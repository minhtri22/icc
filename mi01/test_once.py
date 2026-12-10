"""MI01 V02 TEST-only orchestration. Frozen model and independent verifier unchanged."""
import argparse, ast, hashlib, json, math, os, subprocess, sys, time
from pathlib import Path
from mi01.runner import require, encoded, sha, bytes_used, LIMITS, CAP, THREAD_ENV, SEEDS, ARMS, PreLimitStop

OLD=Path("diagnostics/ICC_F5_MI01_ACQUISITION_V01")
NEW=Path("diagnostics/ICC_F5_MI01_TEST_V01")
DESIGN="dd9596c49e0563903e863b70cb6c58e159fe5551"
RELEASE="1b666a3fbc0cddf183cec8ddc479d7bff2003fea"
BASE={"updates":5472,"presentations":350208,"targets":1013760,"transitions":16127501,"head_rows":1773581}
N=5376
ROLES=("release","free","teacher","verify")

def raw(path,digest):
    p=Path(path)
    require(p.is_file() and not p.is_symlink(),"missing/unsafe file "+str(p))
    b=p.read_bytes();require(sha(b)==digest,"SHA mismatch "+str(p));return b

def read_bound(path,digest):return json.loads(raw(path,digest))
def size():return bytes_used(OLD)+bytes_used(NEW)
def write(name,obj):
    b=encoded(obj);p=NEW/name
    if size()+len(b)>CAP:raise PreLimitStop("evidence reserve")
    with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
    require(p.read_bytes()==b,"readback");return sha(b)

def bind(path,digest):
    m=read_bound(path,digest)
    require(m["design"]==DESIGN and m["release"]==RELEASE and m["authority"]=="TEST_ONCE" and
            m["train_authorized"] is False and m["test_authorized"] is True and m["no_retry"] is True,"authority")
    require(m["base"]==BASE and m["limits"]==LIMITS and m["arms"]==list(ARMS) and m["seeds"]==list(SEEDS),"budget/roster")
    raw(sys.executable,m["python_sha256"])
    require(set(m["source"])=={"mi01/model.py","mi01/runner.py","mi01/custody.py","mi01/verifier.py","mi01/qualification.py","lc01/model.py","lc01/qualify_supervised.py","mi01/test_once.py"},"source set")
    for p,h in m["source"].items():raw(p,h)
    a=read_bound(OLD/"acquisition.json",m["acquisition_sha256"])
    tr=read_bound(OLD/"train_audit.json",m["train_audit_sha256"])
    c=read_bound(OLD/"custody.json",m["custody_sha256"])
    require(a["status"]=="ACQUISITION_COMPLETE" and a["counts"]==BASE and a["test_released"] is False and
            tr["test_released"] is False and c["test_release"] is False and
            a["custody_sha256"]==m["custody_sha256"] and c["roster"]==m["roster_sha256"],"acquisition/custody binding")
    seals=[x for x in a["seals"] if x["step"]==608]
    require(len(a["seals"])==27 and seals==m["final_seals"] and
            [(x["arm"],x["seed"]) for x in seals]==[(a,s) for s in SEEDS for a in ARMS],"final seals identity")
    require(len(tr["results"])==27,"TRAIN panel set")
    for s in seals:
        k=f"{s['arm']}-{s['seed']}-608"
        raw(OLD/(k+".bin"),s["weights"])
    return m

class Monitor:
    def __init__(self,deadline):
        from lc01.qualify_supervised import WorkerResourceProbe
        self.p=WorkerResourceProbe();self.deadline=deadline
        self.peak={"rss":0,"threads":0,"samples":0}
    def __call__(self):
        rss,n,children=self.p.read()
        self.peak["rss"]=max(self.peak["rss"],rss)
        self.peak["threads"]=max(self.peak["threads"],n);self.peak["samples"]+=1
        require(rss<=2*1024**3 and 0<n<=4 and not children,"resource/monitor violation")
        require(size()<=CAP,"evidence breach")
        if time.monotonic()>=self.deadline:raise PreLimitStop("prospective time stop")

def release(m,obs):
    from mi01 import verifier
    obs()
    roster=read_bound(OLD/"private_roster.json",m["roster_sha256"])
    audit=verifier.audit(roster)
    selected=[z for z in roster if z["partition"]=="TEST"]
    require(len(selected)==N,"TEST rows")
    p=[z["prompt"] for z in selected];tf=[[z["prompt"],z["answer"]] for z in selected]
    require(sum(len(y) for _,y in tf)==15104,"TEST targets")
    receipt={"prompt_sha256":write("prompts.json",p),"teacher_sha256":write("teacher.json",tf),
             "roster_sha256":m["roster_sha256"],"audit":audit,"models":len(m["final_seals"])}
    obs();receipt["resources"]=obs.peak
    write("release.json",receipt)

