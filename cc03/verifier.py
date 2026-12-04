"""Independent raw-key, release, prediction and contrast checks."""

import json
import re
from collections import Counter, defaultdict
from hashlib import sha256
from math import isfinite
from struct import pack, unpack

from cc03 import evidence


TABLES = ((0, 0, 0, 1), (0, 1, 1, 0), (1, 1, 0, 1))


def raw(key):
    if (type(key) is not tuple or len(key) != 6 or any(type(v) is not int for v in key)
            or not 0 <= key[0] < 3 or not 1 <= key[1] <= 3 or not 1 <= key[2] <= 3
            or key[1] == key[2] or any(v < 0 or v > 1 for v in key[3:])):
        raise ValueError("illegal raw key")
    op, left, right, *bits = key
    a, b = bits[left - 1], bits[right - 1]
    features = [0.0] * 12
    features[:3] = map(float, bits)
    features[3 + op] = features[5 + left] = features[8 + right] = 1.0
    return TABLES[op][2 * a + b], pack("<12d", *features)


def family(key):
    op, left, right = key[:3]
    if op < 2:
        left, right = sorted((left, right))
    return op, left, right


def audit_record(key, encoded, stored_label):
    target, expected = raw(key)
    if type(stored_label) is not int or target != stored_label or expected != encoded:
        raise ValueError("label or encoding discrepancy")


def audit_roster(records, committed_pairs):
    expected_pairs = {(1, 2), (1, 3), (2, 3)}
    if len(committed_pairs) != 3 or set(committed_pairs) != expected_pairs:
        raise ValueError("invalid committed pair assignment")
    if len(records) != 144:
        raise ValueError("incorrect domain size")
    previous = ()
    family_counts = Counter()
    labels = Counter()
    exposed = defaultdict(set)
    for key, partition, encoded, stored in records:
        audit_record(key, encoded, stored)
        if key <= previous:
            raise ValueError("duplicate or out-of-order raw key")
        previous = key
        op, i, j, *bits = key
        expected_partition = "TEST" if tuple(sorted((i, j))) == committed_pairs[op] else "TRAIN"
        if partition != expected_partition:
            raise ValueError("crossed split commitment")
        family_counts[partition, family(key)] += 1
        labels[partition, op, stored] += 1
        if partition == "TRAIN":
            exposed[op].add((bits[i - 1], bits[j - 1]))
    train_families = sum(p == "TRAIN" for p, _ in family_counts)
    if (train_families != 8 or len(family_counts) != 12
            or any(count != (8 if f[0] == 2 else 16) for (_, f), count in family_counts.items())
            or any(len(exposed[op]) != 4 for op in range(3))):
        raise ValueError("incomplete family/operand coverage")
    for partition, counts in (("TRAIN", ((24, 8), (16, 16), (8, 24))),
                              ("TEST", ((12, 4), (8, 8), (4, 12)))):
        for op, (negative, positive) in enumerate(counts):
            if (labels[partition, op, 0], labels[partition, op, 1]) != (negative, positive):
                raise ValueError("incorrect label counts")
    return dict(family_counts), dict(labels)


def score_row(key, logit_bytes, input_sha):
    target, features = raw(key)
    if (sha256(features).hexdigest() != input_sha or type(logit_bytes) is not bytes
            or len(logit_bytes) != 16):
        raise ValueError("invalid input/logit binding")
    logits = unpack("<2d", logit_bytes)
    if not all(map(isfinite, logits)):
        raise ValueError("nonfinite logits")
    return {"target": target, "tie": logits[0] == logits[1], "family": family(key),
            "correct": logits[target] > logits[1 - target]}


