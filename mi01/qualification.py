"""One bounded NON-SCIENTIFIC fixture suite for MI01 V02. No roster construction."""
import json, time, math
from pathlib import Path
import numpy as np
from mi01 import model,verifier
from lc01 import model as legacy

FIXTURE_SEED=907

def require(ok,why):
    if not ok:raise RuntimeError(why)

def run(observe):
    start=time.monotonic()
    # Raw token fixture, deliberately not a legal scientific prompt/roster row.
    rows=[([0,19,11,17],[9,18]),([0,19,15,12,17],[10,9,18]),
          ([0,5,10,19,19,17],[9,10,10,18])]
    counts={"gradient_checks":0,"fixture_updates":0,"fixture_forwards":0}
    timings={}
    for arm in ("B","A","R"):
        observe()
        w=model.init(arm,FIXTURE_SEED)
        require(sum(a.size for a in w.values())==model.COUNTS[arm],"parameter count")
        require(model.checkpoint(arm,model.restore(arm,model.checkpoint(arm,w)))==model.checkpoint(arm,w),"checkpoint")
        # Avoid zero-at-kink parameters for finite differences, deterministic fixture perturbation.
        for k in w:
            if k.startswith("b") or k=="d" or k=="d_r":
                w[k]+=0.173
        loss,g,st=model.teacher(arm,w,rows,True);counts["fixture_forwards"]+=1
        require(st=={"transitions":sum(len(p)+len(y)-1 for p,y in rows),"head_rows":9,"targets":9},"teacher accounting")
        for k,a in w.items():
            # Cover each block at three fixed locations, include common/soft-routing/role/context gradients.
            for j in sorted({0,a.size//2,a.size-1}):
                observe();old=a.flat[j];eps=1e-5
                a.flat[j]=old+eps;hi=model.teacher(arm,w,rows)[0]
                a.flat[j]=old-eps;lo=model.teacher(arm,w,rows)[0]
                a.flat[j]=old;num=(hi-lo)/(2*eps);analytic=g[k].flat[j]
                require(abs(num-analytic)<=1e-7+2e-4*max(abs(num),abs(analytic)),
                        f"gradient {arm}/{k}/{j}: {num} {analytic}")
                counts["gradient_checks"]+=1;counts["fixture_forwards"]+=2
        fr,tokens,s=model.free(arm,w,[p for p,y in rows]);counts["fixture_forwards"]+=1
        for z,tok in zip(fr,tokens):require(verifier.decode(z)[0]==tok,"emitted tokens")
        require(s["head_rows"]==sum(map(len,fr)) and
                s["transitions"]==sum(len(p)+len(z)-1 for (p,y),z in zip(rows,fr)),"free accounting")
        if arm in ("A","B"):
            lw=legacy.initialize(arm,FIXTURE_SEED)
            X=np.array([[1,0,0,1,1,0,0,0,1,0,0,0,0,1,0,0],
                        [0,1,1,0,0,0,1,0,0,0,1,0,0,0,0,1]],dtype=np.float64)
            ref,_=legacy.forward(arm,lw,X)
            z,_=model.cell(arm,lw,X[:,:4],X[:,4:8],X[:,8:12],X[:,12:16])
            require(np.array_equal(z,ref),"typed-domain equivalence")
        # Bounded representative worst-length dummy batch, no scientific seed, no semantic targets.
        batch=[([0]+[19]*28+[17],[9,10,9,18]) for _ in range(64)]
        m=model.zeros(w);v=model.zeros(w)
        t=time.monotonic()
        for step in range(1,5):
            observe();_,g,st=model.teacher(arm,w,batch,True)
            model.adam(arm,w,m,v,g,step);counts["fixture_updates"]+=1;counts["fixture_forwards"]+=1
        train_secs=(time.monotonic()-t)/4
        t=time.monotonic()
        for _ in range(4):
            observe();model.teacher(arm,w,batch);model.free(arm,w,[p for p,y in batch]);counts["fixture_forwards"]+=2
        eval_secs=(time.monotonic()-t)/4
        timings[arm]={"train_seconds_per_64":train_secs,"teacher_free_seconds_per_64":eval_secs}
    # Paired initialization on non-scientific seed.
    a,b,r=(model.init(k,FIXTURE_SEED) for k in ("A","B","R"))
    for k in model.COMMON:require(np.array_equal(a[k],b[k]) and np.array_equal(b[k],r[k]),"trunk init")
    for k in model.CELL:require(np.array_equal(a[k],b[k]),"cell init")
    # Decision precedence tests operate only on synthetic counts.
    good={"strict":{k:[100,100] for k in "LCTJ"}}
    low={"strict":{**good["strict"],"L":[0,100]}}
    require(verifier.seed_verdict(low,good,good,good)["joint"]=="PASS_SCOPED","acquisition")
    require(verifier.seed_verdict(good,good,good,good)["joint"]=="UNRESOLVED","initial competence")
    require(verifier.seed_verdict(low,good,low,good)["joint"]=="FAIL_SCOPED","failure")
    require(verifier.seed_verdict(low,good,good,good,False,False)["joint"]=="INVALID","invalid precedence")
    require(verifier.arm_verdict(["FAIL_SCOPED"],incomplete=True)=="UNRESOLVED","partial precedence")
    require(verifier.arm_verdict(["PASS_SCOPED","FAIL_SCOPED","PASS_SCOPED"])=="FAIL_SCOPED","replication")
    # AST/static boundaries also checked by launcher before qualification.
    observe()
    train_est=3*sum(608*x["train_seconds_per_64"]+228*x["teacher_free_seconds_per_64"] for x in timings.values())
    test_est=3*sum(84*x["teacher_free_seconds_per_64"] for x in timings.values())
    # Conservative fixture timing estimate, not proof or revised scientific cap.
    return {"status":"PASS_SCOPED" if train_est<1740 and test_est<540 else "HOLD_FEASIBILITY",
            "fixture_seed":FIXTURE_SEED,"counts":counts,"timings":timings,
            "projected_seconds":{"acquisition_compute":train_est,"test_compute":test_est},
            "elapsed":time.monotonic()-start,"scientific_models":0,"scientific_rosters":0,
            "scientific_updates":0,"scientific_forwards":0}
