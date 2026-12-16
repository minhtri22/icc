"""V02 archive schema compatibility successor. V01 consumed; separate Owner grant required."""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","BLIS_NUM_THREADS","PYTHONDONTWRITEBYTECODE"):os.environ[k]="1"
import sys,json,time,itertools,collections
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
import NSI01_MODEL_V01 as n
import NSI01_EVIDENCE_V01 as e
import NSI01_ENDPOINT_CREDIT_V01 as credit
from NSI01_CAUSAL_RUNNER_V01 import sealed,arr
from NSI01_SCIENTIFIC_FLOW_V02 import Store,Journal,runtime,disk,digest,h,need,DetailedWorkerResourceProbe,verify_hard
from cc03.evidence import canonical,sha

MANIFEST="NSI01_ENDPOINT_CREDIT_MANIFEST_V02.json"
OPERATOR="NSI01_ENDPOINT_CREDIT_OPERATOR_V02.ps1"
GRANT="NSI01_ENDPOINT_CREDIT_GRANT_V02.json"
ROOT="diagnostics/ICC_F5_NSI01_ENDPOINT_CREDIT_V02"
OPERATION="ICC_F5_NSI01_TRAIN_ENDPOINT_CREDIT_OBSERVABILITY"
SCOPE="TRAIN_ENDPOINT_CREDIT_ONLY"
ROSTER=tuple((s,u) for s in (113,227,349) for u in (0,608))
LIMITS={"panels":6,"encoder_rows":2304,"core_forward_rows":2304,"local_diagnostic_rows":2304,"local_reference_rows":2304,"split_rows":6912,"reference_rows":2304,"recurrent_row_time":184320,"updates":0,"test_rows":0,"invocations":1,"retry":0}
def grant_contract(m,msha,opsha):
    return {"schema":"icc-nsi01-endpoint-credit-grant/2","operation":OPERATION,"decision":"OWNER_APPROVED","manifest_sha256":msha,"operator_sha256":opsha,"design_commit":m["design_commit"],"scope":SCOPE,**LIMITS,"train":False,"new_roster":False}
def metric_parity(keys,ids,obs,stored,bits,reason):
    scored=e.score_panel("TRAIN",keys,ids.tobytes(),obs,None if bits is None else bits.tolist())
    need(json.loads(canonical(scored))==stored,reason)
def reconstruct(z,uv,a):
    return credit.fp(np.column_stack((z,uv,a)))
