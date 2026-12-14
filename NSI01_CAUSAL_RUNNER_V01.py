"""NSI01 causal assay V01. Only static preflight or separately admitted readout."""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","BLIS_NUM_THREADS","PYTHONDONTWRITEBYTECODE"): os.environ[k]="1"
import sys,json,time,itertools,collections
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
from cc03.evidence import canonical,sha,readback
from NSI01_SCIENTIFIC_FLOW_V02 import Store,Journal,runtime,disk,digest,h,need,DetailedWorkerResourceProbe
from NSI01_CAUSAL_READOUT_V01 import unpack_core,hybrid,validate_hybrid,readout
import NSI01_EVIDENCE_V01 as e

MANIFEST="NSI01_CAUSAL_MANIFEST_V01.json"
OPERATOR="NSI01_CAUSAL_OPERATOR_V01.ps1"
GRANT="NSI01_CAUSAL_GRANT_V01.json"
ROOT="diagnostics/ICC_F5_NSI01_CAUSAL_V01"
SEEDS=(113,227,349)
CONDITIONS=("C00","C10","C01","C11")
OPERATION="ICC_F5_NSI01_OPERAND_OPERATOR_CAUSAL_SUFFICIENCY"
def sealed(root,name,pin,role):
    d=root/name;need(d.is_dir() and not d.is_symlink(),"custody directory")
    s=(d/"seal.json").read_bytes();need(sha(s)==pin,"seal "+name)
    idx=json.loads(s);need(idx["role"]==role and idx["principal"]=="procedural-"+role,"role")
    need({p.name for p in d.iterdir()}=={"seal.json"}|{v["name"] for v in idx["members"]},"inventory")
    members=readback(d,s,8<<20);meta=json.loads(members.pop("binding.json"))
    need(idx["binding"]==h(meta["binding"]) and meta["member_digests"]=={k:sha(v) for k,v in members.items()},"binding")
    return members,meta["binding"]

def arr(b,n,c):
    need(len(b)==8*n*c,"array bytes")
    x=np.frombuffer(b,dtype="<f8").reshape(n,c)
    need(np.isfinite(x).all(),"finite")
    return x

def oracle(k):
    q,i,j,x,v=k
    return int({0:"0001",2:"1101",3:"1011"}[q][2*((x>>i)&1)+((x>>j)&1)])

def map_reference(keys,refkeys):
    need(len(refkeys)==576 and len({k[:4] for k in refkeys})==576 and all(k[4]==0 for k in refkeys),"reference key cardinality")
    ix={k[:4]:i for i,k in enumerate(refkeys)}
    need(all(k[:4] in ix for k in keys),"missing reference")
    ids=[ix[k[:4]] for k in keys]
    need(len(ids)==768 and len(set(ids))==384 and set(collections.Counter(ids).values())=={2},"matched TEST references")
    return ids

