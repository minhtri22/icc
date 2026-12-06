"""PR06-only Owner-operated binding. No TEST access in preflight.
Separate sequential role processes; Pilot B observed, not OS-enforced assurance.
"""
import argparse
import ctypes as C
from ctypes import wintypes as W
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import time

REPO = Path(__file__).absolute().parents[1]
PRIVATE_NAME = "ICC_CC03_PILOT_PR04_V01"
PROPOSAL = "docs/ICC_F1_PR06_CC03_TEST_RELEASE_ADMISSION_PROPOSAL_V01.json"
PROPOSAL_SHA = "ac39cb505e40efca24925397fe12900d6a9fe6f2af2a403137d0549cde26f3fa"
CLOSEOUT = "docs/ICC_F1_PR05_DISTINCT_ACQUISITION_ACCEPTANCE_CLOSEOUT_V01.json"
V04 = "docs/ICC_F1_PR03_CC03_NON_ROSTER_FIXTURE_MANIFEST_V04.json"
BINDING = "docs/ICC_F1_PR06_OWNER_MANUAL_BINDING_MANIFEST_V01.json"
AUDIT_SHA = "8419fce5c5cfb95a0e8814e8d9d05226ec5728b5332db56fa263b6cf480c8800"
MIB = 1048576
NS = 10**9
CAP = 60*MIB
MAX_RSS = 2*1024*MIB
MAX_THREADS = 4
KEYS = tuple((s,u) for s in (17,42,91) for u in (0,2000))
STAGES = ("custodian",) + tuple(f"eval-{s}-{u}" for s,u in KEYS) + ("verify",)
FLAGS = dict(hard_enforcement_proven=False, full_process_tree_observation=False,
             exact_cumulative_writes_proven=False, same_worker_fp_flags_proven=False,
             network_enforced=False, os_role_isolation_proven=False)

def need(ok, message):
    if not ok:
        raise PermissionError(message)

def canonical(x):
    return (json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False)+"\n").encode("ascii")

def sha(x):
    return hashlib.sha256(x).hexdigest()

def ordinary(path, directory=False, single_link=False):
    need(path.is_absolute() and ".." not in path.parts, "absolute ordinary path required")
    if os.name=="nt":
        need(len(path.drive)==2 and path.drive[1]==":" and all(":" not in p for p in path.parts[1:]),"local drive path required")
    for p in (*reversed(path.parents),path):
        st=p.lstat()
        is_dir=p!=path or directory
        need((stat.S_ISDIR(st.st_mode) if is_dir else stat.S_ISREG(st.st_mode))
             and not getattr(st,"st_file_attributes",0)&1024,
             "unexpected path type or reparse point")
        if not is_dir and single_link:
            need(st.st_nlink==1,"multiply linked file")
    return st

def read(path, expected=None, limit=64*MIB, content=True):
    st=ordinary(path,single_link=PRIVATE_NAME in path.parts)
    need(st.st_size<=limit,"read limit")
    h=hashlib.sha256()
    chunks=[]
    with path.open("rb") as f:
        before=os.fstat(f.fileno())
        need(before.st_size==st.st_size and before.st_ino==st.st_ino,"file changed at open")
        remaining=st.st_size
        while remaining:
            b=f.read(min(MIB,remaining))
            need(bool(b),"short read")
            h.update(b);remaining-=len(b)
            if content: chunks.append(b)
        need(not f.read(1),"file grew during read")
        after=os.fstat(f.fileno())
    now=ordinary(path,single_link=PRIVATE_NAME in path.parts)
    stamp=lambda x:(x.st_ino,x.st_size,x.st_mtime_ns)
    need(stamp(st)==stamp(before)==stamp(after)==stamp(now),"file changed during read")
    d=h.hexdigest()
    need(expected is None or d==expected,"SHA256 mismatch")
    return b"".join(chunks) if content else d

def write(path, raw):
    with path.open("xb") as f:
        need(f.write(raw)==len(raw),"short write")
        f.flush();os.fsync(f.fileno())
    need(read(path)==raw,"exclusive write readback")

