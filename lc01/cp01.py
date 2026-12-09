"""CP01 frozen composition assay. No learning, no new weights, one-shot."""
import os,sys,time,json,math,hashlib,subprocess
from pathlib import Path
from itertools import product
from struct import pack,unpack,iter_unpack
from collections import Counter
from cc03.evidence import canonical,sha,seal_bytes,publish,readback
from lc01 import evidence
from lc01.trusted_acquisition_v02 import require,write,disk,ENV
from lc01.qualify_supervised import WorkerResourceProbe
ACQ=Path("diagnostics/LC01_TRUSTED_ACQUISITION_V02")
TEST=Path("diagnostics/LC01_TRUSTED_TEST_V02")
RUNS=[(a,s) for s in (113,227,349) for a in ("A","B")]
PANELS=[(a,s,h) for a,s in RUNS for h in ("H","S")]
CAP=64<<20
MEM=2<<30
ACTIVE=150_000_000_000
TOTAL=180_000_000_000
N={1:512,2:2048,3:8192}
def readj(p):return json.loads(p.read_bytes())
def bind(manifest,digest):
    raw=Path(manifest).read_bytes();require(sha(raw)==digest,"manifest")
    m=json.loads(raw)
    require(m["authority"]=={"train":False,"cp01":True},"authority")
    require(sha(Path(sys.executable).read_bytes())==m["runtime"]["python_exe_sha256"],"interpreter")
    for x in m["source"]:
        require(sha(Path(x["path"]).read_bytes())==x["sha256"],"source "+x["path"])
    return m
def checkpoint(m,a,s):
    item=next(x for x in m["checkpoints"] if (x["arm"],x["seed"])==(a,s))
    p=ACQ/f"checkpoint-{a}-{s}-1000"
    seal=(p/"seal.json").read_bytes()
    require(sha(seal)==item["seal_sha256"],"checkpoint seal")
    b=readj(p/"checkpoint.json")["binding"]
    require((b["arm"],b["seed"],b["update"])==(a,s,1000),"checkpoint binding")
    data=evidence.read_bound(p,seal,"checkpoint",b,"trusted-procedural-learner",65536)
    require(sha(data)==item["parameter_sha256"],"checkpoint parameters")
    return data
def keys(t):
    return [(r,e,x,q) for r in range(4) for e in range(2) for x in product(range(2),repeat=4) for q in product(range(4),repeat=t)]
def roles(r,e,t):
    j=(r+t)%4
    return (r,j) if (e+t-1)%2==0 else (j,r)
def sigmoid(d):
    require(math.isfinite(d),"nonfinite margin")
    if d>=0:return 1.0/(1.0+math.exp(-d))
    v=math.exp(d);return v/(1.0+v)
def obs(start):
    p=WorkerResourceProbe()
    stats={"samples":0,"peak_rss":0,"peak_threads":0}
    def sample():
        rss,n,children=p.read()
        stats["samples"]+=1
        stats["peak_rss"]=max(rss,stats["peak_rss"])
        stats["peak_threads"]=max(n,stats["peak_threads"])
        require(0<n<=4 and rss<=MEM and not children,"resource observation")
        if time.monotonic_ns()-start>=ACTIVE:raise TimeoutError("preventive time stop")
    return sample,stats
def soft_forward(np,model,a,theta,X):
    model.check_params(a,theta)
    require(X.dtype==np.float64 and X.shape[1]==16 and np.isfinite(X).all() and ((X[:,:4]>=0)&(X[:,:4]<=1)).all(),"continuous input")
    for b in (X[:,4:8],X[:,8:12],X[:,12:16]):
        require(np.isin(b,(0.,1.)).all() and (b.sum(axis=1)==1).all(),"onehot")
    require(not (X[:,8:12]*X[:,12:16]).sum(),"distinct roles")
    x,q,left,right=X[:,:4],X[:,4:8],X[:,8:12],X[:,12:16]
    shifted=theta["R"]-theta["R"].max(axis=1,keepdims=True)
    ex=np.exp(shifted);p=ex/ex.sum(axis=1,keepdims=True)
    routes=x@p.T
    u=np.column_stack(((routes*left).sum(axis=1),(routes*right).sum(axis=1)))
    f=np.concatenate((u,q),axis=1)
    pre=f@theta["M"].T+theta["b"]
    if a=="A":pre=pre+X[:,8:16]@theta["C"].T
    h=np.maximum(pre,0.);z=h@theta["V"].T+theta["d"]
    require(all(np.isfinite(v).all() for v in (p,u,pre,h,z)),"nonfinite soft forward")
    return z,u
