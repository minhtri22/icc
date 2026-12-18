"""Matched CP192 diagnostic of KF-RB01 against completed NSI01 V02.
Trusted procedural assurance, no adversarial isolation. No implicit grant.
Reuses the existing data verifier, native ledger and science-first global guard.
"""
import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","BLIS_NUM_THREADS"):
    os.environ[_k]="1"
import json, sys, subprocess
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
from cc03.evidence import canonical, sha, readback
import ICC_KF_RB01_MODEL_V01 as rb
import ICC_KF_RB01_LEARNER_V01 as learner
import NSI01_EVIDENCE_V01 as e
import NSI01_SEPARATING_DATA_V01 as d
from NSI01_SEPARATING_FLOW_V01 import SCI, caps, PINS, adjudicate as separating_decision
from NSI01_SEPARATING_SCIENCE_FIRST_V02 import TotalGuard
from NSI01_SCIENTIFIC_FLOW_V02 import Store, Journal, write_new, runtime, need, disk, digest

OPERATION="ICC_KF_RB01_CP192_MATCHED_DIAGNOSTIC_V01"
ROOT=Path("diagnostics")/OPERATION
OUTER=Path("diagnostics")/(OPERATION+"_OPERATOR")
OLD=Path("diagnostics/ICC_F5_NSI01_SEPARATING_CONTRACT_SCIENCE_FIRST_V02")
HISTORY=Path("diagnostics/LC01_TRUSTED_ACQUISITION_V02")
MANIFEST=Path("ICC_KF_RB01_ASSAY_MANIFEST_V01.json")
GRANT=Path("ICC_KF_RB01_ASSAY_GRANT_V01.json")
OLD_CLOSURE="b28762cae6ea31a21cbcc89a57a0f30c84227064097ae5ca6b86368c7676dc67"
OLD_TEST="990d5477871abc10c1027fe019e826dc146052d27c02b007207bd04c7154594c"
OLD_OUTCOME="c308c548d27eb508963afc66bdd423ce995c9e08fd0d3eaedb53a214000f2a95"
# Settlement report; immutable comparator, ordered TRAIN/COMMON/PRIMARY/exact groups.
BASELINE={(113,"S"):(386,498,241,1),(113,"N"):(385,494,231,0),
          (227,"S"):(366,505,242,3),(227,"N"):(351,463,232,0),
          (349,"S"):(375,501,253,2),(349,"N"):(382,487,257,1)}
RUNS=tuple((s,a) for s in SCI["seeds"] for a in d.ARMS)


def old_member(name, role, pin=None, root=OLD):
    """Read an existing evidence seal and verify all bound bytes, without writing."""
    need(name.isascii() and name.replace("-","").isalnum(), "historical member name")
    p=root/name; seal=(p/"seal.json").read_bytes(); got=sha(seal)
    need(pin is None or got==pin,"historical seal "+name)
    index=json.loads(seal)
    need(index["role"]==role and index["principal"]=="procedural-"+role,"historical role")
    members=readback(p,seal,SCI["artifact"])
    meta=json.loads(members.pop("binding.json")); binding=meta["binding"]
    need(index["binding"]==sha(canonical(binding)) and
         meta["member_digests"]=={k:sha(v) for k,v in members.items()},"historical binding")
    return members,binding,got


def archived_custody():
    """Exact historical bytes, not a new generated roster. Custodian only."""
    closure,bind,_=old_member("acquisition-closure","control",OLD_CLOSURE)
    cl=json.loads(closure["closure.json"])
    need(cl["updates"]==3648 and cl["train_rows"]==1408128 and
         len(cl["snapshots"])==12 and len(cl["terminals"])==6,"historical closure")
    private={}
    for part in ("S","N","COMMON"):
        private[part],b,_=old_member("custody-"+part,"custodian",bind["common"] if part=="COMMON" else None)
        need(b["partition"]==part,"custody partition")
        if part in d.ARMS:
            release,br,_=old_member("train-release-"+part,"custodian",bind[part])
            need(br["arm"]==part and release==d.release(private[part]),"exact historical TRAIN bytes")
    old_test,bt,_=old_member("test-release","custodian",OLD_TEST)
    need(bt["closure"]==OLD_CLOSURE and bt["custody"]==bind["common"] and
         old_test=={"tokens.bin":private["COMMON"]["tokens.bin"]},"exact historical TEST bytes")
    d.verify_split(private,"SCIENTIFIC")
    return private