def load_source(repo, binding_sha, runtime=True, stage=None):
    b=read(repo/BINDING,binding_sha)
    binding=json.loads(b)
    need(binding["schema"]=="icc-cc03/pr06-owner-manual-binding-manifest/1"
         and binding["proposal_sha256"]==PROPOSAL_SHA,"binding scope")
    proposal=read(repo/PROPOSAL,PROPOSAL_SHA)
    p=json.loads(proposal)
    v04=json.loads(read(repo/V04,p["runtime_contract"]["v04_sha256"]))
    role_sources=None
    if stage is not None:
        need(stage in STAGES,"unknown role")
        role_sources={"cc03/"+n for n in ("pr06_owner_manual.py","pr06_control.py","control.py","adjudication.py","evidence.py")}
        role_sources.update("cc03/"+n for n in (
            ("custodian.py","pr06_custody.py") if stage=="custodian" else
            ("forward.py","pr06_evaluate.py") if stage.startswith("eval-") else
            ("verifier.py","pr06_verify.py")))
    observed=set()
    for roster in (v04["source_and_config"],p["source_files"],binding["source_files"]):
        for name,pin in roster.items():
            if role_sources is not None and name not in role_sources:continue
            observed.add(name)
            path=repo/name
            read(path,pin["sha256"],content=False)
            need(path.stat().st_size==pin["bytes"],"source length mismatch")
    need(role_sources is None or observed==role_sources,"role dependency roster incomplete")
    if runtime:
        need(sys.platform=="win32" and sys.version_info[:3]==(3,12,10)
             and sys.maxsize>2**32 and sys.getwindowsversion().build==26300
             and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
             "pinned runtime and -I -S -B required")
        for folder,pins in ((Path(sys.executable).absolute().parent,v04["runtime"]["python_files"]),
                            (Path(os.environ["SystemRoot"])/"System32",v04["runtime"]["windows_files"])):
            for name,d in pins.items(): read(folder/name,d,content=False)
    return proposal,p,v04

def acl_receipt(private):
    # Same ordinary private-root and allowed-principal checks as PR05 Owner controller.
    script = r"""
$ErrorActionPreference='Stop'
$root=$env:ICC_PR06_ROOT
$sid=[Security.Principal.WindowsIdentity]::GetCurrent().User.Value
$allowed=@($sid,'S-1-5-18','S-1-5-32-544')
$out=[ordered]@{owner=$sid;directories=[ordered]@{}}
foreach($name in @('.','control-pr05','learner-pr05','roster','audit','train-prepared')){
    $p=Join-Path $root $name
    $item=Get-Item -LiteralPath $p -Force
    if(-not $item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)){throw 'private directory identity'}
    $acl=Get-Acl -LiteralPath $p
    if($acl.GetOwner([Security.Principal.SecurityIdentifier]).Value -notin $allowed){throw 'private owner mismatch'}
    foreach($ace in $acl.GetAccessRules($true,$true,[Security.Principal.SecurityIdentifier])){
        if($ace.AccessControlType -eq 'Allow' -and $ace.IdentityReference.Value -notin $allowed){throw 'unexpected private allow principal'}
    }
    if($name -eq '.' -and -not $acl.AreAccessRulesProtected){throw 'private root must be protected'}
    $out.directories[$name]=$acl.Sddl
}
$out | ConvertTo-Json -Depth 5 -Compress
"""
    exe=Path(os.environ["SystemRoot"])/"System32/WindowsPowerShell/v1.0/powershell.exe"
    result=subprocess.run([str(exe),"-NoProfile","-NonInteractive","-Command",script],
                          env={**os.environ,"ICC_PR06_ROOT":str(private)},capture_output=True,timeout=15)
    need(result.returncode==0 and len(result.stdout)<=65536,"private ACL preflight failed")
    # No SDDL or SID emitted outside the private control path.
    x=json.loads(result.stdout)
    return sha(canonical(x))

def predecessor(repo, private, p):
    pins=p["release_predecessor"]["pr05_pins"]
    c=private/"control-pr05";l=private/"learner-pr05"
    closeout=read(repo/CLOSEOUT,p["pr05_closeout_sha256"])
    verified=read(c/"verified-acquisition.json",pins["verified_acquisition_sha256"])
    admission=read(c/"admission.json",pins["admission_sha256"])
    read(c/"control-terminal.json",pins["terminal_sha256"],content=False)
    read(l/"worker-terminal.json",pins["worker_terminal_sha256"],content=False)
    read(l/"permit.json",pins["permit_sha256"],content=False)
    read(l/"journal.jsonl",pins["journal_snapshot_sha256"],content=False)
    read(c/"acquisition-closure.json",pins["closure_sha256"],content=False)
    for pin in p["release_predecessor"]["seed_terminal_receipts"]:
        read(c/f"seed-{pin['seed']}-terminal.json",pin["receipt_sha256"],content=False)
    for pin in p["release_predecessor"]["checkpoint_seals"]:
        stem=f"seed-{pin['seed']}-u{pin['update']}"
        read(l/(stem+".json"),pin["receipt_sha256"],content=False)
        read(l/(stem+".bin"),pin["checkpoint_sha256"],content=False)
        need((l/(stem+".bin")).stat().st_size==15376,"checkpoint size")
    # Seal metadata only. No roster.json, audit.json, draw.json or TEST payload.
    audit=json.loads(read(private/"audit/seal.json",AUDIT_SHA))
    roster=json.loads(admission)["roster"]
    need(audit["binding"]==roster,"audit-to-roster binding")
    read(private/"roster/seal.json",roster,content=False)
    return closeout,verified,admission

