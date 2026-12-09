"""TS01: frozen temporal utilization, one shot, no learning."""
import os,sys,time,json,math,subprocess
from pathlib import Path
from itertools import product
from struct import pack,unpack,iter_unpack
from collections import Counter
from lc01.cp01 import ACQ,TEST,RUNS,PANELS,CAP,MEM,ACTIVE,TOTAL,ENV,canonical,sha,seal_bytes,publish,readback,evidence,require,write,disk,readj,checkpoint,obs,soft_forward,sigmoid,sign

EP=list(product(range(2),product(range(2),repeat=2),product(range(2),repeat=4)))
CTX=list(product(range(4),range(2),range(2)))
WORK=((0,0,1),(1,2,0))
SCHEMA={"prefix":"<4d3B: work, packed history, actual recall0, actual recall1","work":"<4d: z0,z1,ui,uj; pre/post in prefixes","query":"<9d: actual staged payload4, logits2,routes2,decoded result","keys":"implicit reset,h,x then q,k,e; delays 0,1,2"}
def bind(manifest,digest):
    raw=Path(manifest).read_bytes();require(sha(raw)==digest,"manifest")
    m=json.loads(raw);require(m["authority"]=={"train":False,"ts01":True},"authority")
    require(sha(Path(sys.executable).read_bytes())==m["runtime"]["python_exe_sha256"],"interpreter")
    for x in m["source"]:require(sha(Path(x["path"]).read_bytes())==x["sha256"],"source "+x["path"])
    require(m["schema_evidence"]==SCHEMA,"evidence schema")
    return m
def initial(reset,h,x):
    # Only WRITE sees original h. RESET clears all state, LOAD replaces work.
    s=(0.,0.,0.,0.);m=0
    m=h[0]+2*h[1]
    if reset:s=(0.,0.,0.,0.);m=0
    s=tuple(map(float,x))
    return s,m
def recall(m):return (m&1,(m>>1)&1)
def stage(s,m):
    h0,h1=recall(m);return (s[0],float(h0),float(h1),s[3])
def qroles(k,e):return (0,k+1) if e==0 else (k+1,0)
def bridge(h,z0,z1):
    d=float(z1)-float(z0);require(math.isfinite(d),"margin")
    return float(z1>z0) if h=="H" else sigmoid(d)
