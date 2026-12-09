"""LC01 V02 trusted TEST, exact sealed acquisition, no optimizer or training.
Separate evaluator and verifier processes, procedural roles, existing job bounds.
"""
import json,os,sys,time,subprocess
from pathlib import Path
from collections import Counter
from struct import unpack
from lc01.trusted_acquisition_v02 import require,sha,canonical,write,disk,ENV,MEM,CAP,RUNS
from lc01 import evidence

ACQ=Path("diagnostics/LC01_TRUSTED_ACQUISITION_V02")
PANELS=[(a,s,u) for a,s in RUNS for u in (0,1000)]
CLOSURE="98d5ded83fd97a6b3017b85558766ee2cf73667ba28888f4d9730b1d6d58b283"
TERMINAL="ea0b40a377c3119af4bbbc80095b04db6cfc52a660bc8aad26011f1033a3fcb5"
DEBIT=315047000000
ACTIVE=1740000000000-DEBIT
TOTAL=1800000000000-DEBIT

def readj(p):
    return json.loads(p.read_bytes())

def bind(path,digest):
    raw=Path(path).read_bytes()
    require(sha(raw)==digest,"test manifest digest")
    m=json.loads(raw)
    require(m["authority"]=={"train":False,"test":True} and m["closure_sha256"]==CLOSURE,"release scope")
    require(sha(Path(sys.executable).read_bytes())==m["runtime"]["python_exe_sha256"],"interpreter")
    for x in m["source"]:
        require(sha(Path(x["path"]).read_bytes())==x["sha256"],"source "+x["path"])
    return m

def checkpoint(item):
    a,s,u=(item[k] for k in ("arm","seed","update"))
    p=ACQ/f"checkpoint-{a}-{s}-{u}"
    seal=(p/"seal.json").read_bytes()
    require(sha(seal)==item["seal_sha256"],"checkpoint seal")
    b=readj(p/"checkpoint.json")["binding"]
    require((b["arm"],b["seed"],b["update"])==(a,s,u),"checkpoint scope")
    params=evidence.read_bound(p,seal,"checkpoint",b,"trusted-procedural-learner",65536)
    require(sha(params)==item["parameter_sha256"],"parameter digest")
    return b,params

def custody():
    public=readj(ACQ/"custody_commitment.json")
    require(sha((ACQ/"custody_commitment.json").read_bytes())=="66bf1af8ec114b80ec7b18feac5be79bea6877b3bc50f02c26ba1abe1a0d7f2a","custody")
    raw=(ACQ/"custody/roster.json").read_bytes()
    private=(ACQ/"custody/draw.json").read_bytes()
    require(sha(raw)==public["roster_sha256"] and sha(private)==public["draw_commitment"],"private commitment")
    return public,json.loads(private),tuple((tuple(k),p,bytes.fromhex(x),y) for k,p,x,y in json.loads(raw))

def preflight(root,m):
    from lc01 import verifier
    raw=(ACQ/"acquisition_closure.json").read_bytes()
    require(sha(raw)==CLOSURE and sha((ACQ/"terminal.json").read_bytes())==TERMINAL,"acquisition identity")
    c=json.loads(raw)
    require(c["updates"]==6000 and c["train_rows"]==3072000 and c["score_rows"]==0 and c["test_released"] is False,"closure counts")
    require([(x["arm"],x["seed"],x["update"]) for x in c["checkpoint_seals"]]==PANELS,"panel order")
    journal=(ACQ/"acquisition.jsonl").read_bytes()
    require(sha(journal)==c["journal_sha256"],"journal digest")
    records=journal.splitlines(keepends=True)
    tail="0"*64;pos=0
    for a,s in RUNS:
        init=next(x for x in c["checkpoint_seals"] if (x["arm"],x["seed"],x["update"])==(a,s,0))
        final=next(x for x in c["checkpoint_seals"] if (x["arm"],x["seed"],x["update"])==(a,s,1000))
        b,_=checkpoint(init)
        require(b["source"]==c["manifest_sha256"] and b["train_release"]==c["train_release_sha256"] and b["journal"]==tail,"initial binding")
        def next_record():
            nonlocal pos,tail
            line=records[pos];pos+=1
            r=json.loads(line)
            require(canonical(r)==line and r["previous"]==tail,"journal chain")
            tail=sha(line)
            return r
        r=next_record()
        require(r["event"]=="checkpoint" and r["seal"]==init,"initial journal")
        previous=init["parameter_sha256"]
        for step in range(1,1001):
            r=next_record()
            require(r["event"]=="update" and (r["arm"],r["seed"],r["update"])==(a,s,step) and r["before"]==previous and r["train_rows"]==512 and r["train_release"]==c["train_release_sha256"],"update binding")
            previous=r["after"]
        b,_=checkpoint(final)
        require(b["source"]==c["manifest_sha256"] and b["train_release"]==c["train_release_sha256"] and b["journal"]==tail and previous==final["parameter_sha256"],"final binding")
        r=next_record()
        require(r["event"]=="checkpoint" and r["seal"]==final,"final journal")
    require(pos==len(records)==6012 and tail==c["journal_tail"],"journal closure")
    public,private,rows=custody()
    audit=verifier.audit_roster(rows,private["tables"],private["assignment"])
    audit_raw=canonical({"groups":sorted([[*k,n] for k,n in audit["groups"].items()]),"labels":sorted([[*k,n] for k,n in audit["labels"].items()]),"roster_sha256":public["roster_sha256"]})
    require(sha(audit_raw)==public["audit_sha256"],"roster audit")
    release=canonical([[list(k),x.hex()] for k,_,x,_ in rows])
    write(root/"inputs.json",release)
    receipt={"closure_sha256":CLOSURE,"roster_sha256":public["roster_sha256"],"inputs_sha256":sha(release),"authority_sha256":m["owner_receipt_sha256"],"panels":12,"test_released":True,"journal_records":pos}
    write(root/"release.json",canonical(receipt))
    return c,receipt

