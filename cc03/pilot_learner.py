"""CC03-only prospective PR05 learner. No action on import. No evaluator."""
import hashlib
import json
import math
import os
import struct
import sys
import time
from pathlib import Path

SEEDS = (17, 42, 91)
PARAMETERS = 1922
MAX_UPDATES = 6000
MAX_ROWS = 576000

def require(ok, message):
    if not ok:
        raise ValueError(message)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def canonical(obj):
    return (json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("ascii")

def write_new(path, data):
    with path.open("xb") as f:
        require(f.write(data) == len(data), "short write")
        f.flush()
        os.fsync(f.fileno())
    require(path.read_bytes() == data, "readback mismatch")

def run(root, permit_digest):
    # The Owner-operated control entry prepares this exact local image ONLY
    # after a distinct PR05 grant. This is procedural, not OS sandbox authority.
    require(sys.platform == "win32" and sys.version_info[:3] == (3, 12, 10) and sys.getwindowsversion().build == 26300 and sys.maxsize > 2**32, "runtime mismatch")
    permit_bytes = (root / "permit.json").read_bytes()
    require(sha(permit_bytes) == permit_digest, "permit mismatch")
    permit = json.loads(permit_bytes)
    require(permit["phase"] == "PR05" and permit["test"] == "LOCKED" and permit["acquisition_authorized"] is True, "no acquisition grant")
    require(set(p.name for p in root.iterdir()) == {"cc03", "pilot_learner.py", "permit.json", "x.bin", "y.bin"}, "unexpected learner member")
    require(set(p.name for p in (root / "cc03").iterdir()) == {"forward.py", "reference.py"}, "learner source closure")
    require(set(permit["learner_source"]) == {"cc03/forward.py","cc03/reference.py","pilot_learner.py"}, "source binding roster")
    for name, digest in permit["learner_source"].items():
        require(sha((root / name).read_bytes()) == digest, "learner source drift")
    require(not any(p.is_symlink() for p in root.rglob("*")), "unexpected link")
    x, y = (root / "x.bin").read_bytes(), (root / "y.bin").read_bytes()
    require(len(x) == 9216 and len(y) == 96 and sha(x) == permit["x_sha256"] and sha(y) == permit["y_sha256"], "TRAIN binding")
    rows = tuple(struct.iter_unpack("<12d", x))
    require(all(v in (0.0, 1.0) for row in rows for v in row) and all(v in (0, 1) for v in y), "invalid TRAIN bytes")
    sys.path.insert(0, str(root))
    from cc03 import reference
    require(Path(reference.__file__).resolve() == root / "cc03" / "reference.py", "reference origin")
    started = time.monotonic_ns()
    deadline = permit["deadline_ns"]
    step_ns = permit["step_reserve_ns"]
    terminal_ns = permit["terminal_reserve_ns"]
    require(started + terminal_ns < deadline and step_ns > 0, "insufficient budget")
    journal = sha(canonical({"permit": permit_digest, "started": started}))
    ledger = root / "journal.jsonl"
    write_new(ledger, b"")
    byte_cap = permit["acquisition_byte_cap"]
    initial_bytes = sum(p.stat().st_size for p in root.rglob("*") if p.is_file())
    # Append-only journal, fixed-size checkpoints, known terminal reserve.
    # External observed inventory is independently retained by the controller.
    def disk_used():
        return sum(p.stat().st_size for p in root.rglob("*") if p.is_file())
    require(initial_bytes + 1048576 < byte_cap, "insufficient evidence reserve")
    sequence = attempted = completed = 0
    seals = []
    seed_states = {str(s):{"status":"NOT_STARTED","attempted":0,"completed":0,
                           "reason":"not reached"} for s in SEEDS}
    stop = None
    unit_started = None
    current_seed = None
    status, reason = "INVALID", "worker interrupted"
    def event(kind, **fields):
        nonlocal sequence
        sequence += 1
        record = canonical({"event": kind, "sequence": sequence, "journal": journal, "active_ns": time.monotonic_ns()-started, **fields})
        require(len(record) <= 4096, "event too large")
        with ledger.open("ab") as f:
            require(f.write(record) == len(record), "journal short write")
            f.flush()
            os.fsync(f.fileno())
        return sequence
    def reserve(bound, seed, update, action, output=65536):
        nonlocal unit_started
        causes = []
        used = disk_used()
        now = time.monotonic_ns()
        if now + bound + terminal_ns > deadline:
            causes.append("active_wall_ns")
        if used + output + 1048576 > byte_cap:
            causes.append("artifact_bytes")
        if causes:
            event("PREVENTIVE_STOP", seed=seed, update=update, withheld=action,
                  binding_caps=causes, now_ns=now, live_bytes=used,
                  attempted_updates=attempted, completed_updates=completed)
            return causes
        unit_started = now
        event("RESERVATION", seed=seed, update=update, action=action,
              bound_ns=bound, artifact_bound=output, deadline_ns=deadline, now_ns=now, live_bytes=used,
              attempted_updates=attempted, completed_updates=completed)
        return []
    def state_digest(state):
        require(len(state) == 3 and all(len(v) == PARAMETERS for v in state), "state shape")
        return sha(b"".join(struct.pack("<1922d", *v) for v in state))
    def checkpoint(seed, update, state):
        # Same V04 evidence layout: 1922 finite little-endian binary64 values.
        theta = state[0]
        require(len(theta) == PARAMETERS and all(type(v) is float and math.isfinite(v) for v in theta), "checkpoint shape/finite")
        data = struct.pack("<1922d", *theta)
        name = f"seed-{seed}-u{update}"
        write_new(root / (name + ".bin"), data)
        fields = {"schema":"icc-cc03/checkpoint/2", "seed":seed, "update":update,
                  "source":permit["source_digest"], "config":permit["config_digest"],
                  "runtime":permit["runtime_digest"], "train_release":permit["train_seal"],
                  "parameters":sha(data), "journal":journal, "sequence":sequence+1}
        meta = canonical(fields)
        write_new(root / (name + ".json"), meta)
        seal = sha(meta)
        (root / (name + ".bin")).chmod(0o444)
        (root / (name + ".json")).chmod(0o444)
        event("CHECKPOINT_SEAL", seed=seed, update=update, parameters=sha(data), sha256=seal, state_sha256=state_digest(state))
        seals.append({"seed":seed,"update":update,"parameters":sha(data),"receipt":seal})
        return sha(data)
    try:
        event("ACQUISITION_START", permit=permit_digest)
        for seed in SEEDS:
            current_seed = seed
            ss = seed_states[str(seed)]
            caps = reserve(step_ns, seed, 0, "INITIALIZE")
            if caps:
                status, reason = "PREVENTIVE_STOP", "before initialization"
                stop = {"seed":seed,"update":0,"withheld":"INITIALIZE","binding_caps":caps}
                ss.update(status="WITHHELD",reason=reason)
                break
            ss.update(status="IN_PROGRESS",reason=None)
            init_started = unit_started
            event("INITIALIZATION_START", seed=seed, update=0)
            state = reference.initialize(seed)
            previous = checkpoint(seed, 0, state)
            previous_state = state_digest(state)
            require(time.monotonic_ns()-init_started <= step_ns, "initialization/seal reserve overrun")
            initial = seals[-1]["receipt"]
            stopped = False
            for step in range(1, 2001):
                caps = reserve(step_ns, seed, step, "OPTIMIZER_UPDATE")
                if caps:
                    status, reason = "PREVENTIVE_STOP", "before update"
                    stop = {"seed":seed,"update":step,"withheld":"OPTIMIZER_UPDATE","binding_caps":caps}
                    ss.update(status="RESOURCE_LIMIT_UNRESOLVED",reason=reason)
                    stopped = True
                    break
                require(attempted < MAX_UPDATES and completed == attempted, "work cap/order")
                attempted += 1
                ss["attempted"] += 1
                begin = unit_started
                event("OPTIMIZER_START", seed=seed, update=step, parameters=previous, state_sha256=previous_state, attempted_rows=attempted*96, attempted_updates=attempted)
                loss, candidate = reference.update(state, rows, y, step)
                after = sha(struct.pack("<1922d", *candidate[0]))
                after_state = state_digest(candidate)
                # All state produced before commit; overrun is invalid, not a
                # compliant resource stop. No retry or partial final checkpoint.
                require(time.monotonic_ns()-begin <= step_ns and time.monotonic_ns()+terminal_ns <= deadline, "observed unit overrun")
                event("OPTIMIZER_COMMIT", seed=seed, update=step, before=previous, parameters=after,
                      loss_fp64le=struct.pack("<d", loss).hex(), state_before=previous_state, state_after=after_state, completed_rows=(completed+1)*96, completed_updates=completed+1, forward_batches=completed+1, backward_batches=completed+1)
                state, previous, previous_state = candidate, after, after_state
                completed += 1
                ss["completed"] += 1
                require(time.monotonic_ns()-begin <= step_ns and time.monotonic_ns()+terminal_ns <= deadline,
                        "complete unit incl journal exceeded reserve")
            if stopped:
                break
            caps = reserve(step_ns, seed, 2000, "FINAL_SEAL")
            if caps:
                status, reason = "PREVENTIVE_STOP", "before final seal"
                stop = {"seed":seed,"update":2000,"withheld":"FINAL_SEAL","binding_caps":caps}
                ss.update(status="RESOURCE_LIMIT_UNRESOLVED",reason=reason)
                break
            seal_started = unit_started
            checkpoint(seed, 2000, state)
            event("ACQUISITION_TERMINAL", seed=seed, update=2000, status="COMPLETE", initial_seal=initial, final_seal=seals[-1]["receipt"])
            require(time.monotonic_ns()-seal_started <= step_ns, "final seal reserve overrun")
            ss.update(status="COMPLETE",reason=None)
        else:
            require(attempted == completed == MAX_UPDATES and len(seals) == 6, "incomplete acquisition")
            event("ACQUISITION_CLOSED", completed_updates=completed, test="LOCKED")
            status, reason = "COMPLETE", None
    except Exception as exc:
        status, reason = "INVALID", type(exc).__name__ + ": " + str(exc)
        if current_seed is not None:
            seed_states[str(current_seed)].update(status="INVALID",reason=reason)
    finally:
        for ss in seed_states.values():
            if ss["status"] == "NOT_STARTED":
                ss.update(reason="not reached after " + status)
        if status == "PREVENTIVE_STOP":
            require(stop is not None, "missing withheld work")
        if time.monotonic_ns() >= deadline:
            status, reason = "INVALID", "terminal deadline reached"
        event("WORKER_TERMINAL", status=status, reason=reason, attempted=attempted, completed=completed)
        terminal = {"status":status,"reason":reason,"journal":journal,"journal_snapshot":sha(ledger.read_bytes()),
                    "attempted_updates":attempted,"completed_updates":completed,
                    "attempted_train_rows":attempted*96,"completed_train_rows":completed*96,
                    "seals":seals,"elapsed_ns":time.monotonic_ns()-started,"test":"LOCKED","runtime":{"python_version":sys.version.split()[0],"windows_build":sys.getwindowsversion().build,"pointer_bits":struct.calcsize("P")*8},"completed_forward_batches":completed,"completed_backward_batches":completed,
                    "seed_states":seed_states,"stop":stop,"permit_sha256":permit_digest,
                    "started_monotonic_ns":started,"partial_native_work":"UNKNOWN_IF_INVALID_IN_FLIGHT",
                    "heldout_forwards":0,"score_forwards":0}
        write_new(root / "worker-terminal.json", canonical(terminal))
        require(time.monotonic_ns() <= deadline and disk_used() <= byte_cap,"worker terminal overrun")
    return 0 if status in ("COMPLETE","PREVENTIVE_STOP") else 1

if __name__ == "__main__":
    require(len(sys.argv) == 2, "exact permit digest required")
    sys.exit(run(Path(__file__).resolve().parent, sys.argv[1]))
