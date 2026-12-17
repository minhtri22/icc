"""Science-first continuation of CP192, distinct V02 attempt. No V01 mutation.
Preserves exact S/N learner, data, closure and adjudication; only timing control changes.
"""
import json, sys, time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
from cc03.evidence import canonical, sha
import NSI01_MODEL_V01 as n
import NSI01_EVIDENCE_V01 as e
import NSI01_SEPARATING_DATA_V01 as d
import NSI01_SEPARATING_LEARNER_V01 as learner
from NSI01_SEPARATING_FLOW_V01 import SCI, PINS, REQUIRED, caps, digest, acquisition_complete, adjudicate
from NSI01_SCIENTIFIC_FLOW_V02 import Store, Journal, Guard, write_new, runtime, need, disk
from NSI01_QUALIFY_V02 import DetailedWorkerResourceProbe

ROOT=Path("diagnostics/ICC_F5_NSI01_SEPARATING_CONTRACT_SCIENCE_FIRST_V02")
OLD=Path("diagnostics/ICC_F5_NSI01_SEPARATING_CONTRACT_V01")
OUTER=Path("diagnostics/ICC_F5_NSI01_SEPARATING_CONTRACT_V01_OPERATOR")
MANIFEST=Path("NSI01_SEPARATING_MANIFEST_V01.json")
OPERATOR=Path("NSI01_SEPARATING_OPERATOR_V01.ps1")
GRANT=Path("NSI01_SEPARATING_GRANT_V01.json")
MANIFEST_SHA="0902ecb278eea718ecc09f28b883cb1b2e192e5e14f9428995456d96bb684ada"
OPERATOR_SHA="ddce2564fe6710392148067e6d1d56b2e5f12d3136e9e277bcd9f8403c90fec4"
GRANT_SHA="4f716ed63c685c9cca2e232c507c386246779b0c003c928e766d39ecffded2ab"
OLD_EVIDENCE={
    OUTER/"operator-terminal.json":"e45b87478b0657360b448a94010359eeb0aeafafc3e28c9e5abd229d1d80ff76",
    OUTER/"stdout.log":"351c129e5203e8df49c4c8cce9c481e5e0ca76fa5fb9f5f9d68a04a98a62f831",
    OUTER/"stderr.log":"69663c51fb97ba44cdb374c75c7efc60b76c9a6c2077bcaedc7ae33fe0e786b2",
    OLD/"journal.jsonl":"2d3b178645c54c8a565d32a6bb928c513ef5e86ad1d07719dd9140163ee7f884"
}

class TotalGuard(Guard):
    """Exact count limits and sampled global safety; no per-update deadline."""
    def __init__(self,store,journal):
        self.s=store; self.j=journal; self.p=store.p; self.c=caps(self.p)
        self.count={k:0 for k in self.c}; self.probe=DetailedWorkerResourceProbe()
        self.samples=0; self.peak_rss=0; self.peak_threads=0
    def run(self,kind,rows,fn,identity):
        need(kind in ("train_rows","native_rows"),"work kind")
        increment={kind:rows,("updates" if kind=="train_rows" else "score_passes"):1}
        need(all(self.count[k]+v<=self.c[k] for k,v in increment.items()),"phase budget")
        self.sample("before-"+kind)
        self.j.add("WORK_RESERVED",kind=kind,rows=rows,identity=identity)
        started=time.monotonic_ns()
        result=fn()
        elapsed=time.monotonic_ns()-started
        self.sample("after-"+kind)
        for k,v in increment.items():self.count[k]+=v
        self.j.add("WORK_COMPLETED",kind=kind,rows=rows,identity=identity,active_ns=elapsed)
        return result

def execute(p,root,base,sources):
    need(p==SCI and digest(root/"one-shot.lock")==base["admission_sha256"],"separate V02 admission")
    s=Store(root,p,base);j=Journal(s);g=TotalGuard(s,j);g.sample("start")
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
    outcome=s.put("verification-outcome","verifier",{"closure":cl["seal"],"test_release":rel["seal"]},
                  {"outcome.json":canonical({"mode":p["mode"],"panels":verified,"decision":decision,"joins":joins})})
    j.add("VERIFICATION_CLOSED",outcome=outcome["seal"],counts=g.count);events=j.audit()
    need(sum(r["event"]=="WORK_RESERVED" for r in events)==sum(r["event"]=="WORK_COMPLETED" for r in events)==g.c["updates"]+g.c["score_passes"],"work journal")
    g.sample("terminal",terminal=True)
    receipt={"mode":p["mode"],"counts":g.count,"snapshots":len(snapshots),"acquisitions":len(terms),"verified_panels":len(verified),
             "joins":joins,"decision":decision,"journal_sha256":digest(j.path),"journal_tail":j.tail,
             "closure":cl["seal"],"test_release":rel["seal"],"outcome":outcome["seal"],"peak_rss_bytes":g.peak_rss,
             "peak_threads":g.peak_threads,"samples":g.samples,"artifact_bytes_before_terminal":disk(root)}
    s.put("worker-terminal","control",{"journal":receipt["journal_sha256"]},{"terminal.json":canonical(receipt)},terminal=True)
    need(disk(root)<=p["artifact"],"terminal cap")
    return receipt

def main():
    need(sys.argv[1:]==["--owner-approved-once"],"explicit new V02 approval required")
    need(digest(MANIFEST)==MANIFEST_SHA and digest(OPERATOR)==OPERATOR_SHA and digest(GRANT)==GRANT_SHA,"V01 package preservation")
    need(all(digest(p)==h for p,h in OLD_EVIDENCE.items()),"V01 evidence preservation")
    old=json.loads((OUTER/"operator-terminal.json").read_bytes())
    need(old["status"]=="HOLD_TECHNICAL" and old["one_shot_consumed"] is True and old["retry_authorized"] is False,"V01 terminal")
    m=json.loads(MANIFEST.read_bytes())
    need(m["profile"]==SCI and set(m["source"])==REQUIRED and all(digest(p)==h for p,h in m["source"].items()),"exact CP192 pins")
    history=Path(m["historical"]["root"])
    need(all(digest(history/p)==h for p,h in m["historical"]["files"].items()),"historical custody")
    need(all(digest(history/("checkpoint-B-"+k)/"parameters.bin")==h for k,h in m["historical"]["parameters"].items()),"historical parameters")
    with threadpool_limits(limits=1):
        rt=runtime(m)
        sources={}
        for seed,pin in PINS.items():
            raw=(history/f"checkpoint-B-{seed}-1000"/"parameters.bin").read_bytes()
            need(len(raw)==2448 and sha(raw)==pin,"frozen B306"); sources[seed]=raw
        ROOT.mkdir(exist_ok=False)
        lock={"operation":"ICC_SCIENCE_FIRST_NATIVE_RELATIONAL_LEARNING_V02","owner_approval":"EXPLICIT_NEW_ATTEMPT","invocations":1,"retry":0,
              "runner_sha256":digest(Path(__file__)),"manifest_sha256":MANIFEST_SHA,"v01_terminal_sha256":OLD_EVIDENCE[OUTER/"operator-terminal.json"],
              "profile":SCI,"timing":"GLOBAL_ONLY","runtime":sha(canonical(rt))}
        write_new(ROOT/"one-shot.lock",canonical(lock))
        receipt=execute(SCI,ROOT,{"admission_sha256":digest(ROOT/"one-shot.lock"),"runner_sha256":lock["runner_sha256"],"runtime":lock["runtime"]},sources)
        print(json.dumps(receipt,sort_keys=True),flush=True)

if __name__=="__main__":
    main()
