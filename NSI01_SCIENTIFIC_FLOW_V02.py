"""NSI01 scientific V02: minimal journal binding correction and sealed V01 roster reuse.
Scientific execution requires separate hash-bound Owner grant and exclusive lock.
Trusted procedural assurance, not adversarial OS isolation. No synthetic rerun.
"""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","BLIS_NUM_THREADS","PYTHONDONTWRITEBYTECODE"):
    os.environ[k]="1"
import sys,json,time,math,platform,traceback,itertools,struct
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits,threadpool_info
from numpy._core import _multiarray_umath
from cc03.evidence import canonical,sha,seal_bytes,publish,readback
from cc03.control import Work,Budget
from lc01 import model as lc,control
import NSI01_MODEL_V01 as n
import NSI01_EVIDENCE_V01 as e
import NSI01_I04_LEARNER_V01 as learner
from NSI01_QUALIFY_V02 import DetailedWorkerResourceProbe

SYN={"mode":"SYNTHETIC","seeds":[907,908,909],"updates":1,"train":384,"test":8,"ref":4,"wall":120,"reserve":15,"artifact":16<<20,"terminal_bytes":1<<20}
SCI={"mode":"SCIENTIFIC","seeds":[113,227,349],"updates":608,"train":384,"test":768,"ref":576,"wall":1800,"reserve":60,"artifact":64<<20,"terminal_bytes":1<<20}
ARMS=("I","R","J")
PARTS=("TRAIN","TEST")
def need(ok,reason):
    if not ok:raise ValueError(reason)
def digest(p):return sha(Path(p).read_bytes())
def h(obj):return sha(canonical(obj))
def disk(root):return sum(p.stat().st_size for p in root.rglob("*") if p.is_file())
def caps(p):
    runs=len(p["seeds"])*3; rows=p["train"]+p["test"]
    return {"updates":runs*p["updates"],"train_rows":runs*p["updates"]*p["train"],
            "native_rows":runs*2*rows,"hard_rows":runs*rows,"reference_rows":len(p["seeds"])*p["ref"],
            "score_passes":runs*3+len(p["seeds"])}
_admission=None
def require_science():
    if _admission is None:
        raise PermissionError("NSI01 separate Owner scientific grant required")
    m,root,manifest_sha,grant_sha,operator_sha=_admission
    lock=json.loads((root/"one-shot.lock").read_bytes())
    need(lock["admission"]=="OWNER_ADMITTED_NSI01_SCIENTIFIC_ONE_SHOT" and
         lock["manifest_sha256"]==manifest_sha and lock["grant_sha256"]==grant_sha and
         lock["operator_sha256"]==operator_sha and lock["retry"]==0,"scientific lock binding")
    need(digest("NSI01_SCIENTIFIC_GRANT_V02.json")==grant_sha,"Owner grant digest")
    return m
def authorize(m,root,manifest_sha,grant_sha):
    global _admission
    need(_admission is None and m["profile"]==SCI and m["scientific_execution_authorized"] is False,"proposal/one-shot boundary")
    grant_path=Path("NSI01_SCIENTIFIC_GRANT_V02.json")
    need(grant_path.is_file() and digest(grant_path)==grant_sha,"Owner grant missing/mismatch")
    grant=json.loads(grant_path.read_bytes())
    operator_sha=digest("NSI01_SCIENTIFIC_OPERATOR_V02.ps1")
    need(grant=={"schema":"icc-nsi01-scientific-grant/1","operation":"ICC_F5_NSI01_EXACT_SCIENTIFIC_EXECUTION",
                 "decision":"OWNER_APPROVED","manifest_sha256":manifest_sha,"operator_sha256":operator_sha,
                 "design_commit":m["design_commit"],"scope":"EXACT_NSI01_V01_SUCCESSOR_V02","roster":True,"train":True,
                 "test_after_acquisition_closure":True,"invocations":1,"retry":0},"grant contract")
    need(root.name=="ICC_F5_NSI01_SCIENTIFIC_V02" and root.parent.resolve()==Path("diagnostics").resolve(),"output root")
    need((root/"one-shot.lock").is_file() and not (root/"journal.jsonl").exists(),"exclusive reservation required")
    _admission=(m,root,manifest_sha,grant_sha,operator_sha)
    require_science()
    return grant
def write_new(path,data):
    with path.open("xb") as f:
        need(f.write(data)==len(data),"short write");f.flush();os.fsync(f.fileno())
    need(path.read_bytes()==data,"write readback")