def evaluate(root,m,digest,start):
    import numpy as np
    from numpy._core import _multiarray_umath as ext
    from threadpoolctl import threadpool_limits,threadpool_info
    from lc01 import model
    require(np.__version__==m["runtime"]["numpy_version"] and sha(Path(ext.__file__).read_bytes())==m["runtime"]["numpy_extension_sha256"],"numpy")
    for f in m["runtime"]["blas_libraries"]:
        require(sha((Path(np.__file__).parent.parent/"numpy.libs"/f["name"]).read_bytes())==f["sha256"],"BLAS hash")
    require(not any(x in sys.modules for x in ("lc01.learner","lc01.custodian","lc01.verifier","psutil")),"evaluator roles")
    sample,stats=obs(start);seals=[];rows=batches=0
    with threadpool_limits(limits=1):
        pools=threadpool_info();require(pools and all(x["num_threads"]==1 for x in pools),"BLAS threads")
        for a,s,h in PANELS:
            sample();raw=checkpoint(m,a,s);theta=model.decode_checkpoint(a,raw)
            for v in theta.values():v.flags.writeable=False
            prev={};members={}
            for t in (1,2,3):
                ks=keys(t);require(len(ks)==N[t],"quota")
                X=np.zeros((len(ks),16),dtype=np.float64)
                for k,(r,e,x,q) in enumerate(ks):
                    X[k,:4]=x if t==1 else prev[r,e,x,q[:-1]]
                    i,j=roles(r,e,t);X[k,4+q[-1]]=X[k,8+i]=X[k,12+j]=1.
                sample()
                print("CP01_BATCH_BEGIN",a,s,h,t,len(ks),flush=True)
                z,u=model.forward(a,theta,X) if h=="H" else soft_forward(np,model,a,theta,X)
                rows+=len(ks);batches+=1
                sample()
                result=X[:,:4].copy()
                for k,(r,e,x,q) in enumerate(ks):
                    d=float(z[k,1])-float(z[k,0])
                    require(math.isfinite(d),"logit difference")
                    result[k,r]=float(z[k,1]>z[k,0]) if h=="H" else sigmoid(d)
                require(np.isfinite(result).all() and ((result>=0)&(result<=1)).all(),"state")
                data=np.column_stack((X[:,:4],result,z,u)).astype("<f8",copy=False).tobytes()
                require(len(data)==96*N[t],"row size")
                members[f"depth{t}.bin"]=data
                prev={k:tuple(result[i]) for i,k in enumerate(ks)}
                print("CP01_BATCH_COMPLETE",a,s,h,t,rows,batches,flush=True)
            require(model.checkpoint_bytes(a,theta)==raw,"weight mutation")
            meta={"arm":a,"seed":s,"interface":h,"manifest_sha256":digest,"checkpoint_sha256":sha(raw),"counts":N,"dtype":"<f8","columns":["pre0","pre1","pre2","pre3","post0","post1","post2","post3","z0","z1","ui","uj"]}
            members["panel.json"]=canonical(meta)
            seal=seal_bytes(members,"evaluator","CP01-trusted",len(seals),time.monotonic_ns()-start,sha(members["panel.json"]))
            p=root/f"panel-{a}-{s}-{h}"
            sd=publish(p,members,seal,2<<20)
            seals.append({"arm":a,"seed":s,"interface":h,"seal_sha256":sd})
            require(disk(root)<CAP-(1<<20),"artifact reserve")
        sample()
    require(rows==129024 and batches==36,"forward budget")
    write(root/"predictions.json",canonical({"seals":seals,"rows":rows,"batches":batches,"updates":0,"resources":stats}))