def release_plan(p, v04, binding_sha, acl_sha, verified, admission):
    v=json.loads(verified);a=json.loads(admission)
    roles={k:"owner-manual-pr06-"+k for k in ("control","custodian","evaluator","verifier")}
    role={"schema":"icc-cc03/pr06-procedural-roles/1","mode":"TRUSTED_OWNER_PROCEDURAL_ISOLATION",
          "principals":roles,"private_acl_observation_sha256":acl_sha,
          "evaluator_inputs":"released keys/features and one sealed checkpoint only; no labels",
          "verifier_inputs":"audited roster and immutable predictions only after all twelve seals",
          "learner_invocation":False,**FLAGS}
    resource={"schema":"icc-cc03/pr06-observed-resource-plan/1",
              "scope":"DIRECT_SEQUENTIAL_PROCESSES_AND_FILE_HIGH_WATER",
              "allocation":p["allocation"],"reservations":p["prospective_reservations"],
              "observer":"OWNER_MANUAL_DIRECT_PROCESS_SAMPLING","io_scope":"OBSERVED_NEW_FILE_HIGH_WATER_DELTA_NOT_EXACT_IO","retry":0,**FLAGS}
    release={"schema":"icc-cc03/pr06-test-release/1","phase":"PR06",
             "sequence":p["release_predecessor"]["journal_events"]+1,
             "journal":v["journal_identity"],"journal_snapshot":v["journal_snapshot"],
             "closure_receipt":v["closure"]["receipt"],
             "acquisition_receipts":[x["receipt_sha256"] for x in p["release_predecessor"]["seed_terminal_receipts"]],
             "seal_digests":[x["receipt_sha256"] for x in p["release_predecessor"]["checkpoint_seals"]],
             "source":p["source_manifest_sha256"],"runtime":sha(canonical(v04["runtime"])),
             "config":sha(canonical({"proposal":PROPOSAL_SHA,"binding":binding_sha,"assurance":"SCIENTIFIC_PILOT_B"})),
             "roster":a["roster"],"train_x":"81805340109da70076cce3d1d51890a9bcdaa028e69a04dc5a8c3bf4a5208ae1",
             "resource_receipt":sha(canonical(resource)),"role_receipt":sha(canonical(role)),
             "principals":roles,"allocation":p["allocation"],"retry":0}
    need(release["sequence"]>v["closure"]["sequence"]+1,"release chronology")
    return release,role,resource

def ensure_unused(root,marker):
    need(not root.exists() and not marker.exists(),"prior PR06 allocation; no retry")

def preflight(repo,private,binding_sha):
    proposal,p,v04=load_source(repo,binding_sha)
    root=private/"control-pr06";marker=private/"pr06-release-consumed.json"
    ensure_unused(root,marker)
    acl=acl_receipt(private)
    closeout,verified,admission=predecessor(repo,private,p)
    release,role,resource=release_plan(p,v04,binding_sha,acl,verified,admission)
    sys.path.insert(0,str(repo))
    from cc03 import pr06_control,control
    closure,terminals,seals,journal=pr06_control._acquisition(json.loads(closeout),json.loads(verified))
    control.require_test_release(closure,terminals,seals,
        {**release,"receipt":sha(canonical(release)),
         "acquisition_receipts":tuple(release["acquisition_receipts"]),
         "seal_digests":tuple(release["seal_digests"])},journal)
    # Prospective chronology check only; it is not a grant or actual release.
    sample=observe(os.getpid())
    need(sample[0]<=MAX_RSS and sample[1]<=MAX_THREADS,"preflight process observation exceeds cap")
    report={"schema":"icc-cc03/pr06-owner-manual-preflight/1","status":"PREFLIGHT_PASS_TEST_LOCKED",
            "proposal_sha256":PROPOSAL_SHA,"binding_manifest_sha256":binding_sha,
            "release_proposal":release,"release_sha256":sha(canonical(release)),
            "role_receipt":role,"resource_receipt":resource,
            "checkpoint_count":len(seals),"preflight_direct_process_peak_rss":sample[0],
            "preflight_direct_process_threads":sample[1],
            "model_forwards":0,"heldout_payload_reads":0,"test":"LOCKED"}
    return report,dict(proposal=proposal,release=canonical(release),closeout=closeout,
                       verified=verified,pr05_admission=admission)

