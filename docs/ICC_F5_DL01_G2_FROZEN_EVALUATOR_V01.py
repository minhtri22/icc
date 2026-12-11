"""G2 V01. Frozen downstream diagnostic only; no import-time scientific call."""
import ast
import hashlib
import json
import math
import os
import sys
import time
import types
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

START = time.monotonic()
sys.dont_write_bytecode = True
ROOT = Path.cwd()
sys.path.insert(0, str(ROOT))
DESIGN = "docs/ICC_F5_DL01_G2_PROGRESSIVE_NATIVE_INTERVENTION_DESIGN_V01_VI.md"
D1 = "docs/ICC_F5_DL01_D1_FROZEN_DIAGNOSTIC_V01.py"
MANIFEST = "docs/ICC_F5_DL01_G2_EXECUTION_MANIFEST_V01.json"
OUT = Path("diagnostics/ICC_F5_DL01_G2_V01")
MODELS = ("A-113","A-227","A-349","B-113","B-227","B-349")
SPLITS = ("TRAIN","TEST")
COUNTS = {"I1":768,"I2":768,"I3":768,"I4":384,"AC":192,"AL":192,
          "INV":288,"IRR":192,"SELF":192,"LC":192}
MI_TABLES = ("0001","0110","1101","1011")
LC_TABLES = ("1001","1011","1101","0001")
LC_ASSIGN = (0,0,1,2)
ROWS = []
CALLS = Counter()
BATCHES = Counter()
WEIGHTS = {}
D = None
M = None

class Invalid(Exception): pass
class Stop(Exception): pass

