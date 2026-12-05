"""CC03-only prospective PR05 admission and TRAIN delivery.

Owner is the trusted control principal under Addendum B. No scientific
authority exists without a separate exact Owner grant and admitted source.
This module does not launch a worker, access the roster or release TEST.
"""
import hashlib
import json
import os
import sys
from pathlib import Path

AUTHORITY = "4c836df97ff1fbc352791038a9cd643759906084"
CANDIDATE = "7f68e91b74ae18301844fbcf10648035f69cec18"
PUBLIC_RECEIPT = "8f964e0e80e2731c51b6a2fab3a6cb19892318478ee6f6e5a4ae32ca94fa18a4"
TRAIN_SEAL = "0426e942acc9c8628b21859e2e38a79da3aa6de16227bad488dd49b5810e8079"
AUDIT_SEAL = "8419fce5c5cfb95a0e8814e8d9d05226ec5728b5332db56fa263b6cf480c8800"
MANIFEST = "eb961eea2b91cf4099accc7b2769a3b3e850ea91b58f6de90639e2686d9c755d"
LEARNER = ("cc03/forward.py", "cc03/reference.py", "pilot_learner.py")

def require(ok, message):
    if not ok:
        raise PermissionError(message)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def read(path, limit=1048576):
    require(path.is_file() and not path.is_symlink(), "ordinary file required")
    with path.open("rb") as f:
        data = f.read(limit+1)
    require(len(data) <= limit, "bounded read exceeded")
    return data

def canonical(obj):
    return (json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False)+"\n").encode("ascii")

def write_new(path, data):
    with path.open("xb") as f:
        require(f.write(data) == len(data), "short delivery")
        f.flush()
        os.fsync(f.fileno())
    require(read(path) == data, "delivery readback")

def bind(repo, private_root, grant_path, grant_sha):
    """Read-only binding, before delivery. Trusted explicit grant is external.
    A hash identifies bytes, not an authenticated identity; Owner must supply
    the exact grant hash independently through the authorized control path.
    """
    raw = read(grant_path)
    require(sha(raw) == grant_sha, "grant digest mismatch")
    grant = json.loads(raw)
    require(grant["schema"] == "icc-cc03/pilot-pr05-owner-grant/1"
            and grant["phase"] == "PR05" and grant["decision"] == "APPROVED"
            and grant["acquisition_authorized"] is True and grant["learner_delivery_authorized"] is True
            and grant["test"] == "LOCKED" and grant["authority"] == AUTHORITY
            and grant["candidate"] == CANDIDATE and grant["public_receipt"] == PUBLIC_RECEIPT
            and grant["train_seal"] == TRAIN_SEAL and grant["audit_seal"] == AUDIT_SEAL,
            "missing exact separate PR05 authority")
    require(sys.platform == "win32" and sys.version_info[:3] == (3,12,10)
            and sys.maxsize > 2**32 and sys.getwindowsversion().build == 26300, "runtime mismatch")
    manifest_raw = read(repo / "docs/ICC_F1_PR03_CC03_NON_ROSTER_FIXTURE_MANIFEST_V04.json")
    require(sha(manifest_raw) == MANIFEST, "V04 manifest mismatch")
    manifest = json.loads(manifest_raw)
    for name, pin in manifest["source_and_config"].items():
        data = read(repo / name)
        require(len(data) == pin["bytes"] and sha(data) == pin["sha256"], "frozen V04 source drift")
    integration = grant["integration_source"]
    require(set(integration) == {"cc03/pilot_admission.py","cc03/pilot_learner.py","cc03/pilot_acquisition.ps1"}, "integration source roster")
    for name,digest in integration.items():
        require(sha(read(repo / name)) == digest, "integration source drift")
    py = Path(sys.executable).resolve().parent
    runtime = manifest["runtime"]
    for name,digest in runtime["python_files"].items():
        require(sha(read(py / name, 67108864)) == digest, "Python runtime pin mismatch")
    for name,digest in runtime["windows_files"].items():
        require(sha(read(Path(os.environ["SystemRoot"]) / "System32" / name, 67108864)) == digest, "Windows runtime pin mismatch")
    receipt = read(private_root / "public-receipt.json")
    require(sha(receipt) == PUBLIC_RECEIPT, "public receipt mismatch")
    public = json.loads(receipt)
    require(public["Status"] == "TRAIN_PREPARATION_COMPLETE_PENDING_DISTINCT_ACCEPTANCE"
            and public["TrainPreparation"]["learner_delivery"] is False
            and public["TrainPreparation"]["heldout_release"] is False, "preparation state")
    # Reuse V04 seal readback in control, not learner. Only TRAIN members.
    sys.path.insert(0, str(repo))
    from cc03 import evidence
    root = private_root / "train-prepared"
    seal = read(root / "seal.json")
    meta = json.loads(seal)
    require(sha(seal) == TRAIN_SEAL and meta["role"] == "custodian"
            and meta["sequence"] == 4 and meta["binding"] == AUDIT_SEAL, "TRAIN seal provenance")
    members = evidence.readback(root, seal, 1048576)
    require(set(members) == {"x.bin","y.bin","release.json"}, "TRAIN member roster")
    release = json.loads(members["release.json"])
    x,y = members["x.bin"],members["y.bin"]
    require(release["schema"] == "icc-cc03/train-preparation/1"
            and release["authority"] == AUTHORITY and release["candidate"] == CANDIDATE
            and release["audit_seal_sha256"] == AUDIT_SEAL
            and release["learner_delivery_authorized"] is False and release["heldout_release_authorized"] is False
            and release["X"] == {"dtype":"<f8","shape":[96,12],"sha256":sha(x)}
            and release["y"] == {"dtype":"u1","shape":[96],"sha256":sha(y)}
            and len(x) == 9216 and len(y) == 96, "TRAIN data binding")
    return grant, manifest, x, y

