"""LC01 scientific control integration, not an execution grant.

Trusted external role transport must provide authenticated OS/resource/custody
receipts. No such live transport is admitted in this candidate. The public live
entrypoints remain fail-closed; the fixture-only path exercises order and
reservation logic without model, roster, entropy, or scientific seed creation.
"""
from dataclasses import replace
from cc03.control import Work
from cc03.evidence import canonical, sha
from lc01 import control
from lc01.runtime_order import AcquisitionOrder, RUNS, PANELS, digest


def require(ok, reason):
    if not ok:
        raise PermissionError(reason)


# Data-only role interface. These are stage permissions, not OS ACLs.
ROLE_STAGES = {
    "custodian": frozenset(("custody", "train_release", "test_release")),
    "learner": frozenset(("initial", "step", "final", "run_terminal")),
    "evaluator": frozenset(("predict",)),
    "verifier": frozenset(("roster_audit", "verify")),
    "control": frozenset(("closure", "terminal")),
}
# Fields permitted across each role boundary; no labels at evaluator or control,
# no raw roster, tables, TEST input, or oracle in learner.
ROLE_INPUT = {
    "custody": frozenset(("manifest",)),
    "roster_audit": frozenset(("private_roster", "commitment")),
    "train_release": frozenset(("commitment", "audit")),
    "initial": frozenset(("arm", "seed", "train_release", "features", "labels")),
    "step": frozenset(("arm", "seed", "update", "before", "train_release")),
    "final": frozenset(("arm", "seed", "update", "parameters", "train_release")),
    "run_terminal": frozenset(("arm", "seed", "initial_seal", "final_seal")),
    "closure": frozenset(("journal_snapshot", "terminal_receipts", "checkpoint_seals")),
    "test_release": frozenset(("acquisition_closure", "owner_test_grant")),
    "predict": frozenset(("arm", "seed", "update", "checkpoint_seal", "released_inputs", "test_release")),
    "verify": frozenset(("checkpoint_seal", "prediction_seal", "private_roster", "test_release")),
    "terminal": frozenset(("status", "journal_snapshot")),
}


def check_message(role, stage, payload):
    require(role in ROLE_STAGES and stage in ROLE_STAGES[role], "wrong role/stage")
    require(type(payload) is dict and payload.keys() == ROLE_INPUT[stage], "role input field mismatch")