def runtime(m):
    r=m["runtime"];need(digest(sys.executable)==r["python_exe_sha256"],"python identity")
    need(platform.python_version()==r["python_version"] and np.__version__==r["numpy_version"],"runtime versions")
    need(digest(_multiarray_umath.__file__)==r["numpy_extension_sha256"],"numpy extension")
    for f in r["blas_libraries"]:
        need(digest(Path(np.__file__).parent.parent/"numpy.libs"/f["name"])==f["sha256"],"BLAS library")
    pools=threadpool_info()
    need(bool(pools) and all(x.get("num_threads")==1 for x in pools),"BLAS threads")
    need("psutil" not in sys.modules,"psutil worker import")
    import threadpoolctl
    need(threadpoolctl.__version__==r["threadpoolctl_version"] and digest(threadpoolctl.__file__)==r["threadpoolctl_sha256"],"threadpoolctl identity")
    return {"python_sha256":digest(sys.executable),"python_version":platform.python_version(),
            "numpy_version":np.__version__,"numpy_extension_sha256":digest(_multiarray_umath.__file__),
            "blas_libraries":r["blas_libraries"],"threadpoolctl_version":threadpoolctl.__version__,
            "threadpoolctl_sha256":digest(threadpoolctl.__file__),
            "blas_pools":[{"internal_api":x.get("internal_api"),"num_threads":x.get("num_threads")} for x in pools]}

class Store:
    def __init__(self,root,profile,base):
        self.root=root;self.p=profile;self.base=base;self.seq=0;self.start=time.monotonic_ns()
    def room(self,n,terminal=False):
        need(disk(self.root)+n+(0 if terminal else self.p["terminal_bytes"])<=self.p["artifact"],"artifact budget")
    def put(self,name,role,binding,members,terminal=False):
        need(name.isascii() and name.replace("-","").isalnum(),"artifact name")
        b={**self.base,**binding};need("binding.json" not in members,"reserved member")
        payload={**members,"binding.json":canonical({"binding":b,"member_digests":{k:sha(v) for k,v in members.items()}})}
        self.seq+=1
        seal=seal_bytes(payload,role,"procedural-"+role,self.seq,time.monotonic_ns()-self.start,h(b))
        sz=sum(map(len,payload.values()))+len(seal)
        self.room(sz+len(seal),terminal)
        d=publish(self.root/name,payload,seal,sz)
        rec={"name":name,"role":role,"binding":b,"seal":d}
        need(self.get(rec,role,binding)==members,"publish verification")
        return rec
    def get(self,rec,role,binding):
        b={**self.base,**binding}
        need(rec["role"]==role and rec["binding"]==b,"binding or role mismatch")
        need(rec["name"].isascii() and rec["name"].replace("-","").isalnum(),"artifact name")
        path=self.root/rec["name"]
        seal=(path/"seal.json").read_bytes();need(sha(seal)==rec["seal"],"seal digest")
        index=json.loads(seal);need(index["role"]==role and index["principal"]=="procedural-"+role and index["binding"]==h(b),"seal provenance")
        members=readback(path,seal,self.p["artifact"])
        meta=json.loads(members.pop("binding.json"))
        need(meta=={"binding":b,"member_digests":{k:sha(v) for k,v in members.items()}},"member binding")
        return members

class Journal:
    def __init__(self,store):
        self.store=store;self.path=store.root/"journal.jsonl";self.tail="0"*64;self.seq=0
        write_new(self.path,b"")
    def add(self,event,**data):
        self.seq+=1
        line=canonical({"seq":self.seq,"previous":self.tail,"event":event,**data})
        self.store.room(len(line))
        with self.path.open("ab") as f:
            need(f.write(line)==len(line),"journal write");f.flush();os.fsync(f.fileno())
        self.tail=sha(line)
    def audit(self,raw=None):
        raw=self.path.read_bytes() if raw is None else raw
        tail="0"*64;out=[]
        for i,line in enumerate(raw.splitlines(keepends=True),1):
            row=json.loads(line)
            need(canonical(row)==line and row["seq"]==i and row["previous"]==tail,"journal chain")
            tail=sha(line);out.append(row)
        need(len(out)==self.seq and tail==self.tail,"journal closure")
        return out