def load(m):
    p=Path(m["parent_root"]);need(digest(p/"operator-terminal.json")==m["parent_terminal"],"parent terminal")
    terminal=json.loads((p/"operator-terminal.json").read_bytes())
    need(terminal["status"]=="COMPLETE_SCIENTIFIC_EXECUTION" and terminal["exit_code"]==0 and terminal["one_shot_consumed"] and not terminal["retry_authorized"],"parent complete")
    need(digest("NSI01_SCIENTIFIC_MANIFEST_V02.json")==m["parent_manifest"],"parent manifest")
    for name,pin in m["parent_seals"].items():need(digest(p/name/"seal.json")==pin,"parent seal")
    custody,cb=sealed(p,"custody-test",m["custody"],"custodian")
    keys=[tuple(k) for k in json.loads(custody["keys.json"])];labels=custody["labels.bin"];tokens=custody["tokens.bin"]
    need(len(keys)==len(set(keys))==768 and len(tokens)==15360 and labels==bytes(oracle(k) for k in keys),"TEST roster")
    need(all(e.parse_key(k)==k and (k[1]^k[2])!=1 for k in keys) and tokens==b"".join(e.token_ids(k) for k in keys),"TEST tokens")
    need(all(sha(custody[k])==v for k,v in m["custody_members"].items()),"custody pins")
    need(cb["partition"]=="TEST" and cb["manifest"]==m["parent_manifest"] and cb["grant"]==m["parent_grant"],"custody authority")
    release,rb=sealed(p,"test-release",m["parent_seals"]["test-release"],"custodian")
    need(release["tokens.bin"]==tokens and rb["custody"]==m["custody"] and rb["closure"]==m["parent_seals"]["acquisition-closure"],"release binding")
    data={}
    for seed in SEEDS:
        z=m["seeds"][str(seed)]
        n,nb=sealed(p,f"native-{seed}-I-608-test",z["native"],"evaluator")
        snap,sb=sealed(p,f"snapshot-{seed}-I-608",z["snapshot"],"learner")
        ri,rib=sealed(p,f"reference-input-{seed}",z["ref_input"],"custodian")
        ro,rob=sealed(p,f"reference-output-{seed}",z["ref_output"],"evaluator")
        need(nb["run"]==[seed,"I",608] and nb["partition"]=="TEST" and nb["checkpoint"]==z["snapshot"] and nb["release"]==m["parent_seals"]["test-release"] and nb["closure"]==m["parent_seals"]["acquisition-closure"] and nb["inputs"]==sha(tokens) and n["tokens.bin"]==tokens,"native binding")
        need(sha(n["observed.bin"])==z["observed"] and sha(snap["parameters.bin"])==z["parameters"] and len(snap["parameters.bin"])==7280,"native pins")
        raw=Path(m["historical_root"],f"checkpoint-B-{seed}-1000","parameters.bin").read_bytes()
        need(sha(raw)==z["core"] and snap["parameters.bin"][4832:]==raw,"frozen core byte identity")
        need(rib["seed"]==seed and rob["seed"]==seed and rob["core"]==sha(raw) and rob["custody"]==z["ref_input"] and rob["input"]==sha(ri["typed.bin"]) and rob["closure"]==m["parent_seals"]["acquisition-closure"],"reference binding")
        for b0 in (nb,sb,rib,rob):need(b0["manifest"]==m["parent_manifest"] and b0["grant"]==m["parent_grant"],"parent authority")
        rk=[tuple(k) for k in json.loads(ri["keys.json"])];ids=map_reference(keys,rk)
        typed=arr(ri["typed.bin"],576,16);routes=arr(ro["routes.bin"],576,2);logits=arr(ro["logits.bin"],576,2)
        need(ri["labels.bin"]==bytes(oracle(k) for k in rk) and all(np.array_equal(typed[i],e.typed(k)) for i,k in enumerate(rk)),"typed keys")
        need(all(logits[i,oracle(k)]>logits[i,1-oracle(k)] for i,k in enumerate(rk)),"positive reference")
        obs=arr(n["observed.bin"],768,20)
        need(np.all((obs[:,8:12]>=0)&(obs[:,8:12]<=1)) and np.allclose(obs[:,8:12].sum(axis=1),1,rtol=0,atol=2e-15),"operator simplex")
        native=np.concatenate((obs[:,2:4],obs[:,8:12]),axis=1)
        typed_f=np.concatenate((routes[ids],typed[ids,4:8]),axis=1)
        data[seed]=(unpack_core(raw),native,typed_f,obs[:,:2],logits[ids])
    return keys,labels,data

def layout(keys,labels):
    groups={}
    for i,(q,l,r,x,v) in enumerate(keys):groups.setdefault((q,l,r,x&~((1<<l)|(1<<r))),[]).append(i)
    need(len(groups)==96 and all(len(g)==8 for g in groups.values()),"groups")
    pairs=[(i,j,c) for i,j in itertools.combinations(range(768),2) if (c:=e.classify(keys[i],keys[j]))]
    counts=collections.Counter(c for i,j,c in pairs);changed=collections.Counter(c for i,j,c in pairs if labels[i]!=labels[j])
    need(tuple(counts[k] for k in e.NAMES)==e.EXPECTED["TEST"] and tuple(changed[k] for k in e.NAMES)==e.CHANGED["TEST"],"witness denominators")
    return list(groups.values()),pairs

def score(z,keys,labels,groups,pairs):
    need(z.shape==(768,2) and np.isfinite(z).all(),"logits")
    margins=[float(z[i,y]-z[i,1-y]) for i,y in enumerate(labels)]
    need(all(np.isfinite(margins)),"finite margin")
    b=[int(v>0) for v in margins];g=[int(all(b[i] for i in k)) for k in groups]
    w={k:[0,0,0,0] for k in e.NAMES}
    for i,j,c in pairs:
        a=w[c];change=labels[i]!=labels[j];both=b[i] and b[j];a[0]+=1;a[1]+=change;a[2]+=both;a[3]+=change and both
    m={"rows":768,"binary_correct":sum(b),"groups_exact":sum(g),"per_operator":{str(q):sum(b[i] for i,k in enumerate(keys) if k[0]==q) for q in (0,2,3)},"role_pairs":{str(l)+str(r):sum(b[i] for i,k in enumerate(keys) if k[1:3]==(l,r)) for l,r in sorted({k[1:3] for k in keys})},"witnesses":w}
    m["exact"]=m["binary_correct"]==768 and m["groups_exact"]==96 and all(a[0]==a[2] and a[1]==a[3] for a in w.values())
    return m,b,g,margins

