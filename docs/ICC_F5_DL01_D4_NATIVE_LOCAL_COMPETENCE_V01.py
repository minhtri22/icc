"""D4 V01: exact paired Local acquisition. External Native Owner grant required.
No model import or scientific work at module import. Separate trusted worker roles."""
import ast
import hashlib
import json
import math
import os
import subprocess
import sys
import time
import types
from collections import Counter, defaultdict
from pathlib import Path

START=time.monotonic()
ROOT=Path("diagnostics/ICC_F5_DL01_D4_V01")
HIST=Path("diagnostics/ICC_F5_MI01_ACQUISITION_V01")
DESIGN=Path("docs/ICC_F5_DL01_D4_NATIVE_LOCAL_COMPETENCE_ACQUISITION_SCIENTIFIC_DESIGN_V01_VI.md")
SEEDS=(113,227,349)
REGIMES=("L","M")
STEPS=(0,304,608)
CAP=32*1024**2
INPUT_CAP=16*1024**2
ACQ={"updates":3648,"presentations":129024,"targets":362496,
     "transitions":3735552,"head_rows":417792,"eval_rows":9216}
TEST={"updates":0,"presentations":0,"targets":0,"transitions":270336,
      "head_rows":36864,"eval_rows":6144}
# ACQ+TEST <= locked total transition/head ceilings. Per-run caps checked independently.
RUNS=[(s,r) for s in SEEDS for r in REGIMES]
WITNESS={"L_operand":640,"L_operator":960,"L_role":320}
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path.cwd()))
class Invalid(RuntimeError):pass
class Stop(RuntimeError):pass
def req(x,msg):
    if not x:raise Invalid(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def read(path,digest=None):
    p=Path(path);req(p.is_file() and not p.is_symlink(),"input path "+str(p))
    b=p.read_bytes()
    if digest is not None:req(sha(b)==digest,"pin "+str(p))
    return b
def js(path,digest=None):return json.loads(read(path,digest))
def blob(b):return hashlib.sha1(("blob %d\0"%len(b)).encode()+b).hexdigest()
def used():return sum(p.stat().st_size for p in ROOT.rglob("*") if p.is_file())
def persist(name,raw):
    if used()+len(raw)>CAP:raise Stop("prospective output cap")
    p=ROOT/name
    with p.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
    req(p.read_bytes()==raw,"write readback "+name)
    return sha(raw)
def save(name,obj):return persist(name,enc(obj))
def append(name,obj):
    b=enc(obj)+b"\n"
    if used()+len(b)>CAP:raise Stop("prospective output cap")
    with (ROOT/name).open("ab") as f:f.write(b);f.flush();os.fsync(f.fileno())
def bind(source_digest,manifest_digest):
    req(sha(read(__file__))==source_digest,"self digest")
    m=js("docs/ICC_F5_DL01_D4_EXECUTION_MANIFEST_V01.json",manifest_digest)
    req(m["design"]=="bf2f243a39bb2e96fe6f1297e67493a5dad60489" and
        blob(read(DESIGN))==m["design_blob"]=="2c8f3b292bf658b7d2788e871131ff5aee767f78","design")
    req(m["authority"]=="IMPLEMENTATION_ONLY_EXTERNAL_OWNER_ADMISSION_REQUIRED"
        and m["allocation"]==ROOT.as_posix() and m["acquisition"]==ACQ and m["test"]==TEST,"scope")
    req(m["seeds"]==list(SEEDS) and m["regimes"]==list(REGIMES),"run identity")
    req(sha(read(sys.executable))==m["runtime"]["python_exe_sha256"]
        and sys.version.split()[0]==m["runtime"]["python_version"],"python")
    for p,h in m["source"].items():ast.parse(read(p,h),filename=p)
    for k,v in m["runtime"]["thread_environment"].items():os.environ[k]=v
    return m
def order(seed,epoch,kind,start,stop):
    return sorted(range(start,stop),key=lambda i:(hashlib.sha256(
        f"MI01-D4-V01|order|{seed}|{epoch}|{kind}|{i}".encode()).digest(),i))
def schedule(seed,epoch):
    l=order(seed,epoch,"L",0,512);n=order(seed,epoch,"N",512,4864);j=0
    for i in range(76):
        a=i*512//76;b=(i+1)*512//76;k=64-(b-a)
        yield l[a:b],n[j:j+k];j+=k
    req(j==4352,"nonlocal schedule")
def zero():return {k:0 for k in ACQ}
def reserve(c,d,cap):
    if any(c[k]+v>cap[k] for k,v in d.items()):raise Stop("prospective logical cap")
def account(c,d,cap):
    for k,v in d.items():c[k]+=v;req(c[k]<=cap[k],"actual logical cap")
def merge(c,d,cap):reserve(c,d,cap);account(c,d,cap)

class Observe:
    def __init__(self,m,deadline):
        self.deadline=deadline
        self.peak={"rss":0,"threads":0,"samples":0,"decisions":{},"candidates":{}}
        def mod(path,name):
            b=read(path,m["source"][path]);v=types.ModuleType(name);v.__file__=path
            exec(compile(b,path,"exec"),v.__dict__);return v
        d=mod("docs/ICC_F5_DL01_D0_ANALYSIS_V03.py","d4_monitor")
        from lc01 import qualify_supervised as probe
        req(Path(probe.__file__).resolve()==Path("lc01/qualify_supervised.py").resolve(),"probe binding")
        self.probe=d.IdentityProbe(probe)
    def __call__(self):
        try:rss,n,s=self.probe.read()
        except Exception as e:raise Invalid("monitor loss "+repr(e)) from e
        p=self.peak;p["rss"]=max(p["rss"],rss);p["threads"]=max(p["threads"],n);p["samples"]+=1
        decision=s["decision"];p["decisions"][decision]=p["decisions"].get(decision,0)+1
        req(0<n<=4 and rss<=2*1024**3,"sampled worker resource")
        for c in s.get("candidates",[]):
            key=enc({"candidate":c,"decision":decision}).decode()
            if key not in p["candidates"]:
                if len(p["candidates"])>=64:raise Stop("observation evidence cap")
                p["candidates"][key]=0
            p["candidates"][key]+=1
            worker=s.get("worker",{}).get("image","").casefold()
            image=c.get("identity",{}).get("image","").casefold()
            req(not(worker and image==worker and c.get("classification")!="OLDER_NON_DESCENDANT"),
                "possible additional interpreter")
        req(used()<=CAP,"actual output cap")
        if time.monotonic()>=self.deadline:raise Stop("terminal reserve")

def scientific_runtime(m):
    import numpy as np
    import numpy._core._multiarray_umath as ext
    from threadpoolctl import threadpool_limits,threadpool_info
    r=m["runtime"]
    req(np.__version__==r["numpy_version"] and sha(read(ext.__file__))==r["numpy_extension_sha256"],"NumPy")
    for x in r["blas_libraries"]:req(sha(read(Path(np.__file__).parent.parent/"numpy.libs"/x["name"]))==x["sha256"],"BLAS pin")
    limiter=threadpool_limits(limits=1);pools=threadpool_info()
    req(pools and all(p["num_threads"]==1 for p in pools)
        and any(Path(p["filepath"]).name==r["blas_libraries"][0]["name"] for p in pools),"BLAS")
    return limiter,pools

def historical(m):
    from mi01 import custody,verifier
    raw=read(HIST/"private_roster.json",m["historical"]["private_roster.json"])
    tr=read(HIST/"train.json",m["historical"]["train.json"])
    req(len(raw)+len(tr)<=INPUT_CAP,"historical input cap")
    rows=json.loads(raw);audit=verifier.audit(rows)
    req(custody.canonical(list(custody.records()))==raw,"historical roster reconstruction")
    train=custody.partition_rows(rows,"TRAIN",True)
    req(custody.canonical(train)==tr,"TRAIN release binding")
    req(len(train)==4864 and all(r["key"][0]=="L" for r in [z for z in rows if z["partition"]=="TRAIN"][:512]),"L prefix")
    req(sum(len(y) for p,y in train)==14080 and sum(len(p)+len(y)-1 for p,y in train)==128000
        and sum(len(p)+len(y)-1 for p,y in train[:512])==10752,"row-based accounting")
    return rows,train,audit

def custody_role(m,o):
    o();rows,train,audit=historical(m)
    # No TEST payload written during acquisition.
    seals={"L":save("L.train.json",train[:512]),"M":save("M.train.json",train)}
    schedules={}
    for seed in SEEDS:
        for e in range(1,9):
            seq=list(schedule(seed,e))
            req(len(seq)==76 and sorted(i for l,n in seq for i in l)==list(range(512))
                and sorted(i for l,n in seq for i in n)==list(range(512,4864))
                and all(len(l)+len(n)==64 and len(l) in (6,7) for l,n in seq),"schedule")
            schedules[f"{seed}/{e}"]=sha(enc(seq))
    o();save("custody.json",{"train":seals,"schedules":schedules,"audit":audit,"test_released":False,"resources":o.peak})

def evaluate(model,w,rows,counts,cap,o,name):
    req(not (ROOT/name).exists(),"panel exists")
    for i in range(0,len(rows),64):
        o();batch=rows[i:i+64]
        d={"transitions":44*len(batch),"head_rows":6*len(batch),"eval_rows":len(batch)}
        reserve(counts,d,cap)
        _,tf,ts=model.teacher("B",w,batch)
        fr,em,fs=model.free("B",w,[p for p,y in batch])
        actual={"transitions":ts["transitions"]+fs["transitions"],"head_rows":ts["head_rows"]+fs["head_rows"],"eval_rows":len(batch)}
        req(all(actual[k]<=d[k] for k in d),"evaluation bound")
        account(counts,actual,cap)
        append(name,{"start":i,"rows":list(zip(tf,fr,em))});o()
    return sha(read(ROOT/name))

def run_cap(regime):
    n=4096 if regime=="L" else 38912
    t=8192 if regime=="L" else 112640
    rr=86016 if regime=="L" else 1024000
    return {"updates":608,"presentations":n,"targets":t,"transitions":rr+1536*44,
            "head_rows":t+1536*6,"eval_rows":1536}

def train_role(m,o,seed,regime):
    req((seed,regime) in RUNS,"run")
    req(not any(k in sys.modules for k in ("mi01.custody","mi01.verifier")),"learner role")
    c=js(ROOT/"custody.json");req(c["test_released"] is False,"TEST locked")
    rows=js(ROOT/(regime+".train.json"),c["train"][regime])
    req(len(rows)==(512 if regime=="L" else 4864),"TRAIN scope")
    from mi01 import model
    limiter,pools=scientific_runtime(m)
    with limiter:
        o();w=model.init("B",seed);mom=model.zeros(w);var=model.zeros(w)
        cap=run_cap(regime);counts=zero();seals=[];step=0
        prefix=f"{regime}-{seed}"
        def snap():
            name=f"{prefix}-{step}"
            raw=model.checkpoint("B",w)
            h=persist(name+".bin",raw)
            if step==0 and regime=="M":req(h==sha(read(ROOT/f"L-{seed}-0.bin")),"paired initialization")
            p=evaluate(model,w,rows[:512],counts,cap,o,name+".pred.jl")
            req(model.checkpoint("B",w)==raw,"evaluation weight mutation")
            seals.append({"step":step,"weights":h,"predictions":p})
        snap()
        for epoch in range(1,9):
            seq=list(schedule(seed,epoch))
            req(sha(enc(seq))==c["schedules"][f"{seed}/{epoch}"],"schedule binding")
            for l,n in seq:
                o();ids=l if regime=="L" else l+n
                batch=[rows[j] for j in ids];targets=sum(len(y) for p,y in batch)
                d={"updates":1,"presentations":len(batch),"targets":targets,
                   "transitions":sum(len(p)+len(y)-1 for p,y in batch),"head_rows":targets}
                reserve(counts,d,cap)
                loss,g,st=model.teacher("B",w,batch,True)
                req(all(st[k]==d[k] for k in ("targets","transitions","head_rows")),"training accounting")
                step+=1;norm=model.adam("B",w,mom,var,g,step);account(counts,d,cap)
                append(prefix+".jl",{"seed":seed,"regime":regime,"step":step,"epoch":epoch,
                       "local_ids":l,"local_digest":sha(enc(l)),"nonlocal_count":len(ids)-len(l),
                       "batch_digest":sha(enc(ids)),"loss":loss,"gradient_norm":norm,"counts":counts.copy()})
                if step in (304,608):snap()
            print("D4",prefix,epoch,step,flush=True)
        req(step==608 and [x["step"] for x in seals]==list(STEPS)
            and all(counts[k]==cap[k] for k in ("updates","presentations","targets","eval_rows")),"run closure")
        o();save(prefix+".receipt.json",{"seed":seed,"regime":regime,"counts":counts,
            "seals":seals,"resources":o.peak,"pools":pools,"test_released":False})

def panel(name,digest):
    out=[]
    for line in read(ROOT/name,digest).splitlines():
        j=json.loads(line);req(j["start"]==len(out) and len(j["rows"])==64,"panel order")
        out.extend(j["rows"])
    return out
def pick(z):return 0 if z[0]>z[1] else 1 if z[1]>z[0] else -1
def local_metrics(records,ledger,partition):
    from mi01 import verifier as V
    n=512 if partition=="TRAIN" else 1024
    req(len(records)==len(ledger)==n,"local panel count")
    stats=defaultdict(lambda:{"n":0,"strict":0,"binary":0,"majority_correct":0,"ce":0.0,"margin_sum":0.0,"binary_correct_strict_failure":0,"initial_eos":0,"termination_failure":0})
    groups=defaultdict(list);truth={};correct={};binary={}
    for rec,(tf,fr,em) in zip(records,ledger):
        k,p,y=V.parse(rec["prompt"]);req(p==partition and k==V.freeze(rec["key"]) and y==rec["answer"] and k[0]=="L","Local binding")
        req(len(tf)==2 and all(len(z)==3 and all(math.isfinite(v) for v in z) for z in tf),"teacher logits")
        pred,tie=V.decode(fr);req(pred==em,"emitted tokens")
        req(k not in truth,"duplicate row");truth[k]=tuple(y)
        ok=not tie and pred==y;b=pick(fr[0])==y[0]-9
        correct[k]=ok;binary[k]=b
        q=k[1][0];roles=k[2][0];bits=k[7];pos=["ABCD".index(x) for x in roles]
        g=(q,roles,tuple(v for i,v in enumerate(bits) if i not in pos))
        groups[g].append((k,tuple(bits[i] for i in pos),k[8]))
        for label in ("all",str(q)):
            s=stats[label];s["n"]+=1;s["strict"]+=int(ok);s["binary"]+=int(b)
            s["majority_correct"]+=int((0,0,1,1)[q]==y[0]-9)
            s["margin_sum"]+=fr[0][y[0]-9]-fr[0][1-(y[0]-9)]
            s["binary_correct_strict_failure"]+=int(b and not ok)
            s["initial_eos"]+=int(pred[0]==18)
            s["termination_failure"]+=int(pred[0]==y[0] and fr[0].count(max(fr[0]))==1 and not ok)
            for z,t in zip(tf,y):
                a=max(z);s["ce"]+=math.log(sum(math.exp(v-a) for v in z))+a-z[(9,10,18).index(t)]
    gc={str(q):{"n":0,"strict":0,"binary":0} for q in range(4)};detail={}
    for g,seq in groups.items():
        req(len(seq)==8 and len({(x,v) for k,x,v in seq})==8,"truth table coverage")
        q=str(g[0]);s=gc[q];s["n"]+=1
        so=all(correct[k] for k,x,v in seq);bo=all(binary[k] for k,x,v in seq)
        s["strict"]+=int(so);s["binary"]+=int(bo);detail[enc(g).decode()]={"strict":so,"binary":bo}
    for s in stats.values():s["ce"]/=2*s["n"];s["mean_margin"]=s.pop("margin_sum")/s["n"]
    req(all(gc[str(q)]["n"]==n//32 and stats[str(q)]["n"]==n//4 for q in range(4)),"operator coverage")
    witnesses={}
    if partition=="TEST":
        # Original verifier's three L pair rules, with non-Local required classes omitted.
        ws=defaultdict(set)
        def pair(cls,k,j):
            if j in truth and truth[k][-2]!=truth[j][-2]:ws[cls].add(tuple(sorted((k,j))))
        for k in truth:
            f,qs,rs,s,r,b,h,x,v=k
            for a in rs[0]:pair("L_operand",k,V.replace(k,7,V.flip(x,"ABCD".index(a))))
            for q in range(4):
                if q!=qs[0]:pair("L_operator",k,V.replace(k,1,(q,)))
            for side in (0,1):
                for a in "ABCD":
                    if a not in rs[0]:
                        rr=list(rs[0]);rr[side]=a;pair("L_role",k,V.replace(k,2,(tuple(rr),)))
        req({k:len(v) for k,v in ws.items()}==WITNESS,"witness denominator")
        witnesses={k:{"n":len(v),"correct":sum(all(correct[x] for x in w) for w in v)} for k,v in ws.items()}
    passes=lambda x:100*x["strict"]>=95*x["n"]
    ok=all(passes(s) for s in stats.values()) and all(passes(s) for s in gc.values())
    ok=ok and all(100*s["correct"]>=95*s["n"] for s in witnesses.values())
    return {"pass":ok,"stats":dict(stats),"groups":gc,"group_keys":detail,"witnesses":witnesses,
            "complete_groups":sum(s["strict"] for s in gc.values())}

def audit_role(m,o):
    rows,train,audit=historical(m)
    local=[z for z in rows if z["partition"]=="TRAIN" and z["key"][0]=="L"]
    c=js(ROOT/"custody.json");req(c["test_released"] is False,"custody")
    totals=zero();runs={};digests={}
    for seed,r in RUNS:
        o();prefix=f"{r}-{seed}";rec=js(ROOT/(prefix+".receipt.json"))
        req((rec["seed"],rec["regime"])==(seed,r) and not rec["test_released"],"run receipt")
        req([s["step"] for s in rec["seals"]]==list(STEPS),"seals")
        merge(totals,rec["counts"],ACQ)
        log=[json.loads(x) for x in read(ROOT/(prefix+".jl")).splitlines()]
        req(len(log)==608,"journal length")
        expected=[(e,l,n) for e in range(1,9) for l,n in schedule(seed,e)]
        for i,(j,(e,l,n)) in enumerate(zip(log,expected),1):
            ids=l if r=="L" else l+n
            req(j["seed"]==seed and j["regime"]==r and j["step"]==i and j["epoch"]==e
                and j["local_ids"]==l and j["local_digest"]==sha(enc(l))
                and j["batch_digest"]==sha(enc(ids)) and j["nonlocal_count"]==len(ids)-len(l)
                and math.isfinite(j["loss"]) and math.isfinite(j["gradient_norm"]),"journal binding")
        # Independently reconcile every recorded training delta and saved panel accounting.
        panel_counts={};ledgers={}
        for s in rec["seals"]:
            step=s["step"];name=f"{prefix}-{step}"
            led=panel(name+".pred.jl",s["predictions"])
            req(len(led)==512,"snapshot row count");ledgers[step]=led
            panel_counts[step]={"transitions":sum(len(p)+len(y)-1+len(p)+len(z[1])-1 for (p,y),z in zip(train[:512],led)),
                                "head_rows":sum(len(z[0])+len(z[1]) for z in led),"eval_rows":512}
        observed=zero();cap=run_cap(r);merge(observed,panel_counts[0],cap)
        for j,(epoch,l,n) in zip(log,expected):
            ids=l if r=="L" else l+n;batch=[train[i] for i in ids]
            t=sum(len(y) for p,y in batch)
            merge(observed,{"updates":1,"presentations":len(ids),"targets":t,
                            "transitions":sum(len(p)+len(y)-1 for p,y in batch),"head_rows":t},cap)
            req(j["counts"]==observed,"journal accounting")
            if j["step"] in (304,608):merge(observed,panel_counts[j["step"]],cap)
        req(observed==rec["counts"],"receipt accounting")
        scores={}
        for s in rec["seals"]:
            step=s["step"];name=f"{prefix}-{step}"
            read(ROOT/(name+".bin"),s["weights"]);led=ledgers[step]
            scores[str(step)]=local_metrics(local,led,"TRAIN")
        mid=scores["304"]["group_keys"];final=scores["608"]["group_keys"]
        retained=sum(mid[k]["strict"] and final[k]["strict"] for k in mid)
        runs[prefix]={"scores":scores,"retained_mid_groups":retained,"seals":rec["seals"],"counts":rec["counts"]}
        digests[prefix]=sha(read(ROOT/(prefix+".receipt.json")))
    for s in SEEDS:req(runs[f"L-{s}"]["seals"][0]["weights"]==runs[f"M-{s}"]["seals"][0]["weights"],"paired init")
    req(all(totals[k]==ACQ[k] for k in ("updates","presentations","targets","eval_rows")),"acquisition totals")
    o();save("acquisition.json",{"status":"ACQUISITION_COMPLETE","runs":runs,"receipt_hashes":digests,
        "custody_sha256":sha(read(ROOT/"custody.json")),"counts":totals,"resources":o.peak,"test_released":False})

def release_role(m,o,digest):
    a=js(ROOT/"acquisition.json",digest);req(a["status"]=="ACQUISITION_COMPLETE" and not a["test_released"],"acquisition gate")
    req(set(a["runs"])=={f"{r}-{s}" for s,r in RUNS},"six final seals")
    for s,r in RUNS:
        name=f"{r}-{s}";rec=a["runs"][name];req(rec["seals"][-1]["step"]==608,"final seal")
        read(ROOT/(name+"-608.bin"),rec["seals"][-1]["weights"])
    rows,_,_=historical(m);local=[z for z in rows if z["partition"]=="TEST" and z["key"][0]=="L"]
    req(len(local)==1024,"TEST scope")
    # Teacher evaluation is in separate evaluator role only; no optimizer entry point.
    payload=[[r["prompt"],r["answer"]] for r in local]
    h=save("local.test.json",payload);o()
    save("test_release.json",{"acquisition":digest,"payload":h,"test_released":True,"resources":o.peak})

def test_role(m,o,digest):
    release=js(ROOT/"test_release.json");req(release["acquisition"]==digest and release["test_released"] is True,"TEST release")
    a=js(ROOT/"acquisition.json",digest);rows=js(ROOT/"local.test.json",release["payload"])
    req(len(rows)==1024,"TEST rows")
    from mi01 import model
    limiter,pools=scientific_runtime(m);counts=zero();seals={}
    with limiter:
        for s,r in RUNS:
            o();name=f"{r}-{s}";raw=read(ROOT/(name+"-608.bin"),a["runs"][name]["seals"][-1]["weights"])
            w=model.restore("B",raw)
            for v in w.values():v.flags.writeable=False
            req(model.checkpoint("B",w)==raw,"frozen restore")
            seals[name]=evaluate(model,w,rows,counts,TEST,o,name+".test.pred.jl")
            req(model.checkpoint("B",w)==raw,"frozen evaluation")
    req(counts["eval_rows"]==6144 and not any(counts[k] for k in ("updates","targets","presentations")),"TEST counts")
    o();save("test_evaluation.json",{"counts":counts,"seals":seals,"resources":o.peak,"pools":pools})

def final_role(m,o,digest):
    a=js(ROOT/"acquisition.json",digest);e=js(ROOT/"test_evaluation.json")
    rows,_,_=historical(m);local=[z for z in rows if z["partition"]=="TEST" and z["key"][0]=="L"]
    scores={};actual=zero()
    for s,r in RUNS:
        o();name=f"{r}-{s}"
        led=panel(name+".test.pred.jl",e["seals"][name])
        test=local_metrics(local,led,"TEST")
        merge(actual,{"transitions":sum(2*len(rec["prompt"])+len(rec["answer"])-1+len(z[1])-1 for rec,z in zip(local,led)),
                     "head_rows":sum(len(z[0])+len(z[1]) for z in led),"eval_rows":len(led)},TEST)
        tr=a["runs"][name]["scores"]
        comp=tr["608"]["pass"] and test["pass"]
        acq="PASS_SCOPED" if tr["608"]["pass"] and not tr["0"]["pass"] else ("UNRESOLVED" if tr["608"]["pass"] else "NOT_ESTABLISHED")
        scores[name]={"competence":"PASS_SCOPED" if comp else "FAIL_SCOPED","acquisition":acq,"test":test}
    req(actual==e["counts"],"TEST accounting")
    def Lpass(x):return x["competence"]=="PASS_SCOPED" and x["acquisition"]=="PASS_SCOPED"
    ls=[scores[f"L-{s}"] for s in SEEDS]
    hl="FAIL_SCOPED" if any(x["competence"]=="FAIL_SCOPED" for x in ls) else ("PASS_SCOPED" if all(map(Lpass,ls)) else "UNRESOLVED")
    gains={str(s):scores[f"L-{s}"]["test"]["complete_groups"]-scores[f"M-{s}"]["test"]["complete_groups"] for s in SEEDS}
    failed=any(scores[f"L-{s}"]["competence"]=="FAIL_SCOPED" or scores[f"M-{s}"]["competence"]!="FAIL_SCOPED" or gains[str(s)]<7 for s in SEEDS)
    hj="FAIL_SCOPED" if failed else ("PASS_SCOPED" if all(map(Lpass,ls)) else "UNRESOLVED")
    total=zero();merge(total,a["counts"],{k:ACQ[k]+TEST[k] for k in ACQ});merge(total,e["counts"],{k:ACQ[k]+TEST[k] for k in ACQ})
    o();save("result.json",{"status":"COMPLETE","H-L":hl,"H-J":hj,"gain_groups":gains,"runs":scores,
         "counts":total,"acquisition_sha256":digest,"resources":o.peak,"fresh_domain_confirmation":False})

def main():
    # A parent command is eligible ONLY after a distinct external Owner/Native grant.
    # The implementation manifest is not a runtime grant.
    req(len(sys.argv)>=4,"exact role/source/manifest")
    role,sd,md=sys.argv[1:4];m=bind(sd,md)
    if role in ("acquire","test"):
        req(len(sys.argv)==(4 if role=="acquire" else 5),"parent args")
        start=START;wall=1200 if role=="acquire" else 180
        deadline=start+wall-(60 if role=="acquire" else 15)
        if role=="acquire":ROOT.mkdir(parents=True,exist_ok=False)
        else:req(ROOT.is_dir() and not (ROOT/"test_release.json").exists() and not (ROOT/"result.json").exists(),"one-shot TEST")
        def child(name,*args):
            remain=deadline-time.monotonic()
            if remain<=0:raise Stop("parent terminal reserve")
            subprocess.run([sys.executable,"-B","-u",__file__,name,sd,md,repr(deadline),*map(str,args)],
                           check=True,timeout=remain)
        try:
            if role=="acquire":
                child("custody")
                for s,r in RUNS:child("train",s,r)
                child("audit")
                result="acquisition.json"
            else:
                h=sys.argv[4];child("release",h);child("evaluate",h);child("final",h);result="result.json"
            req(time.monotonic()-start<=wall and used()<=CAP,"actual parent ceiling")
            print("D4_RESULT",json.dumps({"role":role,"path":str(ROOT/result),"sha256":sha(read(ROOT/result)),
                   "elapsed":time.monotonic()-start,"bytes":used()}),flush=True)
        except BaseException as ex:
            # Child failures retain all partial panels and journal; no automatic retry.
            status="INVALID" if isinstance(ex,Invalid) else "UNRESOLVED"
            if isinstance(ex,subprocess.CalledProcessError) and ex.returncode==3:status="INVALID"
            if time.monotonic()-start>wall or used()>CAP:status="INVALID"
            try:save(role+".partial.json",{"status":status,"error":repr(ex),"elapsed":time.monotonic()-start})
            except Exception:pass
            raise
        return
    req(len(sys.argv)>=5 and role in ("custody","train","audit","release","evaluate","final"),"worker role")
    deadline=float(sys.argv[4]);o=Observe(m,deadline)
    try:
        if role=="custody":req(len(sys.argv)==5,"args");custody_role(m,o)
        elif role=="train":req(len(sys.argv)==7,"args");train_role(m,o,int(sys.argv[5]),sys.argv[6])
        elif role=="audit":req(len(sys.argv)==5,"args");audit_role(m,o)
        else:
            req(len(sys.argv)==6,"TEST args")
            {"release":release_role,"evaluate":test_role,"final":final_role}[role](m,o,sys.argv[5])
    except BaseException as e:
        status="UNRESOLVED" if isinstance(e,Stop) else "INVALID"
        try:save("worker-"+role+".partial.json",{"status":status,"error":repr(e),"resources":o.peak})
        except Exception:pass
        print(status,repr(e),file=sys.stderr,flush=True);sys.exit(2 if status=="UNRESOLVED" else 3)

if __name__=="__main__":main()
