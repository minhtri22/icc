"""Decision rules from V02 §§5–6; callers retain all evidence and fault scopes."""

import json
import re
from dataclasses import dataclass

from cc03 import evidence


EXACT = "EXACT"
NONEXACT = "NONEXACT"
INVALID = "INVALID"
PENDING = "UNRESOLVED"
RESOURCE = "RESOURCE_LIMIT_UNRESOLVED"
BLOCKERS = (INVALID, PENDING, RESOURCE)
TRAIN_FAILURE = "ACQUISITION_FAILURE"
HELDOUT_FAILURE = "RECOMBINATION_FAILURE"
FAILURES = (TRAIN_FAILURE, HELDOUT_FAILURE)
PASS = "PASS_SCOPED"
ACQUIRED = "ACQUIRED"


@dataclass(frozen=True)
class Claim:
    state: str
    evidence: tuple[str, ...]

    def __post_init__(self):
        if self.state not in (EXACT, NONEXACT, *BLOCKERS) or not self.evidence:
            raise ValueError("claim requires an explicit state and evidence or reason")


@dataclass(frozen=True)
class Fault:
    """Phạm vi được đề xuất cùng tham chiếu bằng chứng và hồ sơ chứng minh cách ly."""

    scope: str
    reason: str
    receipt: str
    seed: int | str | None = None
    update: int | None = None
    component: str | None = None
    isolation_receipt: str | None = None
    affected_evidence: tuple[str, ...] = ()

    def __post_init__(self):
        if self.scope not in ("SHARED", "SEED", "CHECKPOINT", "COMPONENT"):
            raise ValueError("phạm vi lỗi không hợp lệ")
        if not self.reason or not isinstance(self.receipt, str) or not re.fullmatch(
                r"[0-9a-f]{64}", self.receipt):
            raise ValueError("lỗi cần lý do và biên nhận")


# Trình tự các mục phải khớp với trường claims do result tạo ra.
DEPENDENCIES = (
    (0, frozenset({"CHECKPOINT", "TRAIN", "TEST", "CONTRAST"})),
    (2000, frozenset({"CHECKPOINT", "TRAIN"})),
    (2000, frozenset({"CHECKPOINT", "TEST"})),
    (2000, frozenset({"CHECKPOINT", "TRAIN", "TEST", "CONTRAST"})),
)


def _fault_targets(fault, results):
    """Trả phạm vi cô lập có căn cứ, hoặc lan lỗi ra phạm vi dùng chung."""
    seeds = {item["seed"] for item in results}
    if fault.scope == "SHARED":
        return None
    if (fault.seed not in seeds or not isinstance(fault.isolation_receipt, str)
            or fault.isolation_receipt == fault.receipt
            or not re.fullmatch(r"[0-9a-f]{64}", fault.isolation_receipt)):
        return None
    if fault.scope == "SEED":
        if fault.update is not None or fault.component is not None:
            return None
        claim_indices = frozenset(range(len(DEPENDENCIES)))
    else:
        if type(fault.update) is not int or fault.update not in (0, 2000):
            return None
        if fault.scope == "CHECKPOINT" and fault.component is not None:
            return None
        if fault.scope == "COMPONENT" and fault.component not in {"TRAIN", "TEST", "CONTRAST"}:
            return None
        claim_indices = frozenset(
            index for index, (update, components) in enumerate(DEPENDENCIES)
            if fault.update == update
            and (fault.scope == "CHECKPOINT" or fault.component in components))
    evidence_ids = set(fault.affected_evidence)
    located = set()
    for item in results:
        for index, claim in enumerate(item["claims"]):
            overlap = evidence_ids.intersection(claim.evidence)
            if overlap and (item["seed"] != fault.seed or index not in claim_indices):
                return None
            located.update(overlap)
    if not located or located != evidence_ids:
        return None
    return claim_indices


def panel(correct, total, expected, evidence):
    if (expected not in (96, 48) or type(total) is not int or type(correct) is not int
            or total != expected or not 0 <= correct <= total):
        raise ValueError("completed panel denominator mismatch")
    return Claim(EXACT if correct == total else NONEXACT, evidence)


