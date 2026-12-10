"""TR01 evaluation of sealed acquisitions. No optimizer, draw, or source rerun."""
import os,sys,time,json,math,subprocess
from pathlib import Path
from itertools import product,combinations,permutations
from collections import Counter
from struct import pack,unpack,iter_unpack
from cc03.evidence import canonical,sha,seal_bytes,publish,readback
from lc01 import evidence
from lc01.trusted_acquisition_v02 import require,write,disk,ENV
from lc01.qualify_supervised import WorkerResourceProbe
SRC=Path("diagnostics/LC01_TRUSTED_ACQUISITION_V02")
TEST=Path("diagnostics/LC01_TRUSTED_TEST_V02")
ACQ=Path("diagnostics/ICC_F4_TR01_ACQUISITION_V01")
IDS=[(a,s,c,u) for s in (113,227,349) for a in ("A","B") for c in ("T","S") for u in (0,25,50,100,200)]
KEYS=[(q,i,j,*x) for q,i,j in product(range(4),range(1,5),range(1,5)) if i!=j for x in product(range(2),repeat=4)]
CAP=64<<20
MEM=2<<30
ACTIVE=45_000_000_000
TOTAL=60_000_000_000
def readj(p):return json.loads(p.read_bytes())
def part(k):return "TRAIN" if tuple(sorted(k[1:3])) in ((1,2),(3,4)) else "TEST"
def encode(k):
    q,i,j,*x=k
    v=list(map(float,x))+[0.]*12
    v[4+q]=v[7+i]=v[11+j]=1.
    return pack("<16d",*v)
def bind(path,digest):
    raw=Path(path).read_bytes();require(sha(raw)==digest,"manifest")
    m=json.loads(raw)
    require(m["authority"]=={"evaluation":True,"test":True,"train":False,"draw":False},"authority")
    require(sha(Path(sys.executable).read_bytes())==m["runtime"]["python_exe_sha256"],"interpreter")
    for v in m["source"]:require(sha(Path(v["path"]).read_bytes())==v["sha256"],"source binding "+v["path"])
    require(m["science"]=={"snapshots":60,"rows":46080,"batches":60,"contrasts":69120,"routes":3840,"updates":0,"draws":0,"wall_seconds":60,"reserve_seconds":15,"artifact_cap_bytes":67108864},"science")
    return m
def closure(m):
    for path,pin in (("manifest.json","acquisition_manifest_sha256"),("terminal.json","acquisition_terminal_sha256"),("acquisition_closure.json","acquisition_closure_sha256")):
        require(sha((ACQ/path).read_bytes())==m[pin],"acquisition "+path)
    c=readj(ACQ/"acquisition_closure.json");t=readj(ACQ/"terminal.json")
    require(t["status"]==c["status"]=="ACQUISITION_COMPLETE_SCOPED" and t["acquisition_closure_sha256"]==m["acquisition_closure_sha256"] and (c["updates"],c["attempted_updates"],c["train_rows"],c["score_rows"],c["draws"],c["snapshot_count"],c["test_released"])==(2400,2400,614400,0,1,60,False),"acquisition scope")
    require([tuple(x["identity"]) for x in c["checkpoint_seals"]]==IDS,"snapshot inventory")
    require(sha((ACQ/"custody_commitment.json").read_bytes())==c["custody_commitment_sha256"] and sha((ACQ/"custody_audit_receipt.json").read_bytes())==c["custody_audit_receipt_sha256"],"custody receipts")
    return c
def checkpoint(m,c,idx):
    a,s,cond,u=IDS[idx];v=c["checkpoint_seals"][idx]
    p=ACQ/f"checkpoint-{a}-{s}-{cond}-{u}";seal=(p/"seal.json").read_bytes()
    require(sha(seal)==v["seal_sha256"],"checkpoint seal")
    members=readback(p,seal,65536);raw=members["parameters.bin"];meta=json.loads(members["checkpoint.json"])
    binding={"identity":list(IDS[idx]),"manifest_sha256":m["acquisition_manifest_sha256"],"train_release_sha256":c["train_release_sha256"],"parent_seal_sha256":v["parent_seal_sha256"],"parent_parameter_sha256":v["parent_parameter_sha256"],"journal_tail":v["journal_tail"]}
    index=json.loads(seal)
    require(set(members)=={"checkpoint.json","parameters.bin"} and meta=={"schema":"icc-tr01/checkpoint/1","binding":binding,"parameter_sha256":v["parameter_sha256"],"count":562 if a=="A" else 306,"dtype":"<f8"} and index["binding"]==sha(canonical(binding)) and index["sequence"]==idx and index["role"]=="learner" and index["principal"]=="trusted-procedural-tr01" and sha(raw)==v["parameter_sha256"] and len(raw)==meta["count"]*8,"snapshot binding")
    if u==0:require(sha(raw)==v["parent_parameter_sha256"],"initial parent")
    return raw,v
