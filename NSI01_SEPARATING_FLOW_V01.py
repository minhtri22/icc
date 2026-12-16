"""CP192 additive scientific flow. Separate exact package and Owner grant required.
Procedural custody, not hostile-code isolation. No grant or live roster at import.
"""
import json,sys,time
from pathlib import Path
import numpy as np
from cc03.evidence import canonical,sha
from cc03.control import Work,Budget
from lc01 import model as lc
import NSI01_MODEL_V01 as n
import NSI01_EVIDENCE_V01 as e
import NSI01_SEPARATING_DATA_V01 as d
import NSI01_SEPARATING_LEARNER_V01 as learner
from NSI01_SCIENTIFIC_FLOW_V02 import Store,Journal,Guard,write_new,runtime,need,disk
from NSI01_QUALIFY_V02 import DetailedWorkerResourceProbe
from threadpoolctl import threadpool_limits

SCI={"mode":"SCIENTIFIC","seeds":[113,227,349],"updates":608,"train":386,"test":764,"wall":1800,"reserve":60,"artifact":64<<20,"terminal_bytes":1<<20}
SYN={**SCI,"mode":"SYNTHETIC","seeds":[907,908,909],"updates":1,"wall":120,"reserve":15,"artifact":32<<20}
ROOT=Path("diagnostics/ICC_F5_NSI01_SEPARATING_CONTRACT_V01")
MANIFEST=Path("NSI01_SEPARATING_MANIFEST_V01.json")
GRANT=Path("NSI01_SEPARATING_GRANT_V01.json")
OPERATOR=Path("NSI01_SEPARATING_OPERATOR_V01.ps1")
SCOPE="ICC_F5_NSI01_SEPARATING_CONTRACT_V01"
PINS={113:"ae7a8d9f5323d9e9a33294945fd21ebd41a24072b95bce8131b2d98672376331",
      227:"605f868d01e65572452af58bc109d91582a1918b3cf33f434c7e29750d8fca93",
      349:"bed3d123d3208a0b77b614e9383707f2433585a93f3e2697b644e0543270f856"}
REQUIRED={"NSI01_SEPARATING_FLOW_V01.py","NSI01_SEPARATING_DATA_V01.py","NSI01_SEPARATING_LEARNER_V01.py",
          "NSI01_MODEL_V01.py","NSI01_EVIDENCE_V01.py","NSI01_SCIENTIFIC_FLOW_V02.py","NSI01_I04_LEARNER_V01.py",
          "NSI01_QUALIFY_V02.py","lc01/qualify_supervised.py","lc01/model.py","lc01/control.py",
          "cc03/reference.py","cc03/forward.py","cc03/evidence.py","cc03/control.py"}
def caps(p):
    runs=2*len(p["seeds"])
    return {"updates":runs*p["updates"],"train_rows":runs*p["updates"]*386,
            "native_rows":2*runs*1150,"score_passes":2*runs,"hard_rows":0,"reference_rows":0}
FULL_LIMITS={**caps(SCI),"acquisitions":6,"snapshots":12,"native_panels":24,"verified_panels":24,
             "core_forward_rows":1421928,"recurrence_transitions":28438560,"bptt_transitions":28162560,
             "derived_witness_joins":64080,"worker_threads":4,"blas_threads":1,"rss_bytes":2<<30,
             "wall_seconds":1800,"terminal_reserve_seconds":60,"artifact_bytes":64<<20,"terminal_bytes":1<<20,
             "unit_train_ns":200000000,"unit_score_ns":2000000000,"retry":0,"invocations":1}
def digest(p):return sha(Path(p).read_bytes())
class SepGuard(Guard):
    def __init__(self,store,journal):
        self.s=store;self.j=journal;self.p=store.p;self.c=caps(self.p)
        self.count={k:0 for k in self.c};self.probe=DetailedWorkerResourceProbe()
        self.samples=0;self.peak_rss=0;self.peak_threads=0
        c=self.c
        self.b=Budget(Work(c["updates"],c["train_rows"],c["native_rows"],c["updates"],c["updates"],
                           c["score_passes"],self.p["artifact"],self.p["wall"]*10**9),
                      Work(artifact_bytes=self.p["terminal_bytes"],active_ns=self.p["reserve"]*10**9),2<<30,4)