def deliver(repo, private_root, grant_path, grant_sha, deadline_ns):
    grant, manifest, x, y = bind(repo, private_root, grant_path, grant_sha)
    import time
    require(grant["preparation_charge_seconds"] >= 90
            and grant["evaluation_reserve_seconds"] > 15
            and grant["acquisition_cap_seconds"] > 30
            and grant["preparation_charge_seconds"] + grant["evaluation_reserve_seconds"] + grant["acquisition_cap_seconds"] <= 1800
            and grant["acquisition_byte_cap"] > 1048576
            and grant["evaluation_byte_reserve"] > 1048576
            and grant["acquisition_byte_cap"] + grant["evaluation_byte_reserve"] + 4194304 <= 268435456,
            "aggregate allocation exceeds scientific cap")
    # Exact budget is reserved before delivery by the Owner control wrapper.
    require(type(deadline_ns) is int and time.monotonic_ns() < deadline_ns
            and type(grant["step_reserve_ns"]) is int and grant["step_reserve_ns"] > 0
            and type(grant["terminal_reserve_ns"]) is int and grant["terminal_reserve_ns"] >= 15_000_000_000,
            "missing reserve")
    require(grant["step_reserve_ns"] + grant["terminal_reserve_ns"] < deadline_ns - time.monotonic_ns(), "insufficient initial reserve")
    root = private_root / "learner-pr05"
    require(not root.exists(), "one acquisition allocation; no retry")
    root.mkdir()
    (root / "cc03").mkdir()
    source = {}
    for name in LEARNER:
        rel = name if name.startswith("cc03/") else "cc03/" + name
        data = read(repo / rel)
        source[name] = sha(data)
        write_new(root / name, data)
    write_new(root / "x.bin", x)
    write_new(root / "y.bin", y)
    permit = {"phase":"PR05","test":"LOCKED","acquisition_authorized":True,
              "owner_grant":grant_sha,"train_seal":TRAIN_SEAL,"x_sha256":sha(x),"y_sha256":sha(y),
              "learner_source":source,"source_digest":sha(canonical(source)),
              "config_digest":grant_sha,"runtime_digest":sha(canonical(manifest["runtime"])),"acquisition_byte_cap":grant["acquisition_byte_cap"],
              "deadline_ns":deadline_ns,"step_reserve_ns":grant["step_reserve_ns"],
              "terminal_reserve_ns":grant["terminal_reserve_ns"]}
    raw = canonical(permit)
    write_new(root / "permit.json", raw)
    return {"permit_sha256":sha(raw),"learner_root":str(root),"delivery_bytes":len(x)+len(y),"test":"LOCKED"}

if __name__ == "__main__":
    require(len(sys.argv) == 6, "expected repo, private root, grant, grant hash, deadline")
    result = deliver(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),Path(sys.argv[3]).resolve(),sys.argv[4],int(sys.argv[5]))
    print(json.dumps(result, sort_keys=True))