class ScientificSupervisor:
    """Connect the existing acquisition order, budget, custody and phase bindings.

    A trusted role supervisor must bind actual transport/principals and observed
    resource receipts before invoking live functions. This object does not
    authenticate OS identities or grant execution. It never imports model code.
    """
    def __init__(self):
        self.order = AcquisitionOrder()
        self.budget = control.new_budget()
        self.commitment = self.audit = self.train_release = self.test_release = None
        self.journal = []
        self.closed = False

    def append(self, event, record):
        require(not self.closed, "terminal already sealed")
        item = {"sequence":len(self.journal), "previous":sha(canonical(self.journal[-1])) if self.journal else "0"*64,
                "event":event, "record":record}
        self.journal.append(item)
        return sha(canonical(item))

    def bind_custody(self, commitment, audit, train_release):
        require(self.commitment is None and self.order.current() == RUNS[0] and not self.order.seals,
                "custody must precede acquisition")
        require(all(digest(x) for x in (commitment,audit,train_release)), "invalid custody binding")
        self.commitment,self.audit,self.train_release = commitment,audit,train_release
        return self.append("CUSTODY_BOUND", {"commitment":commitment,"audit":audit,"train_release":train_release})

    def checkpoint(self, run, update, seal, parameters):
        require(self.train_release is not None, "TRAIN release absent")
        self.order.record_checkpoint(run,update,seal,parameters)
        return self.append("CHECKPOINT_SEALED",{"run":run,"update":update,"seal":seal,"parameters":parameters})

    def reserve_update(self, run, update, before, wall_ns, output_bytes, rss_bound, thread_bound):
        require(self.train_release is not None, "TRAIN release absent")
        ok = self.order.reserve_step(self.budget,run,update,before,wall_ns,output_bytes,rss_bound,thread_bound)
        self.append("UPDATE_RESERVED" if ok else "RESOURCE_STOP",{"run":run,"update":update,"before":before,
                    "wall_ns":wall_ns,"output_bytes":output_bytes,"rss_bound":rss_bound,"thread_bound":thread_bound})
        return ok

    def commit_update(self, run, record, observed, rss, threads, disk, io):
        require(record["train_release"] == self.train_release, "TRAIN release changed")
        ok = self.order.commit_step(self.budget,run,record,observed,rss,threads,disk,io)
        self.append("UPDATE_COMMITTED" if ok else "UPDATE_INVALID",
                    {"transition":record,"work":vars(observed),"rss":rss,"threads":threads,"disk":disk,"io":io})
        return ok

    def finish_run(self, run, terminal):
        self.order.finish_run(run,terminal)
        return self.append("RUN_TERMINAL",{"run":run,"terminal":terminal})

    def close_acquisition(self):
        snapshot = sha(canonical(self.journal))
        payload,closure = self.order.close(snapshot)
        self.append("ACQUISITION_CLOSED",{"closure":closure,"binding":payload})
        return closure

    def authorize_live(self, authority):
        # Do not substitute a caller flag, fake receipt, or matching hash for authority.
        return control.admit_live(authority)

    def bind_test_live(self, release, authority):
        self.authorize_live(authority)
        require(self.order.closure is not None and self.test_release is None,
                "TEST requires completed acquisition, once")
        require(release["acquisition_closure"] == self.order.closure and digest(release["receipt"]),
                "TEST closure/receipt mismatch")
        self.test_release = release["receipt"]
        return self.append("TEST_RELEASE",{"closure":self.order.closure,"receipt":self.test_release})

    def reserve_panel_live(self, panel, release, wall_ns, output_bytes, rss_bound, thread_bound, authority):
        self.authorize_live(authority)
        require(self.test_release is not None and release["receipt"] == self.test_release,
                "TEST release absent or changed")
        return self.order.reserve_score(self.budget,panel,release,wall_ns,output_bytes,rss_bound,thread_bound)

    def commit_panel_live(self, panel, prediction_seal, observed, rss, threads, disk, io, authority):
        self.authorize_live(authority)
        require(self.test_release is not None and digest(prediction_seal), "sealed prediction required")
        ok = self.order.commit_score(self.budget,panel,observed,rss,threads,disk,io)
        self.append("PREDICTION_SEALED" if ok else "PREDICTION_INVALID",
                    {"panel":panel,"seal":prediction_seal,"work":vars(observed),"rss":rss,"threads":threads,"disk":disk,"io":io})
        return ok

    def seal_terminal(self, terminal_verified, observed, rss, threads, disk, io):
        require(not self.closed, "terminal already sealed")
        self.budget.begin_cleanup()
        self.budget.observe(observed,True,rss,threads,disk,io)
        status = self.budget.status(terminal_verified)
        # A complete counter ledger is not a completed scientific assay.
        if status == "COMPLETE" and (self.test_release is None or self.order.scored != set(PANELS)):
            status = "UNRESOLVED"
        record={"status":status,"journal_snapshot":sha(canonical(self.journal)),
                "charged":vars(self.budget.charged),"attempted":vars(self.budget.attempted),
                "completed":vars(self.budget.completed)}
        self.append("TERMINAL",record)
        self.closed=True
        return record


def dispatch_live(role, stage, payload, authority):
    """Fixed role adapters, callable only after real authority is authenticated.
    Each invocation must be inside its own OS-controlled role boundary.
    Persistent learner state belongs only to the isolated learner, not control.
    No approved transport exists yet; control.admit_live always denies.
    """
    check_message(role,stage,payload)
    control.admit_live(authority)
    raise PermissionError("LC01 isolated role transport not admitted")


