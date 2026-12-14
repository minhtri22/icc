"""CP152 factorial orchestration; inherit CP150 readout, custody and scoring."""
import NSI01_CAUSAL_RUNNER_V01 as p
from NSI01_COUPLED_ROUTING_V01 import ALL,NEW,route,make_input,verify_input,factorial
import sys,json,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
from NSI01_CAUSAL_READOUT_V01 import readout
from NSI01_SCIENTIFIC_FLOW_V02 import Store,Journal,runtime,disk,digest,h,need,DetailedWorkerResourceProbe
from cc03.evidence import canonical,sha

MANIFEST="NSI01_COUPLED_MANIFEST_V01.json"
OPERATOR="NSI01_COUPLED_OPERATOR_V01.ps1"
GRANT="NSI01_COUPLED_GRANT_V01.json"
ROOT="diagnostics/ICC_F5_NSI01_COUPLED_V01"
OPERATION="ICC_F5_NSI01_COUPLED_SEMANTIC_FORMATION"
SCOPE="XLQ_FOUR_MISSING_CELLS"
LIMITS={"readout_rows":9216,"batches":12,"mixed_route_rows":4608,"audit_route_rows":4608,"rho_rows":4608,"updates":0,"full_model_calls":0,"invocations":1,"retry":0}
INHERITED={"D000":"C00","D001":"C01","D110":"C10","D111":"C11"}

def grant_contract(m,msha,opsha):
    return {"schema":"icc-nsi01-coupled-grant/1","operation":OPERATION,"decision":"OWNER_APPROVED","manifest_sha256":msha,"operator_sha256":opsha,"design_commit":m["design_commit"],"scope":SCOPE,"readout_rows":9216,"batches":12,"mixed_route_rows":4608,"audit_route_rows":4608,"rho_rows":4608,"train":False,"new_roster":False,"retry":0,"invocations":1}

def load(m):
    need(digest(p.MANIFEST)==m["causal_manifest"],"CP150 manifest")
    old=json.loads(Path(p.MANIFEST).read_bytes());keys,labels,data=p.load(old)
    root=Path(p.ROOT)
    terminal=json.loads((root/"operator-terminal.json").read_bytes())
    need(digest(root/"operator-terminal.json")==m["causal_terminal"] and terminal["status"]=="COMPLETE_CAUSAL_EXECUTION" and terminal["exit_code"]==0 and terminal["one_shot_consumed"] and not terminal["retry_authorized"],"CP150 terminal")
    need(digest(root/"journal.jsonl")==m["causal_journal"]==terminal["journal_sha256"],"CP150 journal")
    need(terminal["worker"]["outcome_seal"]==m["causal_outcome"],"CP150 outcome link")
    o,_=p.sealed(root,"verification-outcome",m["causal_outcome"],"verifier")
    need(sha(o["outcome.json"])==m["causal_outcome_member"],"CP150 outcome member")
    out=json.loads(o["outcome.json"]);need(len(out["panels"])==6 and out["verdicts"]=={"H-O":"FAIL_SCOPED","H-Q":"FAIL_SCOPED"},"CP150 verdicts")
    inherited={}
    for panel in out["panels"]:
        i=panel["input"];r=panel["output"];b=i["binding"];seed=b["seed"];cond=b["condition"]
        need(seed in p.SEEDS and cond in ("C10","C01") and (seed,cond) not in inherited,"CP150 roster")
        pin=old["seeds"][str(seed)]
        need(b["core"]==pin["core"] and b["native"]==pin["native"] and b["reference"]==pin["ref_output"] and b["keys"]==old["custody_members"]["keys.json"] and b["grant"]==terminal["grant_sha256"] and b["manifest"]==m["causal_manifest"],"CP150 binding")
        im,ib=p.sealed(root,i["name"],i["seal"],"custodian");om,ob=p.sealed(root,r["name"],r["seal"],"evaluator")
        need(ib==b and ob==r["binding"]=={**b,"input_seal":i["seal"]},"CP150 paired binding")
        raw,nf,tf,z00,z11=data[seed]
        p.validate_hybrid(p.arr(im["input.bin"],768,6),nf,tf,cond)
        inherited[seed,cond]=p.arr(om["logits.bin"],768,2)
    groups,pairs=p.layout(keys,labels);result={}
    for seed in p.SEEDS:
        ro=old["seeds"][str(seed)];base=Path(old["parent_root"])
        n,nb=p.sealed(base,f"native-{seed}-I-608-test",ro["native"],"evaluator")
        ri,rib=p.sealed(base,f"reference-input-{seed}",ro["ref_input"],"custodian")
        ids=p.map_reference(keys,[tuple(k) for k in json.loads(ri["keys.json"])])
        nat=p.arr(n["observed.bin"],768,20)[:,4:20];typed=p.arr(ri["typed.bin"],576,16)[ids]
        raw=Path(old["historical_root"],f"checkpoint-B-{seed}-1000","parameters.bin").read_bytes()
        rd,nf,tf,z00,z11=data[seed]
        need(sha(raw)==ro["core"] and raw[128:]==rd,"core identity")
        zs={"D000":z00,"D001":inherited[seed,"C01"],"D110":inherited[seed,"C10"],"D111":z11}
        for d,c in INHERITED.items():
            need(p.score(zs[d],keys,labels,groups,pairs)[0]==out["results"][str(seed)]["metrics"][c],"inherited metric")
        result[seed]=(raw,nat,typed,nf[:,:2],tf[:,:2],zs)
    return old,keys,labels,groups,pairs,result

