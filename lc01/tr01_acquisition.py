"""TR01 V01 custody and matched acquisition only. TEST remains locked.
Trusted procedural separation; no new architecture or infrastructure.
"""
import os,sys,time,json,math,subprocess
from pathlib import Path
from itertools import combinations,permutations,product
from collections import Counter
from struct import pack
from cc03.evidence import canonical,sha,seal_bytes,publish,readback
from lc01 import evidence
from lc01.trusted_acquisition_v02 import require,write,disk,ENV
from lc01.qualify_supervised import WorkerResourceProbe
ACQ=Path("diagnostics/LC01_TRUSTED_ACQUISITION_V02")
RUNS=[(a,s,c) for s in (113,227,349) for a in ("A","B") for c in ("T","S")]
SNAPS=(0,25,50,100,200)
CAP=64<<20
MEM=2<<30
ACTIVE=165_000_000_000
TOTAL=180_000_000_000
SYM=("0001","0110","0111","1000","1001","1110")
ASYM=("0010","0100","1011","1101")
PARITY={"0110","1001"}
MATCH={(1,2),(3,4)}
GENESIS="0"*64
def readj(p):return json.loads(p.read_bytes())
def bind(manifest,digest):
    raw=Path(manifest).read_bytes()
    require(sha(raw)==digest,"manifest")
    m=json.loads(raw)
    require(m["authority"]=={"custody":True,"train":True,"test":False},"authority scope")
    require(sha(Path(sys.executable).read_bytes())==m["runtime"]["python_exe_sha256"],"interpreter")
    for x in m["source"]:
        p=Path(x["path"])
        require(p.is_file() and not p.is_symlink() and sha(p.read_bytes())==x["sha256"],"source "+x["path"])
    require(m["science"]["updates"]==2400 and m["science"]["train_rows"]==256 and m["science"]["test_released"] is False,"budget")
    return m
def original(m,a,s,c):
    u=1000 if c=="T" else 0
    item=next(x for x in m["parents"] if (x["arm"],x["seed"],x["update"])==(a,s,u))
    p=ACQ/f"checkpoint-{a}-{s}-{u}"
    seal=(p/"seal.json").read_bytes()
    require(sha(seal)==item["seal_sha256"],"parent seal")
    b=readj(p/"checkpoint.json")["binding"]
    require((b["arm"],b["seed"],b["update"])==(a,s,u),"parent binding")
    data=evidence.read_bound(p,seal,"checkpoint",b,"trusted-procedural-learner",65536)
    require(sha(data)==item["parameter_sha256"],"parent parameters")
    return item,data
def source_draw(m):
    raw=(ACQ/"custody/draw.json").read_bytes()
    require(sha(raw)==m["source_draw_sha256"],"source draw commitment")
    return json.loads(raw)
def all_keys():
    return ((q,i,j,*x) for q,i,j in product(range(4),range(1,5),range(1,5)) if i!=j for x in product(range(2),repeat=4))