def acquisition_complete(profile,store,journal,g,train_recs,common_rec,snapshots,terminals,sources):
    runs=[(s,a) for s in profile["seeds"] for a in d.ARMS];u=profile["updates"]
    need(set(terminals)==set(runs) and set(snapshots)=={(s,a,k) for s,a in runs for k in (0,u)},"acquisition inventory")
    need(g.count["updates"]==caps(profile)["updates"] and g.count["train_rows"]==caps(profile)["train_rows"] and g.count["native_rows"]==0,"acquisition count")
    events=journal.audit()
    for seed,arm in runs:
        tr=train_recs[arm];release=store.get(tr,"custodian",{"arm":arm})
        rd=sha(release["release.json"])
        ev=[r for r in events if r.get("run")==[seed,arm] and r["event"] in ("SNAPSHOT","TRANSITION","ACQ_TERMINAL")]
        need([r["event"] for r in ev]==["SNAPSHOT"]+["TRANSITION"]*u+["SNAPSHOT","ACQ_TERMINAL"],"transition inventory")
        initial,final=[store.get(snapshots[seed,arm,k],"learner",{"run":[seed,arm,k],"train_release":tr["seal"]}) for k in (0,u)]
        term=store.get(terminals[seed,arm],"learner",{"run":[seed,arm],"train_release":tr["seal"]})
        source=sources[seed];ih,fh=sha(initial["parameters.bin"]),sha(final["parameters.bin"])
        need(initial["parameters.bin"][4832:]==final["parameters.bin"][4832:]==source,"closure core")
        need(ev[0]["update"]==0 and ev[-2]["update"]==u and ev[0]["parameter"]==ih and ev[-2]["parameter"]==fh,"snapshot chain")
        need(ev[0]["seal"]==snapshots[seed,arm,0]["seal"] and ev[-2]["seal"]==snapshots[seed,arm,u]["seal"] and ev[-1]["seal"]==terminals[seed,arm]["seal"],"seal chain")
        need(all(json.loads(x["checkpoint.json"])=={"core_source":sha(source),"train_release":rd} for x in (initial,final)),"snapshot provenance")
        last=ih
        for i,r in enumerate(ev[1:-2],1):
            need(r["update"]==i and r["before"]==last and r["train_rows"]==386 and r["train_release"]==rd,"transition chain");last=r["after"]
        expected={"initial":ih,"final":fh,"core_source":sha(source),"train_release":rd,"updates":u,"train_rows":386*u}
        need(last==fh and json.loads(term["terminal.json"])==expected and all(ev[-1].get(k)==v for k,v in expected.items()),"terminal binding")
    for seed in profile["seeds"]:
        cp=[store.get(snapshots[seed,a,0],"learner",{"run":[seed,a,0],"train_release":train_recs[a]["seal"]})["parameters.bin"] for a in d.ARMS]
        need(cp[0]==cp[1],"paired initialization")
    cl=store.put("acquisition-closure","control",{"S":train_recs["S"]["seal"],"N":train_recs["N"]["seal"],"common":common_rec["seal"]},
       {"closure.json":canonical({"journal_sha256":digest(journal.path),"journal_tail":journal.tail,"snapshots":[snapshots[k] for k in snapshots],
                                  "terminals":[terminals[k] for k in terminals],"updates":g.count["updates"],"train_rows":g.count["train_rows"]})})
    journal.add("ACQUISITION_CLOSED",seal=cl["seal"])
    return cl
def adjudicate(metrics,seeds,update):
    need(set(metrics)=={(s,a,k,p) for s in seeds for a in d.ARMS for k in (0,update) for p in (a,"COMMON")},"metric inventory")
    def tr(s,a,k):return metrics[s,a,k,a]["strata"][a]["correct"]==386
    def pr(s,a,k):
        r=metrics[s,a,k,"COMMON"]["strata"]["PRIMARY"]
        return r["correct"]==384 and r["exact_groups"]==48
    sf=all(tr(s,"S",update) and pr(s,"S",update) for s in seeds)
    nt=all(tr(s,"N",update) for s in seeds);nf=all(pr(s,"N",update) for s in seeds)
    acquired=all(not(tr(s,"S",0) and pr(s,"S",0)) for s in seeds)
    if not sf:verdict="FAIL_SCOPED_S_NOT_EXACT"
    elif not nt:verdict="UNRESOLVED_N_ACQUISITION"
    elif nf:verdict="FAIL_SCOPED_SEPARATION_ADVANTAGE_NOT_SHOWN"
    elif not acquired:verdict="UNRESOLVED_S_INITIAL_COMPETENCE"
    else:verdict="PASS_SCOPED_H_SEP"
    return {"verdict":verdict,"S_final_exact":sf,"N_train_exact":nt,"N_primary_exact":nf,"S_acquired":acquired,
            "paired_primary_delta":{str(s):metrics[s,"S",update,"COMMON"]["strata"]["PRIMARY"]["correct"]-metrics[s,"N",update,"COMMON"]["strata"]["PRIMARY"]["correct"] for s in seeds}}
