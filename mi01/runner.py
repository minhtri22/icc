"""MI01 V02 one-shot execution roles. Default/unknown role is refused. TEST requires separate release.
Trusted procedural isolation, not adversarial sandbox. Do not invoke scientific roles without external Owner/task admission.
"""
import argparse, ast, hashlib, json, os, subprocess, sys, time
from pathlib import Path

DESIGN="dd9596c49e0563903e863b70cb6c58e159fe5551"
OWNER="9e850c9f42c2206f7894b9f6fadcf7cb9516f59f"
SEEDS=(113,227,349)
ARMS=("B","A","R")
LIMITS={"updates":5472,"presentations":350208,"targets":1013760,
        "transitions":24127488,"head_rows":2248704}
THREAD_ENV={k:"1" for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","BLIS_NUM_THREADS")}
CAP=128*1024*1024

def require(ok,why):
    if not ok:raise RuntimeError(why)

def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(p):return json.loads(Path(p).read_bytes())
def encoded(obj):return json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")

def bytes_used(root):return sum(p.stat().st_size for p in root.rglob("*") if p.is_file())

def persist(root,name,raw):
    require(bytes_used(root)+len(raw)<=CAP,"evidence cap")
    p=root/name
    with p.open("xb") as f:
        f.write(raw);f.flush();os.fsync(f.fileno())
    require(p.read_bytes()==raw,"readback")
    return sha(raw)

def save(root,name,obj):return persist(root,name,encoded(obj))

def bind(path,digest):
    p=Path(path);raw=p.read_bytes()
    require(sha(raw)==digest,"manifest digest")
    m=json.loads(raw)
    require(m["design"]==DESIGN and m["owner"]==OWNER and m["limits"]==LIMITS,"manifest authority/limits")
    require(m["test_authorized"] is False,"TEST locked in acquisition manifest")
    require(m["seeds"]==list(SEEDS) and m["arms"]==list(ARMS),"arms/seeds")
    require(sha(Path(sys.executable).read_bytes())==m["python_sha256"],"python pin")
    for name,h in m["source"].items():
        q=Path(name);require(q.is_file() and not q.is_symlink() and sha(q.read_bytes())==h,"source pin "+name)
    for name in ("mi01/model.py","mi01/runner.py","mi01/custody.py","mi01/verifier.py","mi01/qualification.py","lc01/model.py","lc01/qualify_supervised.py"):
        require(name in m["source"],"missing source pin "+name)
    return m

def static():
    # AST-only inspection: learner model cannot import roster, oracle, file or runner.
    a=ast.parse(Path("mi01/model.py").read_text(encoding="utf-8"))
    mods=[]
    for n in ast.walk(a):
        if isinstance(n,ast.Import):mods.extend(x.name for x in n.names)
        if isinstance(n,ast.ImportFrom):mods.append(n.module)
    require(set(mods)=={"hashlib","math","numpy"},"model import boundary")
    for name in ("custody","verifier"):
        a=ast.parse(Path(f"mi01/{name}.py").read_text(encoding="utf-8"))
        for n in ast.walk(a):
            if isinstance(n,ast.Import):require(not any(x.name.startswith(("mi01.model","numpy","lc01.model")) for x in n.names),"oracle model import")
            if isinstance(n,ast.ImportFrom):require(not any(x.name=="model" for x in n.names) and not (n.module or "").startswith(("mi01.model","lc01.model")),"oracle model import")
    return {"status":"PASS_SCOPED","model_imports":sorted(mods)}

class PreLimitStop(RuntimeError):pass

class Observe:
    def __init__(self,deadline,root):
        from lc01.qualify_supervised import WorkerResourceProbe
        self.probe=WorkerResourceProbe()
        self.deadline=deadline;self.root=root
        self.peak={"rss":0,"threads":0,"samples":0}
    def __call__(self):
        rss,n,children=self.probe.read()
        self.peak["rss"]=max(self.peak["rss"],rss)
        self.peak["threads"]=max(self.peak["threads"],n)
        self.peak["samples"]+=1
        require(rss<=2*1024**3 and 0<n<=4 and not children,"sampled worker resource")
        require(bytes_used(self.root)<=CAP,"actual evidence breach")
        if time.monotonic()>=self.deadline:
            raise PreLimitStop("prospective time stop")

def runtime():
    require(all(os.environ.get(k)==v for k,v in THREAD_ENV.items()),"thread env")
    require("psutil" not in sys.modules,"psutil forbidden")
    from threadpoolctl import threadpool_limits,threadpool_info
    return threadpool_limits,threadpool_info

def qualify(root,manifest,deadline):
    from mi01 import qualification
    limits,info=runtime()
    observer=Observe(deadline,root)
    with limits(limits=1):
        pools=info();require(pools and all(p["num_threads"]==1 for p in pools),"BLAS")
        result=qualification.run(observer)
    result["resource"]=observer.peak
    result["source"]=manifest["source"]
    result["static"]=static()
    save(root,"qualification.json",result)
    print(json.dumps(result,sort_keys=True),flush=True)
    require(result["status"]=="PASS_SCOPED","fixture hold")

def load_train(root):
    rec=read(root/"custody.json");raw=(root/"train.json").read_bytes()
    require(rec["design"]==DESIGN and not rec["test_release"] and sha(raw)==rec["train"],"TRAIN seal")
    rows=json.loads(raw)
    require(len(rows)==4864 and sum(len(y) for p,y in rows)==14080,"TRAIN accounting")
    return rows,rec

def reserve(counts,delta):
    for k,n in delta.items():
        require(k in LIMITS and type(n)==int and n>=0,"ledger delta")
        if counts[k]+n>LIMITS[k]:raise PreLimitStop("prospective "+k+" stop")

def account(counts,delta):
    for k,n in delta.items():
        counts[k]+=n
        require(counts[k]<=LIMITS[k],"actual "+k+" breach")

def evaluation(arm,w,rows,counts,observe):
    from mi01 import model
    ledger=[]
    for i in range(0,len(rows),64):
        observe();batch=rows[i:i+64]
        bound={"transitions":sum(2*len(p)+len(y)-1+3 for p,y in batch),
               "head_rows":sum(len(y)+4 for p,y in batch)}
        reserve(counts,bound)
        _,tf,ts=model.teacher(arm,w,batch)
        fr,fs=model.free(arm,w,[p for p,y in batch])
        account(counts,{k:ts[k]+fs[k] for k in ("transitions","head_rows")})
        ledger.extend([[a,b] for a,b in zip(tf,fr)])
    return ledger

def train(root,m,deadline):
    from mi01 import model
    require(not any(k in sys.modules for k in ("mi01.custody","mi01.verifier")),"native role imports")
    rows,rec=load_train(root)
    limits,info=runtime();observe=Observe(deadline,root)
    counts={k:0 for k in LIMITS};seals=[];journal=root/"acquisition.jl"
    require(not journal.exists(),"one-shot journal exists")
    def log(obj):
        line=encoded(obj)+b"\n"
        require(bytes_used(root)+len(line)<=CAP,"journal cap")
        with journal.open("ab") as f:
            f.write(line);f.flush();os.fsync(f.fileno())
    log({"event":"begin","custody":sha((root/"custody.json").read_bytes())})
    try:
        with limits(limits=1):
            pools=info();require(pools and all(p["num_threads"]==1 for p in pools),"BLAS")
            for seed in SEEDS:
                for arm in ARMS:
                    observe();w=model.init(arm,seed);mom=model.zeros(w);var=model.zeros(w)
                    step=0
                    def snapshot():
                        ident=f"{arm}-{seed}-{step}"
                        raw=model.checkpoint(arm,w)
                        seal=persist(root,ident+".bin",raw)
                        ledger=evaluation(arm,w,rows,counts,observe)
                        p=save(root,ident+".pred.json",ledger)
                        member={"arm":arm,"seed":seed,"step":step,"weights":seal,"predictions":p}
                        seals.append(member);log({"event":"snapshot",**member,"counts":counts.copy()})
                    snapshot()
                    for epoch in range(1,9):
                        order=model.epoch_order(len(rows),seed,epoch)
                        for i in range(0,len(order),64):
                            observe()
                            batch=[rows[j] for j in order[i:i+64]]
                            n=sum(len(y) for p,y in batch)
                            delta={"updates":1,"presentations":len(batch),"targets":n,
                                   "transitions":sum(len(p)+len(y)-1 for p,y in batch),"head_rows":n}
                            reserve(counts,delta)
                            loss,g,st=model.teacher(arm,w,batch,True)
                            require(st["targets"]==n and st["transitions"]==delta["transitions"] and st["head_rows"]==n,"train accounting")
                            step+=1;norm=model.adam(arm,w,mom,var,g,step);account(counts,delta)
                            log({"event":"update","arm":arm,"seed":seed,"step":step,"epoch":epoch,
                                 "loss":loss,"gradient_norm":norm,"counts":counts.copy()})
                            if step in (304,608):snapshot()
                        print("MI01_PROGRESS",arm,seed,epoch,step,counts["updates"],flush=True)
                    require(step==608,"run updates")
            observe()
        require(counts["updates"]==5472 and counts["presentations"]==350208 and counts["targets"]==1013760,"final counts")
        require(len(seals)==27 and sum(x["step"]==608 for x in seals)==9,"seal count")
        result={"status":"ACQUISITION_COMPLETE","seals":seals,"counts":counts,"resources":observe.peak,
                "custody_sha256":sha((root/"custody.json").read_bytes()),"test_released":False}
        save(root,"acquisition.json",result);print(json.dumps(result),flush=True)
    except BaseException as e:
        save(root,"partial.json",{"status":"UNRESOLVED" if isinstance(e,PreLimitStop) else "INVALID",
             "error":str(e),"counts":counts,"seals":seals,"resources":observe.peak})
        raise

def audit_train(root):
    from mi01 import verifier
    a=read(root/"acquisition.json");c=read(root/"custody.json");raw=(root/"private_roster.json").read_bytes()
    require(sha(raw)==c["roster"] and a["custody_sha256"]==sha((root/"custody.json").read_bytes()),"custody binding")
    rows=json.loads(raw);audit=verifier.audit(rows)
    results={}
    for s in a["seals"]:
        ident=f"{s['arm']}-{s['seed']}-{s['step']}"
        w=(root/(ident+".bin")).read_bytes();p=(root/(ident+".pred.json")).read_bytes()
        require(sha(w)==s["weights"] and sha(p)==s["predictions"],"snapshot seal")
        results[ident]=verifier.score(rows,json.loads(p),"TRAIN")
    save(root,"train_audit.json",{"audit":audit,"results":results,"test_released":False})

def launch_child(role,manifest,digest,root,deadline):
    env={**os.environ,**THREAD_ENV,"PYTHONDONTWRITEBYTECODE":"1"}
    remain=deadline-time.monotonic()
    if remain<=0:raise PreLimitStop("no remaining time")
    # Child owns sampled worker checks; timeout is bounded by pre-reserve deadline.
    subprocess.run([sys.executable,"-B","-u","-m","mi01.runner",role,manifest,digest,str(root),
                    "--deadline",repr(deadline)],env=env,check=True,timeout=remain)

def main():
    p=argparse.ArgumentParser();p.add_argument("role",choices=["qualify","qualify_worker","acquire","custody_worker","train_worker","audit_worker"])
    p.add_argument("manifest");p.add_argument("digest");p.add_argument("root");p.add_argument("--deadline",type=float)
    args=p.parse_args();m=bind(args.manifest,args.digest);root=Path(args.root)
    require(not root.is_absolute() and ".." not in root.parts,"workspace relative allocation")
    if args.role in ("qualify","acquire"):
        root.mkdir(parents=True,exist_ok=False)
        deadline=time.monotonic()+(120 if args.role=="qualify" else 1740)
        if args.role=="qualify":
            require(m["authority"]=="QUALIFICATION_ONLY","qualification authority")
            launch_child("qualify_worker",args.manifest,args.digest,root,deadline)
            return
        require(m["authority"]=="ACQUISITION_ONCE","acquisition authority")
        q=Path(m["qualification_path"]);raw=q.read_bytes();require(sha(raw)==m["qualification_sha256"],"qualification seal")
        result=json.loads(raw);require(result["status"]=="PASS_SCOPED" and result["source"]==m["source"],"qualified exact source")
        launch_child("custody_worker",args.manifest,args.digest,root,deadline)
        launch_child("train_worker",args.manifest,args.digest,root,deadline)
        launch_child("audit_worker",args.manifest,args.digest,root,deadline)
    else:
        require(args.deadline is not None and time.monotonic()<args.deadline,"worker deadline")
        if args.role=="qualify_worker":
            require(m["authority"]=="QUALIFICATION_ONLY","qualification only")
            qualify(root,m,args.deadline)
        else:
            require(m["authority"]=="ACQUISITION_ONCE","acquisition only")
            if args.role=="custody_worker":
                from mi01 import custody
                custody.commit(root)
            elif args.role=="train_worker":train(root,m,args.deadline)
            else:audit_train(root)

if __name__=="__main__":main()
