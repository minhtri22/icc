"""NSI01 qualification V02: observation-only successor to V01, synthetic fixtures unchanged."""
import os
for name in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","BLIS_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[name]="1"
import hashlib,json,time,sys
from pathlib import Path
import numpy as np
from lc01.qualify_supervised import WorkerResourceProbe, ProcessMemory, ProcessEntry, C, win
from threadpoolctl import threadpool_limits, threadpool_info
import NSI01_MODEL_V01 as n
import NSI01_EVIDENCE_V01 as e
from lc01 import model as lc
from cc03.evidence import sha,canonical
from cc03.control import Work
def req(ok,msg):
    if not ok: raise RuntimeError(msg)
class DetailedWorkerResourceProbe(WorkerResourceProbe):
    """Reuse LC01 Win32 setup and structs; retain direct child identities in the same snapshot."""
    def read_detail(self):
        k=self.k
        mem=ProcessMemory();mem.cb=C.sizeof(mem)
        win(k.K32GetProcessMemoryInfo(self.handle,C.byref(mem),C.sizeof(mem)),"K32GetProcessMemoryInfo")
        snap=k.CreateToolhelp32Snapshot(0x2,0)
        win(snap not in (None,C.c_void_p(-1).value),"CreateToolhelp32Snapshot")
        found=None;children=[]
        try:
            entry=ProcessEntry();entry.dwSize=C.sizeof(entry)
            ok=k.Process32FirstW(snap,C.byref(entry))
            win(ok,"Process32FirstW")
            while ok:
                if entry.th32ProcessID==self.pid:
                    found=int(entry.cntThreads)
                if entry.th32ParentProcessID==self.pid:
                    children.append({"pid":int(entry.th32ProcessID),"ppid":int(entry.th32ParentProcessID),
                                     "exe":str(entry.szExeFile),"threads":int(entry.cntThreads)})
                ok=k.Process32NextW(snap,C.byref(entry))
            req(C.get_last_error()==18,"incomplete process snapshot")
        finally:
            win(k.CloseHandle(snap),"CloseHandle snapshot")
        return int(mem.WorkingSetSize),found,sorted(children,key=lambda x:x["pid"])