def row_summary(train,common,arm):
    t=train["strata"][arm];c=common["strata"]["COMMON"];p=common["strata"]["PRIMARY"]
    need((t["rows"],c["rows"],p["rows"],p["complete_groups"])==(386,764,384,48),"metric denominators")
    v=(t["correct"],c["correct"],p["correct"],p["exact_groups"])
    need(all(type(x) is int and 0<=x<=cap for x,cap in zip(v,(386,764,384,48)))
         and v[2]<=v[1] and v[1]-v[2]<=380 and 8*v[3]<=v[2]
         and v[2]<=7*48+v[3],"metric bounds")
    return v


def archived_baseline():
    """Read pinned historical verifier panels; no candidate or learner access."""
    data,b,_=old_member("verification-outcome","verifier",OLD_OUTCOME)
    need(b["closure"]==OLD_CLOSURE and b["test_release"]==OLD_TEST,"baseline provenance")
    payload=json.loads(data["outcome.json"])
    need(payload["mode"]=="SCIENTIFIC" and payload["joins"]==64080 and
         payload["decision"]["verdict"]=="FAIL_SCOPED_S_NOT_EXACT","baseline terminal")
    expected={f"verified-{s}-{a}-{u}-{p}" for s,a in RUNS for u in (0,608) for p in (a,"COMMON")}
    panels={x["name"]:x for x in payload["panels"]}
    need(len(payload["panels"])==len(panels)==24 and set(panels)==expected,"baseline panel inventory")
    result={}
    for s,a in RUNS:
        rows=[]
        for p in (a,"COMMON"):
            name=f"verified-{s}-{a}-608-{p}"; rec=panels[name]
            mem,xb,_=old_member(name,"verifier",rec["seal"])
            need(xb==rec["binding"] and rec["role"]=="verifier","baseline panel binding")
            rows.append(json.loads(mem["metrics.json"]))
        result[s,a]=row_summary(*rows,a)
    need(result==BASELINE,"baseline settlement mismatch")
    return result


def decide(metrics,baseline=BASELINE):
    """Predeclared exact acquisition/use criterion, separate from CP192 H_sep."""
    need(baseline==BASELINE,"fixed comparator")
    need(set(metrics)=={(s,a,u,p) for s,a in RUNS for u in (0,608) for p in (a,"COMMON")},"metric inventory")
    init={};final={}
    for s,a in RUNS:
        for u,out in ((0,init),(608,final)):
            out[s,a]=row_summary(metrics[s,a,u,a],metrics[s,a,u,"COMMON"],a)
    for s in SCI["seeds"]:
        need(init[s,"S"][1:]==init[s,"N"][1:],"paired initial common metrics")
    def exact(v):return v[0]==386 and v[2:]==(384,48)
    s_final=all(exact(final[s,"S"]) for s in SCI["seeds"])
    s_new=all(not exact(init[s,"S"]) for s in SCI["seeds"])
    if s_final and s_new:
        verdict="PASS_SCOPED_NEW_EXACT_RELATIONAL_COMPETENCE"
    elif s_final:
        verdict="UNRESOLVED_INITIAL_COMPETENCE"
    else:
        verdict="FAIL_SCOPED_S_NOT_EXACT"
    def rows(table):return {f"{s}-{a}":list(table[s,a]) for s,a in RUNS}
    delta={sa:tuple(x-y for x,y in zip(final[sa],baseline[sa])) for sa in RUNS}
    # Descriptive, no selection of best seed or statistical inference.
    return {"verdict":verdict,"scope":"CP192_REUSED_DIAGNOSTIC_ONLY",
            "initial":rows(init),"final":rows(final),"NSI01_V02_final":rows(baseline),
            "paired_delta_RB_minus_NSI":rows(delta),
            "S_primary_gain_all_seeds":all(delta[s,"S"][2]>0 for s in SCI["seeds"]),
            "S_primary_gain_total":sum(delta[s,"S"][2] for s in SCI["seeds"]),
            "N_primary_gain_total":sum(delta[s,"N"][2] for s in SCI["seeds"]),
            "S_all_final_exact":s_final,"S_all_initial_not_exact":s_new,
            "N_all_final_exact":all(exact(final[s,"N"]) for s in SCI["seeds"]),
            "S_all_train_exact":all(final[s,"S"][0]==386 for s in SCI["seeds"]),
            "CP192_separation":separating_decision(metrics,SCI["seeds"],608)}