def score_panel(expected_keys, predictions):
    """Lưu vị trí và lỗi của mọi dòng. Bảng INVALID không tạo mẫu số khoa học."""
    expected_keys = tuple(expected_keys)
    if len(set(expected_keys)) != len(expected_keys) or not expected_keys:
        raise ValueError("tập khóa đối chiếu trùng hoặc rỗng")
    for key in expected_keys:
        raw(key)
    expected_set = set(expected_keys)
    prepared = []
    for row in predictions:
        try:
            key, logits, input_sha = row
            key = tuple(key)
            raw(key)
            prepared.append((key, logits, input_sha))
        except (TypeError, ValueError):
            prepared.append(None)
    seen = Counter(row[0] for row in prepared if row is not None)
    scores, ledger = {}, []
    for position, row in enumerate(prepared):
        item = {"position": position, "key": None, "status": "INVALID", "reasons": []}
        ledger.append(item)
        if row is None:
            item["reasons"].append("MALFORMED_ROW_OR_KEY")
            continue
        key, logits, input_sha = row
        item["key"] = key
        if key not in expected_set:
            item["reasons"].append("FOREIGN_KEY")
        elif position >= len(expected_keys) or key != expected_keys[position]:
            item["reasons"].append("OUT_OF_ORDER_KEY")
        if seen[key] > 1:
            item["reasons"].append("DUPLICATE_KEY")
        if type(logits) is str and re.fullmatch(r"[0-9a-f]{32}", logits):
            logits = bytes.fromhex(logits)
        if type(logits) is not bytes or len(logits) != 16:
            item["reasons"].append("INVALID_LOGIT_REPRESENTATION")
        elif not all(map(isfinite, unpack("<2d", logits))):
            item["reasons"].append("NONFINITE_LOGITS")
        if sha256(raw(key)[1]).hexdigest() != input_sha:
            item["reasons"].append("INPUT_DIGEST_MISMATCH")
        if not item["reasons"]:
            scores[key] = score_row(key, logits, input_sha)
            item.update(scores[key], status="VALID")
    for key in expected_keys:
        if key not in seen:
            ledger.append({"position": None, "key": key, "status": "INVALID",
                           "reasons": ["MISSING_KEY"]})
    invalid = any(row["status"] == "INVALID" for row in ledger)
    return {"status": "INVALID" if invalid else "VALID", "rows": ledger,
            "scores": None if invalid else scores}


def verify_prediction(root, seal, byte_limit, expected_keys, expected_binding, verifier):
    """Bảo toàn niêm phong dự đoán và tạo sổ đối chiếu riêng, kể cả khi lỗi."""
    scope = {key: expected_binding[key] for key in ("seed", "update", "partition")}
    if expected_binding.keys() != evidence.PREDICTION_BINDINGS or not verifier:
        raise ValueError("thiếu nguồn đối chiếu độc lập")
    seal_digest = evidence.sha(seal)
    expected_keys = tuple(expected_keys)
    faults = []
    panel = {"status": "INVALID", "rows": [], "scores": None}
    try:
        members = evidence.readback(root, seal, byte_limit)
        if members.keys() != {"prediction.json", "rows.json"}:
            raise ValueError("bộ tệp dự đoán không khớp schema")
        provenance = json.loads(seal)
        if (provenance["role"] != "evaluator" or provenance["principal"] != expected_binding["evaluator"]
                or provenance["binding"] != evidence.sha(evidence.canonical(expected_binding))):
            raise ValueError("niêm phong không khớp vai trò và phạm vi bảng dự đoán")
        header = evidence.prediction_header(members["prediction.json"], expected_binding)
        if len(expected_keys) != header["count"] or expected_keys != tuple(sorted(expected_keys)):
            raise ValueError("sai số dòng trong bộ khóa đối chiếu")
        encoded = members["rows.json"]
        if header["rows"] != evidence.sha(encoded):
            raise ValueError("mã băm dãy dự đoán không khớp")
        predictions = json.loads(encoded)
        if type(predictions) is not list or evidence.canonical(predictions) != encoded:
            raise ValueError("dãy dự đoán không ở dạng tuần tự chuẩn")
        panel = score_panel(expected_keys, predictions)
    except (OSError, KeyError, TypeError, ValueError) as exc:
        faults.append({"scope": scope, "reason": "PANEL_EVIDENCE_INVALID", "detail": str(exc)})
    faults.extend({"scope": scope, "position": row["position"], "key": row["key"],
                   "reason": reason} for row in panel["rows"] for reason in row["reasons"])
    stats = diagnostics(panel["scores"]) if panel["scores"] is not None else None
    denominators = None
    if stats is not None:
        denominators = {"correct": stats["correct"], "total": stats["total"]}
        for entry in ("family", "label"):
            stats[entry] = list(sorted(stats[entry].items()))
    ledger = evidence.record("correctness", prediction_seal=seal_digest, verifier=verifier,
                             **scope, status=panel["status"], rows=panel["rows"], faults=faults,
                             denominators=denominators, diagnostics=stats, pairs=None)
    return ledger, panel["scores"]