def sign(x):return (x>.5)-(x<.5)
def verify(root,m,digest,start):
    require(not any(x in sys.modules for x in ("numpy","lc01.model","lc01.learner","lc01.custodian","psutil")),"verifier roles")
    sample,stats=obs(start)
    private=(ACQ/"custody/draw.json").read_bytes();require(sha(private)==m["draw_commitment"],"draw")
    tables=json.loads(private)["tables"]
    from lc01.verifier import audit_assignment
    audit_assignment(tables,json.loads(private)["assignment"])
    outcome_raw=(TEST/"outcome.json").read_bytes()
    require(sha(outcome_raw)==m["f2_outcome_sha256"],"F2 outcome binding")
    old=json.loads(outcome_raw)
    pcraw=(TEST/"prediction_closure.json").read_bytes();require(sha(pcraw)==old["prediction_closure_sha256"],"F2 prediction closure")
    oldseals=readj(TEST/"prediction_closure.json")["seals"]
    pred=readj(root/"predictions.json")
    require(pred["rows"]==129024 and pred["batches"]==36 and pred["updates"]==0,"prediction counts")
    require([(p["arm"],p["seed"],p["interface"]) for p in pred["seals"]]==PANELS,"panel order")
    summaries=[];hard={};verdicts=[];parity_total=0;verified=0
    for a,s,h in PANELS:
        sample();raw=checkpoint(m,a,s)
        rr=unpack("<16d",raw[:128])
        w=[]
        for j in range(4):
            v=rr[j*4:j*4+4];es=[math.exp(x-max(v)) for x in v];w.append([x/math.fsum(es) for x in es])
        item=next(p for p in pred["seals"] if (p["arm"],p["seed"],p["interface"])==(a,s,h))
        p=root/f"panel-{a}-{s}-{h}";seal=(p/"seal.json").read_bytes()
        require(sha(seal)==item["seal_sha256"],"panel seal")
        members=readback(p,seal,2<<20)
        meta=json.loads(members["panel.json"])
        require((meta["arm"],meta["seed"],meta["interface"],meta["manifest_sha256"],meta["checkpoint_sha256"])==(a,s,h,digest,sha(raw)),"panel binding")
        require(json.loads(seal)["binding"]==sha(members["panel.json"]),"metadata binding")
        require(set(members)=={"panel.json","depth1.bin","depth2.bin","depth3.bin"},"panel members")
        op=TEST/f"prediction-{a}-{s}-1000";oseal=(op/"seal.json").read_bytes()
        require(sha(oseal)==next(x["seal_sha256"] for x in oldseals if (x["arm"],x["seed"],x["update"])==(a,s,1000)),"F2 prediction seal")
        ob=readj(op/"prediction.json")["binding"]
        oldrows={k:unpack("<4d",v) for k,_,v in evidence.read_bound(op,oseal,"prediction",ob,"trusted-procedural-evaluator",1<<20)}
        oracle_prev={};native_prev={};good_prev={};panel=[];dup={}
        for t in (1,2,3):
            sample();ks=keys(t);blob=members[f"depth{t}.bin"]
            require(len(blob)==96*N[t],"depth bytes")
            oracle_next={};native_next={};good_next={};counts=Counter();groups={};first=None
            minmargin=minstate=minroute=float("inf");minerr=float("inf");maxerr=0.;first_failure=None;first_local_failure=None
            for k,v in zip(ks,iter_unpack("<12d",blob)):
                r,e,x,q=k;i,j=roles(r,e,t);parent=(r,e,x,q[:-1]);pre=v[:4];post=v[4:8];z0,z1,ui,uj=v[8:]
                require(all(map(math.isfinite,v)) and all(0<=v0<=1 for v0 in pre+post),"numerical state")
                expected_pre=tuple(map(float,x)) if t==1 else native_prev[parent]
                require(pack("<4d",*pre)==pack("<4d",*expected_pre),"causal transition")
                require(all(pack("<d",post[jj])==pack("<d",pre[jj]) for jj in range(4) if jj!=r),"protected copy")
                d=z1-z0;require(math.isfinite(d),"margin")
                if h=="H":expected=float(z1>z0)
                else:
                    # Independent scalar replay of specified FP64 expression.
                    aexp=math.exp(-d) if d>=0 else math.exp(d)
                    expected=1/(1+aexp) if d>=0 else aexp/(1+aexp)
                require(pack("<d",post[r])==pack("<d",expected),"interface replay")
                b=list(x if t==1 else oracle_prev[parent])
                target=int(tables[q[-1]][2*b[i]+b[j]])
                stale=b.copy();stale[r]=x[r]
                witness=t>=2 and int(tables[q[-1]][2*stale[i]+stale[j]])!=target
                interior=0<pre[r]<1
                for role,u in ((i,ui),(j,uj)):
                    val=math.fsum(p0*v0 for p0,v0 in zip(w[role],pre))
                    require(abs(val-u)<=2e-15 and sign(val)==sign(u),"route provenance")
                    dk=(role,pack("<4d",*pre))
                    if dk in dup:require(abs(dup[dk]-u)<=2e-15 and sign(dup[dk])==sign(u),"duplicate route")
                    dup[dk]=u
                if t==1:
                    prior=oldrows[(q[-1],i+1,j+1,*x)]
                    require((z1>z0,z1<z0,sign(ui),sign(uj))==(prior[1]>prior[0],prior[1]<prior[0],sign(prior[2]),sign(prior[3])),"F2 depth1 parity")
                    parity_total+=1
                native=(z1>z0 if target else z0>z1)
                state=sign(post[r])==(1 if target else -1)
                route=sign(ui)==(1 if b[i] else -1) and sign(uj)==(1 if b[j] else -1)
                full=native and state and route
                allgood=full and (t==1 or good_prev[parent])
                local=not full
                if local and first_local_failure is None:first_local_failure={"r":r,"e":e,"x":x,"q":q,"pre":pre,"post":post,"logits":[z0,z1],"routes":[ui,uj],"oracle_pre":b.copy(),"target":target,"native":native,"state":state,"route":route,"witness":witness,"parent_exact":t==1 or good_prev[parent]}
                b[r]=target;oracle_next[k]=tuple(b);native_next[k]=post;good_next[k]=allgood
                err=abs(post[r]-target)
                minerr=min(minerr,err);maxerr=max(maxerr,err)
                minmargin=min(minmargin,d if target else -d)
                minstate=min(minstate,(post[r]-.5)*(1 if target else -1))
                minroute=min(minroute,(ui-.5)*(1 if (x if t==1 else oracle_prev[parent])[i] else -1),(uj-.5)*(1 if (x if t==1 else oracle_prev[parent])[j] else -1))
                flags={"rows":1,"native":int(native),"state":int(state),"route":int(route),"full":int(full),"all_steps":int(allgood),"witness":int(witness),"witness_exact":int(witness and full),"interior":int(interior),"interior_exact":int(interior and full),"interior_witness":int(interior and witness),"interior_witness_exact":int(interior and witness and full),"saturation":int(post[r] in (0.,1.)),"tie":int(z0==z1),"state_tie":int(post[r]==.5),"protected":1}
                if h=="H":hard[a,s,k]=(native,state,route,sign(post[r]))
                else:
                    hf=hard[a,s,k];flags["HS_disagreement"]=int(hf!=(native,state,route,sign(post[r])))
                counts.update(flags);groups.setdefault(f"{r}/{e}",Counter()).update(flags)
                verified+=1
            oracle_prev,native_prev,good_prev=oracle_next,native_next,good_next
            panel.append({"depth":t,"counts":dict(counts),"schedules":{k:dict(v) for k,v in groups.items()},"min_signed_logit_margin":minmargin,"min_signed_state_margin":minstate,"min_signed_route_margin":minroute,"min_accumulator_error":minerr,"max_accumulator_error":maxerr,"first_local_failure":first_local_failure})
            sample()
        summaries.append({"arm":a,"seed":s,"interface":h,"depths":panel})
        exact=all(x["counts"]["full"]==N[x["depth"]] for x in panel)
        if h=="H":status="PASS_SCOPED" if exact else "INVALID_CONTROL"
        elif not exact:status="FALSIFIED_SCOPED"
        elif any(x["counts"]["interior_witness"]==0 for x in panel[1:]):status="UNRESOLVED_COVERAGE"
        else:status="PASS_SCOPED"
        verdicts.append({"arm":a,"seed":s,"interface":h,"status":status})
        print("CP01_VERIFIED",a,s,h,status,flush=True)
    require(verified==129024 and parity_total==6144,"verification quotas")
    control=all(x["status"]=="PASS_SCOPED" for x in verdicts if x["interface"]=="H")
    require(control,"H validity control discrepancy")
    aggregate={}
    for a in ("A","B"):
        vs=[x["status"] for x in verdicts if x["arm"]==a and x["interface"]=="S"]
        aggregate[a]="FALSIFIED_SCOPED" if "FALSIFIED_SCOPED" in vs else "UNRESOLVED_COVERAGE" if "UNRESOLVED_COVERAGE" in vs else "PASS_SCOPED"
    write(root/"outcome.json",canonical({"panels":summaries,"verdicts":verdicts,"aggregate":aggregate,"verified_rows":verified,"depth1_parity":parity_total,"updates":0,"predictions_sha256":sha((root/"predictions.json").read_bytes()),"resources":stats}))
