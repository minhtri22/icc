"""PR06 phase integration for the existing Owner-supervised role execution."""

import json
from dataclasses import asdict, replace
from time import monotonic_ns

from cc03 import adjudication, control, evidence


BASE = "fed80342060068478afb6f69fe2eae2a8b37705b"
OWNER_PROPOSAL = "1aa49452a948c4d7158443188214877a06ac6d916b0bd19b81beffc3d7b2fa30"
CLOSEOUT = "c496d4fc0c73b2b1258a54a90c8ccfda2043a9957941e156cf6b9430bb83208d"
CHECKPOINTS = tuple((seed, update) for seed in control.SEEDS for update in (0, 2000))
NS = 10**9
LIMIT = control.Work(score_rows=864, score_passes=6, artifact_bytes=60 * control.MIB,
                     active_ns=210 * NS)
PREPARE = control.Work(artifact_bytes=4 * control.MIB, active_ns=30 * NS)
PASS = replace(control.SCORE_UNIT, artifact_bytes=4 * control.MIB, active_ns=20 * NS)
VERIFY = control.Work(artifact_bytes=31 * control.MIB, active_ns=45 * NS)
RSS, THREADS = 2 * control.GIB, 4
ALLOCATION = {
    "checkpoints": 6, "logical_forwards": 864, "evaluation_seconds": 210,
    "evaluation_artifact_bytes": 60 * control.MIB, "terminal_reserve_seconds": 15,
    "terminal_reserve_bytes": control.MIB, "peak_worker_rss": RSS,
    "max_worker_threads": THREADS, "max_concurrent_workers": 1,
    "extra_optimizer_updates": 0, "retry": 0, "acquisition_headroom_transfer": False,
}
TRAIN_X = "81805340109da70076cce3d1d51890a9bcdaa028e69a04dc5a8c3bf4a5208ae1"


def _require(condition, reason):
    if not condition:
        raise PermissionError(reason)


def _acquisition(accepted, verified):
    """Normalize the already pinned PR05 readback for V04's chronology predicate."""
    _require(verified["status"] == "COMPLETE" and verified["test"] == "LOCKED"
             and verified["completed_updates"] == 6000
             and verified["completed_train_rows"] == 576000, "PR05 acquisition incomplete")
    authority = accepted["authority"]
    _require(verified["journal_snapshot"] == authority["journal_snapshot_sha256"]
             and verified["worker_terminal_sha256"] == authority["worker_terminal_sha256"]
             and verified["admission_sha256"] == authority["admission_sha256"]
             and verified["closure"]["receipt"] == authority["closure_sha256"],
             "PR05 authority binding changed")
    events = {(item["seed"], item["update"]): item for item in verified["seal_events"]}
    _require(len(verified["seal_events"]) == len(events) == len(CHECKPOINTS)
             and tuple(events) == CHECKPOINTS, "incorrect checkpoint order")
    for pin, key in zip(accepted["checkpoint_seals"], CHECKPOINTS, strict=True):
        item = events[key]
        _require((pin["seed"], pin["update"]) == key
                 and item["sha256"] == pin["receipt_sha256"]
                 and item["parameters"] == pin["checkpoint_sha256"], "checkpoint pin mismatch")
    terminals = {int(seed): event for seed, event in verified["terminals"].items()}
    for seed, pin in zip(control.SEEDS, accepted["seed_terminal_receipts"], strict=True):
        _require(seed == pin["seed"] and terminals[seed]["receipt"] == pin["receipt_sha256"],
                 "seed receipt pin mismatch")
    journal = {"identity_sha256": verified["journal_identity"],
               "snapshot_sha256": verified["journal_snapshot"],
               "seeds": {int(seed): events for seed, events in verified["histories"].items()}}
    return verified["closure"], terminals, events, journal