def release(root,m,c,digest):
    data=b"".join(map(encode,KEYS))
    write(root/"features.bin",data)
    r={"schema":"icc-tr01/eval-release/1","manifest_sha256":digest,"acquisition_closure_sha256":m["acquisition_closure_sha256"],"target_commitment_sha256":c["target_commitment_sha256"],"features_sha256":sha(data),"keys_sha256":sha(canonical(KEYS)),"rows":768,"train":256,"test":512,"labels_released_to_evaluator":False}
    write(root/"test_release.json",canonical(r))
def released(root,m,c,digest):
    r=readj(root/"test_release.json");data=(root/"features.bin").read_bytes()
    require(r=={"schema":"icc-tr01/eval-release/1","manifest_sha256":digest,"acquisition_closure_sha256":m["acquisition_closure_sha256"],"target_commitment_sha256":c["target_commitment_sha256"],"features_sha256":sha(data),"keys_sha256":sha(canonical(KEYS)),"rows":768,"train":256,"test":512,"labels_released_to_evaluator":False} and data==b"".join(map(encode,KEYS)),"release")
    return data,sha((root/"test_release.json").read_bytes())
def evaluate(root,m,digest,start):
    import numpy as np
    from numpy._core import _multiarray_umath as ext
    from threadpoolctl import threadpool_limits,threadpool_info
    from lc01 import model
    require(np.__version__==m["runtime"]["numpy_version"] and sha(Path(ext.__file__).read_bytes())==m["runtime"]["numpy_extension_sha256"],"NumPy")
    for f in m["runtime"]["blas_libraries"]:require(sha((Path(np.__file__).parent.parent/"numpy.libs"/f["name"]).read_bytes())==f["sha256"],"BLAS")
    require(not any(x in sys.modules for x in ("lc01.learner","lc01.custodian","lc01.verifier","psutil")),"evaluator roles")
    c=closure(m);data,rel=released(root,m,c,digest)
    X=np.frombuffer(data,dtype="<f8").copy().reshape(768,16);X.flags.writeable=False
    input_hashes=[sha(data[i*128:(i+1)*128]) for i in range(768)]
    write(root/"input_hashes.json",canonical(input_hashes))
    sample,stats=obs(start);seals=[];rows=0
    with threadpool_limits(limits=1):
        pools=threadpool_info();require(pools and all(x["num_threads"]==1 for x in pools),"BLAS")
        for idx,(a,s,cond,u) in enumerate(IDS):
            sample();raw,v=checkpoint(m,c,idx);theta=model.decode_checkpoint(a,raw)
            for w in theta.values():w.flags.writeable=False
            print("TR01_EVAL_BEGIN",a,s,cond,u,flush=True)
            z,r=model.forward(a,theta,X);rows+=768;sample()
            require(model.checkpoint_bytes(a,theta)==raw,"mutation")
            meta={"identity":[a,s,cond,u],"manifest_sha256":digest,"checkpoint_seal_sha256":v["seal_sha256"],"parent_seal_sha256":v["parent_seal_sha256"],"train_release_sha256":c["train_release_sha256"],"test_release_sha256":rel,"input_hashes_sha256":sha(canonical(input_hashes)),"rows":768}
            members={"panel.json":canonical(meta),"rows.bin":np.column_stack((z,r)).astype("<f8",copy=False).tobytes()}
            seal=seal_bytes(members,"evaluator","trusted-procedural-tr01",idx,time.monotonic_ns()-start,sha(members["panel.json"]))
            sd=publish(root/f"panel-{a}-{s}-{cond}-{u}",members,seal,1<<20)
            seals.append({"identity":[a,s,cond,u],"seal_sha256":sd});require(disk(root)+disk(ACQ)<CAP-(1<<20),"artifact reserve")
            print("TR01_EVAL_COMPLETE",a,s,cond,u,rows,flush=True)
    require(rows==46080 and len(seals)==60,"quota")
    write(root/"predictions.json",canonical({"rows":rows,"batches":60,"updates":0,"draws":0,"seals":seals,"test_release_sha256":rel,"resources":stats}))