def audit_run(seed,arm,initial,final,terminal,ev,source,rd,refs,updates=608):
    """Same CP192 transition proof, with RB01's exact 3888-byte checkpoint."""
    need([r["event"] for r in ev]==["SNAPSHOT"]+["TRANSITION"]*updates+["SNAPSHOT","ACQ_TERMINAL"],"transition inventory")
    ir,fr=initial["parameters.bin"],final["parameters.bin"]
    ih,fh=sha(ir),sha(fr)
    need(len(ir)==len(fr)==3888 and ir[1440:]==fr[1440:]==source,"closure core")
    need(ev[0]["update"]==0 and ev[-2]["update"]==updates and ev[0]["parameter"]==ih
         and ev[-2]["parameter"]==fh and [ev[0]["seal"],ev[-2]["seal"],ev[-1]["seal"]]==refs,"snapshot chain")
    need(all(json.loads(x["checkpoint.json"])=={"core_source":sha(source),"train_release":rd}
         for x in (initial,final)),"snapshot provenance")
    last=ih
    for i,r in enumerate(ev[1:-2],1):
        need(r["update"]==i and r["before"]==last and r["train_rows"]==386 and r["train_release"]==rd,"transition chain")
        last=r["after"]
    expected={"initial":ih,"final":fh,"core_source":sha(source),"train_release":rd,
              "updates":updates,"train_rows":386*updates}
    need(last==fh and json.loads(terminal["terminal.json"])==expected and
         all(ev[-1].get(k)==v for k,v in expected.items()),"terminal binding")


def acquisition_complete(s,j,g,tr,sealed,snapshots,terms,sources):
    need(set(terms)==set(RUNS) and set(snapshots)=={(seed,a,u) for seed,a in RUNS for u in (0,608)},"acquisition inventory")
    need(g.count["updates"]==3648 and g.count["train_rows"]==1408128 and
         g.count["native_rows"]==g.count["score_passes"]==0,"acquisition count")
    events=j.audit(); initial={}
    for seed,a in RUNS:
        ts=tr[a]["seal"];release=s.get(tr[a],"custodian",{"arm":a})
        snaps=[snapshots[seed,a,u] for u in (0,608)]
        i,f=[s.get(rec,"learner",{"run":[seed,a,u],"train_release":ts}) for u,rec in zip((0,608),snaps)]
        te=s.get(terms[seed,a],"learner",{"run":[seed,a],"train_release":ts})
        ev=[r for r in events if r.get("run")==[seed,a] and r["event"] in ("SNAPSHOT","TRANSITION","ACQ_TERMINAL")]
        audit_run(seed,a,i,f,te,ev,sources[seed],sha(release["release.json"]),
                  [rec["seal"] for rec in snaps]+[terms[seed,a]["seal"]])
        initial[seed,a]=i["parameters.bin"]
    need(all(initial[seed,"S"]==initial[seed,"N"] for seed in SCI["seeds"]),"paired initialization")
    cl=s.put("acquisition-closure","control",{"S":tr["S"]["seal"],"N":tr["N"]["seal"],"common":sealed["COMMON"]["seal"]},
          {"closure.json":canonical({"journal_sha256":digest(j.path),"journal_tail":j.tail,"snapshots":list(snapshots.values()),
               "terminals":list(terms.values()),"updates":3648,"train_rows":1408128})})
    j.add("ACQUISITION_CLOSED",seal=cl["seal"])
    return cl