def bind_release(*, proposal, grant, trusted_grant_sha256, release, closeout, verified, pr05_admission):
    """Bind exact bytes before any role can read held-out data.

    The trusted grant digest comes from the Owner authority channel. The separate
    supervisor owns role isolation, one-shot custody and hard resource controls.
    """
    _require(control._digest(trusted_grant_sha256)
             and evidence.sha(grant) == trusted_grant_sha256, "separate Owner TEST grant required")
    admission, authority, receipt = map(json.loads, (proposal, grant, release))
    _require(admission["schema"] == "icc-cc03/pr06-test-release-admission-proposal/1"
             and admission["parent"] == BASE and admission["owner_proposal_sha256"] == OWNER_PROPOSAL
             and admission["pr05_closeout_sha256"] == CLOSEOUT
             and admission["execution_authorized"] is False and admission["test"] == "LOCKED",
             "wrong TEST release admission proposal")
    _require(authority["schema"] == "icc-cc03/pr06-owner-test-grant/1"
             and authority["phase"] == "PR06" and authority["decision"] == "APPROVED"
             and authority["test_release_authorized"] is True
             and authority["evaluation_execution_authorized"] is True
             and authority["proposal_sha256"] == evidence.sha(proposal)
             and authority["release_sha256"] == evidence.sha(release),
             "Owner grant does not approve the exact PR06 release")
    _require(evidence.canonical(receipt) == release
             and receipt["schema"] == "icc-cc03/pr06-test-release/1"
             and receipt["source"] == admission["source_manifest_sha256"]
             and receipt["allocation"] == admission["allocation"] == ALLOCATION
             and receipt["allocation"]["acquisition_headroom_transfer"] is False
             and receipt["train_x"] == TRAIN_X
             and receipt["retry"] == 0
             and all(control._digest(receipt[name]) for name in (
                 "source", "runtime", "config", "roster", "train_x", "resource_receipt", "role_receipt")),
             "unqualified execution binding")
    roles = receipt["principals"]
    _require(roles.keys() == {"control", "custodian", "evaluator", "verifier"}
             and len(set(roles.values())) == 4
             and all(type(p) is str and p for p in roles.values()), "procedural roles must be distinct")
    _require(evidence.sha(closeout) == CLOSEOUT, "PR05 closeout changed")
    accepted = json.loads(closeout)
    _require(evidence.sha(verified) == accepted["authority"]["verified_acquisition_sha256"],
             "PR05 verified-acquisition changed")
    _require(evidence.sha(pr05_admission) == accepted["authority"]["admission_sha256"]
             and json.loads(pr05_admission)["roster"] == receipt["roster"],
             "release does not bind the admitted PR05 roster")
    closure, terminals, seals, journal = _acquisition(accepted, json.loads(verified))
    chrono = {**receipt, "receipt": evidence.sha(release),
              "acquisition_receipts": tuple(receipt["acquisition_receipts"]),
              "seal_digests": tuple(receipt["seal_digests"])}
    control.require_test_release(closure, terminals, seals, chrono, journal)
    _require(receipt["sequence"] > closure["sequence"] + 1,
             "release must follow the PR05 worker terminal")
    return receipt, seals


def _adjudicate(panels, contrast, seed, update):
    train, test = (adjudication.panel_from_ledger(panels[part], seed, update, part)
                   for part in ("TRAIN", "TEST"))
    joined = json.loads(contrast)
    if (evidence.canonical(joined) != contrast
            or joined["schema"] != "icc-cc03/pr06-contrast-ledger/1"
            or joined["panel_ledgers"] != {p: evidence.sha(raw) for p, raw in panels.items()}):
        raise ValueError("contrast ledger does not bind the independent panels")
    pairs = joined["pairs"]
    if adjudication.INVALID in (train.state, test.state):
        if pairs is not None:
            raise ValueError("invalid inputs cannot create contrast denominators")
        state = adjudication.INVALID
    else:
        if len(pairs) != 268 or any(type(row[-1]) is not bool for row in pairs):
            raise ValueError("contrast ledger is incomplete")
        state = adjudication.EXACT if all(row[-1] for row in pairs) else adjudication.NONEXACT
    pair_claim = adjudication.Claim(state, (evidence.sha(contrast), *train.evidence, *test.evidence))
    return train, test, pair_claim