def is_train(k):return tuple(sorted(k[1:3])) in MATCH
def custody(root,m,digest,start):
    from lc01 import custodian
    sample,stats=obs(start);sample()
    require(not any(k in sys.modules for k in ("numpy","lc01.model","lc01.verifier")),"custody role")
    old=source_draw(m)
    src=tuple(old["tables"])
    require(src==custodian.table_assignment(old["table_index"]) and tuple(old["assignment"])==custodian.split_assignment(old["split_index"]),"source draw")
    p=len(PARITY.intersection(src))
    sy=sorted(set(SYM)-set(src));asym=sorted(set(ASYM)-set(src))
    pairs=[x for x in combinations(sy,2) if len(PARITY.intersection(x))==(2 if p==0 else 0)]
    candidates=[z for x in pairs for z in permutations(sorted((*x,*asym)))]
    require(len(candidates)==(24,72,144)[p],"conditional family count")
    # Exactly one external entropy acquisition: 64 selection bytes, private 32-byte
    # target nonce and separate 32-byte release nonce. Never print opening.
    entropy=os.urandom(128)
    vault=root/"custody";vault.mkdir()
    write(vault/"entropy.bin",entropy)
    index,used=custodian.unbiased_index(entropy[:64],len(candidates))
    chosen=candidates[index]
    opening={"schema":"icc-tr01/private-opening/1","manifest_sha256":digest,"source_draw_sha256":m["source_draw_sha256"],"tables":list(chosen),"candidate_count":len(candidates),"selected_index":index,"selection_bytes_consumed":used,"entropy_provenance":"one os.urandom(128) call; bytes 0:64 rejection stream; 64:96 target nonce; 96:128 release nonce","nonce":entropy[64:96].hex()}
    opening_bytes=canonical(opening);write(vault/"opening.json",opening_bytes)
    rows=[]
    for key in all_keys():
        rows.append([list(key),"TRAIN" if is_train(key) else "TEST",custodian.encode(key).hex(),custodian.label(key,chosen)])
    write(vault/"roster.json",canonical(rows))
    public={"schema":"icc-tr01/custody-commitment/1","manifest_sha256":digest,"target_commitment_sha256":sha(opening_bytes),"draws":1,"train_rows":256,"test_rows":512,"test_released":False}
    write(root/"custody_commitment.json",canonical(public));sample()
    print("TR01_CUSTODY_COMPLETE one_draw=1 TEST_LOCKED",flush=True)
def audit(root,m,digest,start):
    from lc01 import verifier
    sample,stats=obs(start);sample()
    require(not any(k in sys.modules for k in ("numpy","lc01.model","lc01.custodian")),"auditor role")
    old=source_draw(m);verifier.audit_assignment(old["tables"],old["assignment"])
    src=set(old["tables"]);p=len(PARITY&src)
    # Independently enumerate the same conditional family by lexicographic symmetric pair and ordered assignments.
    sym=tuple(sorted(set(SYM)-src));asym=tuple(sorted(set(ASYM)-src))
    candidates=[]
    for i in range(len(sym)):
        for j in range(i+1,len(sym)):
            pair=(sym[i],sym[j])
            if sum(t in PARITY for t in pair)!=(2 if p==0 else 0):continue
            allowed=tuple(sorted(pair+asym))
            candidates.extend(t for t in product(allowed,repeat=4) if len(set(t))==4)
    n=len(candidates);require(n==(24,72,144)[p],"independent candidate count")
    vault=root/"custody";entropy=(vault/"entropy.bin").read_bytes()
    require(len(entropy)==128,"entropy")
    limit=256//n*n
    valid=next(((i+1,v%n) for i,v in enumerate(entropy[:64]) if v<limit),None)
    require(valid is not None,"entropy exhausted")
    used,index=valid
    raw=(vault/"opening.json").read_bytes();opening=json.loads(raw)
    require(raw==canonical(opening),"canonical opening")
    require(opening["manifest_sha256"]==digest and opening["source_draw_sha256"]==m["source_draw_sha256"] and opening["nonce"]==entropy[64:96].hex() and opening["tables"]==list(candidates[index]) and opening["selected_index"]==index and opening["selection_bytes_consumed"]==used and opening["candidate_count"]==n,"opening binding")
    tables=opening["tables"];require(not set(tables)&src and len(set(tables))==4 and len(PARITY&set(tables))!=p,"target novelty")
    public=readj(root/"custody_commitment.json")
    require(public["target_commitment_sha256"]==sha(raw) and public["manifest_sha256"]==digest and public["draws"]==1 and public["test_released"] is False,"public commitment")
    rows=readj(vault/"roster.json");require(len(rows)==768,"roster size")
    X=[];Y=[];counts=Counter();roles=Counter();keys_seen=set()
    for key,record in zip(all_keys(),rows):
        q,i,j,*bits=key;y,encoded=verifier.raw(key,tables)
        partition="TRAIN" if tuple(sorted((i,j))) in ((1,2),(3,4)) else "TEST"
        require(record==[list(key),partition,encoded.hex(),y] and key not in keys_seen,"roster audit")
        keys_seen.add(key);counts[partition,q,bits[i-1],bits[j-1]]+=1;roles[partition,q,i,j]+=1
        if partition=="TRAIN":X.append(encoded);Y.append(y)
    require(len(keys_seen)==768 and len(X)==256 and len(counts)==32,"partition coverage")
    require(all(n==(16 if k[0]=="TRAIN" else 32) for k,n in counts.items()),"local operand coverage")
    require(len(roles)==48 and set(roles.values())=={16},"ordered role coverage")
    rawX=b"".join(X);rawY=bytes(Y)
    train=root/"train";train.mkdir()
    # Release nonce is not the commitment opening nonce. Release digest is safe to publish;
    # raw label hash and release nonce remain in the TRAIN-only release.
    release={"schema":"icc-tr01/train-release/1","count":256,"features_sha256":sha(rawX),"labels_sha256":sha(rawY),"release_nonce":entropy[96:128].hex()}
    rel=canonical(release)
    write(train/"features.bin",rawX);write(train/"labels.bin",rawY);write(train/"release.json",rel)
    write(vault/"audit.json",canonical({"roster_sha256":sha((vault/"roster.json").read_bytes()),"commitment_sha256":sha(raw),"release_sha256":sha(rel),"candidate_count":n,"selection_bytes_consumed":used,"status":"PASS"}))
    write(root/"custody_audit_receipt.json",canonical({"status":"PASS","manifest_sha256":digest,"target_commitment_sha256":sha(raw),"train_release_sha256":sha(rel),"train_rows":256,"test_rows":512,"target_key_overlap":0,"local_pattern_coverage":True,"target_novelty":True,"draws":1,"test_released":False}))
    sample();print("TR01_CUSTODY_AUDIT_PASS TRAIN_ONLY_RELEASE rows=256",flush=True)