class MemoryCounters(C.Structure):
    _fields_=[("cb",W.DWORD),("PageFaultCount",W.DWORD)]+[(n,C.c_size_t) for n in
        ("PeakWorkingSetSize","WorkingSetSize","QuotaPeakPagedPoolUsage","QuotaPagedPoolUsage",
         "QuotaPeakNonPagedPoolUsage","QuotaNonPagedPoolUsage","PagefileUsage","PeakPagefileUsage")]

class ThreadEntry(C.Structure):
    _fields_=[("dwSize",W.DWORD),("cntUsage",W.DWORD),("th32ThreadID",W.DWORD),
              ("th32OwnerProcessID",W.DWORD),("tpBasePri",W.LONG),("tpDeltaPri",W.LONG),("dwFlags",W.DWORD)]

def observe(pid):
    """Direct-process RSS and thread observation only; same scope as PR05."""
    k=C.WinDLL("kernel32",use_last_error=True);ps=C.WinDLL("psapi",use_last_error=True)
    k.OpenProcess.argtypes=[W.DWORD,W.BOOL,W.DWORD];k.OpenProcess.restype=W.HANDLE
    k.CloseHandle.argtypes=[W.HANDLE]
    ps.GetProcessMemoryInfo.argtypes=[W.HANDLE,C.POINTER(MemoryCounters),W.DWORD]
    k.CreateToolhelp32Snapshot.argtypes=[W.DWORD,W.DWORD];k.CreateToolhelp32Snapshot.restype=W.HANDLE
    for f in (k.Thread32First,k.Thread32Next):
        f.argtypes=[W.HANDLE,C.POINTER(ThreadEntry)];f.restype=W.BOOL
    h=k.OpenProcess(0x1000,False,pid)
    need(bool(h),"direct process observation unavailable")
    try:
        m=MemoryCounters();m.cb=C.sizeof(m)
        need(ps.GetProcessMemoryInfo(h,C.byref(m),m.cb),"RSS observation unavailable")
    finally:k.CloseHandle(h)
    snap=k.CreateToolhelp32Snapshot(4,0)
    need(snap not in (None,C.c_void_p(-1).value),"thread observation unavailable")
    try:
        t=ThreadEntry();t.dwSize=C.sizeof(t);n=0
        more=k.Thread32First(snap,C.byref(t))
        need(bool(more),"thread enumeration failed")
        while more:
            n+=int(t.th32OwnerProcessID==pid)
            t.dwSize=C.sizeof(t);more=k.Thread32Next(snap,C.byref(t))
    finally:k.CloseHandle(snap)
    need(n>0,"missing live thread observation")
    return int(m.PeakWorkingSetSize),n

def measure(root,marker,seen):
    paths=[]
    if root.exists():
        ordinary(root,True)
        for p in root.rglob("*"):
            if p.is_dir():ordinary(p,True)
            else:paths.append(p)
    if marker.exists():paths.append(marker)
    live=0
    for p in paths:
        try:n=ordinary(p).st_size
        except FileNotFoundError:
            if p.name=="pending.seal":continue # V04 atomic seal publication only
            raise
        live+=n
        seen[str(p)]=max(seen.get(str(p),0),n)
    return live,sum(seen.values())

