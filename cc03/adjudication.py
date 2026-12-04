"""Decision rules from V02 §§5–6; callers retain all evidence and fault scopes."""

from dataclasses import dataclass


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


def panel(correct, total, expected, evidence):
    if (expected not in (96, 48) or type(total) is not int or type(correct) is not int
            or total != expected or not 0 <= correct <= total):
        raise ValueError("completed panel denominator mismatch")
    return Claim(EXACT if correct == total else NONEXACT, evidence)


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


def aggregate(results, expected_seeds, shared_faults=(), isolated_faults=()):
    if len(expected_seeds) != 3 or tuple(item["seed"] for item in results) != tuple(expected_seeds):
        raise ValueError("three scheduled seed records in order required")
    states = tuple(item["verdict"] for item in results)
    negatives = tuple(item for item in results if item["N"] in FAILURES)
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
    return {"verdict": verdict, "seeds": tuple(results), "shared_faults": tuple(shared_faults),
            "isolated_faults": tuple(isolated_faults), "surviving_failures": () if shared_faults else negatives}
