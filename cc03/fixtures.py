"""Owner-gated synthetic case bodies. The approved supervisor invokes run_case."""

import json
from fractions import Fraction
from hashlib import sha256
from math import isqrt
from struct import pack, unpack

from cc03 import adjudication, control, custodian, evidence, forward, reference, verifier


Q = Fraction
REPLAY = 2


def rounded(value):
    return Q.from_float(float(value))


def same_bits(actual, expected):
    if pack("<d", actual) != pack("<d", float(expected)):
        raise AssertionError("binary64 cell differs")


def cell(low, high):
    same_bits(float(low), high)
    return rounded(low)


def outward(low, high):
    scale = 1 << 1280
    return Q(low * scale // 1, scale), Q(-((-high * scale) // 1), scale)


def exp_cell(operand):
    if operand < -800:
        return Q(0)
    reduced, squares = operand, 0
    while reduced < -Q(1, 2):
        reduced /= 2
        squares += 1
    term = total = Q(1)
    for n in range(1, 161):
        term *= reduced / n
        total += term
    low, high = outward(total + term * reduced / 161, total)
    for _ in range(squares):
        low, high = outward(low * low, high * high)
    return cell(low, high)


def log_cell(operand):
    if operand <= Q(1, 1 << 54):
        return cell(operand - operand * operand / 2, operand)
    r = operand / (2 + operand)
    rr = r * r
    low, power = Q(0), r
    for n in range(160):
        low += 2 * power / (2 * n + 1)
        power *= rr
    return cell(low, low + 2 * power / (321 * (1 - rr)))


def sqrt_cell(operand):
    scale = 1 << 1200
    lower = isqrt(operand * scale * scale // 1)
    return cell(Q(lower, scale), Q(lower + 1, scale))


def expected_loss(z0, z1, target):
    first, second = Q(z0), Q(z1)
    gap = rounded(abs(first - second))
    exp = exp_cell(-gap)
    total = rounded(1 + exp)
    top = int(second > first)
    probabilities = [rounded(exp / total)] * 2
    probabilities[top] = rounded(1 / total)
    return (rounded(log_cell(exp) + (gap if target != top else 0)),
            *(rounded(p - int(k == target)) for k, p in enumerate(probabilities)))


def expected_adam(theta, m, v, g, step):
    theta, m, v, g = map(Q, (theta, m, v, g))
    beta1, beta2 = Q(0.9), Q(0.999)
    p1 = p2 = Q(1)
    for _ in range(step):
        p1, p2 = rounded(p1 * beta1), rounded(p2 * beta2)
    moment = rounded(rounded(beta1 * m) + rounded((1 - beta1) * g))
    square = rounded(g * g)
    variance = rounded(rounded(beta2 * v) + rounded((1 - beta2) * square))
    corrected_m = rounded(moment / rounded(1 - p1))
    corrected_v = rounded(variance / rounded(1 - p2))
    rate = rounded(Q(0.01) * corrected_m)
    denominator = rounded(sqrt_cell(corrected_v) + Q(1e-8))
    return rounded(theta - rounded(rate / denominator)), moment, variance


def numerical_links():
    """Hai hàng giả lập cấp trực tiếp activation và cotangent, độc lập với forward."""
    rows = (
        ((2.0, -1.0), (2.0, 0.0), (2.0, 0.0), (0.75, -0.5)),
        ((-0.5, 1.5), (-0.25, 1.0), (0.0, 1.0), (-0.25, 0.625)),
    )
    weights = (0.5, -2.0, 1.5, 0.25)
    # Các giá trị dưới đây được tính tay theo thứ tự W1, b1, W2, b2.
    expected_rows = (
        (-0.75, 0.375, 0.0, 0.0, -0.375, 0.0, 1.5, 0.0, -1.0, 0.0, 0.75, -0.5),
        (0.0, 0.0, -0.328125, 0.984375, 0.0, 0.65625, 0.0, -0.25, 0.0, 0.625, -0.25, 0.625),
    )
    sums = [0.0] * 12
    for row, expected in zip(rows, expected_rows):
        isolated = [0.0] * 12
        reference.accumulate_row_vjp(isolated, *row, weights)
        for actual, exact in zip(isolated, expected):
            same_bits(actual, exact)
        reference.accumulate_row_vjp(sums, *row, weights)
    gradient = reference.mean_gradient(sums, 2.0)
    oracle_gradient = tuple((Q(a) + Q(b)) / 2 for a, b in zip(*expected_rows))
    for actual, exact in zip(gradient, oracle_gradient):
        same_bits(actual, exact)
    theta = tuple((index - 5) / 8 for index in range(12))
    moment = tuple((3 - index) / 32 for index in range(12))
    variance = tuple((index + 1) / 64 for index in range(12))
    step = 7
    state = (theta, moment, variance)
    divisors = reference.bias_divisors(step)
    transition = reference.adam_transition(state, gradient, divisors)
    expected_state = tuple(zip(*(expected_adam(w, m, v, g, step)
                                 for w, m, v, g in zip(theta, moment, variance, oracle_gradient))))
    assert tuple(map(len, transition)) == (12, 12, 12)
    for candidate, expected in zip(transition, expected_state):
        for actual, exact in zip(candidate, expected):
            same_bits(actual, exact)
    corrupted = (theta, moment, (*variance[:-1], -1.0))
    expect_fault(ArithmeticError, reference.adam_transition, corrupted, gradient, divisors)
    assert corrupted[2][-1] == -1.0 and state == (theta, moment, variance)
    expect_fault(ValueError, reference.adam_transition, state, gradient[:-1], divisors)
    return (*gradient, *(value for member in transition for value in member))


def expect_fault(kind, call, *args):
    try:
        call(*args)
    except kind:
        return
    raise AssertionError(f"expected {kind.__name__}")


def numerics():
    from _sha2 import sha256 as independent_sha

    assert independent_sha(b"abc").hexdigest() == (
        "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
    observed = []
    for layer, index, inputs, outputs in (("W1", 7, 12, 128), ("W2", 11, 128, 2)):
        digest = independent_sha(b"|".join([b"ICC-CC03-V01", b"1009", layer.encode(), str(index).encode()]))
        prefix = int(digest.hexdigest()[:16], 16) // 2048
        scale = sqrt_cell(rounded(Q(6, inputs + outputs)))
        actual = reference.init_weight(1009, layer, index, inputs, outputs)
        same_bits(actual, rounded((Q(prefix, 1 << 52) - 1) * scale))
        observed.append(actual)
    for weights, features, bias, expected in (
        ((2.0**53, 1.0, -(2.0**53)), (1.0, 1.0, 1.0), 0.125, 0.125),
        ((1.25, -0.25), (0.5, -2.0), -0.25, 0.875),
    ):
        value = reference.affine(weights, bias, features)
        same_bits(value, expected)
        observed.append(value)
    for z, expected in ((-2.0, 0.0), (-0.0, 0.0), (0.0, 0.0), (0.25, -0.75)):
        value = reference.relu_vjp(z, -0.75)
        same_bits(value, expected)
        same_bits(forward.relu(z), max(0.0, z))
        observed.append(value)
    for a, b, label in ((0.0, -0.0, 0), (2.5, -1.25, 1), (-4.0, 3.0, 0),
                        (1000.0, 999.5, 0), (1000.0, -1000.0, 1), (0.0, -745.0, 0)):
        loss, derivative = reference.loss_gradient(a, b, label)
        actual = (loss, *derivative)
        for one, two in zip(actual, expected_loss(a, b, label)):
            same_bits(one, two)
        observed.extend(actual)
    weights, bias = reference.affine_vjp_term((0.25, -0.5, 3.0), -0.75)
    for one, two in zip((*weights, bias), (Q(-3, 16), Q(3, 8), Q(-9, 4), Q(-3, 4))):
        same_bits(one, two)
        observed.append(one)
    for state, step in (((0.25, -0.125, 0.0625, 0.375), 1),
                        ((-0.75, 0.125, 0.25, -0.0625), 7),
                        ((0.0625, 0.0, 0.0, 1e-14), 2)):
        actual = reference.adam_scalar(*state, reference.bias_divisors(step))
        for a, b in zip(actual, expected_adam(*state, step)):
            same_bits(a, b)
        observed.extend(actual)
    expect_fault(ArithmeticError, reference.affine, (float("inf"),), 0.0, (1.0,))
    expect_fault(ArithmeticError, reference.loss_gradient, float("nan"), 0.0, 0)
    expect_fault(ArithmeticError, reference.adam_scalar, 0.0, 0.0, 0.0, float("inf"), (0.1, 0.001))
    observed.extend(numerical_links())
    return pack(f"<{len(observed)}d", *observed)


def rows_and_scores():
    examples = (((0, 1, 3, 1, 0, 1), 1), ((0, 3, 1, 1, 0, 1), 1),
                ((1, 1, 3, 1, 0, 1), 0), ((1, 2, 1, 1, 1, 0), 0),
                ((2, 1, 3, 1, 0, 1), 1),
                ((2, 2, 3, 0, 1, 0), 0), ((2, 3, 2, 0, 1, 0), 1),
                ((2, 2, 3, 1, 1, 0), 0))
    predictions = []
    for key, target in examples:
        encoded = pack("<12d", *custodian.encode(key))
        assert custodian.label(key) == target
        verifier.audit_record(key, encoded, target)
        if target:
            logits = pack("<2d", -2.0, 1.0)
        else:
            logits = pack("<2d", 1.0, -2.0)
        predictions.append((key, logits, sha256(encoded).hexdigest()))
    keys = tuple(k for k, _ in examples)
    panel = verifier.score_panel(keys, predictions)
    assert panel["status"] == "VALID" and all(item["correct"] for item in panel["scores"].values())
    _, _, digest = predictions[0]
    tied = verifier.score_row(keys[0], pack("<2d", -0.0, 0.0), digest)
    assert tied["tie"] and not tied["correct"]
    expect_fault(ValueError, verifier.raw, (1, 1, 1, 1, 0, 0))
    expect_fault(ValueError, verifier.audit_record, keys[0], bytes(96), 1)
    expect_fault(ValueError, verifier.audit_record, keys[0], verifier.raw(keys[0])[1], 0)
    missing = verifier.score_panel(keys, predictions[:-1])
    assert missing["scores"] is None and missing["rows"][-1]["reasons"] == ["MISSING_KEY"]
    duplicate = verifier.score_panel(keys, predictions[:-1] + [predictions[0]])
    assert duplicate["scores"] is None and [
        item["position"] for item in duplicate["rows"] if "DUPLICATE_KEY" in item["reasons"]
    ] == [0, 7]
    broken = verifier.score_panel(keys, [(keys[0], pack("<2d", float("nan"), 1.0), "0" * 64),
                                         ("x",), *predictions[2:]])
    assert broken["rows"][0]["reasons"] == ["NONFINITE_LOGITS", "INPUT_DIGEST_MISMATCH"]
    assert broken["rows"][1]["reasons"] == ["MALFORMED_ROW_OR_KEY"] and broken["scores"] is None
    expect_fault(ValueError, verifier.score_row, keys[0], pack("<2d", float("nan"), 1.0), digest)
    expect_fault(ValueError, verifier.score_row, keys[0], predictions[0][1], "0" * 64)
    available = set(keys)
    pairs = {(kind, first, second) for kind, first, second in verifier.pair_keys(keys, keys[5:7])
             if second in available}
    assert pairs == {("SYMMETRY", keys[0], keys[1]), ("IMP_REVERSAL", keys[5], keys[6]),
                     ("IRRELEVANT_FLIP", keys[5], keys[7]),
                     ("OPERATOR_SUBSTITUTION", keys[0], keys[2]),
                     ("OPERATOR_SUBSTITUTION", keys[0], keys[4]),
                     ("OPERATOR_SUBSTITUTION", keys[2], keys[4])}
    return b"rows-and-scores\n"


def seals(root):
    member = {"dummy.bin": bytes.fromhex("00ff1080")}
    seal = evidence.seal_bytes(member, "evaluator-synthetic", "dummy-principal", 2, 3, "dummy-binding")
    path = root / "sealed"
    assert evidence.publish(path, member, seal, 4096) == evidence.sha(seal)
    assert evidence.readback(path, seal, 4096) == member
    expect_fault(FileExistsError, evidence.publish, path, member, seal, 4096)
    expect_fault(ValueError, evidence.readback, path, seal, 1)
    expect_fault(ValueError, evidence.decode_checkpoint, b"")
    # Deliberate corruption of a separate disposable fixture allocation.
    corrupted = root / "corrupted"
    evidence.publish(corrupted, member, seal, 4096)
    (corrupted / "dummy.bin").write_bytes(bytes.fromhex("00ff1180"))
    expect_fault(ValueError, evidence.readback, corrupted, seal, 4096)
    # Seed 17 chỉ là trường metadata giả lập hợp lệ với schema, không tạo seed tensor/roster.
    bindings = dict.fromkeys(evidence.PREDICTION_BINDINGS, "a" * 64)
    bindings.update(seed=17, update=0, partition="TRAIN", evaluator="synthetic")
    metadata = evidence.record("prediction", **bindings, rows="b" * 64,
                               count=96, dtype="<f8", shape=[96, 2])
    assert evidence.prediction_header(metadata, bindings)["shape"] == [96, 2]
    # Đối chứng âm: không nới lỏng tập seed khoa học cho metadata giả lập.
    invalid_seed = {**bindings, "seed": 1009}
    expect_fault(ValueError, lambda: evidence.record(
        "prediction", **invalid_seed, rows="b" * 64, count=96, dtype="<f8", shape=[96, 2]))
    wrong_source = {**bindings, "source": "c" * 64}
    expect_fault(ValueError, evidence.prediction_header, metadata, wrong_source)
    ledger, scores = verifier.verify_prediction(path, seal, 4096, (), bindings, "synthetic")
    record = json.loads(ledger)
    assert scores is None and record["denominators"] is None and record["status"] == "INVALID"
    assert record["prediction_seal"] == evidence.sha(seal)
    assert record["faults"][0]["scope"] == {"seed": 17, "update": 0, "partition": "TRAIN"}
    claim = adjudication.panel_from_ledger(ledger, 17, 0, "TRAIN")
    assert claim.state == adjudication.INVALID and claim.evidence[0] == evidence.sha(ledger)
    return seal


def outcomes():
    a = adjudication
    exact, miss, invalid, pending, stopped = (
        a.Claim(label, ("synthetic",)) for label in (a.EXACT, a.NONEXACT, a.INVALID, a.PENDING, a.RESOURCE))
    matrix = (
        ((miss, exact, exact, exact), (a.EXACT, a.ACQUIRED, a.PASS)),
        ((exact, miss, pending, pending), (a.TRAIN_FAILURE, a.PENDING, a.TRAIN_FAILURE)),
        ((exact, exact, miss, exact), (a.HELDOUT_FAILURE, a.PENDING, a.HELDOUT_FAILURE)),
        ((invalid, miss, pending, stopped), (a.TRAIN_FAILURE, a.INVALID, a.TRAIN_FAILURE)),
        ((miss, exact, exact, miss), (a.HELDOUT_FAILURE, "CRITERION_NOT_MET", a.HELDOUT_FAILURE)),
        ((exact, exact, pending, pending), (a.PENDING, a.PENDING, a.PENDING)),
        ((exact, stopped, stopped, stopped), (a.RESOURCE, a.PENDING, a.PENDING)),
        ((stopped, stopped, stopped, stopped), (a.RESOURCE, a.RESOURCE, a.RESOURCE)),
    )
    decisions = []
    for claims, expected in matrix:
        item = a.result("synthetic-a", *claims)
        assert (item["N"], item["L"], item["verdict"]) == expected
        decisions.append(item)
    assert "REGRESSION" in decisions[1]["diagnostics"]
    assert "RECOMBINATION_REGRESSION" in decisions[2]["diagnostics"]
    ids = "synthetic-a", "synthetic-b", "synthetic-c"
    items = (decisions[3], a.result(ids[1], invalid, invalid, pending, pending),
             a.result(ids[2], stopped, stopped, stopped, stopped))
    assert a.aggregate(items, ids)["verdict"] == "FALSIFIED_SCOPED"
    shared = a.Fault("SHARED", "lỗi điều kiện chung", "a" * 64)
    assert a.aggregate(items, ids, (shared,))["verdict"] == a.INVALID
    assert a.aggregate(items, ids, (shared,))["surviving_failures"] == ()
    all_exact = tuple(a.result(seed, miss, exact, exact, exact) for seed in ids)
    all_stopped = tuple(a.result(seed, stopped, stopped, stopped, stopped) for seed in ids)
    locked = a.result(ids[0], pending, exact, pending, pending)
    assert a.aggregate(all_exact, ids)["verdict"] == a.PASS
    assert a.aggregate(all_stopped, ids)["verdict"] == a.RESOURCE
    assert a.aggregate((locked, *all_stopped[1:]), ids)["verdict"] == a.PENDING
    assert a.aggregate((locked, *items[1:]), ids)["verdict"] == a.INVALID
    linked = (a.result(ids[0], a.Claim(a.NONEXACT, ("a/init",)),
                       a.Claim(a.NONEXACT, ("a/train",)), exact, exact),
              *all_exact[1:])
    initial_only = a.Fault("CHECKPOINT", "lỗi checkpoint đầu", "b" * 64,
                           seed=ids[0], update=0, isolation_receipt="e" * 64,
                           affected_evidence=("a/init",))
    final_train = a.Fault("COMPONENT", "lỗi bằng chứng TRAIN", "c" * 64,
                          seed=ids[0], update=2000, component="TRAIN", isolation_receipt="e" * 64,
                          affected_evidence=("a/train",))
    surviving = a.aggregate(linked, ids, (initial_only,))
    assert surviving["verdict"] == "FALSIFIED_SCOPED" and surviving["seeds"][0]["L"] == a.INVALID
    invalidated = a.aggregate(linked, ids, (final_train,))
    assert invalidated["verdict"] == a.INVALID and invalidated["surviving_failures"] == ()
    ambiguous = a.Fault("CHECKPOINT", "thiếu căn cứ cách ly", "d" * 64, seed=ids[0], update=0)
    assert a.aggregate(linked, ids, (ambiguous,))["shared_faults"] == (ambiguous,)
    crossed = a.Fault("COMPONENT", "mã tham chiếu dùng chung", "f" * 64, seed=ids[0],
                      update=2000, component="TRAIN", isolation_receipt="e" * 64,
                      affected_evidence=("a/train", "synthetic"))
    assert a.aggregate(linked, ids, (crossed,))["shared_faults"] == (crossed,)
    return b"outcomes\n"


def controls():
    Work = control.Work
    stop = Work(artifact_bytes=8, active_ns=4)
    limit = Work(artifact_bytes=32, active_ns=12)
    budget = control.Budget(limit, stop, 100, 1)
    first = Work(artifact_bytes=8, active_ns=4)
    assert budget.reserve("dummy-1", first, 50, 1)
    assert budget.observe(first, True, 49, 1, 8, 8)
    assert not budget.reserve("dummy-2", Work(artifact_bytes=8, active_ns=5), 50, 1)
    assert budget.stop == ("dummy-2", ("active_ns",))
    budget.begin_cleanup()
    assert budget.observe(stop, True, 55, 1, 16, 8)
    assert budget.status(True) == "RESOURCE_LIMIT_UNRESOLVED"
    assert budget.status(False) == "INVALID"
    invalid = control.Budget(limit, stop, 100, 1)
    assert invalid.reserve("dummy-overshoot", first, 50, 1)
    assert not invalid.observe(first, True, 51, 1, 8, 8)
    assert invalid.status(True) == "INVALID"
    expect_fault(PermissionError, control.require_test_release, False, {}, {}, None)
    seed, journal = "synthetic", "a" * 64
    common = {"seed": seed, "journal": journal}
    initial = dict(common, event="CHECKPOINT_SEAL", update=0, sequence=1,
                   sha256="b" * 64, parameters="c" * 64)
    first = dict(common, event="OPTIMIZER_START", update=1, sequence=2,
                 parameters=initial["parameters"])
    last = dict(common, event="OPTIMIZER_COMMIT", update=2000, sequence=3,
                parameters="d" * 64)
    final = dict(common, event="CHECKPOINT_SEAL", update=2000, sequence=4,
                 sha256="e" * 64, parameters=last["parameters"])
    terminal = dict(common, event="ACQUISITION_TERMINAL", update=2000, sequence=5,
                    receipt="f" * 64, initial_seal=initial["sha256"], final_seal=final["sha256"],
                    status="COMPLETE")
    assert control.checkpoint_history(seed, journal, first, last, initial, final, terminal) == (
        1, 2, 3, 4, 5)
    expect_fault(PermissionError, control.checkpoint_history, seed, journal, first, last,
                 {**initial, "sequence": 3}, final, terminal)
    expect_fault(PermissionError, control.checkpoint_history, seed, journal,
                 {**first, "parameters": "0" * 64}, last, initial, final, terminal)
    expect_fault(PermissionError, control.checkpoint_history, seed, journal,
                 {**first, "seed": "other"}, last, initial, final, terminal)
    expect_fault(PermissionError, control.admit_live)
    expect_fault(ValueError, control.role_policy, {})
    return b"controls\n"


def run_case(case_id, root):
    # External Owner-grant validation and enforcement precede even this import.
    if not __debug__:
        raise RuntimeError("fixture assertions must remain enabled")
    if case_id == "F03-SEAL":
        return seals(root)
    cases = {"F01-FP64": numerics, "F02-ROWS": rows_and_scores,
             "F04-VERDICT": outcomes, "F05-CONTROL": controls}
    case = cases[case_id]
    first = case()
    if case_id == "F01-FP64":
        for _ in range(REPLAY - 1):
            assert case() == first
    return first
