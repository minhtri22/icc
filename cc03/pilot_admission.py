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
            and grant["train_seal"] == TRAIN_SEAL and grant["audit_seal"] == AUDIT_SEAL
            and type(grant.get("integration_acceptance")) is str
            and len(grant["integration_acceptance"]) == 64
            and all(c in "0123456789abcdef" for c in grant["integration_acceptance"])
            and type(grant.get("integration_candidate")) is str
            and len(grant["integration_candidate"]) == 40
            and all(c in "0123456789abcdef" for c in grant["integration_candidate"]),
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
    # Read audit seal metadata only: preserve accepted dataset; no raw roster audit.
    audit_raw=read(private_root / "audit" / "seal.json")
    require(sha(audit_raw)==AUDIT_SEAL,"audit seal drift")
    audit=json.loads(audit_raw)
    require(audit["role"]=="verifier" and audit["sequence"]==3
            and audit["principal"]==meta["principal"],"audit custody binding")
    roster_seal=audit["binding"]
    require(type(roster_seal) is str and len(roster_seal)==64
            and all(c in "0123456789abcdef" for c in roster_seal),"roster seal binding")
    return grant, manifest, x, y, public["CommitmentSHA256"], roster_seal

def validate_allocation(grant):
    # Fixed proposed PR04/05/06 allocation; a separate Owner grant must accept it.
    exact = {"preparation_charge_seconds":90,"acquisition_cap_seconds":1500,
             "evaluation_reserve_seconds":210,"preparation_byte_charge":4194304,
             "acquisition_byte_cap":201326592,"evaluation_byte_reserve":62914560,
             "terminal_reserve_ns":15000000000,"terminal_byte_reserve":1048576}
    require(all(type(grant.get(k)) is int and grant[k] == v for k,v in exact.items()),
            "exact prospective allocation required")
    require(type(grant.get("step_reserve_ns")) is int
            and 0 < grant["step_reserve_ns"] < 1470000000000,
            "explicit prospective unit reserve required")

def deliver(repo, private_root, grant_path, grant_sha, deadline_ns):
    grant, manifest, x, y, commitment, roster_seal = bind(repo, private_root, grant_path, grant_sha)
    import time
    validate_allocation(grant)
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
        expected = (manifest["source_and_config"][rel]["sha256"] if rel in manifest["source_and_config"]
                    else grant["integration_source"][rel])
        require(sha(data) == expected, "delivery source changed after precheck")
        source[name] = sha(data)
        write_new(root / name, data)
    write_new(root / "x.bin", x)
    write_new(root / "y.bin", y)
    permit = {"phase":"PR05","test":"LOCKED","acquisition_authorized":True,
              "owner_grant":grant_sha,"train_seal":TRAIN_SEAL,"x_sha256":sha(x),"y_sha256":sha(y),
              "learner_source":source,"source_digest":sha(canonical(source)),
              "config_digest":grant_sha,"runtime_digest":sha(canonical(manifest["runtime"])),"acquisition_byte_cap":167772160,
              "deadline_ns":deadline_ns,"step_reserve_ns":grant["step_reserve_ns"],
              "terminal_reserve_ns":grant["terminal_reserve_ns"]}
    raw = canonical(permit)
    from cc03 import evidence
    control_root=private_root / "control-pr05"
    require(control_root.is_dir() and not control_root.is_symlink(),"control allocation missing")
    admission=evidence.record("admission",parent=CANDIDATE,source_manifest=MANIFEST,
        runtime=permit["runtime_digest"],config=grant_sha,
        roles={"mode":"TRUSTED_OWNER_PROCEDURAL_ISOLATION","learner":"learner-pr05",
               "control":"control-pr05","test_release":False,"os_enforced":False},
        budget={k:grant[k] for k in ("preparation_charge_seconds","acquisition_cap_seconds",
            "evaluation_reserve_seconds","preparation_byte_charge","acquisition_byte_cap",
            "evaluation_byte_reserve","terminal_reserve_ns","terminal_byte_reserve","step_reserve_ns")},
        schema="icc-cc03/admission/1",split=commitment,roster=roster_seal,
        train_release=TRAIN_SEAL,independent_audit=AUDIT_SEAL,grants={"acquisition":grant_sha,
            "integration_acceptance":grant["integration_acceptance"],"integration_candidate":grant["integration_candidate"],
            "test":"LOCKED"},qualification={"authority":AUTHORITY,"public_receipt":PUBLIC_RECEIPT,
            "integration_source":grant["integration_source"],"permit":sha(raw),
            "assurance":"PILOT_B_OBSERVED_ONLY"})
    write_new(control_root / "admission.json",admission)
    write_new(root / "permit.json", raw)
    # Public metadata only; actual private data never leaves the allocation.
    return {"permit_sha256":sha(raw),"learner_root":str(root),"delivery_bytes":len(x)+len(y),"test":"LOCKED",
            "source_digest":permit["source_digest"],"runtime_digest":permit["runtime_digest"]}