def verify(root,m,digest,start):
    require(not any(x in sys.modules for x in ("numpy","lc01.model","lc01.learner","lc01.custodian","psutil")),"verifier roles")
    from lc01 import verifier
    sample,stats=obs(start);sample();c=closure(m);data,rel=released(root,m,c,digest)
    pred=readj(root/"predictions.json")
    require((pred["rows"],pred["batches"],pred["updates"],pred["draws"],pred["test_release_sha256"])==(46080,60,0,0,rel) and [tuple(x["identity"]) for x in pred["seals"]]==IDS,"prediction closure")
    hashes=readj(root/"input_hashes.json");require(hashes==[sha(data[i*128:(i+1)*128]) for i in range(768)],"input hash inventory")
    # Only this verifier consumes private labels, after every prediction seal exists.
    require(all((root/f"panel-{a}-{s}-{cond}-{u}/seal.json").is_file() for a,s,cond,u in IDS),"prediction seals before oracle")
    sr=(SRC/"custody/draw.json").read_bytes();require(sha(sr)==m["source_draw_sha256"],"source draw")
    old=json.loads(sr);verifier.audit_assignment(old["tables"],old["assignment"]);src=old["tables"]
    vault=ACQ/"custody";op=(vault/"opening.json").read_bytes();o=json.loads(op)
    require(sha(op)==c["target_commitment_sha256"] and op==canonical(o) and o["manifest_sha256"]==m["acquisition_manifest_sha256"] and o["source_draw_sha256"]==m["source_draw_sha256"],"target opening")
    ent=(vault/"entropy.bin").read_bytes();require(len(ent)==128 and o["nonce"]==ent[64:96].hex(),"entropy binding")
    P={"0110","1001"};p=len(P&set(src));sy=sorted({"0001","0110","0111","1000","1001","1110"}-set(src));asy=sorted({"0010","0100","1011","1101"}-set(src))
    cand=[v for pair in combinations(sy,2) if len(P&set(pair))==(2 if p==0 else 0) for v in permutations(sorted((*pair,*asy)))]
    n=len(cand);valid=next(((i+1,b%n) for i,b in enumerate(ent[:64]) if b<256//n*n),None)
    require(n==(24,72,144)[p] and valid is not None and valid==(o["selection_bytes_consumed"],o["selected_index"]) and o["candidate_count"]==n and list(cand[valid[1]])==o["tables"],"target draw audit")
    tables=o["tables"];require(not set(src)&set(tables) and len(P&set(tables))!=p,"novelty")
    roster=(vault/"roster.json").read_bytes();records=json.loads(roster)
    au=readj(vault/"audit.json");require(au["roster_sha256"]==sha(roster) and au["commitment_sha256"]==sha(op) and au["release_sha256"]==c["train_release_sha256"] and au["status"]=="PASS","custody audit")
    tx=[];ty=[];targets={};source_targets={};parts={}
    require(len(records)==768,"roster count")
    for k,rec in zip(KEYS,records):
        y,enc=verifier.raw(k,tables);y0,_=verifier.raw(k,src);pt=part(k)
        require(rec==[list(k),pt,enc.hex(),y] and sha(enc)==hashes[len(targets)],"target roster")
        targets[k]=y;source_targets[k]=y0;parts[k]=pt
        if pt=="TRAIN":tx.append(enc);ty.append(y)
    tr=(ACQ/"train/release.json").read_bytes();rr=json.loads(tr)
    require(sha(tr)==c["train_release_sha256"] and rr["release_nonce"]==ent[96:128].hex() and rr["features_sha256"]==sha(b"".join(tx))==sha((ACQ/"train/features.bin").read_bytes()) and rr["labels_sha256"]==sha(bytes(ty))==sha((ACQ/"train/labels.bin").read_bytes()),"TRAIN release consistency")
    prior=(TEST/"outcome.json").read_bytes();require(sha(prior)==m["f2_outcome_sha256"],"F2 outcome")
    pc=(TEST/"prediction_closure.json").read_bytes();require(sha(pc)==json.loads(prior)["prediction_closure_sha256"],"F2 closure")
    oldseals=json.loads(pc)["seals"]
    # Independent contrast keys, partition-preserving; reuse across panels.
    edges=[]
    for k in KEYS:
        q,i,j,*bits=k
        for kind,other in [("swap",(q,j,i,*bits)),*[("irrelevant",(q,i,j,*[b^(ix==v) for ix,b in enumerate(bits)])) for v in range(4) if v+1 not in (i,j)]]:
            if k<other:
                require(parts[k]==parts[other] and (kind!="irrelevant" or targets[k]==targets[other]),"contrast contract")
                edges.append((kind,k,other))
    require(Counter((kind,parts[k]) for kind,k,_ in edges)=={("swap","TRAIN"):128,("swap","TEST"):256,("irrelevant","TRAIN"):256,("irrelevant","TEST"):512},"contrast quota")
    panels=[];parity=0;rows=joins=routes=0
    for idx,(a,s,cond,u) in enumerate(IDS):
        sample();raw,v=checkpoint(m,c,idx);path=root/f"panel-{a}-{s}-{cond}-{u}";seal=(path/"seal.json").read_bytes()
        require(sha(seal)==pred["seals"][idx]["seal_sha256"],"prediction seal")
        members=readback(path,seal,1<<20);meta=json.loads(members["panel.json"]);ix=json.loads(seal)
        require(set(members)=={"panel.json","rows.bin"} and meta=={"identity":[a,s,cond,u],"manifest_sha256":digest,"checkpoint_seal_sha256":v["seal_sha256"],"parent_seal_sha256":v["parent_seal_sha256"],"train_release_sha256":c["train_release_sha256"],"test_release_sha256":rel,"input_hashes_sha256":sha(canonical(hashes)),"rows":768} and ix["binding"]==sha(members["panel.json"]) and ix["sequence"]==idx and ix["role"]=="evaluator" and ix["principal"]=="trusted-procedural-tr01" and len(members["rows.bin"])==768*32,"panel provenance")
        oldrows=None
        if cond=="T" and u==0:
            opath=TEST/f"prediction-{a}-{s}-1000";os=(opath/"seal.json").read_bytes()
            require(sha(os)==next(w["seal_sha256"] for w in oldseals if (w["arm"],w["seed"],w["update"])==(a,s,1000)),"F2 seal")
            ob=readj(opath/"prediction.json")["binding"];oldrows={k:(h,unpack("<4d",v)) for k,h,v in evidence.read_bound(opath,os,"prediction",ob,"trusted-procedural-evaluator",1<<20)}
        scored={};counts=Counter();strata={};minmargin={"TRAIN":float("inf"),"TEST":float("inf")}
        for k,h,(z0,z1,ui,uj) in zip(KEYS,hashes,iter_unpack("<4d",members["rows.bin"])):
            require(all(map(math.isfinite,(z0,z1,ui,uj))) and 0<=ui<=1+1e-14 and 0<=uj<=1+1e-14,"numerical")
            y=targets[k];y0=source_targets[k];q,i,j,*bits=k;pt=parts[k];ok=(z1>z0 if y else z0>z1);margin=(z1-z0)*(1 if y else -1);require(math.isfinite(margin),"margin")
            scored[k]={"target":y,"correct":ok,"tie":z0==z1,"routes":((i,tuple(bits),ui),(j,tuple(bits),uj))}
            counts[pt]+=int(ok);counts["ties"]+=int(z0==z1);minmargin[pt]=min(minmargin[pt],margin)
            ss=strata.setdefault(f"{pt}:q{q}:"+("changed" if y!=y0 else "unchanged"),[0,0]);ss[0]+=int(ok);ss[1]+=1
            if oldrows is not None:
                oh,pv=oldrows[k];require(oh==h and (z1>z0,z1<z0,ui>.5,ui<.5,uj>.5,uj<.5)==(pv[1]>pv[0],pv[1]<pv[0],pv[2]>.5,pv[2]<.5,pv[3]>.5,pv[3]<.5) and ok==(y==y0),"C03 D0 parity")
                parity+=1
        for q in range(4):
            d=sum(x!=y for x,y in zip(src[q],tables[q]))
            for pt,factor in (("TRAIN",16),("TEST",32)):
                for label,n0 in (("changed",factor*d),("unchanged",factor*(4-d))):
                    v0=strata.setdefault(f"{pt}:q{q}:{label}",[0,0]);require(v0[1]==n0,"C03 denominators")
        rr=unpack("<16d",raw[:128]);bindr=verifier.verify_route_binding(scored,[rr[i:i+4] for i in range(0,16,4)]);route=verifier.route_summary(scored)
        contrast={}
        for kind,k,other in edges:
            key=f"{parts[k]}:{kind}:"+("changed" if targets[k]!=targets[other] else "unchanged")
            cv=contrast.setdefault(key,[0,0]);cv[0]+=int(scored[k]["correct"] and scored[other]["correct"]);cv[1]+=1
        exact=sum(v0[0] for v0 in contrast.values())
        panels.append({"identity":[a,s,cond,u],"TRAIN":counts["TRAIN"],"TEST":counts["TEST"],"ties":counts["ties"],"route_correct":route["correct"],"route_total":64,"route_diagonal":bindr["diagonal"],"contrast_correct":exact,"contrast_total":1152,"contrast_strata":contrast,"source_label_strata":strata,"min_signed_margin":minmargin,"full":counts["TRAIN"]==256 and counts["TEST"]==512 and exact==1152 and route["correct"]==64})
        rows+=768;joins+=1152;routes+=64
        print("TR01_VERIFIED",a,s,cond,u,counts["TRAIN"],counts["TEST"],route["correct"],flush=True)
    require((rows,joins,routes,parity)==(46080,69120,3840,4608),"verified quota")
    lookup={tuple(p["identity"]):p for p in panels};gains=[];aggregate={}
    for a in ("A","B"):
        gs=[]
        for s in (113,227,349):
            diffs=[lookup[a,s,"T",u]["TEST"]-lookup[a,s,"S",u]["TEST"] for u in (25,50,100,200)];g=sum(diffs);gs.append(g)
            competence={}
            for c0 in ("T","S"):
                ps=[lookup[a,s,c0,u] for u in (0,25,50,100,200)]
                competence[c0]={"initial_full":ps[0]["full"],"final_full":ps[-1]["full"],"acquired":not ps[0]["full"] and ps[-1]["full"],"first_exact":next((p["identity"][3] for p in ps if p["full"]),None)}
            gains.append({"arm":a,"seed":s,"G_int":g,"G_norm":g/2048,"diffs":diffs,"competence":competence})
        aggregate[a]="POSITIVE_TRANSFER_SUPPORTED_SCOPED" if all(g>=103 for g in gs) else "NEGATIVE_TRANSFER_SUPPORTED_SCOPED" if all(g<=-103 for g in gs) else "NO_CONSISTENT_MATERIAL_ADVANTAGE"
    sample()
    write(root/"outcome.json",canonical({"panels":panels,"gains":gains,"aggregate":aggregate,"verified_rows":rows,"contrast_joins":joins,"unique_route_cases":routes,"D0_parity":parity,"updates":0,"draws":0,"predictions_sha256":sha((root/"predictions.json").read_bytes()),"resources":stats}))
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
        p=subprocess.Popen([sys.executable,"-B","-u","-m","lc01.tr01_evaluation",manifest,digest,str(root),role,str(start)],stdin=subprocess.PIPE,env=env)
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
    require(root==Path(m["allocation"]) and not root.exists(),"one shot")
    root.mkdir();write(root/"manifest.json",Path(manifest).read_bytes())
    status="INVALID";reason=None;resources={}
    try:
        c=closure(m)
        for idx in range(60):checkpoint(m,c,idx)
        release(root,m,c,digest)
        resources["evaluation"]=launch("evaluate",manifest,digest,root,start)
        resources["verification"]=launch("verify",manifest,digest,root,start)
        outcome=readj(root/"outcome.json")
        require((outcome["verified_rows"],outcome["contrast_joins"],outcome["unique_route_cases"],outcome["updates"],outcome["draws"])==(46080,69120,3840,0,0),"outcome")
        for idx in range(60):checkpoint(m,c,idx)
        closure(m);status="COMPLETE"
    except TimeoutError as e:status="RESOURCE_LIMIT_UNRESOLVED";reason=str(e)
    except Exception as e:reason=type(e).__name__+": "+str(e)
    elapsed=time.monotonic_ns()-start;used=disk(root)+disk(ACQ)
    if elapsed>TOTAL or used>CAP-65536:status="INVALID";reason="terminal budget"
    terminal={"status":status,"reason":reason,"elapsed_ns":elapsed,"combined_artifact_bytes_before_terminal":used,"resources":resources,"outcome_sha256":sha((root/"outcome.json").read_bytes()) if (root/"outcome.json").exists() else None}
    write(root/"terminal.json",canonical(terminal));print("TR01_EVALUATION_TERMINAL",json.dumps(terminal,sort_keys=True),flush=True)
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