def launch(role,manifest,digest,root,start):
    import ctypes as C
    from ctypes import wintypes as W
    import psutil
    from lc01.qualify_supervised import win_api,win,Extended
    k=win_api();job=k.CreateJobObjectW(None,None);win(job,"job create");p=None
    stats={"samples":0,"peak_rss":0,"peak_threads":0}
    try:
        flags=0x8|0x100|0x200|0x2000
        lim=Extended();lim.BasicLimitInformation.LimitFlags=flags
        lim.BasicLimitInformation.ActiveProcessLimit=1;lim.ProcessMemoryLimit=lim.JobMemoryLimit=MEM
        win(k.SetInformationJobObject(job,9,C.byref(lim),C.sizeof(lim)),"job limits")
        read=Extended();win(k.QueryInformationJobObject(job,9,C.byref(read),C.sizeof(read),None),"job readback")
        require(read.BasicLimitInformation.LimitFlags&flags==flags and read.BasicLimitInformation.ActiveProcessLimit==1 and read.ProcessMemoryLimit==MEM and read.JobMemoryLimit==MEM,"job limits readback")
        env=os.environ.copy();env.update(ENV)
        p=subprocess.Popen([sys.executable,"-B","-u","-m","lc01.cp01",manifest,digest,str(root),role,str(start)],stdin=subprocess.PIPE,env=env)
        h=W.HANDLE(int(p._handle));win(k.AssignProcessToJobObject(job,h),"job assign")
        member=W.BOOL();win(k.IsProcessInJob(h,job,C.byref(member)),"job membership");require(member.value,"job membership")
        win(k.SetProcessWorkingSetSizeEx(h,1<<20,MEM,4),"working set")
        lo=C.c_size_t();hi=C.c_size_t();ws=W.DWORD();win(k.GetProcessWorkingSetSizeEx(h,C.byref(lo),C.byref(hi),C.byref(ws)),"working set readback")
        require(hi.value==MEM and ws.value&4,"working set cap")
        q=psutil.Process(p.pid);require(q.num_threads()<=4 and q.memory_info().rss<=MEM,"pre-release bounds")
        p.stdin.write(b"G");p.stdin.flush();p.stdin.close()
        while p.poll() is None:
            if time.monotonic_ns()-start>=ACTIVE:raise TimeoutError("preventive time stop")
            try:
                info=q.memory_info();stats["peak_rss"]=max(stats["peak_rss"],info.rss,getattr(info,"peak_wset",info.rss))
                stats["peak_threads"]=max(stats["peak_threads"],q.num_threads());stats["samples"]+=1
                require(0<stats["peak_threads"]<=4 and stats["peak_rss"]<=MEM and not q.children(),"resource breach")
            except psutil.NoSuchProcess:
                if p.poll() is None:raise
            time.sleep(.01)
        if p.returncode==124:raise TimeoutError("worker preventive time stop")
        require(p.returncode==0 and stats["samples"]>0,role+" worker failed")
        return stats
    finally:
        if p is not None and p.poll() is None:
            k.TerminateJobObject(job,125);p.wait(timeout=5)
        k.CloseHandle(job)