def observer(start):
    from lc01.qualify_supervised import WorkerResourceProbe
    p=WorkerResourceProbe()
    stats={"samples":0,"peak_rss":0,"peak_threads":0}
    def observe():
        rss,n,children=p.read()
        stats["samples"]+=1
        stats["peak_rss"]=max(rss,stats["peak_rss"])
        stats["peak_threads"]=max(n,stats["peak_threads"])
        require(0<n<=4 and rss<=MEM and not children,"worker resource breach")
        if time.monotonic_ns()-start>=ACTIVE:raise TimeoutError("preventive deadline")
    return observe,stats

def evaluate(root,m,start):
    import numpy as np
    from numpy._core import _multiarray_umath as ext
    from threadpoolctl import threadpool_limits,threadpool_info
    from lc01 import evaluator
    require(np.__version__==m["runtime"]["numpy_version"] and sha(Path(ext.__file__).read_bytes())==m["runtime"]["numpy_extension_sha256"],"runtime")
    for f in m["runtime"]["blas_libraries"]:
        require(sha((Path(np.__file__).parent.parent/"numpy.libs"/f["name"]).read_bytes())==f["sha256"],"BLAS binding")
    require(not any(x in sys.modules for x in ("lc01.learner","lc01.verifier","lc01.custodian","psutil")),"evaluator role separation")
    c=readj(ACQ/"acquisition_closure.json");rel=readj(root/"release.json")
    require(sha((ACQ/"acquisition_closure.json").read_bytes())==CLOSURE,"closure")
    raw=(root/"inputs.json").read_bytes()
    require(sha(raw)==rel["inputs_sha256"] and rel["authority_sha256"]==m["owner_receipt_sha256"],"input release")
    inputs=tuple((tuple(k),bytes.fromhex(x)) for k,x in json.loads(raw))
    observe,stats=observer(start);seals=[]
    with threadpool_limits(limits=1):
        pools=threadpool_info()
        require(pools and all(p.get("num_threads")==1 for p in pools),"BLAS count")
        for i,item in enumerate(c["checkpoint_seals"]):
            observe()
            b,params=checkpoint(item)
            pb={k:b[k] for k in ("arm","seed","update","source","runtime","config","journal")}
            pb.update(authority=m["owner_receipt_sha256"],role_binding=sha(b"trusted-procedural-evaluator"),checkpoint_seal=item["seal_sha256"],roster=rel["roster_sha256"],released_inputs=rel["inputs_sha256"],acquisition_closure=CLOSURE,test_release=sha((root/"release.json").read_bytes()))
            rows=evaluator._prediction_rows(b["arm"],params,inputs)
            observe()
            p=root/f"prediction-{b['arm']}-{b['seed']}-{b['update']}"
            members=evidence.prediction_members(pb,rows)
            seal,digest=evidence.publish_bound(p,"prediction",pb,members,"trusted-procedural-evaluator",i,time.monotonic_ns()-start,1<<20)
            evidence.read_bound(p,seal,"prediction",pb,"trusted-procedural-evaluator",1<<20)
            seals.append({"arm":b["arm"],"seed":b["seed"],"update":b["update"],"seal_sha256":digest})
            require(disk(ACQ)+disk(root)<CAP-(2<<20),"artifact reserve")
        observe()
    write(root/"prediction_closure.json",canonical({"seals":seals,"score_rows":9216,"updates":0,"resources":stats}))