def _execute(base,sources,private,baseline):
    need(digest(ROOT/"one-shot.lock")==base["admission_sha256"],"exact new admission")
    s=Store(ROOT,SCI,base);j=Journal(s);g=TotalGuard(s,j);g.sample("start")
    sealed={a:s.put("custody-"+a,"custodian",{"partition":a},p) for a,p in private.items()}
    tr={a:s.put("train-release-"+a,"custodian",{"arm":a},d.release(private[a])) for a in d.ARMS}
    releases={a:s.get(tr[a],"custodian",{"arm":a}) for a in d.ARMS}
    need(all(releases[a]==d.release(s.get(sealed[a],"custodian",{"partition":a})) for a in d.ARMS),"release custody")
    for a in d.ARMS:j.add("TRAIN_RELEASED",arm=a,seal=tr[a]["seal"])
    snapshots={};terms={}
    for seed,arm in RUNS:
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
        learner.acquire(seed,sources[seed],rel["tokens.bin"],rel["labels.bin"],json.loads(rel["release.json"]),
                        608,emit,lambda i,fn:g.run("train_rows",386,fn,[seed,arm,i]))
    cl=acquisition_complete(s,j,g,tr,sealed,snapshots,terms,sources)
    common=s.get(sealed["COMMON"],"custodian",{"partition":"COMMON"})
    rel=s.put("test-release","custodian",{"closure":cl["seal"],"custody":sealed["COMMON"]["seal"]},{"tokens.bin":common["tokens.bin"]})
    j.add("TEST_RELEASED",seal=rel["seal"],closure=cl["seal"])
    test=s.get(rel,"custodian",{"closure":cl["seal"],"custody":sealed["COMMON"]["seal"]})["tokens.bin"]
    metrics={};verified=[];joins=0
    for seed,arm in RUNS:
        for u in (0,608):
            cp=s.get(snapshots[seed,arm,u],"learner",{"run":[seed,arm,u],"train_release":tr[arm]["seal"]})["parameters.bin"]
            need(cp[1440:]==sources[seed],"evaluation core provenance")
            t,c=rb.decode(cp);ids=np.frombuffer(releases[arm]["tokens.bin"]+test,dtype=np.uint8).reshape(1150,20)
            z,route,latent=g.run("native_rows",1150,lambda:rb.predict(t,c,ids),[seed,arm,u])
            need(rb.checkpoint(t,c)==cp,"evaluator mutation")
            for part,sl,release in ((arm,slice(0,386),tr[arm]),("COMMON",slice(386,None),rel)):
                bind={"run":[seed,arm,u],"partition":part,"checkpoint":snapshots[seed,arm,u]["seal"],
                      "closure":cl["seal"],"release":release["seal"],"inputs":sha(ids[sl].tobytes())}
                nr=s.put(f"native-{seed}-{arm}-{u}-{part}","evaluator",bind,e.observed_member(ids[sl],z[sl],route[sl],latent[sl]))
                pr=s.get(sealed[part],"custodian",{"partition":part})
                result=d.score(part,pr,s.get(nr,"evaluator",bind),"SCIENTIFIC")
                key=(seed,arm,u,part);need(key not in metrics,"duplicate metric");metrics[key]=result;joins+=result["joins"]
                verified.append(s.put(f"verified-{seed}-{arm}-{u}-{part}","verifier",{"native":nr["seal"],"custody":sealed[part]["seal"]},
                                     {"metrics.json":canonical(result)}))
    need(g.count==caps(SCI) and len(verified)==24 and joins==64080,"work/verification totals")
    result=decide(metrics,baseline)
    out=s.put("verification-outcome","verifier",{"closure":cl["seal"],"test_release":rel["seal"],"historical_outcome":OLD_OUTCOME},
              {"outcome.json":canonical({"mode":"SCIENTIFIC","panels":verified,"decision":result,"joins":joins})})
    j.add("VERIFICATION_CLOSED",outcome=out["seal"],counts=g.count);events=j.audit()
    need(sum(r["event"]=="WORK_RESERVED" for r in events)==sum(r["event"]=="WORK_COMPLETED" for r in events)==3660,"work journal")
    g.sample("terminal",terminal=True)
    receipt={"mode":"SCIENTIFIC","counts":g.count,"snapshots":len(snapshots),"acquisitions":len(terms),"verified_panels":len(verified),
             "joins":joins,"decision":result,"journal_sha256":digest(j.path),"journal_tail":j.tail,"closure":cl["seal"],"test_release":rel["seal"],
             "outcome":out["seal"],"peak_rss_bytes":g.peak_rss,"peak_threads":g.peak_threads,"samples":g.samples,"artifact_bytes_before_terminal":disk(ROOT)}
    s.put("worker-terminal","control",{"journal":receipt["journal_sha256"]},{"terminal.json":canonical(receipt)},terminal=True)
    need(disk(ROOT)<=SCI["artifact"],"terminal cap")
    return receipt