def load(m):
    old=Path(m["consumed_v01"]["terminal_path"])
    need(digest(old)==m["consumed_v01"]["terminal_sha256"],"consumed V01 terminal pin")
    v01=json.loads(old.read_bytes())
    need(v01["one_shot_consumed"] and not v01["retry_authorized"] and v01["status"]=="HOLD_TECHNICAL","V01 settlement")
    root=Path(m["parent_root"]);need(digest(root/"operator-terminal.json")==m["parent_terminal"] and digest("NSI01_SCIENTIFIC_MANIFEST_V02.json")==m["parent_manifest"],"parent pins")
    terminal=json.loads((root/"operator-terminal.json").read_bytes());need(terminal["status"]=="COMPLETE_SCIENTIFIC_EXECUTION" and terminal["exit_code"]==0 and terminal["one_shot_consumed"] and not terminal["retry_authorized"],"parent terminal")
    def authority(b):need(b["manifest"]==m["parent_manifest"] and b["grant"]==m["parent_grant"],"parent authority")
    ps=m["parent_seals"]
    cl,cb=sealed(root,"acquisition-closure",ps["acquisition-closure"],"control");authority(cb)
    vo,vb=sealed(root,"verification-outcome",ps["verification-outcome"],"verifier");authority(vb)
    need(sha(cl["closure.json"])==m["closure_member"] and sha(vo["outcome.json"])==m["outcome_member"],"parent members")
    snapshots={x["name"]:x["seal"] for x in json.loads(cl["closure.json"])["snapshots"]}
    verified={x["name"]:x for x in json.loads(vo["outcome.json"])["panels"]}
    cu,cb=sealed(root,"custody-train",m["custody"],"custodian");authority(cb)
    re,rb=sealed(root,"train-release",ps["train-release"],"custodian");authority(rb)
    need(cb["partition"]==rb["partition"]=="TRAIN" and rb["custody"]==m["custody"] and all(sha(cu[k])==v for k,v in m["custody_members"].items()),"TRAIN custody")
    need(sha(re["release.json"])==m["release_member"] and all(cu[k]==re[k] for k in ("tokens.bin","labels.bin")),"TRAIN release")
    ids,y,_=n.train_arrays(re["tokens.bin"],re["labels.bin"],json.loads(re["release.json"]))
    keys=[tuple(k) for k in json.loads(cu["keys.json"])]
    need(len(keys)==len(set(keys))==384 and all(e.parse_key(k)==k and (k[1]^k[2])==1 for k in keys) and bytes(y)==bytes(e.oracle(k) for k in keys) and ids.tobytes()==b"".join(e.token_ids(k) for k in keys),"TRAIN keys/labels")
    records=[]
    for seed,u in ROSTER:
        p=m["panels"][f"{seed}-{u}"];sn=f"snapshot-{seed}-I-{u}";nn=f"native-{seed}-I-{u}-train";vn=f"verified-{seed}-I-{u}-train"
        need(snapshots[sn]==p["snapshot"] and verified[vn]["seal"]==p["verified"] and verified[vn]["binding"]["native"]==p["native"],"panel roster")
        sm,sb=sealed(root,sn,p["snapshot"],"learner");nm,nb=sealed(root,nn,p["native"],"evaluator");vm,vb=sealed(root,vn,p["verified"],"verifier")
        for b in (sb,nb,vb):authority(b)
        need(sb["run"]==nb["run"]==[seed,"I",u] and sb["train_release"]==nb["release"]==ps["train-release"] and nb["partition"]=="TRAIN" and nb["checkpoint"]==p["snapshot"] and nb["closure"]==ps["acquisition-closure"] and nb["inputs"]==sha(cu["tokens.bin"]) and nm["tokens.bin"]==cu["tokens.bin"],"panel binding")
        need(vb==verified[vn]["binding"] and vb["native"]==p["native"] and vb["custody"]==m["custody"] and vb["hard"]==p["hard"],"verifier binding")
        need((u==0)==(p["hard"] is None),"endpoint hard schema")
        raw=sm["parameters.bin"];obs=nm["observed.bin"]
        core=Path(m["historical_root"],f"checkpoint-B-{seed}-1000","parameters.bin").read_bytes()
        need(len(raw)==7280 and sha(raw)==p["parameters"] and sha(obs)==p["observed"] and sha(core)==m["cores"][str(seed)] and raw[4832:]==core,"exact bytes")
        stored=json.loads(vm["metrics.json"]);need([stored["binary_correct"],stored["groups_exact"]]==p["baseline"],"baseline")
        bits=None
        observed=arr(obs,384,20)
        if u==608:
            hm,hb=sealed(root,f"hard-{seed}-I-train",p["hard"],"evaluator");authority(hb)
            need(hb=={**nb,"native":p["native"]},"hard panel binding")
            bits=verify_hard(observed[:,4:],hm)
            need(bits.shape==(384,) and np.isin(bits,(-1,0,1)).all(),"hard bits")
            bits.flags.writeable=False
        need(stored["hard_correct"]==p["hard_correct"],"archived hard metric pin")
        metric_parity(keys,ids,obs,stored,bits,"inherited score parity")
        # Exercise the same reconstructed-native comparison as the worker, without forward calls.
        metric_parity(keys,ids,reconstruct(observed[:,:2],observed[:,2:4],observed[:,4:]),stored,bits,"archived reconstructed TRAIN metric parity")
        records.append((seed,u,raw,observed,stored,bits))
    return ids,y,keys,records