def main():
    start=time.monotonic(); proc=DetailedWorkerResourceProbe()
    samples=[]
    def sample():
        elapsed=time.monotonic()-start
        record={"event":"RESOURCE_SAMPLE","sample":len(samples)+1,"pid":os.getpid(),
                "utc_ns":time.time_ns(),"elapsed_s":elapsed,"rss_bytes":None,"threads":None,
                "children":None,"failed_predicates":[]}
        try:
            r,t,children=proc.read_detail()
        except Exception as exc:
            record["failed_predicates"]=["OBSERVATION_LOSS"]
            record["error"]=repr(exc)
            print("NSI01_RESOURCE "+json.dumps(record,sort_keys=True),flush=True)
            raise
        elapsed=time.monotonic()-start
        record.update(rss_bytes=r,threads=t,children=children,elapsed_s=elapsed)
        if not 0<=r<=2<<30: record["failed_predicates"].append("RSS_GT_2_GIB_OR_INVALID")
        if t is None or not 0<t<=4: record["failed_predicates"].append("THREAD_COUNT_OUTSIDE_1_TO_4")
        if children: record["failed_predicates"].append("DIRECT_CHILD_PRESENT")
        if elapsed>60: record["failed_predicates"].append("FIXTURE_WALL_GT_60_S")
        print("NSI01_RESOURCE "+json.dumps(record,sort_keys=True),flush=True)
        req(not record["failed_predicates"],"resource sample limit: "+",".join(record["failed_predicates"]))
        samples.append([r,t])
    sample()
    t= n.init(17);c=lc.initialize("B",17)
    req(sum(v.size for v in t.values())==604 and sum(v.size for v in c.values())==306,"count")
    rng=np.random.default_rng(24680)
    # Eight synthetic typed rows; not the scientific roster; legal distinct roles.
    x=rng.integers(0,2,size=(8,4)).astype(np.float64)
    a=np.column_stack((x,np.eye(4)[np.arange(8)%4],np.eye(4)[np.arange(8)%4],np.eye(4)[(np.arange(8)+1)%4]))
    z,u,_=n.core_forward(c,a);zn,un=lc.forward("B",c,a)
    parity=max(float(np.max(np.abs(z-zn))),float(np.max(np.abs(u-un))))
    req(parity<=2e-15,"native parity")
    ids=rng.integers(0,20,size=(4,20),dtype=np.uint8); y=np.array([0,1,1,0],dtype=np.uint8)
    loss,dt,dc=n.loss_gradient(t,c,ids,y)
    def obj():
        z,_,_=n.predict(t,c,ids)
        zz=z-z.max(axis=1,keepdims=True)
        return float(np.mean(np.log(np.exp(zz).sum(axis=1))-zz[np.arange(len(y)),y]))
    err={}
    for block,grad in ((t,dt),(c,dc)):
        for key,val in block.items():
            d=rng.normal(size=val.shape);d/=np.linalg.norm(d)
            old=val.copy();h=1e-5
            val[:]=old+h*d;f1=obj();val[:]=old-h*d;f0=obj();val[:]=old
            ana=float(np.sum(grad[key]*d));num=(f1-f0)/(2*h)
            err[("interface." if block is t else "core.")+key]=abs(ana-num)
            req(abs(ana-num)<=2e-6+2e-5*abs(num),"gradient "+key)
    sample()
    pairs=[]
    for arm in n.ARMS:
        ti,ci,m,v=n.start(arm,17,c);before=lc.checkpoint_bytes("B",ci)
        pairs.append(n.checkpoint(ti,ci)[:604*8])
        req(sum(w.size for w in m.values())==(910 if arm=="J" else 604),"optimizer count")
        nt,nc,nm,nv,_=n.step(arm,ti,ci,m,v,ids,y,1)
        req((lc.checkpoint_bytes("B",nc)!=before)==(arm=="J"),"freeze/update")
        b=n.checkpoint(nt,nc);tx,cx=n.decode(b);req(n.checkpoint(tx,cx)==b,"checkpoint roundtrip")
    req(pairs[0]==pairs[1]==pairs[2],"paired init")
    h,valid=n.hard(a);req(np.array_equal(h,a) and valid.all(),"hard positive")
    a2=a.copy();a2[0,0]=.5;a2[1,8:12]=a2[1,12:16];a2[2,4:8]=.25
    _,valid=n.hard(a2);req(not valid[:3].any(),"hard illegal")
    for fn in (n.start_live,n.step_live,n.evaluate_live):
        try:fn()
        except PermissionError:pass
        else:raise RuntimeError("live path")
    # Reuse existing reservation and evidence primitives, without scientific roster.
    b=e.budget()
    req(b.reserve("fixture",Work(updates=1,train_rows=384,active_ns=1000000000),2<<30,4),"reserve")
    req(b.observe(Work(updates=1,train_rows=384,active_ns=1000),True,1,1,0,0),"observe")
    req(not b.reserve("over",Work(updates=5472,active_ns=1000000),2<<30,4),"budget denial")
    z,u,a3=n.predict(t,c,ids)
    members=e.observed_member(ids,z,u,a3)
    root=Path("diagnostics/ICC_F5_NSI01_QUALIFICATION_V02")
    digest=e.seal_publish(root,"prediction",{"fixture":sha(b"NSI01 synthetic only")},members,"synthetic-fixture",1,0,1<<20)
    sample()
    # Fixed 8 synthetic full-batch transitions, no real task grammar or labels.
    full=rng.integers(0,20,size=(384,20),dtype=np.uint8)
    fy=rng.integers(0,2,size=(384,),dtype=np.uint8)
    bench=[]
    for arm in n.ARMS:
        ti,ci,m,v=n.start(arm,17,c)
        times=[]
        for k in range(1,9):
            s=time.perf_counter()
            ti,ci,m,v,_=n.step(arm,ti,ci,m,v,full,fy,k)
            times.append(time.perf_counter()-s);sample()
        bench.append({"arm":arm,"max_step_s":max(times),"mean_step_s":sum(times)/8})
    # Measured extrapolation only, not a hard runtime guarantee; reserve 60 s.
    estimate=sum(v["max_step_s"] for v in bench)*608*3
    result={"status":"PASS_SCOPED_SYNTHETIC","native_parity_max":parity,"gradient_errors":err,
            "paired_init":True,"freeze":True,"hard_negative":True,"live_denial":True,
            "budget_denial":True,"fixture_evidence_sha256":digest,"fixture_updates":27,
            "bench":bench,"estimated_train_wall_s":estimate,"feasibility_indication":estimate<1740,
            "peak_sampled_rss":max(x[0] for x in samples),"peak_sampled_threads":max(x[1] for x in samples),
            "samples":len(samples),"elapsed_s":time.monotonic()-start,
            "scientific_forwards":0,"scientific_updates":0,"scientific_roster":False}
    print("NSI01_QUALIFICATION "+json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":
    req("psutil" not in sys.modules,"psutil forbidden in worker")
    with threadpool_limits(limits=1):
        pools=threadpool_info()
        print("NSI01_BLAS "+json.dumps([{"internal_api":p.get("internal_api"),"num_threads":p.get("num_threads")} for p in pools],sort_keys=True),flush=True)
        req(bool(pools) and all(p.get("num_threads")==1 for p in pools),"BLAS observation")
        main()