def priority(results,a,b):
    for x,y in ((a,b),(b,a)):
        if all(all(r["metrics"][x][k]>r["metrics"][y][k] for k in ("binary_correct","groups_exact")) and all(r["metrics"][x]["witnesses"][k][3]>=r["metrics"][y]["witnesses"][k][3] for k in ("swap","one_role")) for r in results.values()):return x
    return "MIXED_OR_UNRESOLVED"

def main():
    need(len(sys.argv) in (3,5),"usage")
    mode,msha=sys.argv[1:3];need(mode in ("preflight","execute") and digest(MANIFEST)==msha,"manifest")
    m=json.loads(Path(MANIFEST).read_bytes());need(m["scientific_execution_authorized"] is False and m["limits"]==LIMITS,"scope")
    for f,pin in m["source"].items():need(digest(f)==pin,"source pin "+f)
    root=Path(ROOT)
    if mode=="preflight":
        need(len(sys.argv)==3 and not root.exists() and not Path(GRANT).exists(),"unreserved")
        # Custody and inherited scoring only; no prospective routing or readout.
        with threadpool_limits(limits=1):runtime(m);old,keys,labels,groups,pairs,data=load(m)
        print(json.dumps({"status":"COUPLED_STATIC_CUSTODY_PASS","seeds":len(data),"matched_rows":len(keys)*len(data),"readout_rows":0,"mixed_route_rows":0,"updates":0}),flush=True);return
    need(len(sys.argv)==5 and sys.argv[3]==ROOT,"output path")
    grant_sha=sys.argv[4];opsha=digest(OPERATOR)
    need(digest(GRANT)==grant_sha and json.loads(Path(GRANT).read_bytes())==grant_contract(m,msha,opsha),"Owner grant")
    lock=json.loads((root/"one-shot.lock").read_bytes())
    need(lock["admission"]=="OWNER_ADMITTED_COUPLED_ONE_SHOT" and lock["manifest_sha256"]==msha and lock["grant_sha256"]==grant_sha and lock["operator_sha256"]==opsha and lock["scope"]==SCOPE and lock["retry"]==0 and not (root/"journal.jsonl").exists(),"reservation")
    with threadpool_limits(limits=1):
        rt=runtime(m);s=Store(root,m["profile"],{"manifest":msha,"grant":grant_sha,"runtime":h(rt),"parent_terminal":m["causal_terminal"]});j=Journal(s);probe=DetailedWorkerResourceProbe()
        samples=[];count=0;batches=0;mixed=0;audit=0;rho=0
        def sample(stage,terminal=False):
            r,t,ch=probe.read_detail();elapsed=time.monotonic_ns()-s.start
            need(0<=r<=2<<30 and t is not None and 0<t<=4 and not ch,"resource")
            need(elapsed<(120 if terminal else 105)*10**9 and disk(root)<=(8<<20)-(0 if terminal else 1<<20),"budget")
            samples.append([stage,r,t,elapsed])
        sample("start");old,keys,labels,groups,pairs,data=load(m);results={};refs=[];route_refs=[]
        for seed in p.SEEDS:
            raw,n,t,nr,tr,zs=data[seed];pin=old["seeds"][str(seed)]
            base={"seed":seed,"rows":768,"core":pin["core"],"native":pin["native"],"typed_input":pin["ref_input"],"reference":pin["ref_output"],"keys":old["custody_members"]["keys.json"]}
            need(mixed+1536<=4608 and audit+1536<=4608 and rho+1536<=4608,"routing budget")
            sample("before-route");j.add("ROUTE_RESERVED",seed=seed,mixed_rows=1536,audit_rows=1536,rho_rows=1536)
            routes,parity=route(raw,n,t,nr,tr);mixed+=1536;audit+=1536;rho+=1536
            route_records={}
            for k in ("01","10"):
                b={**base,"value_role":k}
                r=s.put(f"route-{seed}-{k}","custodian",b,{"routes.bin":routes[k].astype("<f8",copy=False).tobytes()})
                v=p.arr(s.get(r,"custodian",b)["routes.bin"],768,2);need(v.tobytes()==routes[k].tobytes(),"route seal readback")
                route_records[k]=(r,b,v);route_refs.append(r)
            j.add("ROUTE_COMPLETED",seed=seed,mixed_rows=1536,audit_rows=1536,rho_rows=1536,seals=[route_records[k][0]["seal"] for k in ("01","10")],parity=parity);sample("after-route")
            for cond in NEW:
                rr,rb,pair=route_records[cond[1:3]];f=make_input(cond,pair,n,t)
                b={**base,"condition":cond,"route_seal":rr["seal"]}
                inp=s.put(f"input-{seed}-{cond.lower()}","custodian",b,{"input.bin":f.astype("<f8",copy=False).tobytes()})
                f=p.arr(s.get(inp,"custodian",b)["input.bin"],768,6);verify_input(cond,f,pair,n,t)
                need(count+768<=9216 and batches<12,"readout budget");sample("before-"+cond)
                j.add("WORK_RESERVED",seed=seed,condition=cond,rows=768,input_seal=inp["seal"])
                z=readout(raw[128:],f);count+=768;batches+=1;sample("after-"+cond)
                ob={**b,"input_seal":inp["seal"]}
                rec=s.put(f"hybrid-{seed}-{cond.lower()}","evaluator",ob,{"logits.bin":z.astype("<f8",copy=False).tobytes()})
                zs[cond]=p.arr(s.get(rec,"evaluator",ob)["logits.bin"],768,2)
                verify_input(cond,p.arr(s.get(inp,"custodian",b)["input.bin"],768,6),p.arr(s.get(rr,"custodian",rb)["routes.bin"],768,2),n,t)
                refs.append({"input":inp,"output":rec});j.add("WORK_COMPLETED",seed=seed,condition=cond,rows=768,seal=rec["seal"])
            sc={c:p.score(zs[c],keys,labels,groups,pairs) for c in ALL}
            results[str(seed)]={"metrics":{c:x[0] for c,x in sc.items()},"row_effects":factorial({c:x[1] for c,x in sc.items()},True),"group_effects":factorial({c:x[2] for c,x in sc.items()},True),"margin_effects":factorial({c:x[3] for c,x in sc.items()},False),"route_parity":parity};sample("scored")
        need((count,batches,mixed,audit,rho,len(refs),len(route_refs))==(9216,12,4608,4608,4608,12,6),"complete")
        verdicts={k:"PASS_SCOPED" if all(r["metrics"][c]["exact"] for r in results.values()) else "FAIL_SCOPED" for k,c in (("H-X0","D100"),("H-L0","D010"),("H-X1","D101"),("H-L1","D011"))}
        out=s.put("verification-outcome","verifier",{"rows":18432},{"outcome.json":canonical({"panels":refs,"routes":route_refs,"results":results,"verdicts":verdicts,"priority":{"native_q":priority(results,"D100","D010"),"typed_q":priority(results,"D101","D011")}})})
        j.add("VERIFICATION_CLOSED",outcome=out["seal"],readout_rows=count,batches=batches,mixed_route_rows=mixed,audit_route_rows=audit,rho_rows=rho);j.audit();sample("terminal",True)
        receipt={"status":"COMPLETE_COUPLED_EXECUTION","readout_rows":count,"batches":batches,"mixed_route_rows":mixed,"audit_route_rows":audit,"rho_rows":rho,"updates":0,"full_model_calls":0,"new_roster":False,"panels":12,"logical_rows":18432,"new_witness_joins":46080,"total_witness_joins":92160,"verdicts":verdicts,"outcome_seal":out["seal"],"journal_sha256":digest(j.path),"samples":len(samples),"peak_rss":max(x[1] for x in samples),"peak_threads":max(x[2] for x in samples)}
        term=s.put("worker-terminal","verifier",{},{"terminal.json":canonical(receipt),"resource.json":canonical(samples)},True)
        print("NSI01_COUPLED_TERMINAL "+json.dumps({**receipt,"terminal_seal":term["seal"]},sort_keys=True),flush=True)
if __name__=="__main__":main()