def grant_contract(commit,manifest_sha):
    return {"schema":"icc-kf-rb01-grant/1","operation":OPERATION,"decision":"OWNER_APPROVED",
            "package_commit":commit,"manifest_sha256":manifest_sha,"roster":True,"train":True,
            "test_after_acquisition_closure":True,"invocations":1,"retry":0}


def launch_contract(commit,manifest_sha,grant_sha):
    return {"operation":OPERATION,"package_commit":commit,"manifest_sha256":manifest_sha,
            "grant_sha256":grant_sha,"wall_seconds":1800,"invocations":1,"retry":0}


def main(args=None):
    args=sys.argv[1:] if args is None else args
    if len(args)!=3 or not GRANT.is_file():
        raise PermissionError("separate exact KF-RB01 Owner grant required")
    commit,manifest_sha,grant_sha=args
    need(all(isinstance(h,str) and len(h)==n and all(c in "0123456789abcdef" for c in h)
             for h,n in ((commit,40),(manifest_sha,64),(grant_sha,64))),"digest syntax")
    need(digest(MANIFEST)==manifest_sha and digest(GRANT)==grant_sha and
         json.loads(GRANT.read_bytes())==grant_contract(commit,manifest_sha),"exact Owner grant")
    need((OUTER/"launch.lock").is_file() and
         json.loads((OUTER/"launch.lock").read_bytes())==launch_contract(commit,manifest_sha,grant_sha),
         "global one-shot launch required")
    head=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
    need(head==commit,"exact package commit")
    m=json.loads(MANIFEST.read_bytes())
    need(m["operation"]==OPERATION and m["profile"]==SCI and m["scientific_execution_authorized"] is False
         and m["limits"]=={**caps(SCI),"acquisitions":6,"snapshots":12,"verified_panels":24,"joins":64080}
         and m["B306"]=={str(k):v for k,v in PINS.items()} and PINS==rb.B306_SHA256,"exact profile")
    need(all(digest(p)==h for p,h in m["source"].items()),"source pins")
    need(m["historical"]["closure"]==OLD_CLOSURE and m["historical"]["test_release"]==OLD_TEST and
         m["historical"]["outcome"]==OLD_OUTCOME and m["historical"]["baseline"]=={f"{s}-{a}":list(BASELINE[s,a]) for s,a in RUNS},"historical pins")
    need(not ROOT.exists(),"one-shot root already exists; no retry")
    with threadpool_limits(limits=1):
        rt=runtime(m)
        sources={}
        for seed,pin in PINS.items():
            raw=(HISTORY/f"checkpoint-B-{seed}-1000"/"parameters.bin").read_bytes()
            need(len(raw)==2448 and sha(raw)==pin,"frozen B306");sources[seed]=raw
        # Read-only custodian verification before consuming the new attempt.
        # Only own released TRAIN bytes enter learner.acquire; baseline is used
        # exclusively in post-closure verifier comparison.
        private=archived_custody()
        baseline=archived_baseline()
        ROOT.mkdir(exist_ok=False)
        lock={"operation":OPERATION,"package_commit":commit,"manifest_sha256":manifest_sha,
              "grant_sha256":grant_sha,"runtime":sha(canonical(rt)),"invocations":1,"retry":0}
        write_new(ROOT/"one-shot.lock",canonical(lock))
        receipt=_execute({"admission_sha256":digest(ROOT/"one-shot.lock"),**lock},sources,private,baseline)
        print(json.dumps(receipt,sort_keys=True),flush=True)


if __name__=="__main__":
    main()