def roster_read(private,release):
    # Only called by authorized custodian or verifier after the durable release.
    from cc03 import evidence
    seal=read(private/"roster/seal.json",release["roster"])
    meta=json.loads(seal)
    need(meta["role"]=="custodian" and meta["sequence"]==2,"roster seal metadata")
    audit_seal=read(private/"audit/seal.json",AUDIT_SHA)
    need(json.loads(audit_seal)["binding"]==release["roster"],"audit binding")
    ordinary(private/"audit/audit.json");ordinary(private/"roster/roster.json")
    audit_members=evidence.readback(private/"audit",audit_seal,MIB)
    audit=json.loads(audit_members["audit.json"])
    need(set(audit_members)=={"audit.json"} and audit["status"]=="PASS"
         and audit["roster_seal_sha256"]==release["roster"]
         and audit["commitment_seal_sha256"]==meta["binding"]
         and (audit["train"],audit["heldout"],audit["contrasts"])==(96,48,268),"accepted audit mismatch")
    members=evidence.readback(private/"roster",seal,MIB)
    need(set(members)=={"roster.json"},"roster members")
    raw=members["roster.json"];rows=json.loads(raw)
    need(canonical(rows)==raw and len(rows)==144,"roster format")
    return tuple((tuple(key),part,bytes.fromhex(enc),label) for key,part,enc,label in rows)

def panel_bindings(release,key,checkpoint_sha,panels):
    seed,update=key
    return {part:{"seed":seed,"update":update,"partition":part,"checkpoint":checkpoint_sha,
                   "roster":release["roster"],"source":release["source"],"runtime":release["runtime"],
                   "config":release["config"],"authorization":sha(canonical(release)),
                   "evaluator":release["principals"]["evaluator"],
                   "input_role":sha(canonical([(k,sha(data)) for k,data in rows]))}
            for part,rows in panels.items()}

def stage_enter(root,stage):
    need(stage in STAGES,"unknown role stage")
    index=STAGES.index(stage)
    for name in STAGES[:index]:
        need((root/(name+".complete.json")).is_file(),"previous role incomplete")
    need(not any((root/(name+".start.json")).exists() for name in STAGES[index:]),
         "role already started or out of order; no retry")
    write(root/(stage+".start.json"),canonical({"stage":stage,"sequence":index+1}))

def stage_result(root,stage,summary):
    write(root/(stage+".complete.json"),canonical(summary))