def synthetic_control_check():
    """Exercise the exact coordinator with opaque fixture digests; zero model work.
    No scientific seed is instantiated, RUNS are only frozen order identifiers.
    Full 6000 synthetic journal transitions are not scientific updates.
    """
    def h(x):return sha(canonical(["FIXTURE_NOT_SCIENCE",x]))
    def denied(fn):
        try:fn()
        except PermissionError:return
        raise AssertionError("expected denial")
    s=ScientificSupervisor()
    denied(lambda:s.checkpoint(RUNS[0],0,h("seal"),h("params")))
    s.bind_custody(h("private"),h("audit"),h("train"))
    denied(lambda:s.checkpoint(RUNS[1],0,h("seal"),h("params")))
    for run in RUNS:
        before=h([run,0]);s.checkpoint(run,0,h([run,"initial"]),before)
        for update in range(1,1001):
            assert s.reserve_update(run,update,before,1000,0,1,1)
            after=h([run,update])
            rec={"arm":run[0],"seed":run[1],"update":update,"before":before,"after":after,
                 "loss":0.0,"train_rows":512,"train_release":h("train")}
            assert s.commit_update(run,rec,replace(control.TRAIN_UNIT,active_ns=1),1,1,0,0)
            before=after
        s.checkpoint(run,1000,h([run,"final"]),before)
        s.finish_run(run,h([run,"terminal"]))
    closure=s.close_acquisition()
    denied(s.close_acquisition)
    denied(lambda:s.bind_test_live({"acquisition_closure":closure,"receipt":h("test")},None))
    denied(lambda:s.reserve_panel_live(PANELS[0],{},1,1,1,1,None))
    check_message("learner","initial",dict.fromkeys(ROLE_INPUT["initial"],"dummy"))
    denied(lambda:check_message("learner","initial",{**dict.fromkeys(ROLE_INPUT["initial"],"dummy"),"private_roster":"dummy"}))
    denied(lambda:check_message("learner","test_release",dict.fromkeys(ROLE_INPUT["test_release"],"dummy")))
    denied(lambda:check_message("evaluator","predict",{**dict.fromkeys(ROLE_INPUT["predict"],"dummy"),"labels":"dummy"}))
    denied(lambda:dispatch_live("custodian","custody",{"manifest":h("manifest")},None))
    terminal=s.seal_terminal(True,Work(active_ns=1),1,1,0,0)
    assert terminal["status"]=="UNRESOLVED" and len(s.order.seals)==12
    assert s.budget.completed.updates==6000 and s.budget.completed.score_rows==0
    # Independent preventive-stop and observed breach paths.
    stop=ScientificSupervisor();stop.bind_custody(h(1),h(2),h(3))
    stop.checkpoint(RUNS[0],0,h(4),h(5))
    assert not stop.reserve_update(RUNS[0],1,h(5),1800*10**9,0,1,1)
    assert stop.seal_terminal(True,Work(active_ns=1),1,1,0,0)["status"]=="RESOURCE_LIMIT_UNRESOLVED"
    bad=ScientificSupervisor();bad.bind_custody(h(1),h(2),h(3))
    bad.checkpoint(RUNS[0],0,h(4),h(5))
    assert bad.reserve_update(RUNS[0],1,h(5),1000,0,1,1)
    rec={"arm":RUNS[0][0],"seed":RUNS[0][1],"update":1,"before":h(5),"after":h(6),"train_rows":512,"train_release":h(3)}
    assert not bad.commit_update(RUNS[0],rec,replace(control.TRAIN_UNIT,active_ns=1),1,5,0,0)
    assert bad.seal_terminal(True,Work(active_ns=1),1,1,0,0)["status"]=="INVALID"
    return {"fixture_only":True,"synthetic_control_transitions":6000,"synthetic_checkpoint_seals":12,
            "acquisition_order":"PASS","phase_denial":"PASS","role_message_denial":"PASS",
            "preventive_stop":"PASS","breach_invalid":"PASS","scientific_forwards":0,
            "scientific_updates":0,"scientific_rosters":0,"live_transport_admitted":False,
            "os_isolation_proven":False,"hard_thread_enforcement_proven":False}