def main(manifest,digest,root):
    start=time.monotonic_ns();m=bind(manifest,digest)
    require(root==Path(m["allocation"]) and not root.exists(),"one shot allocation")
    root.mkdir();write(root/"manifest.json",Path(manifest).read_bytes())
    status="INVALID";reason=None;resources={}
    try:
        require(sha((ACQ/"acquisition_closure.json").read_bytes())==m["closure_sha256"],"F2 closure")
        for a,s in RUNS:checkpoint(m,a,s)
        resources["evaluation"]=launch("evaluate",manifest,digest,root,start)
        resources["verification"]=launch("verify",manifest,digest,root,start)
        result=readj(root/"outcome.json");require(result["verified_rows"]==129024 and result["updates"]==0,"outcome")
        for a,s in RUNS:checkpoint(m,a,s)
        status="COMPLETE"
    except TimeoutError as e:status="RESOURCE_LIMIT_UNRESOLVED";reason=str(e)
    except Exception as e:reason=type(e).__name__+": "+str(e)
    elapsed=time.monotonic_ns()-start;used=disk(root)
    if elapsed>TOTAL or used>CAP-65536:status="INVALID";reason="terminal budget"
    terminal={"status":status,"reason":reason,"elapsed_ns":elapsed,"artifact_bytes_before_terminal":used,"resources":resources,"outcome_sha256":sha((root/"outcome.json").read_bytes()) if (root/"outcome.json").exists() else None}
    write(root/"terminal.json",canonical(terminal));print("CP01_TERMINAL",json.dumps(terminal,sort_keys=True),flush=True)
    return 0 if status=="COMPLETE" else 2
if __name__=="__main__":
    if len(sys.argv)==6:
        require(sys.stdin.buffer.read(1)==b"G","worker release")
        m=bind(sys.argv[1],sys.argv[2]);require(all(os.environ.get(k)==v for k,v in ENV.items()),"thread environment")
        role=sys.argv[4];require(role in ("evaluate","verify"),"role")
        try:(evaluate if role=="evaluate" else verify)(Path(sys.argv[3]),m,sys.argv[2],int(sys.argv[5]))
        except TimeoutError:sys.exit(124)
    elif len(sys.argv)==4:sys.exit(main(sys.argv[1],sys.argv[2],Path(sys.argv[3])))
    else:raise SystemExit("manifest digest allocation")