def add(counts,delta,bound=False):
    for k,v in delta.items():
        require(k in ("transitions","head_rows") and type(v)==int and v>=0,"accounting key")
        if BASE[k]+counts[k]+v>LIMITS[k]:
            if bound:raise PreLimitStop("prospective "+k+" cap")
            raise RuntimeError("actual "+k+" breach")
    if not bound:
        for k,v in delta.items():counts[k]+=v

def append(p,obj):
    b=encoded(obj)+b"\n"
    if size()+len(b)>CAP:raise PreLimitStop("evidence reserve")
    with p.open("ab") as f:f.write(b);f.flush();os.fsync(f.fileno())

def panel(p,digest):
    result=[];counts={"transitions":0,"head_rows":0}
    for line in raw(p,digest).splitlines():
        x=json.loads(line);require(x["start"]==len(result),"panel ordering")
        result.extend(x["rows"])
        for k in counts:counts[k]+=x["counts"][k]
    require(len(result)==N,"panel length")
    return result,counts

def infer(m,role,obs):
    from mi01 import model
    from threadpoolctl import threadpool_limits,threadpool_info
    require(not any(k in sys.modules for k in ("mi01.custody","mi01.verifier")),"native role imports")
    require(all(os.environ.get(k)==v for k,v in THREAD_ENV.items()),"thread environment")
    require("psutil" not in sys.modules,"psutil forbidden")
    rel=json.loads((NEW/"release.json").read_bytes())
    if role=="free":
        payload=read_bound(NEW/"prompts.json",rel["prompt_sha256"])
        counts={"transitions":0,"head_rows":0}
    else:
        payload=read_bound(NEW/"teacher.json",rel["teacher_sha256"])
        f=json.loads((NEW/"free.json").read_bytes());require(f["status"]=="COMPLETE","free first")
        counts=f["counts"].copy()
    require(len(payload)==N,"payload rows")
    initial=counts.copy();members=[]
    with threadpool_limits(limits=1):
        pools=threadpool_info();require(pools and all(x["num_threads"]==1 for x in pools),"BLAS1")
        for s in m["final_seals"]:
            obs();arm=s["arm"];seed=s["seed"];ident=f"{arm}-{seed}-608"
            b=raw(OLD/(ident+".bin"),s["weights"]);w=model.restore(arm,b)
            for a in w.values():a.flags.writeable=False
            p=NEW/(ident+"."+role+".jl");require(not p.exists(),"duplicate panel")
            for i in range(0,N,64):
                obs();batch=payload[i:i+64]
                if role=="free":
                    bound={"transitions":sum(len(x)+3 for x in batch),"head_rows":4*len(batch)}
                    add(counts,bound,True)
                    logits,tokens,st=model.free(arm,w,batch)
                    rows=[[z,t] for z,t in zip(logits,tokens)]
                    actual={"transitions":sum(len(x)+len(t)-1 for x,t in zip(batch,tokens)),
                            "head_rows":sum(map(len,tokens))}
                else:
                    bound={"transitions":sum(len(x)+len(y)-1 for x,y in batch),"head_rows":sum(len(y) for x,y in batch)}
                    add(counts,bound,True)
                    _,rows,st=model.teacher(arm,w,batch,gradient=False)
                    actual=bound
                require(len(rows)==len(batch) and all(st[k]==actual[k] for k in actual),"native accounting")
                add(counts,actual)
                append(p,{"start":i,"rows":rows,"counts":actual})
            require(model.checkpoint(arm,w)==b,"weights mutated")
            h=sha(p.read_bytes());_,pc=panel(p,h)
            members.append({"arm":arm,"seed":seed,"weights":s["weights"],"panel":h,"counts":pc})
            print("MI01_TEST_PROGRESS",role,ident,counts,flush=True)
        obs()
    write("teacher.json.receipt" if role=="teacher" else "free.json",{"status":"COMPLETE","counts":counts,"initial_counts":initial,"members":members,
                       "resources":obs.peak,"updates":0,"BLAS_threads":1})