def train_bytes(root):
    raw=(root/"train/release.json").read_bytes();r=json.loads(raw)
    x=(root/"train/features.bin").read_bytes();y=(root/"train/labels.bin").read_bytes()
    require(raw==canonical(r) and r["schema"]=="icc-tr01/train-release/1" and r["count"]==256 and len(x)==256*16*8 and len(y)==256 and sha(x)==r["features_sha256"] and sha(y)==r["labels_sha256"],"TRAIN release")
    require(readj(root/"custody_audit_receipt.json")["train_release_sha256"]==sha(raw),"audited release")
    return x,y,sha(raw)
def target_id(a,s,c,u):return [a,s,c,u]
def snap_path(root,a,s,c,u):return root/f"checkpoint-{a}-{s}-{c}-{u}"
def append_record(f,tail,body):
    raw=canonical({"previous":tail,**body})
    require(f.write(raw)==len(raw),"journal short write")
    f.flush();os.fsync(f.fileno())
    return sha(raw)
def learner(root,m,digest,start):
    import numpy as np
    from numpy._core import _multiarray_umath as ext
    from threadpoolctl import threadpool_limits,threadpool_info
    from lc01 import model
    require(np.__version__==m["runtime"]["numpy_version"] and sha(Path(ext.__file__).read_bytes())==m["runtime"]["numpy_extension_sha256"],"NumPy")
    for f in m["runtime"]["blas_libraries"]:
        require(sha((Path(np.__file__).parent.parent/"numpy.libs"/f["name"]).read_bytes())==f["sha256"],"BLAS hash")
    require(not any(x in sys.modules for x in ("lc01.custodian","lc01.verifier","psutil")),"learner role")
    x,y,release=train_bytes(root)
    X=np.frombuffer(x,dtype="<f8").astype(np.float64,copy=True).reshape(256,16)
    Y=np.frombuffer(y,dtype=np.uint8).astype(np.int64,copy=True)
    model.validate_x(X);require(np.isin(Y,(0,1)).all(),"TRAIN labels")
    X.flags.writeable=False;Y.flags.writeable=False
    sample,stats=obs(start);sample()
    seals=[];runs=[];attempts=updates=0;tail=GENESIS
    # Check scratch equivalence for all six before any target optimizer update.
    for a,s,c in RUNS:
        if c=="S":
            _,data=original(m,a,s,c)
            require(model.checkpoint_bytes(a,model.initialize(a,s))==data,"scratch equivalence")
    def snapshot(a,s,c,u,theta,parent,tail):
        data=model.checkpoint_bytes(a,theta)
        binding={"identity":target_id(a,s,c,u),"manifest_sha256":digest,"train_release_sha256":release,"parent_seal_sha256":parent["seal_sha256"],"parent_parameter_sha256":parent["parameter_sha256"],"journal_tail":tail}
        meta={"schema":"icc-tr01/checkpoint/1","binding":binding,"parameter_sha256":sha(data),"count":model.PARAMETERS[a],"dtype":"<f8"}
        members={"checkpoint.json":canonical(meta),"parameters.bin":data}
        seal=seal_bytes(members,"learner","trusted-procedural-tr01",len(seals),time.monotonic_ns()-start,sha(canonical(binding)))
        sd=publish(snap_path(root,a,s,c,u),members,seal,65536)
        seals.append({"identity":target_id(a,s,c,u),"seal_sha256":sd,"parameter_sha256":sha(data),"parent_seal_sha256":parent["seal_sha256"],"parent_parameter_sha256":parent["parameter_sha256"],"journal_tail":tail})
    with threadpool_limits(limits=1):
        pools=threadpool_info();require(pools and all(x["num_threads"]==1 for x in pools),"BLAS guard")
        with (root/"acquisition.jsonl").open("xb") as journal:
            for a,s,c in RUNS:
                sample()
                parent,data=original(m,a,s,c);theta=model.decode_checkpoint(a,data)
                mom={k:np.zeros_like(v) for k,v in theta.items()};var={k:np.zeros_like(v) for k,v in theta.items()}
                require(all(not v.any() for v in (*mom.values(),*var.values())),"fresh optimizer")
                snapshot(a,s,c,0,theta,parent,tail)
                print("TR01_RUN_BEGIN",a,s,c,flush=True)
                for u in range(1,201):
                    sample();require(attempts<2400 and updates==attempts,"one-step budget")
                    before=sha(model.checkpoint_bytes(a,theta))
                    common={"identity":target_id(a,s,c,u),"parent_seal_sha256":parent["seal_sha256"],"parent_parameter_sha256":parent["parameter_sha256"],"train_release_sha256":release,"before":before,"train_rows":256}
                    tail=append_record(journal,tail,{"kind":"attempt",**common})
                    attempts+=1
                    loss,g=model.loss_gradient(a,theta,X,Y)
                    theta,mom,var=model.adam(a,theta,mom,var,g,u)
                    after=sha(model.checkpoint_bytes(a,theta));updates+=1
                    tail=append_record(journal,tail,{"kind":"commit",**common,"after":after,"pre_update_loss":loss})
                    sample()
                    if u in SNAPS:snapshot(a,s,c,u,theta,parent,tail)
                    require(disk(root)<CAP-(1<<20) if u in SNAPS else True,"artifact reserve")
                runs.append({"arm":a,"seed":s,"condition":c,"updates":200,"train_rows":51200,"parent_seal_sha256":parent["seal_sha256"],"parent_parameter_sha256":parent["parameter_sha256"],"scratch_equivalent":True if c=="S" else None,"optimizer_reset":True})
                print("TR01_RUN_COMPLETE",a,s,c,updates,flush=True)
    require(attempts==updates==2400 and len(seals)==60,"completed quota")
    write(root/"learner_closure.json",canonical({"status":"ACQUISITION_COMPLETE","attempted_updates":attempts,"updates":updates,"train_rows":updates*256,"score_rows":0,"test_released":False,"runs":runs,"checkpoint_seals":seals,"train_release_sha256":release,"journal_sha256":sha((root/"acquisition.jsonl").read_bytes()),"journal_tail":tail,"resources":stats}))