def verify_acquisition(repo, root, control_root, grant_sha, permit_sha):
    """Control-only readback. Never initializes a model or reads TEST/roster."""
    import math
    import struct
    sys.path.insert(0, str(repo))
    manifest_raw=read(repo / "docs/ICC_F1_PR03_CC03_NON_ROSTER_FIXTURE_MANIFEST_V04.json")
    require(sha(manifest_raw)==MANIFEST,"manifest drift before verification")
    for name in ("cc03/control.py","cc03/evidence.py"):
        require(sha(read(repo / name))==json.loads(manifest_raw)["source_and_config"][name]["sha256"],
                "control dependency drift")
    from cc03 import control, evidence
    def digest(s):
        return type(s) is str and len(s)==64 and all(c in "0123456789abcdef" for c in s)
    permit_raw=read(root / "permit.json")
    require(sha(permit_raw)==permit_sha,"permit changed")
    permit=json.loads(permit_raw)
    require(permit["owner_grant"]==grant_sha and permit["test"]=="LOCKED"
            and permit["source_digest"]==sha(canonical(permit["learner_source"])),"permit provenance")
    for name,pin in permit["learner_source"].items():
        require(sha(read(root / name))==pin,"learner source changed")
    for n in ("x","y"):
        require(sha(read(root / (n+".bin")))==permit[n+"_sha256"],"TRAIN changed")
    admission_raw=read(control_root / "admission.json")
    admission=json.loads(admission_raw)
    require(admission["schema"]=="icc-cc03/admission/1" and admission["config"]==grant_sha
            and admission["qualification"]["permit"]==permit_sha,"admission binding")
    w=json.loads(read(root / "worker-terminal.json"))
    require(w["status"] in ("COMPLETE","PREVENTIVE_STOP") and w["test"]=="LOCKED"
            and w["permit_sha256"]==permit_sha and w["heldout_forwards"]==w["score_forwards"]==0,
            "invalid worker terminal")
    require(w["runtime"]=={"python_version":"3.12.10","windows_build":26300,"pointer_bits":64},
            "worker runtime observation mismatch")
    raw=read(root / "journal.jsonl",64*1048576)
    snapshot=sha(raw)
    require(snapshot==w["journal_snapshot"] and digest(w["journal"]) and snapshot!=w["journal"],"journal snapshot")
    events=[json.loads(line) for line in raw.splitlines(keepends=True)]
    require(raw==b"".join(canonical(e) for e in events),"noncanonical journal")
    last_ns=-1
    for i,e in enumerate(events,1):
        require(e["sequence"]==i and e["journal"]==w["journal"] and type(e["active_ns"]) is int
                and e["active_ns"]>=last_ns,"journal chronology")
        last_ns=e["active_ns"]
    pos=0
    total=0
    def take(kind,seed=None,step=None):
        nonlocal pos
        require(pos<len(events),"missing journal event")
        e=events[pos]
        require(e["event"]==kind and (seed is None or e.get("seed")==seed)
                and (step is None or e.get("update")==step),"unexpected journal event")
        pos+=1
        return e
    def reserve(seed,step,action):
        def observed_causes(e):
            require(type(e["now_ns"]) is int and type(e["live_bytes"]) is int
                    and e["now_ns"]>=0 and e["live_bytes"]>=0,"reservation measurement")
            causes=[]
            if e["now_ns"]+permit["step_reserve_ns"]+permit["terminal_reserve_ns"]>permit["deadline_ns"]:
                causes.append("active_wall_ns")
            if e["live_bytes"]+65536+1048576>permit["acquisition_byte_cap"]:
                causes.append("artifact_bytes")
            return causes
        if pos<len(events) and events[pos]["event"]=="PREVENTIVE_STOP":
            e=take("PREVENTIVE_STOP",seed,step)
            require(e["withheld"]==action and e["binding_caps"]
                    and e["binding_caps"]==observed_causes(e)
                    and e["attempted_updates"]==e["completed_updates"]==total,"stop binding")
            return {"seed":seed,"update":step,"withheld":action,"binding_caps":e["binding_caps"]}
        e=take("RESERVATION",seed,step)
        require(e["action"]==action and e["bound_ns"]==permit["step_reserve_ns"]
                and e["deadline_ns"]==permit["deadline_ns"] and e["artifact_bound"]==65536
                and not observed_causes(e)
                and e["attempted_updates"]==e["completed_updates"]==total,"reservation binding")
        return None
    seals={}
    terminals={}
    histories={}
    states={}
    stop=None
    def checkpoint(seed,step):
        e=take("CHECKPOINT_SEAL",seed,step)
        name=f"seed-{seed}-u{step}"
        data=read(root / (name+".bin"))
        evidence.decode_checkpoint(data)
        expected=evidence.record("checkpoint",seed=seed,update=step,
            source=permit["source_digest"],config=grant_sha,runtime=permit["runtime_digest"],
            train_release=TRAIN_SEAL,parameters=sha(data),journal=w["journal"],sequence=e["sequence"])
        require(read(root / (name+".json"))==expected and e["parameters"]==sha(data)
                and e["sha256"]==sha(expected) and digest(e["state_sha256"]),"checkpoint readback/binding")
        if step==0:
            require(e["state_sha256"]==sha(data+bytes(2*len(data))),"initial zero moments binding")
        seals[seed,step]=e
        return e
    require(take("ACQUISITION_START")["permit"]==permit_sha,"acquisition entry")
    for seed in (17,42,91):
        if stop:
            states[str(seed)]={"status":"NOT_STARTED","attempted":0,"completed":0}
            continue
        stop=reserve(seed,0,"INITIALIZE")
        if stop:
            states[str(seed)]={"status":"WITHHELD","attempted":0,"completed":0}
            continue
        take("INITIALIZATION_START",seed,0)
        init=checkpoint(seed,0)
        previous=init["parameters"]
        previous_state=init["state_sha256"]
        count=0
        for step in range(1,2001):
            stop=reserve(seed,step,"OPTIMIZER_UPDATE")
            if stop:
                break
            first=take("OPTIMIZER_START",seed,step)
            require(first["parameters"]==previous and first["state_sha256"]==previous_state
                    and first["attempted_updates"]==total+1 and first["attempted_rows"]==(total+1)*96,
                    "optimizer start chain")
            if step==1:
                first_step=first
            commit=take("OPTIMIZER_COMMIT",seed,step)
            total+=1
            count+=1
            loss=bytes.fromhex(commit["loss_fp64le"])
            require(len(loss)==8 and math.isfinite(struct.unpack("<d",loss)[0])
                    and commit["before"]==previous and commit["state_before"]==previous_state
                    and digest(commit["parameters"]) and digest(commit["state_after"])
                    and commit["completed_updates"]==commit["forward_batches"]==commit["backward_batches"]==total
                    and commit["completed_rows"]==total*96,"optimizer commit chain")
            previous,previous_state=commit["parameters"],commit["state_after"]
        if not stop:
            stop=reserve(seed,2000,"FINAL_SEAL")
        if stop:
            states[str(seed)]={"status":"RESOURCE_LIMIT_UNRESOLVED","attempted":count,"completed":count}
            continue
        final=checkpoint(seed,2000)
        require(final["parameters"]==previous and final["state_sha256"]==previous_state,"final state binding")
        terminal=take("ACQUISITION_TERMINAL",seed,2000)
        receipt=evidence.record("acquisition_terminal",seed=seed,update=2000,event=terminal["event"],
            sequence=terminal["sequence"],journal=w["journal"],status=terminal["status"],
            initial_seal=terminal["initial_seal"],final_seal=terminal["final_seal"])
        terminal={**terminal,"receipt":sha(receipt)}
        control.checkpoint_history(seed,w["journal"],first_step,commit,init,final,terminal)
        write_new(control_root / f"seed-{seed}-terminal.json",receipt)
        terminals[seed]=terminal
        histories[seed]=(first_step,commit)
        states[str(seed)]={"status":"COMPLETE","attempted":count,"completed":count}
    closure=None
    if not stop:
        e=take("ACQUISITION_CLOSED")
        require(e["completed_updates"]==6000 and e["test"]=="LOCKED","closure counts")
        closure=e
    e=take("WORKER_TERMINAL")
    expected_status="PREVENTIVE_STOP" if stop else "COMPLETE"
    require(pos==len(events) and e["status"]==w["status"]==expected_status
            and e["attempted"]==e["completed"]==total and e["reason"]==w["reason"]
            and w["attempted_updates"]==w["completed_updates"]==total
            and w["attempted_train_rows"]==w["completed_train_rows"]==total*96
            and w["completed_forward_batches"]==w["completed_backward_batches"]==total
            and w["stop"]==stop,"terminal accounting")
    require(set(w["seed_states"])==set(states),"seed disposition roster")
    for seed,state in states.items():
        require(all(w["seed_states"][seed][k]==v for k,v in state.items()),"seed disposition mismatch")
    reported=[{"seed":s,"update":u,"parameters":v["parameters"],"receipt":v["sha256"]}
              for (s,u),v in seals.items()]
    require(reported==w["seals"],"seal inventory mismatch")
    result={"status":expected_status,"journal_identity":w["journal"],"journal_snapshot":snapshot,
            "worker_terminal_sha256":sha(read(root / "worker-terminal.json")),
            "seed_states":w["seed_states"],"stop":stop,"completed_updates":total,
            "completed_train_rows":total*96,"started_monotonic_ns":w["started_monotonic_ns"],"seals":reported,"seal_events":list(seals.values()),"test":"LOCKED",
            "closure":None,"terminals":terminals,"histories":histories}
    if closure is not None:
        require(total==6000 and len(seals)==6 and len(terminals)==3,"all seed closure")
        receipt=evidence.record("acquisition_closure",event=closure["event"],sequence=closure["sequence"],
            journal=w["journal"],journal_snapshot=snapshot)
        write_new(control_root / "acquisition-closure.json",receipt)
        result["closure"]={**json.loads(receipt),"receipt":sha(receipt)}
    result["admission_sha256"]=sha(admission_raw)
    for seed,ss in w["seed_states"].items():
        write_new(control_root / f"seed-{seed}-disposition.json",canonical(
            {"seed":int(seed),"state":ss,"journal_snapshot":snapshot,
             "worker_terminal_sha256":result["worker_terminal_sha256"],
             "initial_seal":seals.get((int(seed),0),{}).get("sha256"),
             "final_seal":seals.get((int(seed),2000),{}).get("sha256")}))
    data=canonical(result)
    write_new(control_root / "verified-acquisition.json",data)
    return {"status":expected_status,"verified_sha256":sha(data),"completed_updates":total,"test":"LOCKED"}

if __name__ == "__main__":
    if len(sys.argv)==7 and sys.argv[1]=="verify":
        result=verify_acquisition(Path(sys.argv[2]).resolve(),Path(sys.argv[3]).resolve(),
            Path(sys.argv[4]).resolve(),sys.argv[5],sys.argv[6])
    else:
        require(len(sys.argv)==6,"expected repo, private root, grant, grant hash, deadline")
        result=deliver(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),
            Path(sys.argv[3]).resolve(),sys.argv[4],int(sys.argv[5]))
    print(json.dumps(result,sort_keys=True))