def strata(keys,y,z,vals):
    correct=z[np.arange(len(y)),y]>z[np.arange(len(y)),1-y];groups={}
    for i,(q,l,r,x,v) in enumerate(keys):groups.setdefault((q,l,r,x&~((1<<l)|(1<<r))),[]).append(i)
    exact=np.zeros(len(y),bool)
    for g in groups.values():exact[g]=correct[g].all()
    use={k:np.flatnonzero(v).tolist() for k,v in (("correct",correct),("incorrect",~correct),("exact_group",exact),("inexact_group",~exact))}
    for f in ("selected","swap","operator"):
        pairs=[(i,j) for i,j in itertools.combinations(range(len(keys)),2) if y[i]!=y[j] and e.classify(keys[i],keys[j])==f]
        need(len(pairs)==dict(selected=192,swap=64,operator=192)[f],"TRAIN witness")
        use[f]=[i for p in pairs for i in p]
    return {k:{"endpoint_memberships":len(ix),"unique_rows":len(set(ix)),"metrics":{name:credit.describe(v[ix]) for name,v in vals.items()}} for k,ix in use.items()}
def summarize_pair(a,b):
    need(set(a)==set(b),"paired keys")
    return {k:credit.describe(b[k]-a[k]) for k in a}
def main():
    need(len(sys.argv) in (3,5),"usage");mode,msha=sys.argv[1:3];need(mode in ("preflight","execute") and digest(MANIFEST)==msha,"manifest")
    m=json.loads(Path(MANIFEST).read_bytes());need(m["scientific_execution_authorized"] is False and m["limits"]==LIMITS and m["profile"]=={"mode":"ENDPOINT_CREDIT_ONLY","wall":120,"reserve":15,"artifact":32<<20,"terminal_bytes":1<<20},"scope")
    for f,pin in m["source"].items():need(digest(f)==pin,"source pin "+f)
    root=Path(ROOT)
    if mode=="preflight":
        need(len(sys.argv)==3 and not root.exists() and not Path(GRANT).exists(),"unreserved")
        with threadpool_limits(limits=1):runtime(m);ids,y,keys,records=load(m)
        print(json.dumps({"status":"ENDPOINT_CREDIT_V02_STATIC_CUSTODY_PASS","panels":len(records),"hard_panels":sum(x[5] is not None for x in records),"hard_correct":[x[4]["hard_correct"] for x in records],"encoder_rows":0,"updates":0}),flush=True);return
    need(len(sys.argv)==5 and sys.argv[3]==ROOT,"output root")
    grant_sha=sys.argv[4];opsha=digest(OPERATOR)
    need(digest(GRANT)==grant_sha and json.loads(Path(GRANT).read_bytes())==grant_contract(m,msha,opsha),"Owner grant")
    lock=json.loads((root/"one-shot.lock").read_bytes())
    need(lock["admission"]=="OWNER_ADMITTED_ENDPOINT_CREDIT_ONE_SHOT" and lock["manifest_sha256"]==msha and lock["grant_sha256"]==grant_sha and lock["operator_sha256"]==opsha and lock["scope"]==SCOPE and lock["retry"]==0 and not (root/"journal.jsonl").exists(),"reservation")
    with threadpool_limits(limits=1):
        rt=runtime(m);s=Store(root,m["profile"],{"manifest":msha,"grant":grant_sha,"runtime":h(rt),"parent_terminal":m["parent_terminal"]});j=Journal(s);probe=DetailedWorkerResourceProbe();samples=[]
        def sample(stage,terminal=False):
            r,t,ch=probe.read_detail();elapsed=time.monotonic_ns()-s.start
            need(0<=r<=2<<30 and t is not None and 0<t<=4 and not ch,"resource")
            need(elapsed<(120 if terminal else 105)*10**9 and disk(root)<=(32<<20)-(0 if terminal else 1<<20),"budget")
            samples.append([stage,r,t,elapsed,disk(root)])
        sample("start");ids,y,keys,records=load(m);refs=[];results={};paired={};prior={};rawbytes=0
        for seed,u,raw,obs,stored,bits in records:
            need(len(refs)<6,"panel budget");sample("before-panel")
            p=m["panels"][f"{seed}-{u}"];b={"seed":seed,"update":u,"arm":"I","partition":"TRAIN","rows":384,"snapshot":p["snapshot"],"native":p["native"],"verified":p["verified"],"hard":p["hard"],"keys":m["custody_members"]["keys.json"],"release":m["parent_seals"]["train-release"]}
            desc=s.put(f"descriptor-{seed}-{u}","custodian",b,{"descriptor.json":canonical({"fields":credit.FIELDS,"blocks":["X","L","Q"],"shared_order":["W_e","W_h","b_h"],"dtype":"<f8","row_order":"sealed TRAIN","batch_scale":384})})
            j.add("WORK_RESERVED",seed=seed,update=u,rows=384,descriptor=desc["seal"],recurrent_row_time=30720)
            t,c=n.decode(raw)
            for v in (*t.values(),*c.values()):v.flags.writeable=False
            payload,parity=credit.observe(t,c,ids,y,obs)
            need(n.checkpoint(t,c)==raw,"immutable checkpoint")
            rawbytes+=sum(map(len,payload.values()));need(rawbytes<=31217664,"raw budget")
            rec=s.put(f"credit-{seed}-{u}","evaluator",{**b,"descriptor":desc["seal"]},payload)
            read=s.get(rec,"evaluator",{**b,"descriptor":desc["seal"]})
            summary,vals=credit.metrics(read,t,c,y)
            z=credit.unpack(read,384)["local.bin"][:,16:18]
            metric_parity(keys,ids,reconstruct(z,credit.unpack(read,384)["local.bin"][:,18:20],credit.unpack(read,384)["local.bin"][:,:16]),stored,bits,"reconstructed TRAIN metric parity")
            summary.update(parity=parity,baseline=stored,strata=strata(keys,y,z,vals))
            # Seal each panel summary separately to bound memory and file size.
            out=s.put(f"verified-credit-{seed}-{u}","verifier",{**b,"credit":rec["seal"]},{"metrics.json":canonical(summary)})
            results[f"{seed}-{u}"]={"summary_seal":out["seal"],"cancellation":summary["cancellation"],"parity":parity,"baseline":stored}
            if u==0:prior[seed]=vals
            else:paired[str(seed)]=summarize_pair(prior.pop(seed),vals)
            refs.append({"descriptor":desc,"credit":rec,"verified":out});j.add("WORK_COMPLETED",seed=seed,update=u,rows=384,seal=rec["seal"]);sample("after-panel")
        need(len(refs)==6 and not prior and rawbytes==31217664,"complete raw payload")
        outcome=s.put("verification-outcome","verifier",{"panels":6},{"outcome.json":canonical({"panels":refs,"results":results,"paired":paired,"historical_origin":"UNRESOLVED"})})
        j.add("VERIFICATION_CLOSED",outcome=outcome["seal"],raw_bytes=rawbytes);j.audit();sample("terminal",True)
        receipt={"status":"COMPLETE_ENDPOINT_CREDIT_EXECUTION",**LIMITS,"new_roster":False,"raw_bytes":rawbytes,"historical_origin":"UNRESOLVED","outcome_seal":outcome["seal"],"journal_sha256":digest(j.path),"samples":len(samples),"peak_rss":max(x[1] for x in samples),"peak_threads":max(x[2] for x in samples)}
        term=s.put("worker-terminal","verifier",{},{"terminal.json":canonical(receipt),"resource.json":canonical(samples)},True)
        print("NSI01_ENDPOINT_CREDIT_TERMINAL "+json.dumps({**receipt,"terminal_seal":term["seal"]},sort_keys=True),flush=True)
if __name__=="__main__":main()