class Guard:
    def __init__(self,store,journal):
        self.s=store;self.j=journal;self.p=store.p;self.c=caps(self.p)
        self.count={k:0 for k in self.c}
        self.probe=DetailedWorkerResourceProbe();self.samples=0;self.peak_rss=0;self.peak_threads=0
        cap=self.c
        self.b=Budget(Work(cap["updates"],cap["train_rows"],cap["native_rows"]+cap["hard_rows"]+cap["reference_rows"],
                           cap["updates"],cap["updates"],cap["score_passes"],self.p["artifact"],self.p["wall"]*10**9),
                      Work(artifact_bytes=self.p["terminal_bytes"],active_ns=self.p["reserve"]*10**9),2<<30,4)
    def sample(self,stage,terminal=False):
        r,t,ch=self.probe.read_detail();elapsed=time.monotonic_ns()-self.s.start
        self.samples+=1;self.peak_rss=max(self.peak_rss,r);self.peak_threads=max(self.peak_threads,t or 0)
        fail=[]
        if not 0<=r<=2<<30:fail.append("RSS")
        if t is None or not 0<t<=4:fail.append("THREADS")
        if ch:fail.append("CHILDREN")
        if elapsed>=(self.p["wall"]-(0 if terminal else self.p["reserve"]))*10**9:fail.append("WALL")
        size=disk(self.s.root)
        if size>self.p["artifact"]-(0 if terminal else self.p["terminal_bytes"]):fail.append("ARTIFACT")
        print("NSI01_I04_RESOURCE "+json.dumps({"sample":self.samples,"stage":stage,"rss_bytes":r,"threads":t,
              "children":ch,"elapsed_ns":elapsed,"disk_bytes":size,"failed":fail},sort_keys=True),flush=True)
        need(not fail,"resource "+",".join(fail))
        return r,t,size
    def run(self,kind,rows,fn,identity):
        need(kind in ("train_rows","native_rows","hard_rows","reference_rows"),"work kind")
        train=kind=="train_rows"
        increment={kind:rows,("updates" if train else "score_passes"):1}
        need(all(self.count[k]+v<=self.c[k] for k,v in increment.items()),"phase budget")
        self.sample("before-"+kind)
        # Conservative per-unit reservation plus actual sampled total wall deadline.
        unit_ns=2_000_000_000 if self.p["mode"]=="SYNTHETIC" or not train else 200_000_000
        bound=Work(updates=int(train),train_rows=rows if train else 0,score_rows=0 if train else rows,
                   forward_batches=int(train),backward_batches=int(train),score_passes=int(not train),active_ns=unit_ns)
        need(self.b.reserve(kind,bound,2<<30,4),"budget reservation")
        self.j.add("WORK_RESERVED",kind=kind,rows=rows,identity=identity)
        started=time.monotonic_ns()
        result=fn()
        elapsed=time.monotonic_ns()-started
        r,t,size=self.sample("after-"+kind)
        need(self.b.observe(Work(updates=int(train),train_rows=rows if train else 0,score_rows=0 if train else rows,
            forward_batches=int(train),backward_batches=int(train),score_passes=int(not train),active_ns=elapsed),True,r,t,size,0),"budget observation")
        for k,v in increment.items():self.count[k]+=v
        self.j.add("WORK_COMPLETED",kind=kind,rows=rows,identity=identity)
        return result