def role_main(repo,private,root,binding_sha,grant_sha,stage):
    proposal,p,_=load_source(repo,binding_sha,stage=stage)
    sys.path.insert(0,str(repo))
    from cc03 import pr06_control,evidence
    marker=private/"pr06-release-consumed.json"
    m=json.loads(read(marker))
    grant=read(root/"grant.json",grant_sha)
    release=read(root/"release.json",m["release_sha256"])
    g=json.loads(grant)
    need(m["grant_sha256"]==grant_sha and m["binding_manifest_sha256"]==binding_sha
         and g["binding_manifest_sha256"]==binding_sha,"role authority mismatch")
    pins=p["release_predecessor"]["pr05_pins"]
    accepted=read(repo/CLOSEOUT,p["pr05_closeout_sha256"])
    verified=read(private/"control-pr05/verified-acquisition.json",pins["verified_acquisition_sha256"])
    admission=read(private/"control-pr05/admission.json",pins["admission_sha256"])
    # Only control preflight hashes all checkpoint binaries and journal. The role
    # receives exact predecessor metadata; evaluator reads only its one checkpoint.
    bound,seals=pr06_control.bind_release(proposal=proposal,grant=grant,trusted_grant_sha256=grant_sha,
                                         release=release,closeout=accepted,verified=verified,
                                         pr05_admission=admission)
    read(root/"role-receipt.json",bound["role_receipt"],content=False)
    read(root/"resource-receipt.json",bound["resource_receipt"],content=False)
    stage_enter(root,stage)
    sequence=bound["sequence"]+STAGES.index(stage)+1
    if stage=="custodian":
        from cc03 import pr06_custody
        records=roster_read(private,bound)
        panels=pr06_custody.release_panels(records,bound["roster"],bound,bound["train_x"])
        # Only keys/features, no oracle labels or weights.
        data=canonical({part:[[k,v.hex()] for k,v in rows] for part,rows in panels.items()})
        write(root/"released-panels.json",data)
        summary={"stage":stage,"panel_sha256":sha(data),"score_rows":0,"score_passes":0}
    elif stage.startswith("eval-"):
        from cc03 import pr06_evaluate
        _,s,u=stage.split("-");key=int(s),int(u)
        panel_raw=read(root/"released-panels.json",
                       json.loads(read(root/"custodian.complete.json"))["panel_sha256"])
        panels={p:tuple((tuple(k),bytes.fromhex(v)) for k,v in rows) for p,rows in json.loads(panel_raw).items()}
        ck=read(private/"learner-pr05"/f"seed-{s}-u{u}.bin",seals[key]["parameters"],15376)
        b=panel_bindings(bound,key,seals[key]["parameters"],panels)
        out=root/f"pred-{s}-{u}"
        preds=pr06_evaluate.evaluate_checkpoint(ck,panels,b,out,sequence,time.monotonic_ns,4*MIB)
        summary={"stage":stage,"seals":{p:sha(v) for p,v in preds.items()},"score_rows":144,"score_passes":1}
    else:
        from cc03 import pr06_verify,verifier
        records=roster_read(private,bound)
        # Independent key/encoding derivation; does not use evaluator projection.
        panels={part:tuple((k,verifier.raw(k)[1]) for k,p,_,_ in records if p==part)
                for part in ("TRAIN","TEST")}
        keys={p:tuple(k for k,_ in rows) for p,rows in panels.items()}
        for s,u in KEYS:
            key=s,u;pred=root/f"pred-{s}-{u}"
            prior=json.loads(read(root/f"eval-{s}-{u}.complete.json"))
            preds={p:read(pred/p.lower()/"seal.json",d) for p,d in prior["seals"].items()}
            b=panel_bindings(bound,key,seals[key]["parameters"],panels)
            pr06_verify.verify_checkpoint(pred,preds,keys,b,bound["principals"]["verifier"],4*MIB,
                root/f"verify-{s}-{u}",sequence,time.monotonic_ns(),31*MIB//6)
        summary={"stage":stage,"score_rows":0,"score_passes":0}
    stage_result(root,stage,summary)


def monitor_stage(argv,env,root,marker,seen,stage,wall_bound,byte_bound,started,charged_bytes):
    """Narrow PR06/fixture observer. Retain terminal/logs on every started unit."""
    begin=time.monotonic_ns();last=begin;gap=0;samples=peak=threads=0
    child=None;error=None;exited=True;exit_code=None;pid=None
    logs={s:root/(stage+"."+s) for s in ("stdout","stderr","observations.jsonl")}
    try:
        with logs["stdout"].open("xb") as out,logs["stderr"].open("xb") as err,logs["observations.jsonl"].open("xb") as log:
            child=subprocess.Popen(argv,cwd=root,env=env,stdout=out,stderr=err)
            pid=child.pid;exited=False
            while child.poll() is None:
                now=time.monotonic_ns()
                need(now-begin<wall_bound and now-started<195*NS,"stage deadline")
                try:rss,th=observe(pid)
                except OSError:
                    if child.poll() is not None:break
                    raise
                live,high=measure(root,marker,seen)
                peak=max(peak,rss);threads=max(threads,th);samples+=1
                gap=max(gap,now-last);last=now
                log.write(canonical({"pid":pid,"seq":samples,"active_ns":now-started,
                                     "peak_rss":rss,"threads":th,"live":live,"high_water":high}))
                log.flush()
                need(peak<=MAX_RSS and threads<=MAX_THREADS and high<=CAP-MIB
                     and high-charged_bytes<=byte_bound,"observed resource breach")
                time.sleep(.05)
            exit_code=child.wait(timeout=1);exited=True
            need(exit_code==0 and samples>0,"role terminal or observations missing")
    except Exception as exc:error=type(exc).__name__
    finally:
        if child is not None:
            try:
                if child.poll() is None:child.kill()
                exit_code=child.wait(timeout=1);exited=True
            except Exception as exc:
                exited=False;error=type(exc).__name__
    end=time.monotonic_ns();gap=max(gap,end-last)
    live,high=measure(root,marker,seen)
    complete=(error is None and exited and exit_code==0 and samples>0
              and end-begin<=wall_bound and end-started<=195*NS
              and high<=CAP-MIB and high-charged_bytes<=byte_bound)
    record={"stage":stage,"status":"COMPLETE" if complete else "INVALID",
            "pid":pid,"launched":child is not None,"direct_process_exited":exited,"exit_code":exit_code,
            "begin_ns":begin-started,"end_ns":end-started,"samples":samples,"max_gap_ns":gap,
            "peak_rss":peak,"max_threads":threads,"live":live,"high_water":high,
            "log_sha256":{n:read(p,content=False) for n,p in logs.items() if p.exists()},
            "reason":error,"scope":"DIRECT_PROCESS_AND_FILE_HIGH_WATER"}
    write(root/(stage+".monitor.json"),canonical(record))
    return record

class OwnerSupervisor:
    def __init__(self,repo,private,root,binding_sha,grant_sha,authority,report,started,prior_report_bytes):
        self.repo,self.private,self.root=repo,private,root
        self.binding_sha,self.grant_sha=binding_sha,grant_sha
        self.authority,self.report,self.started=authority,report,started
        self.marker=private/"pr06-release-consumed.json"
        need(type(prior_report_bytes) is int and 0<prior_report_bytes<=MIB,"bounded original preflight receipt bytes required")
        self.seen={"prior_preflight_report":prior_report_bytes};self.charged_bytes=0;self.active=False

    def bind(self,release,root):
        need(root==self.root and sha(canonical(release))==self.report["release_sha256"],"release drift")
        ensure_unused(root,self.marker)
        write(self.marker,canonical({"grant_sha256":self.grant_sha,"release_sha256":self.report["release_sha256"],
                                     "binding_manifest_sha256":self.binding_sha,"retry":0}))
        p=json.loads(self.authority["proposal"])
        return {"resource_receipt":release["resource_receipt"],"role_receipt":release["role_receipt"],
                "checkpoints":tuple(x["checkpoint_sha256"] for x in p["release_predecessor"]["checkpoint_seals"])}

    def _measure(self):
        return measure(self.root,self.marker,self.seen)

    def _dispatch(self,stage,bound):
        from cc03 import control
        need(not self.active and stage in STAGES,"sequential role boundary")
        begin=time.monotonic_ns()
        need(begin-self.started+bound.active_ns+15*NS<=210*NS,"global preventive deadline")
        _,high=self._measure()
        need(high<=CAP-MIB and high-self.charged_bytes<=bound.artifact_bytes,"pre-stage artifact bound")
        env={"SystemRoot":os.environ["SystemRoot"],"WINDIR":os.environ["SystemRoot"],
             "PATH":str(Path(sys.executable).parent)+";"+str(Path(os.environ["SystemRoot"])/"System32"),
             "TEMP":str(self.root),"TMP":str(self.root),"LOCALAPPDATA":str(self.private.parent)}
        argv=[sys.executable,"-I","-S","-B",str(self.repo/"cc03/pr06_owner_manual.py"),
              "role","--binding-sha256",self.binding_sha,"--grant-sha256",self.grant_sha,"--stage",stage]
        self.active=True
        record=monitor_stage(argv,env,self.root,self.marker,self.seen,stage,bound.active_ns,
                             bound.artifact_bytes,self.started,self.charged_bytes)
        self.active=not record["direct_process_exited"]
        need(record["status"]=="COMPLETE","role terminal or observations invalid")
        end=time.monotonic_ns();live,high=self._measure()
        result=json.loads(read(self.root/(stage+".complete.json")))
        need(result["stage"]==stage,"role completion binding")
        delta=high-self.charged_bytes
        work=control.Work(score_rows=result["score_rows"],score_passes=result["score_passes"],
                          active_ns=end-begin,artifact_bytes=delta)
        self.charged_bytes=high
        return result,work,record["peak_rss"],record["max_threads"],live,delta


    def release(self,release,bound):
        begin=time.monotonic_ns()
        write(self.root/"grant.json",self.authority["grant"])
        write(self.root/"release.json",self.authority["release"])
        write(self.root/"role-receipt.json",canonical(self.report["role_receipt"]))
        write(self.root/"resource-receipt.json",canonical(self.report["resource_receipt"]))
        result,work,*obs=self._dispatch("custodian",bound)
        from dataclasses import replace
        return None,replace(work,active_ns=max(work.active_ns,time.monotonic_ns()-begin)),*obs

    def evaluate(self,release,key,checkpoint_sha,bound):
        s,u=key;result,work,*obs=self._dispatch(f"eval-{s}-{u}",bound)
        seals={p:read(self.root/f"pred-{s}-{u}"/p.lower()/"seal.json",d) for p,d in result["seals"].items()}
        return seals,work,*obs

    def verify(self,release,predictions,bound):
        from cc03 import evidence
        _,work,*obs=self._dispatch("verify",bound)
        results={}
        for s,u in KEYS:
            folder=self.root/f"verify-{s}-{u}"
            seal=read(folder/"seal.json")
            members=evidence.readback(folder,seal,31*MIB//6)
            results[s,u]=({"TRAIN":members["train.json"],"TEST":members["test.json"]},
                          members["contrasts.json"],seal)
        return results,work,*obs

    def finalize(self,publish,bound):
        from cc03 import control
        begin=time.monotonic_ns()
        need(not self.active and begin-self.started<210*NS,"terminal window")
        rss,threads=observe(os.getpid())
        result=publish()
        rss2,th2=observe(os.getpid())
        live,high=self._measure()
        return (result,control.Work(active_ns=time.monotonic_ns()-begin,artifact_bytes=high-self.charged_bytes),
                max(rss,rss2),max(threads,th2),live,high-self.charged_bytes)

def main():
    started=time.monotonic_ns()
    ap=argparse.ArgumentParser()
    ap.add_argument("mode",choices=("preflight","live","role"))
    ap.add_argument("--binding-sha256",required=True)
    ap.add_argument("--grant-sha256")
    ap.add_argument("--grant",type=Path)
    ap.add_argument("--preflight-report",type=Path)
    ap.add_argument("--stage")
    a=ap.parse_args()
    private=Path(os.environ["LOCALAPPDATA"])/PRIVATE_NAME
    root=private/"control-pr06"
    if a.mode=="role":
        need(a.grant_sha256 and a.stage and a.grant is None,"internal role authority required")
        role_main(REPO,private,root,a.binding_sha256,a.grant_sha256,a.stage)
        return
    if a.mode=="live":
        need(a.grant and a.grant.is_absolute() and a.grant_sha256 and a.preflight_report and a.preflight_report.is_absolute(),"exact separate Owner grant and original preflight report required")
        grant=read(a.grant,a.grant_sha256)
        g=json.loads(grant)
        need(g["schema"]=="icc-cc03/pr06-owner-test-grant/1" and g["phase"]=="PR06"
             and g["decision"]=="APPROVED" and g["test_release_authorized"] is True
             and g["evaluation_execution_authorized"] is True
             and g["proposal_sha256"]==PROPOSAL_SHA
             and g["binding_manifest_sha256"]==a.binding_sha256,"exact live authority missing")
        prior_raw=read(a.preflight_report,g["preflight_report_sha256"],MIB)
        prior=json.loads(prior_raw)
        charge=g["preflight_charge_ns"]
        need(canonical(prior)==prior_raw and prior["status"]=="PREFLIGHT_PASS_TEST_LOCKED"
             and prior["release_sha256"]==g["release_sha256"]
             and prior["binding_manifest_sha256"]==a.binding_sha256
             and prior["test"]=="LOCKED" and prior["heldout_payload_reads"]==0
             and type(charge) is int and 0<charge<=30*NS
             and prior["preflight_active_ns"]==charge,"original bounded preflight receipt required")
        started-=charge
    report,authority=preflight(REPO,private,a.binding_sha256)
    if a.mode=="preflight":
        report["preflight_active_ns"]=time.monotonic_ns()-started
        need(report["preflight_active_ns"]<=30*NS,"preflight time exceeded")
        print(canonical(report).decode("ascii").rstrip())
        print("PREFLIGHT_REPORT_SHA256="+sha(canonical(report)))
        print("TEST LOCKED")
        return
    need(g["release_sha256"]==report["release_sha256"],"Owner grant does not bind actual release plan")
    need(time.monotonic_ns()-started+45*NS<=210*NS,"insufficient cumulative live and terminal reserve")
    authority.update(grant=grant,trusted_grant_sha256=a.grant_sha256)
    from cc03 import pr06_control
    supervisor=OwnerSupervisor(REPO,private,root,a.binding_sha256,a.grant_sha256,authority,report,started,len(prior_raw))
    result=pr06_control.run(root,supervisor,**authority)
    live,high=supervisor._measure()
    elapsed=time.monotonic_ns()-started
    ok=(not supervisor.active and elapsed<=210*NS and high<=CAP)
    witness={"schema":"icc-cc03/pr06-postwrite-witness/1","terminal_sha256":result["terminal_sha256"],
             "status":result["status"] if ok else "INVALID","elapsed_ns":elapsed,"observed_file_high_water":high,
             "live_bytes":live,"release_sha256":report["release_sha256"],"grant_sha256":a.grant_sha256,
             "retry":0,"prior_preflight_charge_ns":charge,"prior_preflight_report_bytes":len(prior_raw),
             "direct_worker_active":supervisor.active,**FLAGS}
    print("PR06 POSTWRITE WITNESS: "+canonical(witness).decode("ascii").rstrip())
    need(witness["status"]=="COMPLETE","PR06 incomplete; no retry")

if __name__=="__main__":
    try:main()
    except Exception as exc:
        # Private role errors are not dumped into the public console.
        print("PR06 HOLD_OR_INVALID: "+type(exc).__name__,file=sys.stderr)
        sys.exit(1)
