"""D1 V01: one frozen Local diagnostic, no training or held-out TEST."""
import os,sys,time,hashlib,json,ast,types,math
from pathlib import Path
from itertools import product
from collections import Counter,defaultdict
START=time.monotonic()
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","BLIS_NUM_THREADS"):os.environ[k]="1"
sys.dont_write_bytecode=True
ROOT=Path.cwd()
sys.path.insert(0,str(ROOT))
A="diagnostics/ICC_F5_MI01_ACQUISITION_V01/"
T="diagnostics/ICC_F5_MI01_TEST_V01/"
L="diagnostics/LC01_TRUSTED_ACQUISITION_V02/"
MFILE="docs/ICC_F5_DL01_D1_EXECUTION_MANIFEST_V01.json"
OUT=Path("diagnostics/ICC_F5_DL01_D1_V01")
COUNTS=Counter();READS={};BYTES=0;USED=0;PANELS={};PEAK={"rss":0,"threads":0,"samples":0}
OBS={"first":None,"last":None,"stop":None,"candidate_samples":0,"outcomes":{},"distinct":{},"role_attribution":"NOT_ATTESTED","hard_descendant_exclusion":False}
MON=None;M=None
class Invalid(Exception):pass
class Stop(Exception):pass
def req(ok,msg):
    if not ok:raise Invalid(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def observe():
    if time.monotonic()-START>=150:raise Stop("terminal reserve")
    if MON is None:return
    try:rss,n,s=MON.read()
    except Exception as e:
        OBS["stop"]={"decision":"MONITOR_LOSS","error":repr(e)}
        raise Invalid("monitor loss")
    PEAK["rss"]=max(PEAK["rss"],rss);PEAK["threads"]=max(PEAK["threads"],n);PEAK["samples"]+=1
    if OBS["first"] is None:OBS["first"]=s
    OBS["last"]=s;d=s["decision"];OBS["outcomes"][d]=OBS["outcomes"].get(d,0)+1
    if not (0<n<=4 and rss<=2147483648):OBS["stop"]=s;raise Invalid("sampled resource ceiling")
    if s["legacy_child_predicate"]:
        OBS["candidate_samples"]+=1
        k=json.dumps([s["candidates"],d,s.get("error")],sort_keys=True)
        if k not in OBS["distinct"]:
            if len(OBS["distinct"])>=64:OBS["stop"]=s;raise Stop("observation evidence cap")
            OBS["distinct"][k]={"sample":s,"count":0}
        OBS["distinct"][k]["count"]+=1
        worker=s.get("worker",{}).get("image","").casefold()
        for c in s["candidates"]:
            image=c.get("identity",{}).get("image","").casefold()
            if c.get("classification")!="OLDER_NON_DESCENDANT" and worker and image==worker:
                OBS["stop"]=s;raise Invalid("possible additional diagnostic interpreter")
def verified(path,digest):
    p=Path(path);req(p.is_file() and not p.is_symlink(),"source missing "+path);b=p.read_bytes();req(sha(b)==digest,"source pin "+path);return b
def module(path,name):
    b=verified(path,M["source"][path]);ast.parse(b,filename=path);m=types.ModuleType(name);m.__file__=path;exec(compile(b,path,"exec"),m.__dict__);return m
def load(path,digest=None):
    global BYTES
    path=Path(path).as_posix();req(path in M["pins"] and path not in READS,"input scope/read count "+path)
    p=Path(path);v=M["pins"][path]
    if not p.is_file():raise Stop("missing input "+path)
    req(not p.is_symlink() and p.stat().st_size==v["bytes"] and (digest is None or digest==v["sha256"]),"input metadata "+path)
    observe();req(BYTES+v["bytes"]<=M["limits"]["inputs"],"input byte cap")
    b=p.read_bytes();BYTES+=len(b);READS[path]={"bytes":len(b),"sha256":sha(b)}
    req(READS[path]==v,"input pin "+path);return b
def write(name,obj):
    global USED
    b=json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    if USED+len(b)>M["limits"]["outputs"]-262144:raise Stop("output reserve")
    p=OUT/name
    with p.open("xb") as f:f.write(b);f.flush()
    req(p.read_bytes()==b,"output readback");USED+=len(b)
    return {"path":p.as_posix(),"bytes":len(b),"sha256":sha(b)}
def tick(name,n):
    observe();req(COUNTS[name]+n<=M["limits"][name],"logical cap "+name);COUNTS[name]+=n
def batches(seq):
    for i in range(0,len(seq),64):yield seq[i:i+64]
def oracle(k,tables):
    q,i,j,*x=k;return int(tables[q][2*x[i]+x[j]])
def part(k,lc=False):
    q,i,j,*_=k;pair=tuple(sorted((i,j)));match={(0,1):0,(2,3):0,(0,2):1,(1,3):1,(0,3):2,(1,2):2}[pair]
    return ("TEST" if match==M["lc_assignment"][q] else "TRAIN") if lc else ("TRAIN" if match==0 else "TEST")
def key_of(k):
    return (k[1][0],"ABCD".index(k[2][0][0]),"ABCD".index(k[2][0][1]),*k[7])
def signs(z):
    return tuple((float(z[i])>float(z[j]))-(float(z[i])<float(z[j])) for i in range(len(z)) for j in range(i+1,len(z)))
def compare(a,b):
    req(len(a)==len(b) and all(math.isfinite(float(x)) for x in list(a)+list(b)),"invalid logit")
    delta=max(abs(float(x)-float(y)) for x,y in zip(a,b))
    scaled=max(abs(float(x)-float(y))/(1+max(abs(float(x)),abs(float(y)))) for x,y in zip(a,b))
    return delta,scaled,signs(a)==signs(b)
def ok(z,y):return float(z[y])>float(z[1-y])
def pick(z):return 0 if z[0]>z[1] else 1 if z[1]>z[0] else -1
def score(typed,table):
    d=defaultdict(Counter)
    for k,z in typed.items():
        y=oracle(k,table);p=part(k)
        for g in (p,p+"/q"+str(k[0]),p+"/roles"+str(k[1])+str(k[2]),"ALL"):
            d[g]["n"]+=1;d[g]["correct"]+=int(ok(z,y));d[g]["ties"]+=int(pick(z)==-1)
    return {k:dict(v) for k,v in d.items()}
def contrasts(typed):
    res=defaultdict(Counter)
    for k,z in typed.items():
        q,i,j,*x=k;y=oracle(k,M["mi_tables"])
        variants=[]
        for n in range(4):
            if x[n]==0:
                v=x.copy();v[n]=1;variants.append(("selected" if n in (i,j) else "irrelevant",(q,i,j,*v)))
        variants.append(("operator",((q+1)%4,i,j,*x)))
        for typ,v in variants:
            w=typed[v];yy=oracle(v,M["mi_tables"]);group=typ+"/"+("changed" if yy!=y else "unchanged")
            for g in (group,part(k)+"/"+group):
                c=res[g];c["n"]+=1;c["both_correct"]+=int(ok(z,y) and ok(w,yy));c["prediction_same"]+=int(pick(z)==pick(w));c["non_tied_invariance"]+=int(pick(z)>=0 and pick(z)==pick(w))
    return {k:dict(v) for k,v in res.items()}
def routes(keys,uv):
    d={}
    for k,(u,v) in zip(keys,uv):
        _,i,j,*x=k
        for role,w in ((i,u),(j,v)):
            a=(role,*x);w=float(w)
            if a in d:req(abs(d[a]-w)<=1e-12,"route repeated value")
            else:d[a]=w
    req(len(d)==64,"route cardinality")
    return {"correct":sum((w>.5 if k[1+k[0]] else w<.5) for k,w in d.items()),"n":64,"cases":[[list(k),v] for k,v in sorted(d.items())]}
def main():
    global M,MON
    req(len(sys.argv)==3 and sha(Path(__file__).read_bytes())==sys.argv[1],"source binding")
    b=Path(MFILE).read_bytes();req(sha(b)==sys.argv[2],"manifest binding");M=json.loads(b)
    req(M["design"]=="153d063a9d3d0574ec0363800b6484e4dd020afd" and len(M["pins"])==39 and M["input_bytes"]==18004655,"manifest scope")
    req(sha(Path(sys.executable).read_bytes())==M["runtime"]["python_exe_sha256"] and sys.version.split()[0]==M["runtime"]["python_version"],"python pin")
    for p,h in M["source"].items():ast.parse(verified(p,h),filename=p)
    D=module("docs/ICC_F5_DL01_D0_ANALYSIS_V03.py","d1_observer");P=module("lc01/qualify_supervised.py","d1_probe")
    MON=D.IdentityProbe(P);observe()
    import numpy as np
    import numpy._core._multiarray_umath as ext
    req(np.__version__==M["runtime"]["numpy_version"] and sha(Path(ext.__file__).read_bytes())==M["runtime"]["numpy_extension_sha256"],"numpy pin")
    from threadpoolctl import threadpool_limits,threadpool_info
    threadpool_limits(limits=1)
    pools=threadpool_info();req(pools and all(p["num_threads"]==1 for p in pools),"BLAS threads")
    libs=Path(np.__file__).parent.parent/"numpy.libs"
    for v in M["runtime"]["blas_libraries"]:
        req(sha((libs/v["name"]).read_bytes())==v["sha256"],"BLAS library pin")
    req(any(Path(p["filepath"]).name==M["runtime"]["blas_libraries"][0]["name"] for p in pools),"loaded BLAS identity");observe()
    MI=module("mi01/model.py","d1_mi");LC=module("lc01/model.py","d1_lc");E10=module("docs/ICC_F5_MI01_DISTINCT_RAW_REPLAY_V01.py","d1_oracle")
    # Reuse exact LC checkpoint member validation on in-memory, hash-checked members.
    from lc01 import evidence as EV
    req(Path(EV.__file__).resolve()==(ROOT/"lc01/evidence.py").resolve(),"evidence module binding")
    E10.load=load
    roster=json.loads(load(A+"private_roster.json"));req(len(roster)==10240,"roster count")
    rows={"TRAIN":[],"TEST":[]};ordinals=Counter();keys=set()
    for z in roster:
        k,p,y=E10.interpret(z["prompt"]);req(k==E10.arr(z["key"]) and p==z["partition"] and y==z["answer"],"roster oracle")
        req(k not in keys,"duplicate roster");keys.add(k)
        i=ordinals[p];ordinals[p]+=1
        if k[0]=="L":
            kk=key_of(k);req(len(z["prompt"])==20 and y==[9+oracle(kk,M["mi_tables"]),18] and p==part(kk),"Local semantics")
            rows[p].append((i,kk,k[-1],z["prompt"],y[0]-9))
    req(dict(ordinals)=={"TRAIN":4864,"TEST":5376} and [len(rows[p]) for p in rows]==[512,1024],"Local partition")
    domain=sorted({z[1] for z in rows["TRAIN"]+rows["TEST"]})
    legal=[(q,i,j,*x) for q in range(4) for i in range(4) for j in range(4) if i!=j for x in product((0,1),repeat=4)]
    req(domain==legal and len(domain)==768,"semantic domain")
    for p,rr in rows.items():
        v=defaultdict(list)
        for _,k,ser,_,_ in rr:v[k].append(ser)
        req(len(v)==(256 if p=="TRAIN" else 512) and all(sorted(x)==[0,1] for x in v.values()),"serialization pairs")
    draw=json.loads(load(L+"custody/draw.json"));req(draw["tables"]==M["lc_tables"] and draw["assignment"]==M["lc_assignment"],"LC assignment")
    load(L+"acquisition_closure.json")
    common=[k for k in domain if str(k[0]) in M["common_map"]]
    req(len(common)==576 and all(oracle(k,M["mi_tables"])==oracle((M["common_map"][str(k[0])],*k[1:]),M["lc_tables"]) for k in common),"semantic map")
    def array(ks):
        X=np.zeros((len(ks),16),dtype=np.float64)
        for i,k in enumerate(ks):q,a,b,*x=k;X[i,:4]=x;X[i,4+q]=1;X[i,8+a]=1;X[i,12+b]=1
        return X
    def downstream(a,w,f,c):
        pre=f@w["M"].T+w["b"]
        if a=="A":pre+=c@w["C"].T
        return np.maximum(pre,0.)@w["V"].T+w["d"]
    def check_arrays(*xs):req(all(np.isfinite(x).all() for x in xs),"nonfinite diagnostic")
    for a in ("A","B"):
        for seed in (113,227,349):
            name=f"{a}-{seed}";ident=name+"-608";observe()
            raw=load(A+ident+".bin");w=MI.restore(a,raw);req(MI.checkpoint(a,w)==raw,"MI restore")
            for z in w.values():z.flags.writeable=False
            ref={"TRAIN":E10.read_panel(A+ident+".pred.jl",M["pins"][A+ident+".pred.jl"]["sha256"],4864)[0],"TEST":E10.read_panel(T+ident+".free.jl",M["pins"][T+ident+".free.jl"]["sha256"],5376)[0]}
            native=[];parity={k:{"n":0,"max_abs":0.0,"max_scaled":0.0,"rank_disagree":0,"numeric_disagree":0} for k in ("N","N1","N2")}
            for p,rr in rows.items():
                for batch in batches(rr):
                    n=len(batch);tick("recurrence",20*n);h=np.zeros((n,16),dtype=np.float64);tokens=np.array([z[3] for z in batch],dtype=np.int64)
                    for pos in range(20):h=MI.advance(w,h,tokens[:,pos])
                    tick("N",n);z,cache=MI.head(a,w,h);x,q,l,r,pr,rt,f,c,pre,act=cache[1]
                    tick("N1",n);z1,_=MI.cell(a,w,x,q,l,r)
                    tick("N2",n);z2=downstream(a,w,f,c)
                    check_arrays(h,x,q,l,r,f,c,z,z1,z2)
                    for j,(ordinal,k,ser,prompt,y) in enumerate(batch):
                        original=ref[p][ordinal][1][0] if p=="TRAIN" else ref[p][ordinal][0][0]
                        for label,left,right in (("N",z[j],original),("N1",z1[j],z[j,:2]),("N2",z2[j],z[j,:2])):
                            d,scaled,rank=compare(left,right);v=parity[label];v["n"]+=1;v["max_abs"]=max(v["max_abs"],d);v["max_scaled"]=max(v["max_scaled"],scaled);v["rank_disagree"]+=int(not rank);v["numeric_disagree"]+=int(scaled>1e-10)
                        native.append([p,ordinal,list(k),ser,y,z[j].tolist(),list(original),z1[j].tolist(),z2[j].tolist(),h[j].tolist(),np.concatenate((x[j],q[j],l[j],r[j])).tolist(),f[j].tolist(),c[j].tolist()])
            # Retain observed parity failures rather than continuing intervention interpretation.
            if any(v["rank_disagree"] or v["numeric_disagree"] for v in parity.values()):
                PANELS[name]={"native":write(name+"-native.json",native),"parity":parity}
                raise Invalid("native/no-op parity "+name)
            td={};ed={};typed=[];uvs=[]
            for ks in batches(domain):
                X=array(ks);x,q,l,r=(X[:,i:i+4] for i in (0,4,8,12))
                tick("T",len(ks));z,cache=MI.cell(a,w,x,q,l,r);f,c=cache[6:8]
                exact=np.column_stack(([k[3+k[1]] for k in ks],[k[3+k[2]] for k in ks],q))
                tick("E",len(ks));e=downstream(a,w,exact,c);check_arrays(z,e,f,exact)
                for j,k in enumerate(ks):
                    td[k]=z[j].tolist();ed[k]=e[j].tolist();uvs.append(f[j,:2].tolist());typed.append([list(k),part(k),oracle(k,M["mi_tables"]),td[k],ed[k],f[j,:2].tolist()])
            route=routes(domain,uvs)
            # LC checkpoint reader semantics, cached members with exact original seal.
            root=L+f"checkpoint-{a}-{seed}-1000/"
            seal=load(root+"seal.json");meta=load(root+"checkpoint.json");params=load(root+"parameters.bin")
            binding=json.loads(meta)["binding"];req((binding["arm"],binding["seed"],binding["update"])==(a,seed,1000),"LC binding")
            old=EV.readback
            def cached(path,expected,limit):
                req(Path(path).as_posix()==root.rstrip("/") and expected==seal and len(seal)+len(meta)+len(params)<=limit,"LC seal cache")
                j=json.loads(seal);req(j["schema"]=="icc-cc03/seal/1" and len(j["members"])==2,"LC seal")
                members={"checkpoint.json":meta,"parameters.bin":params}
                req({v["name"] for v in j["members"]}==set(members) and all(len(members[v["name"]])==v["bytes"] and sha(members[v["name"]])==v["sha256"] for v in j["members"]),"LC member binding")
                return members
            EV.readback=cached
            try:lr=EV.read_bound(Path(root),seal,"checkpoint",binding,"trusted-procedural-learner",65536)
            finally:EV.readback=old
            req(lr==params,"LC bytes");lw=LC.decode_checkpoint(a,lr)
            for v in lw.values():v.flags.writeable=False
            positive=[];pu=[];pc=Counter()
            for ks in batches(domain):
                tick("P",len(ks));z,u=LC.forward(a,lw,array(ks));check_arrays(z,u)
                for j,k in enumerate(ks):
                    y=oracle(k,M["lc_tables"]);p=part(k,True);pc[p]+=int(ok(z[j],y));pu.append(u[j].tolist());positive.append([list(k),p,y,z[j].tolist(),u[j].tolist()])
            proute=routes(domain,pu)
            req(LC.checkpoint_bytes(a,lw)==lr and MI.checkpoint(a,w)==raw,"frozen weight mutation")
            paired=defaultdict(Counter)
            for p,ordinal,k,ser,y,z,*_ in native:
                k=tuple(k)
                for cond,ds in (("T",td),("E",ed)):
                    paired[cond+"/"+p][str(int(ok(z,y)))+str(int(ok(ds[k],y)))]+=1
            ts=score(td,M["mi_tables"]);es=score(ed,M["mi_tables"])
            verdict={c:{p:("PASS_SCOPED" if 100*d[p]["correct"]>=95*d[p]["n"] else "FAIL_SCOPED") for p in ("TRAIN","TEST")} for c,d in (("T",ts),("E",es))}
            record={"native":write(name+"-native.json",native),"typed":write(name+"-typed.json",typed),"positive":write(name+"-positive.json",positive),"parity":parity,"T":ts,"E":es,"route_T":route,"route_P":proute,"P":dict(pc),"positive_valid":pc=={"TRAIN":512,"TEST":256} and proute["correct"]==64,"paired":{k:dict(v) for k,v in paired.items()},"contrasts_T":contrasts(td),"contrasts_E":contrasts(ed),"verdict":verdict,"R_softmax":MI.softmax(w["R"]).tolist(),"mi_weight_sha256":sha(raw),"lc_weight_sha256":sha(lr)}
            PANELS[name]=record
            req(record["positive_valid"],"LC positive control "+name)
            print("D1_PANEL "+name,flush=True)
    req(len(READS)==39 and BYTES==M["input_bytes"] and dict(COUNTS)=={k:M["limits"][k] for k in ("N","N1","N2","T","E","P","recurrence")},"complete accounting")
    observe()
    verdict={a:{c:("PASS_SCOPED" if all(PANELS[f"{a}-{s}"]["verdict"][c][p]=="PASS_SCOPED" for s in (113,227,349) for p in ("TRAIN","TEST")) else "FAIL_SCOPED") for c in ("T","E")} for a in ("A","B")}
    return {"status":"COMPLETE","verdict":verdict,"runtime":{"numpy":np.__version__,"pools":pools}}
if __name__=="__main__":
    OUT.mkdir(parents=True,exist_ok=False)
    try:result=main()
    except Stop as e:result={"status":"UNRESOLVED","error":str(e)}
    except Invalid as e:result={"status":"INVALID","error":str(e)}
    except Exception as e:result={"status":"UNRESOLVED_TECHNICAL","error":repr(e)}
    result.update({"panels":PANELS,"counts":dict(COUNTS),"historical_reads":READS,"historical_bytes":BYTES,"resources":PEAK,"process_observation":OBS,"elapsed":time.monotonic()-START,"output_bytes_before_receipt":USED,"optimizer_updates":0,"backward_calls":0,"new_parameter_sets":0,"train_test_invocations":0})
    b=json.dumps(result,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    req(USED+len(b)<=16777216-65536,"terminal evidence cap")
    p=OUT/"result.json"
    with p.open("xb") as f:f.write(b);f.flush()
    req(p.read_bytes()==b,"terminal readback")
    summary={"status":result["status"],"error":result.get("error"),"verdict":result.get("verdict"),"sha256":sha(b),"bytes":len(b),"total_output":USED+len(b),"counts":dict(COUNTS),"historical_bytes":BYTES,"files":len(READS),"resources":PEAK,"elapsed":time.monotonic()-START,"panels":{k:{"parity":v["parity"],"T":{p:v["T"][p] for p in ("TRAIN","TEST")},"E":{p:v["E"][p] for p in ("TRAIN","TEST")},"route_T":v["route_T"]["correct"],"P":v["P"],"route_P":v["route_P"]["correct"],"paired":v["paired"],"verdict":v["verdict"]} for k,v in PANELS.items() if "T" in v}}
    print("D1_RESULT "+json.dumps(summary,sort_keys=True,separators=(",",":")),flush=True)
    req(time.monotonic()-START<=180,"wall ceiling")
    sys.exit(0 if result["status"]=="COMPLETE" else 2)
