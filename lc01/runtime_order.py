"""LC01 serial order and closure binding. No process launch and no authority minting.
Supervisor must authenticate grants, resource observations, role and seal provenance.
"""
from dataclasses import replace
from cc03.evidence import canonical, sha
from lc01.control import TRAIN_UNIT, SCORE_UNIT, admit_live

RUNS = tuple((arm,seed) for seed in (113,227,349) for arm in ("A","B"))
PANELS = tuple((arm,seed,update) for arm,seed in RUNS for update in (0,1000))


def digest(s):
    return type(s) is str and len(s)==64 and all(c in "0123456789abcdef" for c in s)


class AcquisitionOrder:
    def __init__(self):
        self.next_step = {r:1 for r in RUNS}
        self.seals = {}
        self.parameters = {}
        self.terminals = {}
        self.scored = set()
        self.closure = None

    def current(self):
        return next((r for r in RUNS if r not in self.terminals),None)

    def record_checkpoint(self, run, update, seal, parameter_sha):
        if (run!=self.current() or update not in (0,1000)
                or self.next_step[run]!=update+1 or (run,update) in self.seals
                or not digest(seal) or not digest(parameter_sha)):
            raise PermissionError("checkpoint order or binding")
        if update==1000 and self.parameters.get(run)!=parameter_sha:
            raise PermissionError("final parameter hash does not match last commit")
        self.seals[run,update]=seal
        self.parameters[run]=parameter_sha

    def reserve_step(self,budget,run,step,before,wall_ns,output_bytes,rss,threads):
        if (run!=self.current() or step!=self.next_step[run] or step>1000
                or (run,0) not in self.seals or self.parameters[run]!=before):
            raise PermissionError("TRAIN order, initial seal or parameter identity")
        return budget.reserve(f"train-{run[0]}-{run[1]}-{step}",
            replace(TRAIN_UNIT,active_ns=wall_ns,artifact_bytes=output_bytes),rss,threads)

    def commit_step(self,budget,run,record,observed,rss,threads,disk,io):
        step=self.next_step[run]
        if (run!=self.current() or not budget.in_flight
                or budget.in_flight[0]!=f"train-{run[0]}-{run[1]}-{step}"):
            raise PermissionError("unmatched TRAIN reservation")
        if ((record["arm"],record["seed"],record["update"])!=(*run,step)
                or record["before"]!=self.parameters[run] or not digest(record["after"])
                or record["train_rows"]!=512):
            raise ValueError("transition mismatch")
        full=all(getattr(observed,k)==getattr(TRAIN_UNIT,k) for k in (
            "updates","train_rows","score_rows","forward_batches","backward_batches","score_passes"))
        if budget.observe(observed,full,rss,threads,disk,io):
            self.parameters[run]=record["after"]
            self.next_step[run]+=1
            return True
        return False

    def finish_run(self,run,terminal_sha):
        if (run!=self.current() or self.next_step[run]!=1001
                or (run,1000) not in self.seals or not digest(terminal_sha)):
            raise PermissionError("run not complete")
        self.terminals[run]=terminal_sha

    def close(self,journal_snapshot):
        if self.current() is not None or len(self.seals)!=12 or not digest(journal_snapshot) or self.closure is not None:
            raise PermissionError("acquisition not closed")
        payload={"journal_snapshot":journal_snapshot,
            "terminal_receipts":[self.terminals[r] for r in RUNS],
            "checkpoint_seals":[self.seals[(a,s),u] for a,s,u in PANELS]}
        self.closure=sha(canonical(payload))
        return payload,self.closure

    def reserve_score(self,budget,panel,release,wall_ns,output_bytes,rss,threads):
        admit_live(release)  # No TEST authorization in current candidate.
        if (self.closure is None or release["acquisition_closure"]!=self.closure
                or panel not in PANELS or panel in self.scored
                or panel!=next((p for p in PANELS if p not in self.scored),None)):
            raise PermissionError("unreleased or out-of-order evaluation")
        return budget.reserve(f"score-{panel[0]}-{panel[1]}-{panel[2]}",
            replace(SCORE_UNIT,active_ns=wall_ns,artifact_bytes=output_bytes),rss,threads)

    def commit_score(self,budget,panel,observed,rss,threads,disk,io):
        if not budget.in_flight or budget.in_flight[0]!=f"score-{panel[0]}-{panel[1]}-{panel[2]}":
            raise PermissionError("unmatched evaluation reservation")
        full=all(getattr(observed,k)==getattr(SCORE_UNIT,k) for k in (
            "updates","train_rows","score_rows","forward_batches","backward_batches","score_passes"))
        if budget.observe(observed,full,rss,threads,disk,io):
            self.scored.add(panel)
            return True
        return False