def pair_keys(keys, heldout_keys):
    """Enumerate independently from sealed raw keys, without additional forwards."""
    legal = set(keys)
    held = set(heldout_keys)
    if not held <= legal:
        raise ValueError("foreign heldout key")
    for first in sorted(legal):
        op, i, j, *bits = first
        raw(first)
        swap = op, j, i, *bits
        flip_bits = list(bits)
        remaining = 6 - i - j - 1
        flip_bits[remaining] ^= 1
        flip = op, i, j, *flip_bits
        if first < swap:
            if op < 2:
                yield "SYMMETRY", first, swap
            elif first in held and bits[i - 1] != bits[j - 1]:
                if swap not in held:
                    raise ValueError("heldout implication direction missing")
                yield "IMP_REVERSAL", first, swap
        if first < flip:
            yield "IRRELEVANT_FLIP", first, flip
        for alternative in range(op + 1, 3):
            yield "OPERATOR_SUBSTITUTION", first, (alternative, i, j, *bits)


def score_contrasts(scored, heldout):
    if len(scored) != 144 or len(heldout) != 48:
        raise ValueError("sealed full TRAIN/TEST join required")
    ledger = []
    counts = Counter()
    for kind, first, second in pair_keys(scored, heldout):
        if second not in scored:
            raise ValueError("missing contrast endpoint")
        one, two = scored[first], scored[second]
        expected = raw(first)[0], raw(second)[0]
        targets = one["target"], two["target"]
        relation = expected[0] != expected[1]
        if (targets != expected or (kind == "IMP_REVERSAL" and not relation)
                or (kind in ("SYMMETRY", "IRRELEVANT_FLIP") and relation)):
            raise ValueError("contrast relation or independent target discrepancy")
        held_count = int(first in heldout) + int(second in heldout)
        counts[kind, held_count] += 1
        ledger.append((kind, first, second, held_count, relation, one["correct"], two["correct"],
                       one["correct"] and two["correct"]))
    expected_counts = {("IMP_REVERSAL", 2): 4, ("SYMMETRY", 0): 32, ("SYMMETRY", 2): 16,
                       ("IRRELEVANT_FLIP", 0): 48, ("IRRELEVANT_FLIP", 2): 24,
                       ("OPERATOR_SUBSTITUTION", 0): 48, ("OPERATOR_SUBSTITUTION", 1): 96}
    if counts != expected_counts:
        raise ValueError("contrast denominator mismatch")
    return ledger


def diagnostics(scored):
    if not scored:
        raise ValueError("missing scored observations")
    family_counts = defaultdict(lambda: [0, 0])
    label_counts = defaultdict(lambda: [0, 0])
    for row in scored.values():
        for counts in (family_counts[row["family"]], label_counts[row["target"]]):
            counts[0] += int(row["correct"])
            counts[1] += 1
    rates = [correct / total for correct, total in family_counts.values()]
    return {"correct": sum(row["correct"] for row in scored.values()), "total": len(scored),
            "family": dict(family_counts), "label": dict(label_counts),
            "worst": min(rates), "macro": sum(rates) / len(rates)}