def effects(values):
    patterns=collections.Counter("".join(str(int(x)) for x in r) for r in zip(*values))
    def summary(v):
        return {"sum":sum(v),"mean":sum(v)/len(v),"positive":sum(x>0 for x in v),"negative":sum(x<0 for x in v),"zero":sum(x==0 for x in v)}
    a,b,c,d=values
    return {"patterns":dict(patterns),"C10":{"rescue":sum(not x and y for x,y in zip(a,b)),"damage":sum(x and not y for x,y in zip(a,b)),"net":sum(b)-sum(a)},"C01":{"rescue":sum(not x and y for x,y in zip(a,c)),"damage":sum(x and not y for x,y in zip(a,c)),"net":sum(c)-sum(a)},"O_native_q":summary([y-x for x,y in zip(a,b)]),"O_typed_q":summary([y-x for x,y in zip(c,d)]),"Q_native_uv":summary([y-x for x,y in zip(a,c)]),"Q_typed_uv":summary([y-x for x,y in zip(b,d)]),"interaction":summary([w-y-z+x for x,y,z,w in zip(a,b,c,d)])}

def grant_contract(m,msha,opsha):
    return {"schema":"icc-nsi01-causal-grant/1","operation":OPERATION,"decision":"OWNER_APPROVED","manifest_sha256":msha,"operator_sha256":opsha,"design_commit":m["design_commit"],"scope":"C10_C01_READOUT_ONLY","readout_rows":4608,"batches":6,"train":False,"new_roster":False,"retry":0,"invocations":1}