def evaluate(root,m,digest,start):
    import numpy as np
    from numpy._core import _multiarray_umath as ext
    from threadpoolctl import threadpool_limits,threadpool_info
    from lc01 import model
    require(np.__version__==m["runtime"]["numpy_version"] and sha(Path(ext.__file__).read_bytes())==m["runtime"]["numpy_extension_sha256"],"numpy")
    for f in m["runtime"]["blas_libraries"]:require(sha((Path(np.__file__).parent.parent/"numpy.libs"/f["name"]).read_bytes())==f["sha256"],"BLAS hash")
    require(not any(x in sys.modules for x in ("lc01.learner","lc01.custodian","lc01.verifier","psutil")),"evaluator roles")
    sample,stats=obs(start);seals=[];rows=batches=0
    with threadpool_limits(limits=1):
        pools=threadpool_info();require(pools and all(x["num_threads"]==1 for x in pools),"BLAS threads")
        for a,s,h in PANELS:
            sample();raw=checkpoint(m,a,s);theta=model.decode_checkpoint(a,raw)
            for v in theta.values():v.flags.writeable=False
            states=[initial(r,b,x) for r,b,x in EP];members={}
            # Subsequent steps receive states only, never episode keys.
            def forward(payloads,contexts,kind,d):
                nonlocal rows,batches
                X=np.zeros((len(payloads),16),dtype=np.float64);X[:,:4]=payloads
                for k,(q,i,j) in enumerate(contexts):X[k,4+q]=X[k,8+i]=X[k,12+j]=1.
                sample();print("TS01_BATCH_BEGIN",a,s,h,kind,d,len(X),flush=True)
                z,u=model.forward(a,theta,X) if h=="H" else soft_forward(np,model,a,theta,X)
                rows+=len(X);batches+=1;sample()
                print("TS01_BATCH_COMPLETE",a,s,h,kind,d,rows,batches,flush=True)
                return z,u
            for d in range(3):
                members[f"prefix{d}.bin"]=b"".join(pack("<4d3B",*st,b,*recall(b)) for st,b in states)
                inp=[stage(st,b) for st,b in states for _ in CTX]
                contexts=[(q,*qroles(k,e)) for _ in states for q,k,e in CTX]
                z,u=forward(inp,contexts,"query",d)
                members[f"query{d}.bin"]=b"".join(pack("<9d",*v,*zz,*uu,bridge(h,*zz)) for v,zz,uu in zip(inp,z,u))
                if d<2:
                    payload=[st for st,b in states];contexts=[WORK[d]]*len(states)
                    z,u=forward(payload,contexts,"work",d+1)
                    members[f"work{d+1}.bin"]=b"".join(pack("<4d",*zz,*uu) for zz,uu in zip(z,u))
                    states=[((bridge(h,*zz),*st[1:]),b) for (st,b),zz in zip(states,z)]
            require(model.checkpoint_bytes(a,theta)==raw,"weight mutation")
            members["panel.json"]=canonical({"arm":a,"seed":s,"interface":h,"manifest_sha256":digest,"checkpoint_sha256":sha(raw),"schema":SCHEMA})
            seal=seal_bytes(members,"evaluator","TS01-trusted",len(seals),time.monotonic_ns()-start,sha(members["panel.json"]))
            sd=publish(root/f"panel-{a}-{s}-{h}",members,seal,2<<20)
            seals.append({"arm":a,"seed":s,"interface":h,"seal_sha256":sd})
            require(disk(root)<CAP-(1<<20),"artifact reserve")
        sample()
    require(rows==76800 and batches==60,"forward quota")
    write(root/"predictions.json",canonical({"seals":seals,"rows":rows,"batches":batches,"updates":0,"resources":stats}))
