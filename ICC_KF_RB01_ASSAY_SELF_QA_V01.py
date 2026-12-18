"""Preparation QA only: fake aggregate metrics, fake seals and transition chains.
No scientific or fixture forward, loss-gradient, initialization, optimizer or roster call.
"""
import ast, copy, hashlib, json, tempfile
from pathlib import Path
import ICC_KF_RB01_ASSAY_V01 as a
import ICC_KF_RB01_ASSAY_LAUNCH_V01 as launch
import ICC_KF_RB01_LEARNER_V01 as learner
from cc03.evidence import canonical, sha
from NSI01_SCIENTIFIC_FLOW_V02 import Store

checks={}
def check(name,ok):
    if not ok:raise AssertionError(name)
    checks[name]=True

def rejects(fn):
    try:fn()
    except (ValueError,PermissionError,FileNotFoundError):return True
    return False

def fake_metrics(initial,final):
    out={}
    for s,arm in a.RUNS:
        for u,data in ((0,initial),(608,final)):
            tr,cm,pr,gr=data[s,arm]
            out[s,arm,u,arm]={"strata":{arm:{"rows":386,"correct":tr}}}
            out[s,arm,u,"COMMON"]={"strata":{"COMMON":{"rows":764,"correct":cm},
                "PRIMARY":{"rows":384,"correct":pr,"complete_groups":48,"exact_groups":gr}}}
    return out

def uniform(s,n):
    return {(seed,arm):s if arm=="S" else n for seed,arm in a.RUNS}

