"""Owner-authorized trusted LC01 acquisition, one invocation, TEST locked.
Procedural custody, not an adversarial sandbox. No changes to scientific kernels.
"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

CAP=64<<20
MEM=1<<30
ACTIVE=1740_000_000_000
TOTAL=1800_000_000_000
RUNS=tuple((a,s) for s in (113,227,349) for a in ("A","B"))
ENV={k:"1" for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","BLIS_NUM_THREADS")}
ENV["PYTHONDONTWRITEBYTECODE"]="1"

def require(ok,reason):
    if not ok:raise RuntimeError(reason)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def canonical(v):
    return (json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode("ascii")

def write(p,raw):
    with p.open("xb") as f:
        require(f.write(raw)==len(raw),"short write")
        f.flush();os.fsync(f.fileno())
    require(p.read_bytes()==raw,"readback")

def disk(root):
    return sum(p.stat().st_size for p in root.rglob("*") if p.is_file())

def bind(manifest,digest):
    raw=Path(manifest).read_bytes()
    require(sha(raw)==digest,"manifest binding")
    m=json.loads(raw)
    require(m["authority"]=={"custody":True,"train":True,"test":False},"authority scope")
    require(m["mode"]=="TRUSTED_SCIENTIFIC_EXECUTION","mode")
    require(sha(Path(sys.executable).read_bytes())==m["runtime"]["python_exe_sha256"],"runtime binding")
    for x in m["source"]:
        p=Path(x["path"])
        require(p.is_file() and not p.is_symlink() and sha(p.read_bytes())==x["sha256"],"source binding: "+x["path"])
    return m

def prepare(root,start):
    from lc01 import custodian,verifier
    # Independent external entropy blocks; no outcome-dependent redraw.
    e1,e2=os.urandom(64),os.urandom(64)
    ti,n1=custodian.unbiased_index(e1,2160)
    si,n2=custodian.unbiased_index(e2,36)
    private,digest=custodian.commitment(ti,si,{"source":"os.urandom","table_entropy":e1.hex(),"split_entropy":e2.hex(),"table_bytes_consumed":n1,"split_bytes_consumed":n2})
    rows=custodian.roster(private,digest)
    roster=canonical([[list(k),p,x.hex(),y] for k,p,x,y in rows])
    audit=verifier.audit_roster(rows,private["tables"],private["assignment"])
    audit_bytes=canonical({"groups":sorted([[*k,n] for k,n in audit["groups"].items()]),"labels":sorted([[*k,n] for k,n in audit["labels"].items()]),"roster_sha256":sha(roster)})
    vault=root/"custody";vault.mkdir()
    write(vault/"draw.json",canonical(private))
    write(vault/"roster.json",roster)
    write(vault/"audit.json",audit_bytes)
    x,y=custodian.train_payload(rows)
    # Independent audit binds exact serialized TRAIN release to audited roster.
    require(x==b"".join(r[2] for r in rows if r[1]=="TRAIN") and y==bytes(r[3] for r in rows if r[1]=="TRAIN"),"release binding")
    train=root/"train";train.mkdir()
    write(train/"features.bin",x);write(train/"labels.bin",y)
    release={"features_sha256":sha(x),"labels_sha256":sha(y),"count":512}
    write(train/"release.json",canonical(release))
    public={"draw_commitment":digest,"roster_sha256":sha(roster),"audit_sha256":sha(audit_bytes),"train_release_sha256":sha(canonical(release)),"train_rows":512,"test_rows":256,"test_released":False}
    write(root/"custody_commitment.json",canonical(public))
    require(time.monotonic_ns()-start<ACTIVE,"preparation deadline")
    return public

def worker(manifest,digest,root,start):
    require(sys.stdin.buffer.read(1)==b"G","trusted worker not released")
    m=bind(manifest,digest)
    require(all(os.environ.get(k)==v for k,v in ENV.items()),"thread configuration")
    import numpy as np
    from numpy._core import _multiarray_umath as ext
    from threadpoolctl import threadpool_limits,threadpool_info
    from lc01 import learner,model,evidence
    from lc01.qualify_supervised import WorkerResourceProbe
    require(np.__version__==m["runtime"]["numpy_version"],"NumPy version")
    require(sha(Path(ext.__file__).read_bytes())==m["runtime"]["numpy_extension_sha256"],"NumPy binding")
    for f in m["runtime"]["blas_libraries"]:
        require(sha((Path(np.__file__).parent.parent/"numpy.libs"/f["name"]).read_bytes())==f["sha256"],"BLAS binding")
    require("lc01.custodian" not in sys.modules and "lc01.verifier" not in sys.modules and "psutil" not in sys.modules,"learner import separation")
    release=json.loads((root/"train/release.json").read_bytes())
    X,y,td=learner.train_arrays((root/"train/features.bin").read_bytes(),(root/"train/labels.bin").read_bytes(),release)
    probe=WorkerResourceProbe();peak_rss=peak_threads=samples=0
    last=None
    def observe():
        nonlocal peak_rss,peak_threads,samples,last
        rss,n,children=probe.read()
        now=time.monotonic_ns()
        require(last is None or now-last<=250_000_000,"worker monitoring gap")
        last=now;samples+=1
        peak_rss=max(peak_rss,rss);peak_threads=max(peak_threads,n)
        require(0<n<=4 and rss<=MEM and not children,"worker resource breach")
        if now-start>=ACTIVE:raise TimeoutError("preventive deadline")
    def append(handle,record,tail):
        raw=canonical({"previous":tail,**record})
        require(handle.write(raw)==len(raw),"short journal write")
        return sha(raw)
    tail="0"*64;completed=0;seals=[];runs=[]
    ledger=root/"acquisition.jsonl"
    with threadpool_limits(limits=1),ledger.open("xb") as j:
        pools=threadpool_info()
        require(pools and all(p.get("num_threads")==1 for p in pools),"BLAS observation")
        observe()
        for arm,seed in RUNS:
            observe()
            state=learner._start(arm,seed,td)
            for u in (0,1000):
                if u==1000:
                    for step in range(1,1001):
                        observe()
                        state,record=learner._step(state,X,y,td)
                        require(state.update==step,"update order")
                        completed+=1
                        tail=append(j,{"event":"update",**record},tail)
                        if step%100==0:
                            j.flush();os.fsync(j.fileno())
                            require(disk(root)<CAP-(2<<20),"artifact reserve")
                    observe()
                binding={"arm":arm,"seed":seed,"update":u,"source":digest,"runtime":sha(canonical(m["runtime"])),"config":sha(canonical(m["science"])),"authority":m["owner_receipt_sha256"],"role_binding":sha(b"trusted-procedural-learner"),"train_release":td,"journal":tail}
                members=learner.checkpoint(state,binding)
                p=root/f"checkpoint-{arm}-{seed}-{u}"
                seal,sealdigest=evidence.publish_bound(p,"checkpoint",binding,members,"trusted-procedural-learner",len(seals),time.monotonic_ns()-start,65536)
                require(evidence.read_bound(p,seal,"checkpoint",binding,"trusted-procedural-learner",65536)==model.checkpoint_bytes(arm,state.theta),"checkpoint readback")
                seals.append({"arm":arm,"seed":seed,"update":u,"seal_sha256":sealdigest,"parameter_sha256":sha(members["parameters.bin"])})
                tail=append(j,{"event":"checkpoint","seal":seals[-1]},tail)
                j.flush();os.fsync(j.fileno())
                observe()
            runs.append({"arm":arm,"seed":seed,"updates":1000,"last_pre_update_loss":record["loss"]})
            print(json.dumps({"event":"RUN_COMPLETE",**runs[-1],"completed_updates":completed}),flush=True)
        observe()
    require(completed==6000 and len(seals)==12,"acquisition count")
    require(disk(root)<CAP-(2<<20),"artifact reserve")
    closure={"status":"ACQUISITION_COMPLETE","manifest_sha256":digest,"train_release_sha256":td,"updates":completed,"train_rows":completed*512,"score_rows":0,"test_released":False,"checkpoint_seals":seals,"runs":runs,"journal_sha256":sha(ledger.read_bytes()),"journal_tail":tail,"worker_samples":samples,"worker_peak_rss":peak_rss,"worker_peak_threads":peak_threads}
    write(root/"acquisition_closure.json",canonical(closure))
    print(json.dumps({"event":"ACQUISITION_COMPLETE","closure_sha256":sha(canonical(closure)),"updates":completed,"checkpoint_count":len(seals),"test_released":False}),flush=True)
    return 0

def supervise(manifest,digest,root):
    start=time.monotonic_ns()
    m=bind(manifest,digest)
    require(not root.exists(),"one-shot allocation already exists")
    root.mkdir()
    write(root/"manifest.json",Path(manifest).read_bytes())
    p=job=None;k=None
    status="INVALID";reason=None;peak_threads=peak_rss=samples=0
    public=None
    try:
        public=prepare(root,start)
        # Parent is trusted custody/control, not a learner. No model import.
        require("lc01.model" not in sys.modules,"custody model import")
        import ctypes as C
        from ctypes import wintypes as W
        import psutil
        from lc01.qualify_supervised import win_api,win,Extended
        k=win_api()
        job=k.CreateJobObjectW(None,None);win(job,"job create")
        flags=0x8|0x100|0x200|0x2000
        limits=Extended();limits.BasicLimitInformation.LimitFlags=flags
        limits.BasicLimitInformation.ActiveProcessLimit=1
        limits.ProcessMemoryLimit=limits.JobMemoryLimit=MEM
        win(k.SetInformationJobObject(job,9,C.byref(limits),C.sizeof(limits)),"job limits")
        read=Extended();win(k.QueryInformationJobObject(job,9,C.byref(read),C.sizeof(read),None),"job readback")
        require(read.BasicLimitInformation.LimitFlags&flags==flags and read.BasicLimitInformation.ActiveProcessLimit==1 and read.ProcessMemoryLimit==MEM and read.JobMemoryLimit==MEM,"job readback")
        env=os.environ.copy();env.update(ENV)
        p=subprocess.Popen([sys.executable,"-B","-u","-m","lc01.trusted_acquisition",manifest,digest,str(root),"--worker",str(start)],stdin=subprocess.PIPE,env=env)
        h=W.HANDLE(int(p._handle));win(k.AssignProcessToJobObject(job,h),"job assignment")
        member=W.BOOL();win(k.IsProcessInJob(h,job,C.byref(member)),"job membership");require(member.value,"job membership")
        win(k.SetProcessWorkingSetSizeEx(h,1<<20,MEM,4),"working set")
        low=C.c_size_t();high=C.c_size_t();ws=W.DWORD()
        win(k.GetProcessWorkingSetSizeEx(h,C.byref(low),C.byref(high),C.byref(ws)),"working set readback")
        require(high.value==MEM and ws.value&4,"working set cap")
        q=psutil.Process(p.pid)
        require(q.num_threads()<=4 and q.memory_info().rss<=MEM,"pre-release bounds")
        p.stdin.write(b"G");p.stdin.flush();p.stdin.close()
        last=time.monotonic_ns()
        while p.poll() is None:
            now=time.monotonic_ns()
            require(now-last<=250_000_000,"supervisor monitoring gap")
            last=now
            if now-start>=ACTIVE:raise TimeoutError("preventive deadline")
            try:
                info=q.memory_info()
                peak_rss=max(peak_rss,info.rss,getattr(info,"peak_wset",info.rss))
                peak_threads=max(peak_threads,q.num_threads())
                samples+=1
                require(0<peak_threads<=4 and peak_rss<=MEM and not q.children(),"observed resource breach")
            except psutil.NoSuchProcess:
                if p.poll() is None:raise
            time.sleep(.01)
        require(p.returncode==0 and samples>0,"worker terminal failure")
        closure=json.loads((root/"acquisition_closure.json").read_bytes())
        require(closure["updates"]==6000 and closure["train_rows"]==3072000 and closure["score_rows"]==0 and len(closure["checkpoint_seals"])==12 and closure["test_released"] is False,"closure contract")
        for item in closure["checkpoint_seals"]:
            cp=root/f"checkpoint-{item['arm']}-{item['seed']}-{item['update']}"
            require(sha((cp/"seal.json").read_bytes())==item["seal_sha256"] and sha((cp/"parameters.bin").read_bytes())==item["parameter_sha256"],"terminal checkpoint readback")
        require(sha((root/"acquisition.jsonl").read_bytes())==closure["journal_sha256"],"journal digest")
        status="ACQUISITION_COMPLETE"
    except TimeoutError as exc:
        status="RESOURCE_LIMIT_UNRESOLVED";reason=str(exc)
    except Exception as exc:
        reason=type(exc).__name__+": "+str(exc)
    finally:
        if p is not None and p.poll() is None:
            if job and k:k.TerminateJobObject(job,125)
            if p.poll() is None:p.kill()
            try:p.wait(timeout=5)
            except subprocess.TimeoutExpired:status="INVALID";reason="worker terminal unverified"
        if job and k:k.CloseHandle(job)
        elapsed=time.monotonic_ns()-start
        if elapsed>TOTAL or disk(root)>CAP-65536:status="INVALID";reason="terminal budget"
        terminal={"status":status,"reason":reason,"custody_commitment":public,"elapsed_ns":elapsed,"supervisor_samples":samples,"peak_threads":peak_threads,"peak_rss":peak_rss,"worker_exit":p.returncode if p else None,"worker_terminal":p is None or p.poll() is not None,"artifact_bytes_before_terminal":disk(root),"test_released":False,"os_role_isolation_claimed":False}
        if (root/"acquisition_closure.json").is_file():terminal["closure_sha256"]=sha((root/"acquisition_closure.json").read_bytes())
        write(root/"terminal.json",canonical(terminal))
        print("LC01_TRUSTED_TERMINAL "+json.dumps(terminal,sort_keys=True),flush=True)
    return 0 if status=="ACQUISITION_COMPLETE" else 2

if __name__=="__main__":
    if len(sys.argv)==6 and sys.argv[4]=="--worker":
        sys.exit(worker(sys.argv[1],sys.argv[2],Path(sys.argv[3]),int(sys.argv[5])))
    if len(sys.argv)==4:
        sys.exit(supervise(sys.argv[1],sys.argv[2],Path(sys.argv[3])))
    raise SystemExit("exact manifest, digest and one-shot allocation required")