def run(root, supervisor, **authority):
    """Run once under a trusted supervisor. There is no standalone live entry point.

    The supervisor returns observations from one bounded role invocation per unit:
    (result, Work, peak RSS, peak threads, live bytes, I/O bytes). It owns private
    paths and independently enforces time, process, access and artifact bounds.
    """
    started = monotonic_ns()
    release, seals = bind_release(**authority)
    budget = control.Budget(LIMIT, control.TERMINAL, RSS, THREADS)
    order = control.AssayOrder()
    order.next_update = dict.fromkeys(control.SEEDS, 2001)
    # The Owner supervisor binds this allocation to a durable, single-use release.
    # It must never be reopened under another path after a failed invocation.
    _require(supervisor.bind(release, root) == {
        "resource_receipt": release["resource_receipt"], "role_receipt": release["role_receipt"],
        "checkpoints": tuple(seals[key]["parameters"] for key in CHECKPOINTS),
    }, "supervisor did not bind exact roles, resources and checkpoint bytes")
    root.mkdir()
    observations = []
    evidence_refs = {}
    outcome = None
    reason = None
    last_sequence = release["sequence"]

    def unit(name, bound, invoke, score=None):
        before = monotonic_ns()
        if before - started + bound.active_ns + control.TERMINAL.active_ns > LIMIT.active_ns:
            budget.stop = name, ("active_ns",)
            raise RuntimeError("insufficient wall time")
        if not budget.reserve(name, bound, RSS, THREADS):
            raise RuntimeError("preventive reservation stop")
        result, used, rss, threads, disk, io = invoke(bound)
        used = replace(used, active_ns=max(used.active_ns, monotonic_ns() - before))
        count_fields = ("updates", "train_rows", "score_rows", "forward_batches",
                        "backward_batches", "score_passes")
        full = all(getattr(used, field) == getattr(bound, field) for field in count_fields)
        if score is None:
            valid = budget.observe(used, full, rss, threads, disk, io)
        else:
            valid = order.commit_score(budget, *score, used, rss, threads, disk, io)
        observations.append({"unit": name, "reserved": asdict(bound), "observed": asdict(used),
                             "rss": rss, "threads": threads, "disk": disk, "io": io})
        if not valid:
            raise RuntimeError("resource or logical-work observation rejected")
        return result

    try:
        unit("custodian-release", PREPARE, lambda bound: supervisor.release(release, bound))
        predictions = {}
        for seed, update in CHECKPOINTS:
            key = seed, update
            prediction = unit(f"score-{seed}-{update}", PASS, lambda bound:
                              supervisor.evaluate(release, key, seals[key]["parameters"], bound), key)
            if prediction.keys() != {"TRAIN", "TEST"}:
                raise ValueError("incomplete prediction seals")
            sequences = []
            for raw in prediction.values():
                header = json.loads(raw)
                if (header["role"] != "evaluator" or header["principal"] != release["principals"]["evaluator"]
                        or type(header["sequence"]) is not int or header["sequence"] <= last_sequence):
                    raise ValueError("prediction seal predates release or has wrong role")
                sequences.append(header["sequence"])
            last_sequence = max(sequences)
            predictions[key] = prediction
        if order.scored != set(CHECKPOINTS):
            raise ValueError("all twelve panels must be sealed before verification")
        readbacks = unit("independent-verification", VERIFY, lambda bound:
                         supervisor.verify(release, predictions, bound))
        if tuple(readbacks) != CHECKPOINTS:
            raise ValueError("unordered or incomplete independent readback")
        claims = {}
        last_prediction = last_sequence
        for key, (panels, contrast, verifier_seal) in readbacks.items():
            if panels.keys() != {"TRAIN", "TEST"}:
                raise ValueError("incomplete independent panel ledgers")
            seal_info = json.loads(verifier_seal)
            verifier_principal = release["principals"]["verifier"]
            if (type(seal_info["sequence"]) is not int or seal_info["sequence"] <= last_prediction
                    or verifier_seal != evidence.seal_bytes(
                        {"train.json": panels["TRAIN"], "test.json": panels["TEST"], "contrasts.json": contrast},
                        "verifier", verifier_principal, seal_info["sequence"], seal_info["active_ns"],
                        evidence.sha(evidence.canonical(
                            {partition: evidence.sha(raw) for partition, raw in predictions[key].items()})))):
                raise ValueError("incorrect verifier seal or sequence")
            last_sequence = max(last_sequence, seal_info["sequence"])
            for partition, ledger in panels.items():
                header = json.loads(ledger)
                if (header["prediction_seal"] != evidence.sha(predictions[key][partition])
                        or header["verifier"] != verifier_principal):
                    raise ValueError("wrong prediction or verifier receipt")
            claims[key] = _adjudicate(panels, contrast, *key)
            evidence_refs[f"{key[0]}-{key[1]}"] = {
                **{p: evidence.sha(raw) for p, raw in panels.items()}, "contrast": evidence.sha(contrast),
                "verifier_seal": evidence.sha(verifier_seal)}
        decisions = [adjudication.result(seed, adjudication.joint_initial(*claims[seed, 0]),
                                         *claims[seed, 2000]) for seed in control.SEEDS]
        outcome = adjudication.aggregate(decisions, control.SEEDS)
    except Exception as exc:
        reason = type(exc).__name__
        if not budget.stop:
            budget.invalid = budget.invalid or (budget.in_flight or ("integration",))[0]
        if budget.in_flight:
            observations.append({"unit": budget.in_flight[0], "observation": "MISSING_OR_INCOMPLETE"})
        budget.in_flight = None

    budget.begin_cleanup()
    status = "INVALID" if budget.invalid else "RESOURCE_LIMIT_UNRESOLVED" if budget.stop else "COMPLETE"
    terminal = evidence.record(
        "terminal", phase="PR06", status=status, grant=authority["trusted_grant_sha256"],
        reason=reason, withheld=budget.stop, scope="PR06_EVALUATION",
        admission=evidence.sha(authority["proposal"]), active_ns=monotonic_ns() - started,
        work={"charged": asdict(budget.charged), "attempted": asdict(budget.attempted),
              "completed": asdict(budget.completed), "units": observations, "retry": 0},
        peaks={"rss": budget.peak_rss, "threads": budget.peak_threads, "disk": budget.peak_disk},
        evidence=evidence_refs, absent=[name for name in (f"{s}-{u}" for s, u in CHECKPOINTS)
                                        if name not in evidence_refs],
        cleanup="external supervisor terminal observation and sealed readback required",
    )
    members = {"terminal.json": terminal}
    if outcome is not None:
        members["outcome.json"] = evidence.record(
            "outcome", admission=evidence.sha(authority["proposal"]), terminal=evidence.sha(terminal),
            seed_decisions=[
                {**item, **{k: [asdict(c) for c in item[k]]
                            for k in ("claims", "original_claims")}} for item in outcome["seeds"]],
            faults=[], aggregate=outcome["verdict"])
    seal = evidence.seal_bytes(members, "control", release["principals"]["control"],
                               last_sequence + 1,
                               monotonic_ns() - started, evidence.sha(authority["release"]))
    def publish_terminal():
        return evidence.publish(root / "terminal", members, seal, control.TERMINAL.artifact_bytes)

    terminal_digest, used, rss, threads, disk, io = supervisor.finalize(
        publish_terminal, control.TERMINAL)
    valid = (terminal_digest == evidence.sha(seal) and monotonic_ns() - started <= LIMIT.active_ns
             and all(getattr(used, field) == 0 for field in (
                 "updates", "train_rows", "score_rows", "forward_batches", "backward_batches", "score_passes")))
    budget.observe(used, valid, rss, threads, disk, io)
    return {"terminal_sha256": terminal_digest, "status": budget.status(valid)}