def main():
    need(len(sys.argv) in (3,5),"usage")
    mode,msha=sys.argv[1:3]
    need(mode in ("preflight","execute") and digest(MANIFEST)==msha,"manifest")
    m=json.loads(Path(MANIFEST).read_bytes())
    need(m["scientific_execution_authorized"] is False and m["limits"]=={"readout_rows":4608,"batches":6,"updates":0,"full_model_calls":0,"invocations":1,"retry":0},"scope")
    for f,pin in m["source"].items():need(digest(f)==pin,"source pin "+f)
    root=Path(ROOT)
    if mode=="preflight":
        need(len(sys.argv)==3 and not root.exists() and not Path(GRANT).exists(),"unreserved")
        with threadpool_limits(limits=1):
            runtime(m);keys,labels,data=load(m)
        print(json.dumps({"status":"CAUSAL_STATIC_CUSTODY_PASS","seeds":len(data),"matched_rows":len(keys)*len(data),"frozen_core_bytes":3,"readout_calls":0,"scientific_updates":0}),flush=True)
        return
    need(len(sys.argv)==5 and sys.argv[3]==ROOT,"output path")
    grant_sha=sys.argv[4];opsha=digest(OPERATOR)
    need(digest(GRANT)==grant_sha and json.loads(Path(GRANT).read_bytes())==grant_contract(m,msha,opsha),"Owner grant")
    lock=json.loads((root/"one-shot.lock").read_bytes())
    need(lock["admission"]=="OWNER_ADMITTED_CAUSAL_ONE_SHOT" and lock["manifest_sha256"]==msha and lock["grant_sha256"]==grant_sha and lock["operator_sha256"]==opsha and lock["retry"]==0 and not (root/"journal.jsonl").exists(),"reservation")
    with threadpool_limits(limits=1):
        rt=runtime(m);s=Store(root,m["profile"],{"manifest":msha,"grant":grant_sha,"runtime":h(rt),"parent_terminal":m["parent_terminal"]})
        j=Journal(s);probe=DetailedWorkerResourceProbe();samples=[];count=0;batches=0
        def sample(stage,terminal=False):
            r,t,ch=probe.read_detail();elapsed=time.monotonic_ns()-s.start
            need(0<=r<=2<<30 and t is not None and 0<t<=4 and not ch,"resource")
            need(elapsed<(120 if terminal else 105)*10**9 and disk(root)<=(8<<20)-(0 if terminal else 1<<20),"budget")
            samples.append([stage,r,t,elapsed])
        sample("start");keys,labels,data=load(m);groups,pairs=layout(keys,labels);results={};refs=[]
        for seed in SEEDS:
            raw,native,typed,z00,z11=data[seed];zs={"C00":z00,"C11":z11}
            for cond in ("C10","C01"):
                f=hybrid(native,typed,cond);validate_hybrid(f,native,typed,cond)
                binding={"seed":seed,"condition":cond,"rows":768,"core":m["seeds"][str(seed)]["core"],"native":m["seeds"][str(seed)]["native"],"reference":m["seeds"][str(seed)]["ref_output"],"keys":m["custody_members"]["keys.json"]}
                inp=s.put(f"input-{seed}-{cond.lower()}","custodian",binding,{"input.bin":f.astype("<f8",copy=False).tobytes()})
                mem=s.get(inp,"custodian",binding);f=arr(mem["input.bin"],768,6);validate_hybrid(f,native,typed,cond)
                need(count+768<=4608 and batches<6,"readout budget");sample("before-"+cond)
                j.add("WORK_RESERVED",seed=seed,condition=cond,rows=768,input_seal=inp["seal"])
                z=readout(raw,f);count+=768;batches+=1;sample("after-"+cond)
                ob={**binding,"input_seal":inp["seal"]}
                rec=s.put(f"hybrid-{seed}-{cond.lower()}","evaluator",ob,{"logits.bin":z.astype("<f8",copy=False).tobytes()})
                mem=s.get(rec,"evaluator",ob);validate_hybrid(arr(s.get(inp,"custodian",binding)["input.bin"],768,6),native,typed,cond)
                zs[cond]=arr(mem["logits.bin"],768,2);refs.append({"input":inp,"output":rec});j.add("WORK_COMPLETED",seed=seed,condition=cond,rows=768,seal=rec["seal"])
            scored=[score(zs[c],keys,labels,groups,pairs) for c in CONDITIONS]
            base=scored[0][0];expected=m["baseline"][str(seed)]
            need(base["binary_correct"]==expected["binary_correct"] and base["groups_exact"]==expected["groups_exact"] and base["witnesses"]==expected["witnesses"] and base["per_operator"]==expected["per_operator"] and scored[3][0]["exact"],"baseline")
            margin=[x[3] for x in scored];mi=[d-b-c+a for a,b,c,d in zip(*margin)]
            results[str(seed)]={"metrics":{c:x[0] for c,x in zip(CONDITIONS,scored)},"row_effects":effects([x[1] for x in scored]),"group_effects":effects([x[2] for x in scored]),"margin_interaction":{"mean":sum(mi)/768,"positive":sum(x>0 for x in mi),"negative":sum(x<0 for x in mi),"zero":sum(x==0 for x in mi)}}
            sample("scored")
        need(count==4608 and batches==6 and len(refs)==6,"complete")
        verdicts={h0:"PASS_SCOPED" if all(r["metrics"][c]["exact"] for r in results.values()) else "FAIL_SCOPED" for h0,c in (("H-O","C10"),("H-Q","C01"))}
        partial="MIXED_OR_UNRESOLVED"
        if all(v=="FAIL_SCOPED" for v in verdicts.values()):
            for a,b in (("C10","C01"),("C01","C10")):
                if all(all(r["metrics"][a][k]>r["metrics"][b][k] for k in ("binary_correct","groups_exact")) for r in results.values()):partial=a
        else:partial="NOT_APPLICABLE"
        out=s.put("verification-outcome","verifier",{"rows":9216},{"outcome.json":canonical({"panels":refs,"results":results,"verdicts":verdicts,"partial_advantage":partial})})
        j.add("VERIFICATION_CLOSED",outcome=out["seal"],readout_rows=count,batches=batches)
        j.audit();sample("terminal",True)
        receipt={"status":"COMPLETE_CAUSAL_EXECUTION","readout_rows":count,"batches":batches,"updates":0,"full_model_calls":0,"new_roster":False,"panels":6,"logical_rows":9216,"new_witness_joins":23040,"total_witness_joins":46080,"verdicts":verdicts,"outcome_seal":out["seal"],"journal_sha256":digest(j.path),"samples":len(samples),"peak_rss":max(x[1] for x in samples),"peak_threads":max(x[2] for x in samples)}
        term=s.put("worker-terminal","verifier",{},{"terminal.json":canonical(receipt),"resource.json":canonical(samples)},True)
        print("NSI01_CAUSAL_TERMINAL "+json.dumps({**receipt,"terminal_seal":term["seal"]},sort_keys=True),flush=True)
if __name__=="__main__":main()