def synthetic_rows(profile):
    # Invalid historical grammar by construction: 17 NOP tokens and three base-20 digits.
    # Distinct IDs, no historical scientific keys, target table, or scientific seed.
    out={}
    for part,start,count in (("TRAIN",0,profile["train"]),("TEST",profile["train"],profile["test"])):
        keys=list(range(start,start+count))
        tokens=b"".join(bytes([19]*17+[i//400,(i//20)%20,i%20]) for i in keys)
        labels=bytes(i%2 for i in keys)
        out[part]=(keys,tokens,labels)
    return out
def scientific_rows():
    m=require_science()
    parent=m["parent_attempt"];root=Path(parent["root"])
    need(root.name=="ICC_F5_NSI01_SCIENTIFIC_V01" and root.parent.resolve()==Path("diagnostics").resolve(),"parent root")
    need(not root.is_symlink() and {x.name for x in root.iterdir()}==set(parent["inventory"]),"parent inventory")
    for f,pin in parent["files"].items():
        need(digest(root/f)==pin,"parent custody "+f)
    terminal=json.loads((root/"operator-terminal.json").read_bytes())
    need(terminal["one_shot_consumed"] is True and terminal["retry_authorized"] is False and
         terminal["status"]=="HOLD_TECHNICAL" and terminal["exit_code"]==1 and
         terminal["scientific_verdicts"] is None and (root/"journal.jsonl").stat().st_size==0,"parent stopped before acquisition")
    mem={}
    for name in ("custody-train","custody-test","train-release"):
        d=root/name;need(not d.is_symlink(),"parent custody directory")
        seal=(d/"seal.json").read_bytes()
        need(sha(seal)==parent["files"][name+"/seal.json"],"parent seal")
        info=json.loads(seal)
        need(info["role"]=="custodian" and info["principal"]=="procedural-custodian" and
             {x.name for x in d.iterdir()}=={"seal.json"}|{x["name"] for x in info["members"]},"parent seal inventory")
        payload=readback(d,seal,1<<20)
        meta=json.loads(payload.pop("binding.json"))
        need(info["binding"]==h(meta["binding"]) and meta["member_digests"]=={k:sha(v) for k,v in payload.items()},"parent member binding")
        mem[name]=(payload,meta["binding"])
    out={}
    for part in PARTS:
        payload,binding=mem["custody-"+part.lower()]
        need(set(payload)=={"keys.json","tokens.bin","labels.bin"} and binding["partition"]==part and
             binding["manifest"]==parent["manifest_sha256"] and binding["grant"]==parent["grant_sha256"],"parent roster binding")
        keys=[tuple(k) for k in json.loads(payload["keys.json"])]
        need(canonical(keys)==payload["keys.json"],"parent canonical keys")
        out[part]=(keys,payload["tokens.bin"],payload["labels.bin"])
    train=out["TRAIN"];payload,binding=mem["train-release"]
    need(set(payload)=={"tokens.bin","labels.bin","release.json"} and
         payload["tokens.bin"]==train[1] and payload["labels.bin"]==train[2] and
         json.loads(payload["release.json"])=={"count":SCI["train"],"tokens_sha256":sha(train[1]),"labels_sha256":sha(train[2])} and
         binding["partition"]=="TRAIN" and binding["custody"]==parent["files"]["custody-train/seal.json"] and
         binding["manifest"]==parent["manifest_sha256"] and binding["grant"]==parent["grant_sha256"],"parent TRAIN release binding")
    return out

def ref_inputs(p,seed):
    if p["mode"]=="SCIENTIFIC":
        require_science()
        keys=[(q,i,j,x,0) for q in (0,2,3) for i in range(4) for j in range(4) if i!=j for x in range(16)]
        return np.stack([e.typed(k) for k in keys]),bytes(e.oracle(k) for k in keys),keys
    x=np.zeros((4,16),dtype=np.float64)
    for i in range(4):
        x[i,:4]=[(i>>k)&1 for k in range(4)]
        x[i,4+i]=x[i,8+i]=x[i,12+(i+1)%4]=1.
    return x,bytes([0,1,0,1]),list(range(4))

def source_core(p,seed,arm):
    if p["mode"]=="SCIENTIFIC":
        m=require_science()
        pins={
            (113,0):"9f90ce3afe265911becd8ded1e6fe0e37289a2b9086ad1243bfea30d98dde756",
            (113,1000):"ae7a8d9f5323d9e9a33294945fd21ebd41a24072b95bce8131b2d98672376331",
            (227,0):"fb9d3029b67b08c3fb28b70d4d7a5df05446094cf4f310e3267e76cd78ea5ed8",
            (227,1000):"605f868d01e65572452af58bc109d91582a1918b3cf33f434c7e29750d8fca93",
            (349,0):"11d1923d6ec1cae0f5003c77f4c9bf3336853cb85fff0fc9e17dff9318645df3",
            (349,1000):"bed3d123d3208a0b77b614e9383707f2433585a93f3e2697b644e0543270f856"}
        u=1000 if arm=="I" else 0
        path=Path("diagnostics/LC01_TRUSTED_ACQUISITION_V02")/f"checkpoint-B-{seed}-{u}"/"parameters.bin"
        raw=path.read_bytes();need(len(raw)==2448 and sha(raw)==pins[seed,u]==m["historical"]["parameters"][f"{seed}-{u}"],"historical B306 binding")
        return raw
    need(seed in SYN["seeds"],"non-fixture seed")
    c=lc.initialize("B",seed+100 if arm=="I" else seed)
    return lc.checkpoint_bytes("B",c)

def strict_bits(z):
    need(z.ndim==2 and z.shape[1]==2 and np.isfinite(z).all(),"nonfinite or malformed logits")
    return np.where(z[:,0]==z[:,1],-1,np.argmax(z,axis=1)).astype(np.int8)
def hard_eval(core,latent):
    projected,ok=n.hard(latent)
    z=np.zeros((len(latent),2),dtype=np.float64)
    if ok.any():z[ok]=lc.forward("B",core,projected[ok])[0]
    return projected,ok,z
def verify_hard(latent,m):
    p,ok=n.hard(latent)
    need(m["projected.bin"]==p.astype("<f8").tobytes() and m["valid.bin"]==ok.astype(np.uint8).tobytes(),"hard projection provenance")
    need(len(m["logits.bin"])==len(ok)*16,"hard logits size")
    z=np.frombuffer(m["logits.bin"],dtype="<f8").reshape(-1,2)
    need(np.isfinite(z).all() and (z[~ok]==0).all(),"invalid hard evidence")
    bits=strict_bits(z);bits[~ok]=-1
    return bits

def synthetic_score(keys,tokens,labels,observed,hard=None):
    need(len(keys)==len(labels) and len(tokens)==20*len(keys) and len(set(keys))==len(keys),"synthetic rows")
    need(len(observed)==160*len(keys),"native ledger length")
    a=np.frombuffer(observed,dtype="<f8").reshape(-1,20);need(np.isfinite(a).all(),"nonfinite panel")
    y=np.frombuffer(labels,dtype=np.uint8);ok=strict_bits(a[:,:2])==y
    groups=[ok[i:i+8] for i in range(0,len(ok),8)]
    return {"rows":len(ok),"binary_correct":int(ok.sum()),"groups_exact":sum(bool(v.all()) for v in groups),
            "pairs":len(ok)//2,"pairs_exact":sum(bool(ok[i] and ok[i+1]) for i in range(0,len(ok),2)),
            "hard_correct":None if hard is None else int((hard==y).sum())}

def adjudicate_scientific(metrics,refs):
    # Pure decision logic, no roster or model calls; invoked only on supplied aggregate evidence.
    expected={(s,a,u,p) for s in SCI["seeds"] for a in ARMS for u in (0,608) for p in PARTS}
    need(set(metrics)==expected and set(refs)==set(SCI["seeds"]),"missing/extra scientific panel")
    if not all(refs.values()):return {"H-A":"INVALID_REFERENCE","H-S":"INVALID_REFERENCE","H-I/R":"INVALID_REFERENCE","H-I/J":"INVALID_REFERENCE"}
    def full(s,a,u,p,semantic=False):
        m=metrics[s,a,u,p];N=e.COUNT[p]
        if semantic:return m["semantics_exact"]==N and (u==0 or m["hard_correct"]==N)
        return (m["binary_correct"]==N and m["groups_exact"]==N//8 and
                all(m["per_operator"][q]==N//3 for q in e.TABLE) and
                all(v[0]==v[2] and v[1]==v[3] for v in m["witnesses"].values()))
    def outcome(semantic):
        final=[all(full(s,"I",608,p,semantic) for p in PARTS) for s in SCI["seeds"]]
        initial=[all(full(s,"I",0,p,semantic) for p in PARTS) for s in SCI["seeds"]]
        return "FAIL_SCOPED" if not all(final) else ("PASS_SCOPED" if not any(initial) else "UNRESOLVED_FIXED_COMPETENCE")
    ha=outcome(False);hs=outcome(True)
    result={"H-A":ha,"H-S":hs}
    for a in ("R","J"):
        gains=[metrics[s,"I",608,"TEST"]["groups_exact"]-metrics[s,a,608,"TEST"]["groups_exact"] for s in SCI["seeds"]]
        result["H-I/"+a]="NOT_ADJUDICATED" if ha!="PASS_SCOPED" else ("PASS_SCOPED" if min(gains)>=7 else "NOT_SUPPORTED_SCOPED")
        result["gains_"+a]=gains
    return result

def complete(expected,actual):
    need(set(expected)==set(actual) and len(actual)==len(expected),"missing/duplicate panel")
def add_unique(table,key,value):
    need(key not in table,"duplicate panel");table[key]=value
def expect_denial(name,fn,checks):
    try:fn()
    except (ValueError,PermissionError,RuntimeError) as exc:checks[name]=str(exc)
    else:raise RuntimeError("negative control accepted: "+name)

def execute(m,root,manifest_sha,rt):
    need(require_science()==m,"admission binding")
    p=m["profile"];need(p==SCI,"exact scientific profile required")
    s=Store(root,p,{"manifest":manifest_sha,"runtime":h(rt),"profile":h(p),"source":h(m["source"]),"grant":_admission[3],"parent_attempt":h(m["parent_attempt"])})
    j=Journal(s);g=Guard(s,j);checks={}
    g.sample("start")
    rows=scientific_rows()
    need(set(rows["TRAIN"][0]).isdisjoint(rows["TEST"][0]),"split overlap")
    need(isinstance(j,Journal),"journal binding before custody")
    private={}
    # Verifier-side independent enumeration and bit truth check before releasing TRAIN.
    # No model operations or extra contrast joins.
    for part,(keys,tokens,labels) in rows.items():
        roles=((0,1),(1,0),(2,3),(3,2)) if part=="TRAIN" else ((0,2),(2,0),(0,3),(3,0),(1,2),(2,1),(1,3),(3,1))
        expected={(q,i,j,x,v) for (i,j),(q,x,v) in itertools.product(roles,itertools.product((0,2,3),range(16),(0,1)))}
        N=e.COUNT[part]
        need(len(keys)==len(expected)==N and set(keys)==expected and len(labels)==N and len(tokens)==20*N,"exact roster")
        need(len({tokens[k:k+20] for k in range(0,len(tokens),20)})==N,"unique raw inputs")
        for k,(q,i,rhs,x,v) in enumerate(keys):
            l=(x>>i)&1;r=(x>>rhs)&1
            y=(l&r) if q==0 else ((1-l)|r) if q==2 else ((1-r)|l)
            order=(0,1,2,3) if v==0 else (3,2,1,0)
            hist=(1,9,2,9) if v==0 else (2,9,1,9)
            expected_token=bytes((0,*hist,3,*[t for z in order for t in (5+z,9+((x>>z)&1))],16,11+q,5+i,5+rhs,16,17))
            need(labels[k]==y and tokens[k*20:k*20+20]==expected_token,"verifier independent input/label binding")
        need(len(set(keys))==N,"unique roster keys")
        private[part]=s.put("custody-"+part.lower(),"custodian",{"partition":part},
            {"keys.json":canonical(keys),"tokens.bin":tokens,"labels.bin":labels})
    train=rows["TRAIN"];release={"count":p["train"],"tokens_sha256":sha(train[1]),"labels_sha256":sha(train[2])}
    tr=s.put("train-release","custodian",{"partition":"TRAIN","custody":private["TRAIN"]["seal"]},
             {"tokens.bin":train[1],"labels.bin":train[2],"release.json":canonical(release)})
    released=s.get(tr,"custodian",{"partition":"TRAIN","custody":private["TRAIN"]["seal"]})
    need(set(released)=={"tokens.bin","labels.bin","release.json"},"learner release scope")
    release=json.loads(released["release.json"]);release_digest=h(release)
    expected_runs=[(seed,arm) for seed in p["seeds"] for arm in ARMS]
    snapshots={};terminals={};sources={}
    def release_test():
        complete(expected_runs,list(terminals))
        complete([(seed,arm,u) for seed,arm in expected_runs for u in (0,p["updates"])],list(snapshots))
        for seed,arm in expected_runs:
            for u in (0,p["updates"]):
                rec=snapshots[seed,arm,u]
                s.get(rec,"learner",{"run":[seed,arm,u],"train_release":tr["seal"]})
            rec=terminals[seed,arm];s.get(rec,"learner",{"run":[seed,arm],"train_release":tr["seal"]})
        raw=j.path.read_bytes();events=j.audit(raw)
        for seed,arm in expected_runs:
            ev=[r for r in events if r.get("run")==[seed,arm] and r["event"] in ("SNAPSHOT","TRANSITION","ACQ_TERMINAL")]
            need([r["event"] for r in ev]==["SNAPSHOT"]+["TRANSITION"]*p["updates"]+["SNAPSHOT","ACQ_TERMINAL"],"acquisition journal order")
            need(ev[0]["update"]==0 and ev[-2]["update"]==p["updates"],"snapshot order")
            last=ev[0]["parameter"]
            for i,r in enumerate(ev[1:-2],1):
                need(r["update"]==i and r["before"]==last and r["train_rows"]==p["train"] and r["train_release"]==release_digest,"transition chain");last=r["after"]
            need(last==ev[-2]["parameter"] and ev[-1]["final"]==last and ev[-1]["initial"]==ev[0]["parameter"],"terminal chain")
            need(ev[0]["seal"]==snapshots[seed,arm,0]["seal"] and ev[-2]["seal"]==snapshots[seed,arm,p["updates"]]["seal"] and ev[-1]["seal"]==terminals[seed,arm]["seal"],"seal chain")
        need(g.count["updates"]==5472 and g.count["train_rows"]==2101248,"complete acquisition budget")
        closure=s.put("acquisition-closure","control",{"train_release":tr["seal"]},
            {"closure.json":canonical({"journal_sha256":sha(raw),"journal_tail":j.tail,
             "snapshots":[snapshots[k] for k in snapshots],"terminals":[terminals[k] for k in terminals],"updates":g.count["updates"]})})
        j.add("ACQUISITION_CLOSED",seal=closure["seal"])
        v=s.get(private["TEST"],"custodian",{"partition":"TEST"})
        rel=s.put("test-release","custodian",{"closure":closure["seal"],"custody":private["TEST"]["seal"]},{"tokens.bin":v["tokens.bin"]})
        j.add("TEST_RELEASED",seal=rel["seal"],closure=closure["seal"])
        return closure,rel
    need(isinstance(j,Journal) and g.j is j,"journal binding before acquisition")
    j.add("TRAIN_RELEASED",seal=tr["seal"])
    for seed,arm in expected_runs:
        core=source_core(p,seed,arm);sources[seed,arm]=core
        def emit(kind,u,raw,details):
            if kind=="snapshot":
                binding={"run":[seed,arm,u],"train_release":tr["seal"]}
                rec=s.put(f"snapshot-{seed}-{arm}-{u}","learner",binding,
                         {"parameters.bin":raw,"checkpoint.json":canonical(details)})
                add_unique(snapshots,(seed,arm,u),rec)
                j.add("SNAPSHOT",run=[seed,arm],update=u,parameter=sha(raw),seal=rec["seal"])
            elif kind=="transition":j.add("TRANSITION",run=[seed,arm],update=u,**details)
            elif kind=="terminal":
                rec=s.put(f"acquisition-{seed}-{arm}","learner",{"run":[seed,arm],"train_release":tr["seal"]},
                         {"terminal.json":canonical(details)})
                add_unique(terminals,(seed,arm),rec);j.add("ACQ_TERMINAL",run=[seed,arm],seal=rec["seal"],**details)
            else:raise ValueError("unknown learner event")
        learner.acquire(arm,seed,core,released["tokens.bin"],released["labels.bin"],release,p["updates"],emit,
            lambda i,fn:g.run("train_rows",p["train"],fn,[seed,arm,i]))
    for seed in p["seeds"]:
        initial=[s.get(snapshots[seed,a,0],"learner",{"run":[seed,a,0],"train_release":tr["seal"]})["parameters.bin"] for a in ARMS]
        need(all(v[:4832]==initial[0][:4832] for v in initial),"paired interface snapshots")
        need(initial[1][4832:]==initial[2][4832:],"paired scratch B306")
    closure,test_release=release_test()
    test_tokens=s.get(test_release,"custodian",{"closure":closure["seal"],"custody":private["TEST"]["seal"]})["tokens.bin"]
    # Evaluator sees token-only inputs after closure; verifier reads private labels separately.
    inputs={"TRAIN":released["tokens.bin"],"TEST":test_tokens}
    ids=np.frombuffer(inputs["TRAIN"]+inputs["TEST"],dtype=np.uint8).reshape(-1,20)
    native={};hard={};reference={};metrics={};ref_metrics={};verified={};reference_inputs={}
    def panel_binding(seed,arm,u,part):
        return {"run":[seed,arm,u],"partition":part,"checkpoint":snapshots[seed,arm,u]["seal"],
                "closure":closure["seal"],"release":(tr if part=="TRAIN" else test_release)["seal"],"inputs":sha(inputs[part])}
    expected_native=[(seed,arm,u,part) for seed,arm in expected_runs for u in (0,p["updates"]) for part in PARTS]
    expected_hard=[k for k in expected_native if k[2]==p["updates"]]
    for seed,arm in expected_runs:
        for u in (0,p["updates"]):
            cp=s.get(snapshots[seed,arm,u],"learner",{"run":[seed,arm,u],"train_release":tr["seal"]})["parameters.bin"]
            t,c=n.decode(cp)
            z,route,latent=g.run("native_rows",len(ids),lambda:n.predict(t,c,ids),[seed,arm,u])
            need(n.checkpoint(t,c)==cp,"evaluator mutated checkpoint")
            for part,sl in (("TRAIN",slice(0,p["train"])),("TEST",slice(p["train"],None))):
                k=(seed,arm,u,part);b=panel_binding(*k)
                rec=s.put(f"native-{seed}-{arm}-{u}-{part.lower()}","evaluator",b,e.observed_member(ids[sl],z[sl],route[sl],latent[sl]))
                add_unique(native,k,rec)
            if u==p["updates"]:
                # Re-read sealed native ledger; hard projection consumes cached latents, never oracle.
                saved=[]
                for part in PARTS:
                    k=(seed,arm,u,part);rec=native[k];mem=s.get(rec,"evaluator",panel_binding(*k))
                    saved.append(np.frombuffer(mem["observed.bin"],dtype="<f8").reshape(-1,20)[:,4:])
                cached=np.concatenate(saved,axis=0);_,valid=n.hard(cached)
                projection,ok,logits=g.run("hard_rows",int(valid.sum()),lambda:hard_eval(c,cached),[seed,arm,u])
                need(n.checkpoint(t,c)==cp,"hard evaluator mutated checkpoint")
                for part,sl in (("TRAIN",slice(0,p["train"])),("TEST",slice(p["train"],None))):
                    k=(seed,arm,u,part);b={**panel_binding(*k),"native":native[k]["seal"]}
                    rec=s.put(f"hard-{seed}-{arm}-{part.lower()}","evaluator",b,
                        {"projected.bin":projection[sl].astype("<f8").tobytes(),"valid.bin":ok[sl].astype(np.uint8).tobytes(),
                         "logits.bin":logits[sl].astype("<f8").tobytes()})
                    add_unique(hard,k,rec)
    for seed in p["seeds"]:
        x,y,keys=ref_inputs(p,seed);need(len(x)==p["ref"] and len(set(keys))==len(keys),"reference denominator")
        raw=x.astype("<f8").tobytes();core=sources[seed,"I"]
        ref_c=s.put(f"reference-input-{seed}","custodian",{"seed":seed},{"typed.bin":raw,"keys.json":canonical(keys),"labels.bin":y})
        # Typed input only is given to original native B306 reference forward.
        z,route=g.run("reference_rows",len(x),lambda:lc.forward("B",lc.decode_checkpoint("B",core),np.frombuffer(raw,dtype="<f8").reshape(-1,16)),[seed])
        b={"seed":seed,"core":sha(core),"custody":ref_c["seal"],"input":sha(raw),"closure":closure["seal"]}
        rec=s.put(f"reference-output-{seed}","evaluator",b,{"logits.bin":z.astype("<f8").tobytes(),"routes.bin":route.astype("<f8").tobytes()})
        add_unique(reference,seed,rec);reference_inputs[seed]=ref_c
        a=s.get(ref_c,"custodian",{"seed":seed});v=s.get(rec,"evaluator",b)
        zz=np.frombuffer(v["logits.bin"],dtype="<f8").reshape(-1,2)
        need(len(zz)==len(a["labels.bin"])==p["ref"] and len(v["routes.bin"])==16*p["ref"],"reference evidence count")
        need(a["typed.bin"]==raw and json.loads(a["keys.json"])==json.loads(canonical(keys)),"reference input binding")
        ref_metrics[seed]=int((strict_bits(zz)==np.frombuffer(a["labels.bin"],dtype=np.uint8)).sum())
    complete(expected_native,list(native));complete(expected_hard,list(hard));complete(p["seeds"],list(reference))
    for k in expected_native:
        seed,arm,u,part=k
        a=s.get(private[part],"custodian",{"partition":part})
        keys=json.loads(a["keys.json"]);mem=s.get(native[k],"evaluator",panel_binding(*k))
        need(mem["tokens.bin"]==a["tokens.bin"]==inputs[part],"panel input binding")
        latent=np.frombuffer(mem["observed.bin"],dtype="<f8").reshape(-1,20)[:,4:]
        bits=None
        if k in hard:bits=verify_hard(latent,s.get(hard[k],"evaluator",{**panel_binding(*k),"native":native[k]["seal"]}))
        keys=[tuple(k0) for k0 in keys]
        need(a["labels.bin"]==bytes(e.oracle(k0) for k0 in keys),"custodian oracle agreement")
        metrics[k]=e.score_panel(part,keys,a["tokens.bin"],mem["observed.bin"],None if bits is None else bits.tolist())
        rec=s.put(f"verified-{seed}-{arm}-{u}-{part.lower()}","verifier",{"native":native[k]["seal"],"hard":hard[k]["seal"] if k in hard else None,"custody":private[part]["seal"]},
              {"metrics.json":canonical(metrics[k])})
        add_unique(verified,k,rec)
    complete(expected_native,list(verified))
    decisions=adjudicate_scientific(metrics,{seed:ref_metrics[seed]==p["ref"] for seed in p["seeds"]})
    outcome=s.put("verification-outcome","verifier",{"closure":closure["seal"],"test_release":test_release["seal"]},
        {"outcome.json":canonical({"mode":p["mode"],"panels":[verified[k] for k in expected_native],
          "references":[{"seed":seed,"input":reference_inputs[seed]["seal"],"output":reference[seed]["seal"],"correct":ref_metrics[seed]} for seed in p["seeds"]],
          "decisions":decisions,"prior_synthetic_qa":"CP120"})})
    need(g.count["updates"]==g.c["updates"] and g.count["train_rows"]==g.c["train_rows"] and
         g.count["native_rows"]==g.c["native_rows"] and g.count["reference_rows"]==g.c["reference_rows"] and
         g.count["score_passes"]==g.c["score_passes"] and g.count["hard_rows"]<=g.c["hard_rows"],"work totals")
    j.add("VERIFICATION_CLOSED",panels=len(metrics),outcome=outcome["seal"],counts=g.count)
    events=j.audit()
    need(sum(r["event"]=="WORK_RESERVED" for r in events)==sum(r["event"]=="WORK_COMPLETED" for r in events)==g.c["updates"]+g.c["score_passes"],"work journal")
    g.sample("terminal",terminal=True)
    g.b.begin_cleanup();need(g.b.observe(Work(),True,g.peak_rss,g.peak_threads,disk(root),0),"terminal accounting")
    need(g.b.status(True)=="COMPLETE","budget closure")
    receipt={"status":"COMPLETE_SCIENTIFIC_EXECUTION","mode":p["mode"],"counts":g.count,"limits":g.c,
        "snapshots":len(snapshots),"acquisition_terminals":len(terminals),"native_panels":len(native),
        "hard_panels":len(hard),"reference_panels":len(reference),"verified_panels":len(metrics),
        "prior_synthetic_qa":"CP120","journal_sha256":digest(j.path),"journal_tail":j.tail,"journal_events":len(events),
        "closure_seal":closure["seal"],"test_release_seal":test_release["seal"],"verification_outcome_seal":outcome["seal"],"resource_samples":g.samples,
        "peak_rss_bytes":g.peak_rss,"peak_threads":g.peak_threads,"reference_correct":ref_metrics,
        "scientific_roster":True,"scientific_forwards":sum(g.count[k] for k in ("train_rows","native_rows","hard_rows","reference_rows")),"scientific_updates":g.count["updates"],"scientific_verdicts":decisions,
        "artifact_bytes_before_terminal":disk(root),"runtime":rt}
    rec=s.put("worker-terminal","control",{"journal":receipt["journal_sha256"]},{"terminal.json":canonical(receipt)},terminal=True)
    need(disk(root)<=p["artifact"],"terminal artifact cap")
    print("NSI01_SCIENTIFIC_TERMINAL "+json.dumps({**receipt,"terminal_seal":rec["seal"]},sort_keys=True),flush=True)

def main():
    need(len(sys.argv)==5,"usage manifest manifest_sha run_dir grant_sha")
    manifest=Path(sys.argv[1]);expected=sys.argv[2];root=Path(sys.argv[3]);grant_sha=sys.argv[4]
    need(manifest.name=="NSI01_SCIENTIFIC_MANIFEST_V02.json" and digest(manifest)==expected,"manifest hash")
    m=json.loads(manifest.read_bytes())
    need(m["profile"]==SCI and m["scientific_execution_authorized"] is False,"proposal mode")
    for path,pin in m["source"].items():need(digest(path)==pin,"source pin "+path)
    authorize(m,root,expected,grant_sha)
    # All six raw historic B306 sources and seals pinned, no training before this readback.
    base=Path(m["historical"]["root"])
    for f,pin in m["historical"]["files"].items():need(digest(base/f)==pin,"historic custody "+f)
    for name,pin in m["historical"]["parameters"].items():
        seed,u=name.split("-");p=base/f"checkpoint-B-{seed}-{u}"/"parameters.bin"
        raw=p.read_bytes();need(len(raw)==2448 and sha(raw)==pin and all(math.isfinite(v) for v in struct.unpack("<306d",raw)),"B306 bytes")
    with threadpool_limits(limits=1):
        rt=runtime(m);execute(m,root,expected,rt)
    return 0

if __name__=="__main__":
    try:sys.exit(main())
    except Exception as exc:
        print("NSI01_SCIENTIFIC_FAILURE "+json.dumps({"status":"INCOMPLETE_TECHNICAL","reason":repr(exc),"scientific_verdicts":None},sort_keys=True),flush=True)
        traceback.print_exc();sys.exit(1)