def verify(root,m,start):
    from lc01 import verifier,adjudication as adj
    require(not any(x in sys.modules for x in ("numpy","lc01.model","lc01.learner","lc01.evaluator","lc01.custodian","psutil")),"verifier role separation")
    c=readj(ACQ/"acquisition_closure.json");rel=readj(root/"release.json")
    pc=readj(root/"prediction_closure.json")
    require(sha((ACQ/"acquisition_closure.json").read_bytes())==CLOSURE and pc["score_rows"]==9216 and pc["updates"]==0,"prediction closure")
    require([(x["arm"],x["seed"],x["update"]) for x in pc["seals"]]==PANELS,"prediction panel order")
    public,private,records=custody()
    observe,stats=observer(start);panels=[];by={}
    for item,ps in zip(c["checkpoint_seals"],pc["seals"]):
        observe()
        b,params=checkpoint(item)
        a,s,u=(b[k] for k in ("arm","seed","update"))
        p=root/f"prediction-{a}-{s}-{u}"
        seal=(p/"seal.json").read_bytes()
        require(sha(seal)==ps["seal_sha256"],"prediction seal binding")
        pb=readj(p/"prediction.json")["binding"]
        require(all(pb[k]==b[k] for k in ("arm","seed","update","source","runtime","config","journal")) and pb["checkpoint_seal"]==item["seal_sha256"] and pb["acquisition_closure"]==CLOSURE and pb["roster"]==public["roster_sha256"] and pb["released_inputs"]==rel["inputs_sha256"] and pb["test_release"]==sha((root/"release.json").read_bytes()) and pb["authority"]==m["owner_receipt_sha256"],"prediction binding")
        preds=evidence.read_bound(p,seal,"prediction",pb,"trusted-procedural-evaluator",1<<20)
        r=unpack("<16d",params[:128])
        z=verifier.score_panel(records,private["tables"],private["assignment"],preds,tuple(r[i:i+4] for i in range(0,16,4)))
        require(len(z["contrast_rows"])==1152 and sum(x["changed"] for x in z["contrast_rows"])==96,"contrast quotas")
        strata={}
        for x in z["contrast_rows"]:
            key="/".join((x["kind"],x["partition"],"changed" if x["changed"] else "unchanged"))
            n=strata.setdefault(key,[0,0]);n[0]+=int(x["correct"]);n[1]+=1
        groups={}
        parts={k:part for k,part,_,_ in records}
        for k,x in z["rows"].items():
            g="/".join(map(str,(parts[k],k[0],*sorted(k[1:3]))))
            n=groups.setdefault(g,[0,0]);n[0]+=int(x["correct"]);n[1]+=1
        summary={"arm":a,"seed":s,"update":u,"TRAIN":z["TRAIN"],"TEST":z["TEST"],"contrasts":z["contrasts_correct"],"route":z["route"]["correct"],"diagonal":z["route_binding"]["diagonal"],"margin":z["route_binding"]["margin"],"strata":strata,"groups":groups,"ties":sum(x["tie"] for x in z["rows"].values())}
        z["rows"]=[{"key":k,**x} for k,x in sorted(z["rows"].items())]
        z["summary"]=summary
        raw=canonical(z)
        write(root/f"verified-{a}-{s}-{u}.json",raw)
        summary["verification_sha256"]=sha(raw)
        panels.append(summary);by[a,s,u]=summary
        require(disk(ACQ)+disk(root)<CAP-(2<<20),"artifact reserve")
        observe()
    def axes(p):
        t=adj.axis("VALID",p["TRAIN"],512);v=adj.axis("VALID",p["TEST"],256);c=adj.axis("VALID",p["contrasts"],1152)
        return t,v,adj.joint(t,v,c),adj.axis("VALID",p["route"],64)
    decisions=[];pairs=[]
    for a,s in RUNS:
        i,f=axes(by[a,s,0]),axes(by[a,s,1000])
        decisions.append({"arm":a,"seed":s,**adj.seed(i[2],f[2],i[3],f[3]),"train":f[0],"test":f[1]})
    for s in (113,227,349):
        a,b=[next(x for x in decisions if (x["arm"],x["seed"])==(arm,s)) for arm in ("A","B")]
        pairs.append({"B_full":b["full"],"A_train":a["train"],"A_test":a["test"],"comparison_state":"VALID"})
    outcome={"panels":panels,"decisions":decisions,"verdict":adj.adjudicate(pairs),"score_rows":9216,"contrast_joins":13824,"route_cases":768,"updates":0,"resources":stats,"prediction_closure_sha256":sha((root/"prediction_closure.json").read_bytes())}
    write(root/"outcome.json",canonical(outcome))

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
        require(read.BasicLimitInformation.LimitFlags&flags==flags and read.BasicLimitInformation.ActiveProcessLimit==1 and read.ProcessMemoryLimit==MEM and read.JobMemoryLimit==MEM,"job readback")
        env=os.environ.copy();env.update(ENV)
        p=subprocess.Popen([sys.executable,"-B","-u","-m","lc01.trusted_test_v02",manifest,digest,str(root),role,str(start)],stdin=subprocess.PIPE,env=env)
        h=W.HANDLE(int(p._handle));win(k.AssignProcessToJobObject(job,h),"job assignment")
        member=W.BOOL();win(k.IsProcessInJob(h,job,C.byref(member)),"job member");require(member.value,"job member")
        win(k.SetProcessWorkingSetSizeEx(h,1<<20,MEM,4),"working set")
        lo=C.c_size_t();hi=C.c_size_t();ws=W.DWORD();win(k.GetProcessWorkingSetSizeEx(h,C.byref(lo),C.byref(hi),C.byref(ws)),"working set readback")
        require(hi.value==MEM and ws.value&4,"working set cap")
        q=psutil.Process(p.pid)
        require(q.num_threads()<=4 and q.memory_info().rss<=MEM,"pre-release bounds")
        p.stdin.write(b"G");p.stdin.flush();p.stdin.close()
        while p.poll() is None:
            if time.monotonic_ns()-start>=ACTIVE:raise TimeoutError("preventive deadline")
            try:
                info=q.memory_info()
                stats["peak_rss"]=max(stats["peak_rss"],info.rss,getattr(info,"peak_wset",info.rss))
                stats["peak_threads"]=max(stats["peak_threads"],q.num_threads());stats["samples"]+=1
                require(0<stats["peak_threads"]<=4 and stats["peak_rss"]<=MEM and not q.children(),"resource breach")
            except psutil.NoSuchProcess:
                if p.poll() is None:raise
            time.sleep(.01)
        require(p.returncode==0 and stats["samples"]>0,role+" terminal failure")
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
        preflight(root,m)
        resources["evaluator"]=launch("evaluate",manifest,digest,root,start)
        resources["verifier"]=launch("verify",manifest,digest,root,start)
        result=readj(root/"outcome.json")
        require(result["score_rows"]==9216 and result["contrast_joins"]==13824 and result["updates"]==0 and len(result["panels"])==12,"outcome quotas")
        for item in readj(ACQ/"acquisition_closure.json")["checkpoint_seals"]:checkpoint(item)
        status="COMPLETE"
    except TimeoutError as e:status="RESOURCE_LIMIT_UNRESOLVED";reason=str(e)
    except Exception as e:reason=type(e).__name__+": "+str(e)
    elapsed=time.monotonic_ns()-start
    used=disk(ACQ)+disk(root)
    if elapsed>TOTAL or used>CAP-65536:status="INVALID";reason="terminal budget"
    terminal={"status":status,"reason":reason,"test_elapsed_ns":elapsed,"acquisition_elapsed_ns":DEBIT,"cumulative_elapsed_ns":elapsed+DEBIT,"artifact_bytes_before_terminal":used,"resources":resources,"outcome_sha256":sha((root/"outcome.json").read_bytes()) if (root/"outcome.json").is_file() else None}
    write(root/"terminal.json",canonical(terminal))
    print("LC01_TEST_TERMINAL "+json.dumps(terminal,sort_keys=True),flush=True)
    return 0 if status=="COMPLETE" else 2

if __name__=="__main__":
    if len(sys.argv)==6:
        require(sys.stdin.buffer.read(1)==b"G","worker release")
        m=bind(sys.argv[1],sys.argv[2])
        require(all(os.environ.get(k)==v for k,v in ENV.items()),"thread environment")
        role=sys.argv[4];require(role in ("evaluate","verify"),"role")
        (evaluate if role=="evaluate" else verify)(Path(sys.argv[3]),m,int(sys.argv[5]))
    elif len(sys.argv)==4:
        sys.exit(main(sys.argv[1],sys.argv[2],Path(sys.argv[3])))
    else:raise SystemExit("manifest digest allocation")