def _execute(p,root,base,sources,admission):
    need((p==SYN and admission=="SYNTHETIC_ONLY") or (p==SCI and admission==_live and _live is not None),"admission")
    s=Store(root,p,base);j=Journal(s);g=SepGuard(s,j);g.sample("start")
    private={a:d.encode_private(a,p["mode"]) for a in ("S","N","COMMON")}
    d.verify_split(private,p["mode"])
    sealed={a:s.put("custody-"+a,"custodian",{"partition":a},b) for a,b in private.items()}
    tr={a:s.put("train-release-"+a,"custodian",{"arm":a},d.release(private[a])) for a in d.ARMS}
    releases={a:s.get(tr[a],"custodian",{"arm":a}) for a in d.ARMS}
    need(all(releases[a]==d.release(s.get(sealed[a],"custodian",{"partition":a})) for a in d.ARMS),"release custody")
    for a in d.ARMS:j.add("TRAIN_RELEASED",arm=a,seal=tr[a]["seal"])
    snapshots={};terms={}
    for seed in p["seeds"]:
        for arm in d.ARMS:
            rel=releases[arm];ts=tr[arm]["seal"]
            def emit(kind,u,raw,details):
                run=[seed,arm]
                if kind=="snapshot":
                    key=(seed,arm,u);need(key not in snapshots,"duplicate snapshot")
                    rec=s.put(f"snapshot-{seed}-{arm}-{u}","learner",{"run":[seed,arm,u],"train_release":ts},
                              {"parameters.bin":raw,"checkpoint.json":canonical(details)})
                    snapshots[key]=rec;j.add("SNAPSHOT",run=run,update=u,parameter=sha(raw),seal=rec["seal"])
                elif kind=="transition":j.add("TRANSITION",run=run,update=u,**details)
                elif kind=="terminal":
                    need((seed,arm) not in terms,"duplicate terminal")
                    rec=s.put(f"acquisition-{seed}-{arm}","learner",{"run":run,"train_release":ts},{"terminal.json":canonical(details)})
                    terms[seed,arm]=rec;j.add("ACQ_TERMINAL",run=run,seal=rec["seal"],**details)
                else:raise ValueError("event")
            learner.acquire(seed,sources[seed],rel["tokens.bin"],rel["labels.bin"],json.loads(rel["release.json"]),p["updates"],emit,
                            lambda i,fn:g.run("train_rows",386,fn,[seed,arm,i]))
    cl=acquisition_complete(p,s,j,g,tr,sealed["COMMON"],snapshots,terms,sources)
    common=s.get(sealed["COMMON"],"custodian",{"partition":"COMMON"})
    rel=s.put("test-release","custodian",{"closure":cl["seal"],"custody":sealed["COMMON"]["seal"]},{"tokens.bin":common["tokens.bin"]})
    j.add("TEST_RELEASED",seal=rel["seal"],closure=cl["seal"])
    test=s.get(rel,"custodian",{"closure":cl["seal"],"custody":sealed["COMMON"]["seal"]})["tokens.bin"]
    metrics={};verified=[];joins=0
    for seed in p["seeds"]:
        for arm in d.ARMS:
            for u in (0,p["updates"]):
                cp=s.get(snapshots[seed,arm,u],"learner",{"run":[seed,arm,u],"train_release":tr[arm]["seal"]})["parameters.bin"]
                t,c=n.decode(cp);ids=np.frombuffer(releases[arm]["tokens.bin"]+test,dtype=np.uint8).reshape(1150,20)
                z,route,latent=g.run("native_rows",1150,lambda:n.predict(t,c,ids),[seed,arm,u])
                need(n.checkpoint(t,c)==cp,"evaluator mutation")
                for part,sl,release in ((arm,slice(0,386),tr[arm]),("COMMON",slice(386,None),rel)):
                    bind={"run":[seed,arm,u],"partition":part,"checkpoint":snapshots[seed,arm,u]["seal"],
                          "closure":cl["seal"],"release":release["seal"],"inputs":sha(ids[sl].tobytes())}
                    nr=s.put(f"native-{seed}-{arm}-{u}-{part}","evaluator",bind,e.observed_member(ids[sl],z[sl],route[sl],latent[sl]))
                    pr=s.get(sealed[part],"custodian",{"partition":part})
                    result=d.score(part,pr,s.get(nr,"evaluator",bind),p["mode"])
                    key=(seed,arm,u,part);need(key not in metrics,"duplicate metric");metrics[key]=result;joins+=result["joins"]
                    verified.append(s.put(f"verified-{seed}-{arm}-{u}-{part}","verifier",{"native":nr["seal"],"custody":sealed[part]["seal"]},{"metrics.json":canonical(result)}))
    need(g.count==caps(p) and len(verified)==24 and joins==64080,"work/verification totals")
    decision=adjudicate(metrics,p["seeds"],p["updates"])
    if p==SYN:decision={"synthetic_branch_only":decision,"scientific_verdict":"NOT_ADJUDICATED"}
    outcome=s.put("verification-outcome","verifier",{"closure":cl["seal"],"test_release":rel["seal"]},
                  {"outcome.json":canonical({"mode":p["mode"],"panels":verified,"decision":decision,"joins":joins})})
    j.add("VERIFICATION_CLOSED",outcome=outcome["seal"],counts=g.count);events=j.audit()
    need(sum(r["event"]=="WORK_RESERVED" for r in events)==sum(r["event"]=="WORK_COMPLETED" for r in events)==g.c["updates"]+g.c["score_passes"],"work journal")
    g.sample("terminal",terminal=True);g.b.begin_cleanup()
    need(g.b.observe(Work(),True,g.peak_rss,g.peak_threads,disk(root),0) and g.b.status(True)=="COMPLETE","budget closure")
    receipt={"mode":p["mode"],"counts":g.count,"snapshots":len(snapshots),"acquisitions":len(terms),"verified_panels":len(verified),
             "joins":joins,"decision":decision,"journal_sha256":digest(j.path),"journal_tail":j.tail,
             "closure":cl["seal"],"test_release":rel["seal"],"outcome":outcome["seal"],"peak_rss_bytes":g.peak_rss,
             "peak_threads":g.peak_threads,"samples":g.samples,"artifact_bytes_before_terminal":disk(root)}
    s.put("worker-terminal","control",{"journal":receipt["journal_sha256"]},{"terminal.json":canonical(receipt)},terminal=True)
    need(disk(root)<=p["artifact"],"terminal cap")
    return receipt