def verify(root,m,digest,start):
    require(not any(x in sys.modules for x in ("numpy","lc01.model","lc01.learner","lc01.custodian","psutil")),"verifier roles")
    sample,stats=obs(start)
    private=(ACQ/"custody/draw.json").read_bytes();require(sha(private)==m["draw_commitment"],"draw")
    p=json.loads(private);tables=p["tables"]
    from lc01.verifier import audit_assignment
    audit_assignment(tables,p["assignment"])
    oldraw=(TEST/"outcome.json").read_bytes();require(sha(oldraw)==m["f2_outcome_sha256"],"F2 outcome")
    pcraw=(TEST/"prediction_closure.json").read_bytes();require(sha(pcraw)==json.loads(oldraw)["prediction_closure_sha256"],"F2 closure")
    oldseals=json.loads(pcraw)["seals"]
    pred=readj(root/"predictions.json")
    require((pred["rows"],pred["batches"],pred["updates"])==(76800,60,0),"quota")
    require([(v["arm"],v["seed"],v["interface"]) for v in pred["seals"]]==PANELS,"panel order")
    def target(q,x,i,j):return int(tables[q][2*x[i]+x[j]])
    def decoded(h,z0,z1):
        d=z1-z0;require(math.isfinite(d),"margin")
        if h=="H":return float(z1>z0)
        ex=math.exp(-d) if d>=0 else math.exp(d)
        return 1/(1+ex) if d>=0 else ex/(1+ex)
    def eq(a,b):return pack("<"+"d"*len(a),*a)==pack("<"+"d"*len(b),*b)
    def valid_payload(v):return all(math.isfinite(x) and 0<=x<=1 for x in v)
    summaries=[];verdicts=[];total=parity=recalls=prefixes=0
    for a,s,h in PANELS:
        sample();raw=checkpoint(m,a,s);rr=unpack("<16d",raw[:128]);w=[]
        for j in range(4):
            row=rr[4*j:4*j+4];ex=[math.exp(x-max(row)) for x in row];w.append([v/math.fsum(ex) for v in ex])
        def score(v,q,i,j,b,z0,z1,ui,uj,out):
            require(valid_payload(v) and all(map(math.isfinite,(z0,z1,ui,uj,out))),"finite")
            for role,u in ((i,ui),(j,uj)):
                val=math.fsum(p*x for p,x in zip(w[role],v))
                require(abs(val-u)<=2e-15 and sign(val)==sign(u),"route provenance")
            y=target(q,b,i,j)
            native=z1>z0 if y else z0>z1
            state=sign(out)==(1 if y else -1)
            route=sign(ui)==(1 if b[i] else -1) and sign(uj)==(1 if b[j] else -1)
            return y,native,state,route,native and state and route
        item=next(v for v in pred["seals"] if (v["arm"],v["seed"],v["interface"])==(a,s,h))
        path=root/f"panel-{a}-{s}-{h}";seal=(path/"seal.json").read_bytes()
        require(sha(seal)==item["seal_sha256"],"seal")
        members=readback(path,seal,2<<20);meta=json.loads(members["panel.json"])
        require(meta=={"arm":a,"seed":s,"interface":h,"manifest_sha256":digest,"checkpoint_sha256":sha(raw),"schema":SCHEMA},"panel binding")
        require(json.loads(seal)["binding"]==sha(members["panel.json"]),"seal metadata")
        require(set(members)=={"panel.json",*[f"prefix{d}.bin" for d in range(3)],*[f"query{d}.bin" for d in range(3)],"work1.bin","work2.bin"},"members")
        op=TEST/f"prediction-{a}-{s}-1000";oseal=(op/"seal.json").read_bytes()
        require(sha(oseal)==next(v["seal_sha256"] for v in oldseals if (v["arm"],v["seed"],v["update"])==(a,s,1000)),"old seal")
        ob=readj(op/"prediction.json")["binding"]
        oldrows={k:unpack("<4d",v) for k,_,v in evidence.read_bound(op,oseal,"prediction",ob,"trusted-procedural-evaluator",1<<20)}
        prev=[tuple(map(float,x)) for r,b,x in EP];oracle=[x for r,b,x in EP];good=[True]*128
        panel=[];first=None;work_summaries=[]
        for d in range(3):
            sample();pb=members[f"prefix{d}.bin"];require(len(pb)==128*35,"prefix bytes")
            ps=list(iter_unpack("<4d3B",pb));prefixes+=128
            same={}
            for idx,((r,b,x),v) in enumerate(zip(EP,ps)):
                st=v[:4];mem,read0,read1=v[4:];want=(0,0) if r else b
                require(eq(st,prev[idx]) and valid_payload(st),"prefix transition")
                require((mem,read0,read1)==(want[0]+2*want[1],*want),"retention/reset")
                if x in same:require(eq(st,same[x]),"work history independence")
                same[x]=st;recalls+=2
            qb=members[f"query{d}.bin"];require(len(qb)==2048*72,"query bytes")
            c=Counter();strata={};records={};maxerr=0.;minerr=1.;minmargin=float("inf");minroute=float("inf")
            for n,v in enumerate(iter_unpack("<9d",qb)):
                idx,ci=divmod(n,16);r,b,x=EP[idx];q,k,e=CTX[ci];i,j=qroles(k,e)
                st=ps[idx][:4];mem=ps[idx][4];want=(0,0) if r else b
                payload=v[:4];z0,z1,ui,uj,out=v[4:]
                require(eq(payload,(st[0],float(mem&1),float((mem>>1)&1),st[3])),"staged payload")
                require(eq((out,),(decoded(h,z0,z1),)),"decode")
                b0=(oracle[idx][0],*want,oracle[idx][3])
                y,native,state,route,full=score(payload,q,i,j,b0,z0,z1,ui,uj,out)
                if d==0:
                    prior=oldrows[(q,i+1,j+1,*map(int,payload))]
                    require((z1>z0,z1<z0,sign(ui),sign(uj))==(prior[1]>prior[0],prior[1]<prior[0],sign(prior[2]),sign(prior[3])),"D0 parity")
                    parity+=1
                flip=list(b0);flip[k+1]=1-flip[k+1]
                hist=not r and target(q,flip,i,j)!=y
                stale=list(b0);stale[0]=x[0]
                cur=d>0 and target(q,stale,i,j)!=y
                reset_sensitive=not r and target(q,(b0[0],0,0,b0[3]),i,j)!=y
                interior=0<st[0]<1
                flags={"rows":1,"native":int(native),"state":int(state),"route":int(route),"full":int(full),"whole":int(full and good[idx]),"history_witness":int(hist),"history_exact":int(hist and full),"current_witness":int(cur),"current_exact":int(cur and full),"reset_witness":int(reset_sensitive),"reset_exact":int(reset_sensitive and full),"interior":int(interior),"interior_history":int(interior and hist),"interior_history_exact":int(interior and hist and full),"joint":int(hist and cur),"joint_interior":int(hist and cur and interior),"joint_interior_exact":int(hist and cur and interior and full),"ties":int(z0==z1),"state_ties":int(out==.5)}
                c.update(flags);strata.setdefault(str(r),Counter()).update(flags)
                records[r,b,x,q,k,e]=(y,full,native,state,route,sign(out),z1>z0,z1<z0,sign(ui),sign(uj),payload)
                err=abs(out-y);maxerr=max(maxerr,err);minerr=min(minerr,err);minmargin=min(minmargin,(z1-z0)*(1 if y else -1));minroute=min(minroute,(ui-.5)*(1 if b0[i] else -1),(uj-.5)*(1 if b0[j] else -1))
                if not full and first is None:first={"kind":"query","depth":d,"episode":idx,"context":ci,"axes":[native,state,route],"target":y,"row":v}
                total+=1
            contrasts=Counter()
            for (r,b,x,q,k,e),v in records.items():
                if not r:
                    for j,label in ((k,"selected"),(1-k,"nonselected")):
                        if b[j]!=0:continue
                        other=list(b);other[j]=1
                        w2=records[r,tuple(other),x,q,k,e]
                        change=v[0]!=w2[0];require(label!="nonselected" or not change,"oracle nuisance")
                        contrasts[label+"_pairs"]+=1;contrasts[label+"_changed"]+=int(change)
                        contrasts[label+"_exact"]+=int(v[1] and w2[1])
                    w2=records[1,b,x,q,k,e]
                    contrasts["reset_pairs"]+=1;contrasts["reset_changed"]+=int(v[0]!=w2[0]);contrasts["reset_exact"]+=int(v[1] and w2[1])
                else:
                    w2=records[0,(0,0),x,q,k,e]
                    require(eq(v[-1],w2[-1]) and v[5:10]==w2[5:10],"reset decision consistency")
                    contrasts["reset_consistency"]+=1
            panel.append({"depth":d,"counts":dict(c),"reset_strata":{k:dict(v) for k,v in strata.items()},"contrasts":dict(contrasts),"min_signed_logit_margin":minmargin,"min_signed_route_margin":minroute,"min_error":minerr,"max_error":maxerr})
            if d<2:
                wb=members[f"work{d+1}.bin"];require(len(wb)==128*32,"work bytes")
                q,i,j=WORK[d];wc=Counter();nextp=[];nexto=[];nextg=[];maxwe=0.;minwe=1.
                for idx,(z0,z1,ui,uj) in enumerate(iter_unpack("<4d",wb)):
                    st=ps[idx][:4];b0=oracle[idx];out=decoded(h,z0,z1)
                    y,native,state,route,full=score(st,q,i,j,b0,z0,z1,ui,uj,out)
                    nextp.append((out,*st[1:]));nexto.append((y,*b0[1:]));nextg.append(full and good[idx])
                    wc.update({"rows":1,"native":int(native),"state":int(state),"route":int(route),"full":int(full),"whole":int(nextg[-1]),"ties":int(z0==z1),"state_ties":int(out==.5)})
                    err=abs(out-y);maxwe=max(maxwe,err);minwe=min(minwe,err)
                    if not full and first is None:first={"kind":"work","depth":d+1,"episode":idx,"axes":[native,state,route],"target":y,"logits":[z0,z1],"routes":[ui,uj]}
                    total+=1
                prev,oracle,good=nextp,nexto,nextg
                work_summaries.append({"depth":d+1,"counts":dict(wc),"min_error":minwe,"max_error":maxwe})
            sample()
        exact=all(v["counts"]["full"]==v["counts"]["rows"] and v["counts"]["whole"]==v["counts"]["rows"] for v in panel+work_summaries)
        coverage=all(v["counts"]["history_witness"] and v["counts"]["current_witness"] and v["counts"]["reset_witness"] and (h=="H" or v["counts"]["interior_history"]) for v in panel[1:])
        status="INVALID_CONTROL" if h=="H" and not exact else "FALSIFIED_SCOPED" if not exact else "UNRESOLVED_COVERAGE" if not coverage else "PASS_SCOPED"
        summaries.append({"arm":a,"seed":s,"interface":h,"query":panel,"work":work_summaries,"first_failure":first,"retention":768,"prefixes":384})
        verdicts.append({"arm":a,"seed":s,"interface":h,"status":status})
        print("TS01_VERIFIED",a,s,h,status,flush=True)
    require((total,parity,recalls,prefixes)==(76800,24576,9216,4608),"verified quotas")
    require(all(v["status"]=="PASS_SCOPED" for v in verdicts if v["interface"]=="H"),"H control validity/coverage")
    aggregate={}
    for a in ("A","B"):
        vs=[v["status"] for v in verdicts if v["arm"]==a and v["interface"]=="S"]
        aggregate[a]="FALSIFIED_SCOPED" if "FALSIFIED_SCOPED" in vs else "UNRESOLVED_COVERAGE" if "UNRESOLVED_COVERAGE" in vs else "PASS_SCOPED"
    write(root/"outcome.json",canonical({"panels":summaries,"verdicts":verdicts,"aggregate":aggregate,"verified_rows":total,"D0_parity":parity,"retention_checks":recalls,"prefixes":prefixes,"updates":0,"predictions_sha256":sha((root/"predictions.json").read_bytes()),"resources":stats}))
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
        p=subprocess.Popen([sys.executable,"-B","-u","-m","lc01.ts01",manifest,digest,str(root),role,str(start)],stdin=subprocess.PIPE,env=env)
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
        result=readj(root/"outcome.json");require(result["verified_rows"]==76800 and result["updates"]==0,"outcome")
        for a,s in RUNS:checkpoint(m,a,s)
        status="COMPLETE"
    except TimeoutError as e:status="RESOURCE_LIMIT_UNRESOLVED";reason=str(e)
    except Exception as e:reason=type(e).__name__+": "+str(e)
    elapsed=time.monotonic_ns()-start;used=disk(root)
    if elapsed>TOTAL or used>CAP-65536:status="INVALID";reason="terminal budget"
    terminal={"status":status,"reason":reason,"elapsed_ns":elapsed,"artifact_bytes_before_terminal":used,"resources":resources,"outcome_sha256":sha((root/"outcome.json").read_bytes()) if (root/"outcome.json").exists() else None}
    write(root/"terminal.json",canonical(terminal));print("TS01_TERMINAL",json.dumps(terminal,sort_keys=True),flush=True)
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