def panel_from_ledger(data, seed, update, partition):
    """Dùng sổ đã đọc lại và giữ mã định danh nguồn trong phụ thuộc của kết luận."""
    fields = json.loads(data)
    if (type(fields) is not dict or fields.pop("schema", None) != "icc-cc03/correctness/2"
            or evidence.record("correctness", **fields) != data
            or (fields["seed"], fields["update"], fields["partition"]) != (seed, update, partition)
            or partition not in ("TRAIN", "TEST") or update not in (0, 2000)
            or type(fields["prediction_seal"]) is not str
            or not re.fullmatch(r"[0-9a-f]{64}", fields["prediction_seal"])):
        raise ValueError("sổ kết quả không khớp phạm vi đã xác nhận")
    bindings = (evidence.sha(data), fields["prediction_seal"])
    if fields["status"] == "INVALID" and fields["faults"] and fields["denominators"] is None:
        return Claim(INVALID, bindings)
    if fields["status"] != "VALID" or fields["faults"]:
        raise ValueError("trạng thái sổ kết quả không nhất quán")
    expected = 96 if partition == "TRAIN" else 48
    counts = fields["denominators"]
    rows = fields["rows"]
    if (type(counts) is not dict or len(rows) != expected
            or any(row["status"] != "VALID" or type(row["correct"]) is not bool for row in rows)
            or sum(row["correct"] for row in rows) != counts["correct"]):
        raise ValueError("mẫu số hoặc số đúng của sổ kết quả không khớp")
    return panel(counts["correct"], counts["total"], expected, bindings)


def _blocker(*states):
    return next(label for label in BLOCKERS if label in states)


def joint_initial(train, test, required_pairs):
    claims = (train, test, required_pairs)
    states = tuple(claim.state for claim in claims)
    validity = tuple(dict.fromkeys(reason for claim in claims for reason in claim.evidence))
    if all(state in (EXACT, NONEXACT) for state in states):
        return Claim(NONEXACT if NONEXACT in states else EXACT, validity)
    return Claim(_blocker(*states), validity)


def result(seed, initial, train, test, required_pairs):
    final = (train.state, test.state, required_pairs.state)
    if final[0] == NONEXACT:
        native = TRAIN_FAILURE
    elif final[0] == EXACT and NONEXACT in final[1:]:
        native = HELDOUT_FAILURE
    elif final == (EXACT, EXACT, EXACT):
        native = EXACT
    else:
        native = _blocker(*final)
    diagnostics = []
    if initial.state == EXACT:
        learned = PENDING
        diagnostics.append("FIXED_UPDATE_0_COMPETENCE")
        if native in FAILURES:
            diagnostics.append("REGRESSION" if native == TRAIN_FAILURE else "RECOMBINATION_REGRESSION")
    elif initial.state == NONEXACT:
        learned = ACQUIRED if native == EXACT else "CRITERION_NOT_MET" if native in FAILURES else native
    else:
        learned = _blocker(initial.state, native, *final)
    if native in FAILURES:
        verdict = native
    elif native == EXACT and learned == ACQUIRED:
        verdict = PASS
    else:
        verdict = _blocker(native, learned)
    return {"seed": seed, "N": native, "L": learned, "verdict": verdict,
            "diagnostics": diagnostics, "claims": (initial, train, test, required_pairs)}


def aggregate(results, expected_seeds, faults=()):
    results = tuple(results)
    if len(expected_seeds) != 3 or len(set(expected_seeds)) != 3 or (
            tuple(item["seed"] for item in results) != tuple(expected_seeds)):
        raise ValueError("three scheduled seed records in order required")
    resolved = tuple((fault, _fault_targets(fault, results)) for fault in faults)
    shared_faults = tuple(fault for fault, targets in resolved if targets is None)
    isolated_faults = tuple(fault for fault, targets in resolved if targets is not None)
    assessed = []
    for item in results:
        claims = []
        for index, claim in enumerate(item["claims"]):
            affected = tuple(fault.receipt for fault, targets in resolved
                             if targets is None or (item["seed"] == fault.seed and index in targets))
            claims.append(Claim(INVALID, (*claim.evidence, *affected)) if affected else claim)
        adjudicated = result(item["seed"], *claims)
        adjudicated["original_claims"] = item["claims"]
        assessed.append(adjudicated)
    states = tuple(item["verdict"] for item in assessed)
    negatives = tuple(item for item in assessed if item["N"] in FAILURES)
    if shared_faults:
        verdict = INVALID
    elif negatives:
        verdict = "FALSIFIED_SCOPED"
    elif isolated_faults or INVALID in states:
        verdict = INVALID
    elif states == (PASS, PASS, PASS):
        verdict = PASS
    else:
        verdict = _blocker(*states)
    return {"verdict": verdict, "seeds": tuple(assessed), "shared_faults": shared_faults,
            "isolated_faults": isolated_faults, "surviving_failures": negatives}