def main():
    check("no_grant_no_live_entrypoint",rejects(lambda:a.main([])))
    check("no_grant_no_outer_launch",rejects(lambda:launch.main([])))
    check("global_outer_limit",a.launch_contract("a"*40,"b"*64,"c"*64)["wall_seconds"]==1800)
    check("exact_profile",a.SCI["seeds"]==[113,227,349] and a.SCI["updates"]==608
          and (a.SCI["train"],a.SCI["test"])==(386,764))
    check("exact_work_counts",a.caps(a.SCI)=={"updates":3648,"train_rows":1408128,
          "native_rows":13800,"score_passes":12,"hard_rows":0,"reference_rows":0})
    check("three_historical_core_hashes",a.PINS==a.rb.B306_SHA256 and len(a.PINS)==3)
    check("no_extra_arm",len(a.RUNS)==6 and set(x[1] for x in a.RUNS)=={"S","N"})
    check("global_only_guard_reused",a.TotalGuard.__module__=="NSI01_SEPARATING_SCIENCE_FIRST_V02")
    check("same_release_adapter",learner.train_arrays.__module__=="NSI01_SEPARATING_LEARNER_V01")
    check("grant_scope",a.grant_contract("a"*40,"b"*64)=={
        "schema":"icc-kf-rb01-grant/1","operation":a.OPERATION,"decision":"OWNER_APPROVED",
        "package_commit":"a"*40,"manifest_sha256":"b"*64,"roster":True,"train":True,
        "test_after_acquisition_closure":True,"invocations":1,"retry":0})
    check("no_grant_installed",not a.GRANT.exists())
    check("no_run_root",not a.ROOT.exists() and not a.OUTER.exists())
    # Verify formula source without actually computing a step.
    old=ast.parse(Path("NSI01_MODEL_V01.py").read_text())
    new=ast.parse(Path("ICC_KF_RB01_LEARNER_V01.py").read_text())
    def assignment(tree,names):
        step=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="step")
        return {node.targets[0].id:ast.unparse(node.value) for node in step.body
                if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name)
                and node.targets[0].id in names}
    old_adam=assignment(old,{"nm","nv","w"});new_adam=assignment(new,{"nm","nv","nt"})
    check("adam_formula_same",old_adam["nm"].replace("in train","in t")==new_adam["nm"]
          and old_adam["nv"].replace("in train","in t")==new_adam["nv"]
          and old_adam["w"].replace("train[k]","t[k]").replace("in train","in t")==new_adam["nt"])
    check("same_bias_divisors",learner.bias_divisors is a.rb.nsi.bias_divisors)
    # Synthetic summary witnesses, not model results. Initial common identical S/N.
    low=(160,316,160,0); exact=(386,764,384,48)
    init=uniform(low,low)
    p=uniform(exact,(386,700,320,10))
    good=a.decide(fake_metrics(init,p))
    check("exact_S_new_competence_PASS",good["verdict"]=="PASS_SCOPED_NEW_EXACT_RELATIONAL_COMPETENCE")
    check("separation_pass_distinct",good["CP192_separation"]["verdict"]=="PASS_SCOPED_H_SEP")
    both=a.decide(fake_metrics(init,uniform(exact,exact)))
    check("both_succeed_not_separation",both["verdict"]=="PASS_SCOPED_NEW_EXACT_RELATIONAL_COMPETENCE"
          and both["N_all_final_exact"] and both["CP192_separation"]["verdict"]=="FAIL_SCOPED_SEPARATION_ADVANTAGE_NOT_SHOWN")
    weak=uniform((386,610,320,12),(376,550,280,8))
    w=a.decide(fake_metrics(init,weak))
    check("partial_improvement_not_exact_PASS",w["verdict"]=="FAIL_SCOPED_S_NOT_EXACT"
          and w["S_primary_gain_all_seeds"] and w["S_primary_gain_total"]==224)
    no_train=a.decide(fake_metrics(init,uniform((385,764,384,48),low)))
    check("TRAIN_acquisition_required",no_train["verdict"]=="FAIL_SCOPED_S_NOT_EXACT")
    mixed=uniform(exact,exact);mixed[349,"S"]=(386,763,383,47)
    check("one_seed_failure_not_hidden",a.decide(fake_metrics(init,mixed))["verdict"]=="FAIL_SCOPED_S_NOT_EXACT")
    already=uniform(exact,exact)
    check("initial_exact_not_new",a.decide(fake_metrics(already,already))["verdict"]=="UNRESOLVED_INITIAL_COMPETENCE")
    x=fake_metrics(init,p); x.pop((113,"S",608,"COMMON"))
    check("missing_panel_rejected",rejects(lambda:a.decide(x)))
    x=fake_metrics(init,p);x[113,"S",608,"COMMON"]["strata"]["PRIMARY"]["rows"]=383
    check("wrong_denominator_rejected",rejects(lambda:a.decide(x)))
    x=fake_metrics(init,p);x[113,"S",0,"COMMON"]["strata"]["COMMON"]["correct"]=317
    check("unpaired_initial_rejected",rejects(lambda:a.decide(x)))
    x=fake_metrics(init,p);x[113,"S",608,"COMMON"]["strata"]["PRIMARY"]["exact_groups"]=47
    check("impossible_group_count_rejected",rejects(lambda:a.decide(x)))
    check("baseline_fixed",rejects(lambda:a.decide(fake_metrics(init,p),{})))
    # Mock archive metadata only: test verifier-panel indexing and exact summary.
    # This is no claim of raw historical evidence readback.
    from unittest.mock import patch
    fake_old=fake_metrics(init,a.BASELINE)
    old_panels=[]
    old_mems={}
    for seed,arm in a.RUNS:
        for u in (0,608):
            for part in (arm,"COMMON"):
                name=f"verified-{seed}-{arm}-{u}-{part}"
                pin=sha(name.encode()); binding={"fixture":name}
                old_panels.append({"name":name,"role":"verifier","seal":pin,"binding":binding})
                old_mems[name]=({"metrics.json":canonical(fake_old[seed,arm,u,part])},binding,pin)
    old_payload={"mode":"SCIENTIFIC","joins":64080,"decision":{"verdict":"FAIL_SCOPED_S_NOT_EXACT"},
                 "panels":old_panels}
    old_mems["verification-outcome"]=({"outcome.json":canonical(old_payload)},
        {"closure":a.OLD_CLOSURE,"test_release":a.OLD_TEST},a.OLD_OUTCOME)
    def fixture_member(name,role,pin=None,root=None):
        result=old_mems[name]
        if role!="verifier" or pin!=result[2]:raise ValueError("fixture seal")
        return result
    with patch.object(a,"old_member",fixture_member):
        check("archived_baseline_panel_index_fixture",a.archived_baseline()==a.BASELINE)
        old_payload["panels"]=old_panels[:-1]
        old_mems["verification-outcome"]=({"outcome.json":canonical(old_payload)},
            {"closure":a.OLD_CLOSURE,"test_release":a.OLD_TEST},a.OLD_OUTCOME)
        check("archived_baseline_missing_panel_rejected",rejects(a.archived_baseline))
    # Fake 3888 byte checkpoint and hash-chain records; not initialized parameters.
    src=b"c"*2448; rd="d"*64;ir=b"i"*1440+src;fr=b"f"*1440+src
    ih,fh=sha(ir),sha(fr);tr={"core_source":sha(src),"train_release":rd}
    i={"parameters.bin":ir,"checkpoint.json":canonical(tr)}
    f={"parameters.bin":fr,"checkpoint.json":canonical(tr)}
    te={"initial":ih,"final":fh,**tr,"updates":2,"train_rows":772}
    term={"terminal.json":canonical(te)}
    refs=["initial","final","terminal"]
    mid=sha(b"fake transition")
    ev=[{"event":"SNAPSHOT","update":0,"parameter":ih,"seal":refs[0]},
        {"event":"TRANSITION","update":1,"before":ih,"after":mid,"train_rows":386,"train_release":rd},
        {"event":"TRANSITION","update":2,"before":mid,"after":fh,"train_rows":386,"train_release":rd},
        {"event":"SNAPSHOT","update":2,"parameter":fh,"seal":refs[1]},
        {"event":"ACQ_TERMINAL","seal":refs[2],**te}]
    a.audit_run(907,"S",i,f,term,ev,src,rd,refs,updates=2)
    check("synthetic_closure_chain",True)
    f2={**f,"parameters.bin":fr[:-1]+b"x"}
    check("closure_core_change_rejected",rejects(lambda:a.audit_run(907,"S",i,f2,term,ev,src,rd,refs,updates=2)))
    bad=copy.deepcopy(ev);bad[2]["before"]="wrong"
    check("closure_chain_break_rejected",rejects(lambda:a.audit_run(907,"S",i,f,term,bad,src,rd,refs,updates=2)))
    check("closure_missing_update_rejected",rejects(lambda:a.audit_run(907,"S",i,f,term,ev[:-1],src,rd,refs,updates=2)))
    check("closure_wrong_release_rejected",rejects(lambda:a.audit_run(907,"S",i,f,term,ev,src,"e"*64,refs,updates=2)))
    # Real seal/readback path, only arbitrary bytes.
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp);s=Store(root,a.SCI,{"fixture":"not-science"})
        rec=s.put("fixture-record","custodian",{"part":"fixture"},{"payload.bin":b"arbitrary"})
        m,b,g=a.old_member("fixture-record","custodian",rec["seal"],root=root)
        check("sealed_historical_readback",m=={"payload.bin":b"arbitrary"} and b==rec["binding"] and g==rec["seal"])
        check("wrong_archive_pin_rejected",rejects(lambda:a.old_member("fixture-record","custodian","0"*64,root=root)))
        (root/"fixture-record"/"payload.bin").write_bytes(b"tampered!")
        check("changed_archive_member_rejected",rejects(lambda:a.old_member("fixture-record","custodian",rec["seal"],root=root)))
    # Structural ordering inspection: no live flow is invoked here.
    code=Path("ICC_KF_RB01_ASSAY_V01.py").read_text()
    x=code[code.index("def _execute"):code.index("def grant_contract")]
    check("closure_precedes_TEST",x.index("cl=acquisition_complete")<x.index('s.put("test-release"')<x.index("rb.predict"))
    check("learner_own_release_only", 'learner.acquire(seed,sources[seed],rel["tokens.bin"],rel["labels.bin"]' in x and "baseline" not in x[x.index("learner.acquire"):x.index("cl=acquisition_complete")])
    check("historical_comparison_post_scoring",x.index("need(g.count==caps")<x.index("result=decide"))
    print(json.dumps({"status":"PASS_PREPARATION_ONLY","check_count":len(checks),"checks":checks,
        "scientific_roster_rows":0,"model_calls":0,"optimizer_updates":0,
        "historical_raw_artifacts_read":False,"execution_authorized":False},indent=2,sort_keys=True))

if __name__=="__main__":main()