_live=None
def run_scientific(manifest_sha,grant_sha,operator_sha):
    global _live
    if not all(x.is_file() for x in (MANIFEST,GRANT,OPERATOR)):
        raise PermissionError("exact successor package and separate Owner grant required")
    need(_live is None and digest(MANIFEST)==manifest_sha and digest(GRANT)==grant_sha and digest(OPERATOR)==operator_sha,"package digest")
    m=json.loads(MANIFEST.read_bytes())
    need(m["schema"]=="icc-nsi01-separating-proposal/1" and m["operation"]==SCOPE and m["profile"]==SCI and m["limits"]==FULL_LIMITS and m["scientific_execution_authorized"] is False,"exact proposal")
    need(set(m["source"])==REQUIRED and all(digest(f)==h for f,h in m["source"].items()),"source pins")
    need(json.loads(GRANT.read_bytes())=={"schema":"icc-nsi01-separating-grant/1","operation":SCOPE,"decision":"OWNER_APPROVED",
         "manifest_sha256":manifest_sha,"operator_sha256":operator_sha,"roster":True,"train":True,
         "test_after_acquisition_closure":True,"invocations":1,"retry":0},"grant binding")
    with threadpool_limits(limits=1):
        rt=runtime(m)
        sources={}
        for seed,pin in PINS.items():
            raw=(Path("diagnostics/LC01_TRUSTED_ACQUISITION_V02")/f"checkpoint-B-{seed}-1000"/"parameters.bin").read_bytes()
            need(len(raw)==2448 and sha(raw)==pin,"frozen source");sources[seed]=raw
        ROOT.mkdir(exist_ok=False)
        lock={"manifest_sha256":manifest_sha,"grant_sha256":grant_sha,"operator_sha256":operator_sha,"retry":0}
        write_new(ROOT/"one-shot.lock",canonical(lock));_live=sha(canonical(lock))
        return _execute(SCI,ROOT,{**lock,"runtime":sha(canonical(rt))},sources,_live)
def run_fixture(root):
    root=Path(root)
    need(root.parent.resolve()==Path("diagnostics").resolve() and root.name.startswith("NSI01-SEPARATING-QA-") and root.is_dir() and not any(root.iterdir()),"fixture root")
    with threadpool_limits(limits=1):
        sources={seed:lc.checkpoint_bytes("B",lc.initialize("B",seed+100)) for seed in SYN["seeds"]}
        return _execute(SYN,root,{"fixture":"NON_SCIENTIFIC_NOP_GRAMMAR"},sources,"SYNTHETIC_ONLY")
if __name__=="__main__":
    if len(sys.argv)!=4:raise PermissionError("exact successor grant arguments required")
    print(json.dumps(run_scientific(*sys.argv[1:]),sort_keys=True))