def req(value, message):
    if not value:
        raise Invalid(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def git_blob(raw):
    return hashlib.sha1(("blob %d\0" % len(raw)).encode()+raw).hexdigest()

def checked(path, digest):
    p = Path(path)
    if not p.is_file():
        raise Stop("missing file "+str(path))
    req(not p.is_symlink(), "symlink "+str(path))
    raw = p.read_bytes()
    req(sha(raw)==digest, "sha256 "+str(path))
    return raw

def module(path, digest, name):
    raw = checked(path,digest)
    ast.parse(raw,filename=path)
    mod = types.ModuleType(name)
    mod.__file__ = path
    exec(compile(raw,path,"exec"),mod.__dict__)
    return mod

def observe():
    if time.monotonic()-START >= 75:
        raise Stop("terminal reserve")
    req(D is not None and D.MON is not None, "monitor unavailable")
    D.observe_original()

def valid_key(k):
    return (len(k)==7 and all(type(x) is int for x in k)
            and all(0<=x<4 for x in k[:3]) and k[1]!=k[2]
            and all(x in (0,1) for x in k[3:]))

def oracle(k,lc=False):
    req(valid_key(k),"semantic key")
    return int((LC_TABLES if lc else MI_TABLES)[k[0]][2*k[3+k[1]]+k[3+k[2]]])

def part(k,lc=False):
    match = {(0,1):0,(2,3):0,(0,2):1,(1,3):1,(0,3):2,(1,2):2}[tuple(sorted(k[1:3]))]
    if lc:
        return "TEST" if match==LC_ASSIGN[k[0]] else "TRAIN"
    return "TRAIN" if match==0 else "TEST"

def flip(k,index):
    a=list(k); a[3+index]^=1
    return tuple(a)

def pick(z):
    return 0 if z[0]>z[1] else 1 if z[1]>z[0] else -1

def parity(z,ref):
    d,s,r=D.compare(z,ref)
    return {"max_abs":d,"max_scaled":s,"rank_equal":r,"pass":s<=1e-10 and r}

def vector(row,n):
    req(len(row)==n and all(math.isfinite(float(v)) for v in row),"nonfinite or shape")
    return row

def native_index(rows):
    out={}
    for row in rows:
        req(len(row)==13,"native row shape")
        p,ordinal,k,ser,y,z,ref,n1,n2,h,adapter,f,c=row
        k=tuple(k)
        req(valid_key(k) and p==part(k) and ser in (0,1) and y==oracle(k)
            and type(ordinal) is int and ordinal>=0,"native semantic binding")
        for v,n in ((z,3),(ref,3),(n1,2),(n2,2),(h,16),(adapter,16),(f,6),(c,8)):
            vector(v,n)
        req((k,ser) not in out,"duplicate native key")
        out[k,ser]={"key":k,"ser":ser,"p":p,"y":y,"z":z[:2],"f":f,"c":c,"ordinal":ordinal}
    domain={(k,ser) for k in product(range(4),range(4),range(4),*[(0,1)]*4)
            if k[1]!=k[2] for ser in (0,1)}
    req(set(out)==domain and len(out)==1536,"native domain")
    return out

def lc_index(rows):
    out={}
    for k,p,y,z,u in rows:
        k=tuple(k)
        req(valid_key(k) and p==part(k,True) and y==oracle(k,True) and k not in out,"LC semantic binding")
        vector(z,2);vector(u,2)
        out[k]={"key":k,"p":p,"y":y,"z":z,"route":u}
    req(len(out)==768 and Counter(v["p"] for v in out.values())=={"TRAIN":512,"TEST":256},"LC domain")
    return out

def read_assets(MI,LC,EV,r):
    assets={}
    for name in MODELS:
        a,seed=name.split("-")
        base="diagnostics/ICC_F5_DL01_D1_V01/"+name
        n=native_index(json.loads(D.load(base+"-native.json")))
        p=lc_index(json.loads(D.load(base+"-positive.json")))
        raw=D.load("diagnostics/ICC_F5_MI01_ACQUISITION_V01/"+name+"-608.bin")
        w=MI.restore(a,raw)
        req(MI.checkpoint(a,w)==raw,"MI restore")
        for v in w.values(): v.flags.writeable=False
        root="diagnostics/LC01_TRUSTED_ACQUISITION_V02/checkpoint-"+name+"-1000/"
        seal=D.load(root+"seal.json")
        meta=D.load(root+"checkpoint.json")
        params=D.load(root+"parameters.bin")
        binding=json.loads(meta)["binding"]
        req((binding["arm"],binding["seed"],binding["update"])==(a,int(seed),1000),"LC checkpoint binding")
        old=EV.readback
        def cached(path,expected,limit):
            req(Path(path).as_posix()==root.rstrip("/") and expected==seal
                and len(seal)+len(meta)+len(params)<=limit,"LC seal cache")
            j=json.loads(seal)
            members={"checkpoint.json":meta,"parameters.bin":params}
            req(j["schema"]=="icc-cc03/seal/1" and len(j["members"])==2
                and {v["name"] for v in j["members"]}==set(members)
                and all(len(members[v["name"]])==v["bytes"]
                        and sha(members[v["name"]])==v["sha256"] for v in j["members"]),"LC member binding")
            return members
        EV.readback=cached
        try:
            lr=EV.read_bound(Path(root),seal,"checkpoint",binding,"trusted-procedural-learner",65536)
        finally:
            EV.readback=old
        req(lr==params,"LC bytes")
        lw=LC.decode_checkpoint(a,lr)
        req(LC.checkpoint_bytes(a,lw)==params,"LC restore")
        for v in lw.values():v.flags.writeable=False
        expected=r["input_pins"][name]
        req([D.READS[base+"-native.json"]["sha256"],D.READS[base+"-positive.json"]["sha256"],
             sha(raw),sha(params)]==expected,"locked appendix pin "+name)
        assets[name]=(n,p,w,lw,raw,params)
    req(len(D.READS)==36 and D.BYTES==M["input_bytes"],"input accounting")
    return assets

def build_plan(r,assets):
    plan=defaultdict(list)
    seen=set();lc_seen=set()
    def add(name,p,q,slot,ser,cond,R,DON,T,unit,direction=None):
        n=assets[name][0]
        for k in (R,DON,T):
            req(valid_key(k) and k[0]==q and part(k)==p and k[1:3]==R[1:3]
                and (k,ser) in n,"roster key join")
        rr,dd,tt=(n[k,ser] for k in (R,DON,T))
        f=list(rr["f"]); c=list(rr["c"])
        if cond in ("I1","AC","AL","INV","IRR","SELF"):f[slot]=dd["f"][slot]
        elif cond=="I2": f[:2]=dd["f"][:2]
        elif cond in ("I3","I4"):
            f=list(dd["f"])
            if cond=="I4":c=list(dd["c"])
        else:raise Invalid("condition")
        target=tt["y"]; ref=None
        if cond=="SELF":ref=rr["z"]
        if cond=="I4" or (cond=="I3" and name.startswith("B")):ref=tt["z"]
        strict=(cond=="AC" and pick(dd["z"])==1-target and pick(rr["z"])==1-target)
        plan[name,cond].append({"model":name,"split":p,"q":q,"slot":slot,"ser":ser,
            "unit":unit,"direction":direction,"recipient":R,"donor":DON,"target":T,
            "oracle":target,"donor_oracle":dd["y"],"recipient_oracle":rr["y"],
            "recipient_logits":rr["z"],"donor_logits":dd["z"],"target_logits":tt["z"],
            "recipient_f":rr["f"],"recipient_c":rr["c"],"target_f":tt["f"],"target_c":tt["c"],
            "f":f,"c":c,"donor_scalar":dd["f"][slot],"strict":strict,"parity_ref":ref})
    for row in r["roster"]:
        name,p,q,slot,ser,matched,d,iv,ir,ix=row
        req(name in MODELS and p in SPLITS and q in range(4) and slot in (0,1) and ser in (0,1),"stratum")
        group=(name,p,q,slot,ser)
        req(group not in seen and len(matched)==2,"duplicate stratum");seen.add(group)
        req(tuple(matched[0][1:3])!=tuple(matched[1][1:3]),"matched role distinction")
        tag="/".join(map(str,group))
        for j,k0 in enumerate(matched):
            k=tuple(k0);req(valid_key(k) and k[3+k[slot+1]]==0,"matched low key")
            t=flip(k,k[slot+1]);req(oracle(k)!=oracle(t),"matched oracle sensitivity")
            for R,T,direction in ((k,t,"0->1"),(t,k,"1->0")):
                for cond in ("I1","I2","I3","I4") if name.startswith("A") else ("I1","I2","I3"):
                    add(name,p,q,slot,ser,cond,R,T,T,tag+"/M"+str(j),direction)
        d=tuple(d);req(valid_key(d),"donor key")
        al=flip(d,d[slot+1]);ac=flip(al,d[2-slot]);ct=flip(d,d[2-slot])
        req(oracle(d)!=oracle(ct) and oracle(ac)!=oracle(ct),"family oracle opposition")
        add(name,p,q,slot,ser,"AL",al,d,d,tag+"/F")
        add(name,p,q,slot,ser,"AC",ac,d,ct,tag+"/F")
        req(plan[name,"AL"][-1]["donor_scalar"]==plan[name,"AC"][-1]["donor_scalar"],"shared scalar")
        req((iv is None)==(q==1),"invariance XOR rule")
        if iv is not None:
            k=tuple(iv);req(valid_key(k) and k[3+k[slot+1]]==0,"invariance low key")
            t=flip(k,k[slot+1]);req(oracle(k)==oracle(t),"invariance oracle")
            add(name,p,q,slot,ser,"INV",k,t,t,tag+"/V","0->1")
            add(name,p,q,slot,ser,"INV",t,k,k,tag+"/V","1->0")
        k=tuple(ir);req(valid_key(k) and ix in range(4) and ix not in k[1:3],"irrelevant index")
        t=flip(k,ix);req(oracle(k)==oracle(t),"irrelevant oracle")
        add(name,p,q,slot,ser,"IRR",k,t,t,tag+"/R")
        k=tuple(matched[0]);add(name,p,q,slot,ser,"SELF",k,k,k,tag+"/S")
    req(seen==set(product(MODELS,SPLITS,range(4),(0,1),(0,1))),"stratum coverage")
    for name,p,q,ks in r["lc"]:
        group=(name,p,q)
        req(name in MODELS and p in SPLITS and q in range(4) and group not in lc_seen,"LC group")
        lc_seen.add(group);req(len(ks)==4 and len({tuple(k[1:3]) for k in ks})==4,"LC roles")
        for k in map(tuple,ks):
            req(valid_key(k) and k[0]==q and part(k,True)==p and k in assets[name][1],"LC roster join")
            v=assets[name][1][k]
            plan[name,"LC"].append({"model":name,"split":p,"q":q,"key":k,"oracle":oracle(k,True),
                                   "parity_ref":v["z"],"stored_route":v["route"]})
    req(lc_seen==set(product(MODELS,SPLITS,range(4))),"LC group coverage")
    tally=Counter()
    for (name,cond),seq in plan.items():tally[cond]+=len(seq)
    req(dict(tally)==COUNTS and sum(tally.values())==3936,"exact planned accounting")
    return plan

def run_plan(np,MI,LC,assets,plan):
    for name in MODELS:
        a=name[0]
        _,_,w,lw,raw,params=assets[name]
        # Parity/positive controls first; no extra rows.
        order=("SELF","I4","LC","I1","I2","I3","AL","AC","INV","IRR") if a=="A" else (
            "SELF","I3","LC","I1","I2","AL","AC","INV","IRR")
        for cond in order:
            for seq in D.batches(plan[name,cond]):
                observe()
                req(CALLS[cond]+len(seq)<=COUNTS[cond] and sum(CALLS.values())+len(seq)<=3936,"evaluation cap")
                CALLS[cond]+=len(seq);BATCHES[cond]+=1
                if cond=="LC":
                    X=np.zeros((len(seq),16),dtype=np.float64)
                    for i,row in enumerate(seq):
                        q,j,k,*bits=row["key"];X[i,:4]=bits;X[i,4+q]=1;X[i,8+j]=1;X[i,12+k]=1
                    z,u=LC.forward(a,lw,X)
                    req(np.isfinite(z).all() and np.isfinite(u).all(),"nonfinite LC")
                else:
                    f=np.array([r["f"] for r in seq],dtype=np.float64)
                    c=np.array([r["c"] for r in seq],dtype=np.float64)
                    pre=f@w["M"].T+w["b"]
                    if a=="A":pre+=c@w["C"].T
                    z=np.maximum(pre,0.)@w["V"].T+w["d"]
                    req(np.isfinite(z).all(),"nonfinite MI")
                failure=False
                for i,r in enumerate(seq):
                    v=dict(r);v["condition"]=cond;v["logits"]=z[i].tolist()
                    v["correct"]=pick(v["logits"])==v["oracle"]
                    v["tie"]=pick(v["logits"])<0
                    if r["parity_ref"] is not None:
                        v["parity"]=parity(v["logits"],r["parity_ref"])
                        failure|=not v["parity"]["pass"]
                    if cond=="LC":
                        v["route"]=u[i].tolist();failure|=not v["correct"]
                    else:
                        base=pick(r["recipient_logits"]);pred=pick(v["logits"])
                        v["baseline_correct"]=base==r["oracle"]
                        v["rescue"]=v["correct"] and not v["baseline_correct"]
                        v["loss"]=v["baseline_correct"] and not v["correct"]
                        v["invariance"]=base>=0 and base==pred
                        vf=lambda f,c:np.array(f+(c if a=="A" else []),dtype=np.float64)
                        target=vf(r["target_f"],r["target_c"])
                        v["hybrid_distance"]=float(np.linalg.norm(vf(r["f"],r["c"])-target))
                        v["native_distance"]=float(np.linalg.norm(vf(r["recipient_f"],r["recipient_c"])-target))
                    # Raw interventions keep exact hybrid coordinates and all logits; source rows are pinned by key.
                    for field in ("recipient_f","recipient_c","target_f","target_c"):
                        v.pop(field,None)
                    ROWS.append(v)
                req(not failure,"reference parity or LC correctness "+name+"/"+cond)
                observe()
        req(MI.checkpoint(a,w)==raw and LC.checkpoint_bytes(a,lw)==params,"weight mutation "+name)
        WEIGHTS[name]={"mi_before_after":sha(raw),"lc_before_after":sha(params)}
    req(dict(CALLS)==COUNTS and len(ROWS)==3936 and len(WEIGHTS)==6,"actual accounting")

def summary(np):
    buckets=defaultdict(list)
    groups=defaultdict(list)
    for r in ROWS:
        p=(r["model"],r["split"])
        groups[p].append(r)
        if r["condition"]!="LC":
            # All strata and directional summaries, without mixing arms/dimensions.
            for g in (p+(r["condition"],),p+(r["condition"],r["q"],r["slot"],r["ser"]),
                      p+(r["condition"],"direction",r["direction"])):
                buckets[g].append(r)
    def describe(rr):
        h=[r["hybrid_distance"] for r in rr];n=[r["native_distance"] for r in rr]
        pairs=defaultdict(list)
        for r in rr:pairs[r["unit"]].append(r)
        return {"n":len(rr),"correct":sum(r["correct"] for r in rr),"ties":sum(r["tie"] for r in rr),
                "rescue":sum(r["rescue"] for r in rr),"loss":sum(r["loss"] for r in rr),
                "invariance":sum(r["invariance"] for r in rr),
                "both_end_correct":sum(len(v)==2 and all(r["correct"] for r in v) for v in pairs.values()),
                "hybrid_p10_p50_p90":np.percentile(h,[10,50,90]).tolist(),
                "native_p10_p50_p90":np.percentile(n,[10,50,90]).tolist()}
    report={}
    for g,rr in groups.items():
        by=defaultdict(list)
        for r in rr:by[r["condition"]].append(r)
        req(len(by["I1"])==64 and len(by["AL"])==len(by["AC"])==16 and len(by["INV"])==24
            and len(by["IRR"])==16 and len(by["LC"])==16,"group accounting")
        matched=describe(by["I1"])
        family=defaultdict(dict)
        for r in by["AL"]+by["AC"]:
            req(r["condition"] not in family[r["unit"]],"duplicate family condition")
            family[r["unit"]][r["condition"]]=r
        req(len(family)==16 and all(set(v)=={"AL","AC"} and v["AL"]["donor_scalar"]==v["AC"]["donor_scalar"]
             and v["AL"]["oracle"]!=v["AC"]["oracle"] for v in family.values()),"family accounting")
        outcomes=Counter(str(int(v["AL"]["correct"]))+str(int(v["AC"]["correct"])) for v in family.values())
        strict=[r for r in by["AC"] if r["strict"]]
        inv=describe(by["INV"]);irr=describe(by["IRR"])
        primary=matched["both_end_correct"]>=31 and matched["rescue"]-matched["loss"]>=4
        leakage=outcomes["11"]==16 and len(strict)>=4 and all(r["correct"] for r in strict)
        invariance=inv["invariance"]>=23 and irr["invariance"]==16
        # Report all gates, preserving separate failure and unresolved interpretations.
        verdict="PASS_SCOPED" if primary and leakage and invariance else (
            "UNRESOLVED" if len(strict)<4 or not invariance or (primary and not leakage) else "FAIL_SCOPED")
        report["/".join(g)]={"verdict":verdict,"primary_substitution":"PASS_SCOPED" if primary else "FAIL_SCOPED",
            "leakage_alternative":"SCOPED_FIXED_COPY_REJECTED" if leakage else "UNRESOLVED",
            "representation_sensitivity":"CONTROL_PASS_SCOPED" if invariance else "UNRESOLVED",
            "matched":matched,"family_outcomes_AL_AC":dict(outcomes),
            "strict_n":len(strict),"strict_correct":sum(r["correct"] for r in strict),
            "INV":inv,"IRR":irr,"LC_correct":sum(r["correct"] for r in by["LC"])}
    req(len(report)==12,"group count")
    # Compact per-stratum summaries to stay inside evidence cap; raw rows retain every field.
    arm={a:("PASS_SCOPED" if all(v["verdict"]=="PASS_SCOPED" for k,v in report.items() if k.startswith(a))
            else "MIXED_OR_UNRESOLVED_NO_ARM_PASS") for a in ("A","B")}
    return {"groups":report,"arm":arm,"breakdown":{"/".join(map(str,k)):describe(v) for k,v in buckets.items()}}

def main():
    global D,M
    req(len(sys.argv)==3,"exact source and manifest SHA256 arguments required")
    req(sha(Path(__file__).read_bytes())==sys.argv[1],"evaluator hash")
    raw=checked(MANIFEST,sys.argv[2]);M=json.loads(raw)
    req(M["design"]=="a318759cd6caf1ce0b0dd0aed5d8bdd6aa9b043c"
        and M["counts"]==COUNTS and M["input_bytes"]==11140041
        and M["allocation"]==OUT.as_posix(),"manifest scope")
    for key in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","BLIS_NUM_THREADS"):
        os.environ[key]="1"
    design=Path(DESIGN).read_bytes()
    req(git_blob(design)=="dd49aaf18018259c58ab693d4a6e29e90384f408","exact design blob")
    roster=json.loads(design.decode("utf-8").split("\x60\x60\x60json\n")[1].split("\n\x60\x60\x60")[0])
    req(roster["counts"]==COUNTS and roster["total"]==3936 and len(roster["roster"])==192
        and roster["model_names"]==list(MODELS) and roster["mi_tables"]==list(MI_TABLES)
        and roster["lc_tables"]==list(LC_TABLES) and roster["lc_assignment"]==list(LC_ASSIGN),"locked appendix")
    D=module(D1,M["d1_source_sha256"],"g2_d1_reuse")
    D.M=M;D.START=START;D.OUT=OUT;D.observe_original=D.observe;D.observe=observe
    for p,h in M["source"].items():ast.parse(checked(p,h),filename=p)
    req(sha(Path(sys.executable).read_bytes())==M["runtime"]["python_exe_sha256"]
        and sys.version.split()[0]==M["runtime"]["python_version"],"python pin")
    monitor=D.module("docs/ICC_F5_DL01_D0_ANALYSIS_V03.py","g2_observer")
    probe=D.module("lc01/qualify_supervised.py","g2_probe")
    D.MON=monitor.IdentityProbe(probe);observe()
    import numpy as np
    import numpy._core._multiarray_umath as ext
    req(np.__version__==M["runtime"]["numpy_version"] and sha(Path(ext.__file__).read_bytes())==M["runtime"]["numpy_extension_sha256"],"numpy pin")
    from threadpoolctl import threadpool_limits,threadpool_info
    threadpool_limits(limits=1);pools=threadpool_info()
    req(pools and all(p["num_threads"]==1 for p in pools),"BLAS threads")
    libs=Path(np.__file__).parent.parent/"numpy.libs"
    for v in M["runtime"]["blas_libraries"]:req(sha((libs/v["name"]).read_bytes())==v["sha256"],"BLAS pin")
    req(any(Path(p["filepath"]).name==M["runtime"]["blas_libraries"][0]["name"] for p in pools),"loaded BLAS identity")
    MI=D.module("mi01/model.py","g2_mi");LC=D.module("lc01/model.py","g2_lc")
    from lc01 import evidence as EV
    req(Path(EV.__file__).resolve()==(ROOT/"lc01/evidence.py").resolve(),"evidence module binding")
    assets=read_assets(MI,LC,EV,roster)
    plan=build_plan(roster,assets)
    observe()
    run_plan(np,MI,LC,assets,plan)
    result=summary(np);observe()
    return {"status":"COMPLETE","summary":result,"runtime":{"numpy":np.__version__,"pools":pools}}

if __name__=="__main__":
    OUT.mkdir(parents=True,exist_ok=False)
    try:
        result=main()
    except Invalid as e:result={"status":"INVALID","error":str(e)}
    except Stop as e:result={"status":"UNRESOLVED_TECHNICAL","error":str(e)}
    except Exception as e:
        result={"status":"INVALID" if D is not None and isinstance(e,D.Invalid) else "UNRESOLVED_TECHNICAL","error":repr(e)}
    result.update({"rows":ROWS,"actual_counts":dict(CALLS),"actual_batches":dict(BATCHES),"weights":WEIGHTS,
        "historical_reads":D.READS if D else {},"historical_bytes":D.BYTES if D else 0,
        "resources":D.PEAK if D else {},"process_observation":D.OBS if D else {},
        "elapsed":time.monotonic()-START,"recurrence":0,"optimizer_updates":0,"backward_calls":0,
        "new_parameter_sets":0,"train_test_invocations":0})
    b=json.dumps(result,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    req(len(b)<=8*1024*1024,"terminal evidence cap")
    p=OUT/"result.json"
    with p.open("xb") as f:f.write(b);f.flush()
    req(p.read_bytes()==b,"result readback")
    print("G2_RESULT "+json.dumps({"status":result["status"],"error":result.get("error"),"sha256":sha(b),
        "bytes":len(b),"counts":dict(CALLS),"batches":dict(BATCHES),"elapsed":time.monotonic()-START}),flush=True)
    req(time.monotonic()-START<=90,"wall ceiling")
    sys.exit(0 if result["status"]=="COMPLETE" else 2)