def closeout(root,m,digest,start):
    require(not any(x in sys.modules for x in ("numpy","lc01.model","lc01.custodian","lc01.learner")),"closure verifier role")
    sample,stats=obs(start);sample()
    raw=(root/"learner_closure.json").read_bytes();cl=json.loads(raw)
    require(cl["status"]=="ACQUISITION_COMPLETE" and (cl["attempted_updates"],cl["updates"],cl["train_rows"],cl["score_rows"],cl["test_released"])==(2400,2400,614400,0,False),"learner closure")
    release=readj(root/"custody_audit_receipt.json")["train_release_sha256"]
    require(cl["train_release_sha256"]==release,"release")
    journal=(root/"acquisition.jsonl").read_bytes();require(sha(journal)==cl["journal_sha256"],"journal hash")
    lines=journal.splitlines(keepends=True);require(len(lines)==4800,"journal quota")
    require([v["identity"] for v in cl["checkpoint_seals"]]==[target_id(a,s,c,u) for a,s,c in RUNS for u in SNAPS],"seal inventory")
    require([(v["arm"],v["seed"],v["condition"]) for v in cl["runs"]]==RUNS,"run inventory")
    tail=GENESIS;k=0;ns=0
    for a,s,c in RUNS:
        sample();parent,data=original(m,a,s,c);before=sha(data)
        for u in range(201):
            if u:
                common={"identity":target_id(a,s,c,u),"parent_seal_sha256":parent["seal_sha256"],"parent_parameter_sha256":parent["parameter_sha256"],"train_release_sha256":release,"before":before,"train_rows":256}
                attempt=json.loads(lines[k]);require(attempt=={"previous":tail,"kind":"attempt",**common} and lines[k]==canonical(attempt),"attempt binding")
                tail=sha(lines[k]);k+=1
                commit=json.loads(lines[k]);expected={"previous":tail,"kind":"commit",**common,"after":commit["after"],"pre_update_loss":commit["pre_update_loss"]}
                require(commit==expected and lines[k]==canonical(commit) and math.isfinite(commit["pre_update_loss"]),"commit binding")
                before=commit["after"];tail=sha(lines[k]);k+=1
            if u in SNAPS:
                item=cl["checkpoint_seals"][ns];p=snap_path(root,a,s,c,u);seal=(p/"seal.json").read_bytes()
                require(sha(seal)==item["seal_sha256"],"snapshot seal")
                members=readback(p,seal,65536);require(set(members)=={"checkpoint.json","parameters.bin"},"snapshot members")
                binding={"identity":target_id(a,s,c,u),"manifest_sha256":digest,"train_release_sha256":release,"parent_seal_sha256":parent["seal_sha256"],"parent_parameter_sha256":parent["parameter_sha256"],"journal_tail":tail}
                meta={"schema":"icc-tr01/checkpoint/1","binding":binding,"parameter_sha256":before,"count":562 if a=="A" else 306,"dtype":"<f8"}
                index=json.loads(seal)
                require(members["checkpoint.json"]==canonical(meta) and sha(members["parameters.bin"])==before==item["parameter_sha256"] and len(members["parameters.bin"])==meta["count"]*8 and index["binding"]==sha(canonical(binding)) and index["role"]=="learner" and index["principal"]=="trusted-procedural-tr01" and index["sequence"]==ns,"snapshot binding")
                require(item["parent_seal_sha256"]==parent["seal_sha256"] and item["parent_parameter_sha256"]==parent["parameter_sha256"] and item["journal_tail"]==tail,"snapshot parent")
                ns+=1
        rr=next(v for v in cl["runs"] if (v["arm"],v["seed"],v["condition"])==(a,s,c))
        require(rr["updates"]==200 and rr["train_rows"]==51200 and rr["optimizer_reset"] is True and (c!="S" or rr["scratch_equivalent"] is True),"run closure")
    require(k==4800 and ns==60 and tail==cl["journal_tail"],"journal tail")
    sample()
    write(root/"acquisition_closure.json",canonical({"schema":"icc-tr01/acquisition-closure/1","status":"ACQUISITION_COMPLETE_SCOPED","manifest_sha256":digest,"custody_commitment_sha256":sha((root/"custody_commitment.json").read_bytes()),"custody_audit_receipt_sha256":sha((root/"custody_audit_receipt.json").read_bytes()),"target_commitment_sha256":readj(root/"custody_commitment.json")["target_commitment_sha256"],"train_release_sha256":release,"learner_closure_sha256":sha(raw),"journal_sha256":cl["journal_sha256"],"journal_tail":tail,"checkpoint_seals":cl["checkpoint_seals"],"runs":cl["runs"],"draws":1,"attempted_updates":2400,"updates":2400,"train_rows":614400,"score_rows":0,"test_released":False,"snapshot_count":60,"parent_checkpoints_verified":12,"worker_resources":cl["resources"],"closure_resources":stats}))
    print("TR01_ACQUISITION_CLOSURE_PASS snapshots=60 updates=2400 score_rows=0",flush=True)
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
        p=subprocess.Popen([sys.executable,"-B","-u","-m","lc01.tr01_acquisition",manifest,digest,str(root),role,str(start)],stdin=subprocess.PIPE,env=env)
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
        require(sha((ACQ/"acquisition_closure.json").read_bytes())==m["source_closure_sha256"],"source closure")
        require(sha((ACQ/"terminal.json").read_bytes())==m["source_terminal_sha256"],"source terminal")
        for a,s,c in RUNS:original(m,a,s,c)
        for role in ("custody","audit","learner","closeout"):
            resources[role]=launch(role,manifest,digest,root,start)
        cl=readj(root/"acquisition_closure.json")
        require((cl["updates"],cl["train_rows"],cl["snapshot_count"],cl["score_rows"],cl["test_released"])==(2400,614400,60,0,False),"closure")
        for a,s,c in RUNS:original(m,a,s,c)
        status="ACQUISITION_COMPLETE_SCOPED"
    except TimeoutError as e:status="RESOURCE_LIMIT_UNRESOLVED";reason=str(e)
    except Exception as e:reason=type(e).__name__+": "+str(e)
    elapsed=time.monotonic_ns()-start;used=disk(root)
    if elapsed>TOTAL or used>CAP-65536:status="INVALID";reason="terminal budget"
    terminal={"status":status,"reason":reason,"elapsed_ns":elapsed,"artifact_bytes_before_terminal":used,"resources":resources,"test_released":False,"acquisition_closure_sha256":sha((root/"acquisition_closure.json").read_bytes()) if (root/"acquisition_closure.json").exists() else None}
    write(root/"terminal.json",canonical(terminal))
    print("TR01_TERMINAL",json.dumps(terminal,sort_keys=True),flush=True)
    return 0 if status=="ACQUISITION_COMPLETE_SCOPED" else 2
if __name__=="__main__":
    if len(sys.argv)==6:
        require(sys.stdin.buffer.read(1)==b"G","worker release")
        m=bind(sys.argv[1],sys.argv[2]);require(all(os.environ.get(k)==v for k,v in ENV.items()),"thread environment")
        role=sys.argv[4];roles={"custody":custody,"audit":audit,"learner":learner,"closeout":closeout}
        require(role in roles,"role")
        try:roles[role](Path(sys.argv[3]),m,sys.argv[2],int(sys.argv[5]))
        except TimeoutError:sys.exit(124)
    elif len(sys.argv)==4:sys.exit(main(sys.argv[1],sys.argv[2],Path(sys.argv[3])))
    else:raise SystemExit("manifest digest allocation")
