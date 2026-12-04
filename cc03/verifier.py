"""Independent raw-key, release, prediction and contrast checks."""

from collections import Counter, defaultdict
from hashlib import sha256
from math import isfinite
from struct import pack, unpack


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
    """Call with readback-verified bytes from one complete partition seal."""
    if len(expected_keys) != len(predictions) or len(set(expected_keys)) != len(expected_keys):
        raise ValueError("incomplete or duplicate panel keys")
    evidence = {}
    for expected, (key, logits, digest) in zip(expected_keys, predictions):
        if key != expected:
            raise ValueError("foreign, duplicate or out-of-order prediction key")
        evidence[key] = score_row(key, logits, digest)
    return evidence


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