def verify(m,obs):
    from mi01 import verifier
    require("mi01.model" not in sys.modules,"verifier model import")
    roster=read_bound(OLD/"private_roster.json",m["roster_sha256"])
    audit=verifier.audit(roster);obs()
    rel=json.loads((NEW/"release.json").read_bytes())
    selected=[z for z in roster if z["partition"]=="TEST"]
    prompts=read_bound(NEW/"prompts.json",rel["prompt_sha256"])
    tf=read_bound(NEW/"teacher.json",rel["teacher_sha256"])
    require(prompts==[z["prompt"] for z in selected] and tf==[[z["prompt"],z["answer"]] for z in selected],"release content")
    tr=read_bound(OLD/"train_audit.json",m["train_audit_sha256"])
    f=json.loads((NEW/"free.json").read_bytes());t=json.loads((NEW/"teacher.json.receipt").read_bytes())
    require(f["status"]==t["status"]=="COMPLETE" and f["updates"]==t["updates"]==0,"role receipt")
    counts={"transitions":0,"head_rows":0};results={};verdicts={}
    for s,fm,tm in zip(m["final_seals"],f["members"],t["members"]):
        obs();arm=s["arm"];seed=s["seed"];ident=f"{arm}-{seed}-608"
        require(all(x["arm"]==arm and x["seed"]==seed and x["weights"]==s["weights"] for x in (fm,tm)),"panel identity")
        free,fc=panel(NEW/(ident+".free.jl"),fm["panel"])
        teacher,tc=panel(NEW/(ident+".teacher.jl"),tm["panel"])
        calc_f={"transitions":sum(len(p)+len(e)-1 for p,(z,e) in zip(prompts,free)),"head_rows":sum(len(e) for z,e in free)}
        calc_t={"transitions":sum(len(p)+len(y)-1 for p,y in tf),"head_rows":sum(len(y) for p,y in tf)}
        require(fc==fm["counts"]==calc_f and tc==tm["counts"]==calc_t,"independent panel accounting")
        add(counts,{k:fc[k]+tc[k] for k in counts})
        score=verifier.score(roster,[[z,a,b] for z,(a,b) in zip(teacher,free)],"TEST")
        require(score["teacher_targets"]==15104,"teacher target denominator")
        results[ident]=score
        i,mid,fin=[tr["results"][f"{arm}-{seed}-{step}"] for step in (0,304,608)]
        verdicts[ident]=verifier.seed_verdict(i,mid,fin,score)
    require(len(results)==9 and len(f["members"])==len(t["members"])==9 and counts==t["counts"],"total accounting")
    for k in counts:require(f["counts"][k]==sum(x["counts"][k] for x in f["members"]),"free receipt accounting")
    require(t["initial_counts"]==f["counts"] and f["initial_counts"]=={"transitions":0,"head_rows":0},"phase accounting")
    arm_verdicts={a:verifier.arm_verdict([verdicts[f"{a}-{s}-608"]["joint"] for s in SEEDS]) for a in ARMS}
    obs()
    result={"status":"TEST_COMPLETE","results":results,"seed_verdicts":verdicts,"arm_verdicts":arm_verdicts,
            "test_counts":counts,"aggregate_counts":{k:BASE[k]+counts.get(k,0) for k in BASE},
            "updates":0,"audit":audit,"resources":obs.peak,"final_seals":m["final_seals"],
            "free_receipt_sha256":sha((NEW/"free.json").read_bytes()),
            "teacher_receipt_sha256":sha((NEW/"teacher.json.receipt").read_bytes())}
    write("test_result.json",result);print("MI01_TEST_COMPLETE",json.dumps(arm_verdicts),counts,flush=True)

def main():
    start=time.monotonic()
    p=argparse.ArgumentParser();p.add_argument("role",choices=("once",)+ROLES)
    p.add_argument("manifest");p.add_argument("digest");p.add_argument("--deadline",type=float);a=p.parse_args()
    m=bind(a.manifest,a.digest)
    if a.role=="once":
        require(not NEW.exists(),"one-shot TEST allocation already exists")
        # Source-only static check. No model invocation.
        from mi01.runner import static
        static()
        for path in m["source"]:
            if path.endswith(".py"):ast.parse(Path(path).read_text(encoding="utf-8"))
        NEW.mkdir(parents=True,exist_ok=False)
        deadline=start+540
        try:
            for role in ROLES:
                remain=deadline-time.monotonic()
                if remain<=0:raise PreLimitStop("pre-reserve stop")
                env={**os.environ,**THREAD_ENV,"PYTHONDONTWRITEBYTECODE":"1"}
                subprocess.run([sys.executable,"-B","-u","-m","mi01.test_once",role,a.manifest,a.digest,
                                "--deadline",repr(deadline)],env=env,check=True,timeout=remain)
            require(time.monotonic()-start<=600 and size()<=CAP,"actual aggregate limit")
            write("terminal.json",{"status":"COMPLETE","elapsed":time.monotonic()-start,"aggregate_evidence_bytes_before_terminal":size(),
                                  "result_sha256":sha((NEW/"test_result.json").read_bytes()),"test_once_consumed":True})
        except BaseException as e:
            write("terminal.json",{"status":"UNRESOLVED" if isinstance(e,(PreLimitStop,subprocess.TimeoutExpired)) else "HOLD_CHILD_OR_PROTOCOL",
                                  "error":str(e),"elapsed":time.monotonic()-start,"test_once_consumed":True})
            raise
    else:
        require(a.deadline is not None and NEW.is_dir(),"worker scope")
        obs=Monitor(a.deadline)
        try:
            if a.role=="release":release(m,obs)
            elif a.role=="verify":verify(m,obs)
            else:infer(m,a.role,obs)
        except BaseException as e:
            write(a.role+".partial.json",{"status":"UNRESOLVED" if isinstance(e,PreLimitStop) else "INVALID_OR_TECHNICAL",
                                          "error":str(e),"resources":obs.peak})
            raise

if __name__=="__main__":main()
