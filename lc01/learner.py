"""LC01 learner integration. No custodian or verifier import. No live entrypoint.
The approved role supervisor must authenticate a future acquisition grant before
calling any scientific stage. The current control.admit_live remains fail-closed.
"""
from dataclasses import dataclass
import numpy as np
from cc03.evidence import sha, canonical
from lc01 import model, control, evidence


@dataclass(frozen=True)
class LearnerState:
    arm: str
    seed: int
    update: int
    theta: dict
    m: dict
    v: dict
    train_digest: str


def train_arrays(features, labels, release):
    # Inputs contain only X/y, never raw keys, TEST or table assignments.
    if type(features) is not bytes or len(features) != 512*16*8:
        raise ValueError("TRAIN features byte count")
    if type(labels) is not bytes or len(labels) != 512:
        raise ValueError("TRAIN labels byte count")
    if set(release) != {"features_sha256","labels_sha256","count"} or release["count"] != 512:
        raise ValueError("TRAIN release schema")
    if sha(features) != release["features_sha256"] or sha(labels) != release["labels_sha256"]:
        raise ValueError("TRAIN release digest mismatch")
    X = np.frombuffer(features,dtype="<f8").astype(np.float64,copy=True).reshape(512,16)
    y = np.frombuffer(labels,dtype=np.uint8).astype(np.int64,copy=True)
    model.validate_x(X)
    if not np.isin(y,(0,1)).all():
        raise ValueError("illegal TRAIN labels")
    X.flags.writeable = False
    y.flags.writeable = False
    return X,y,sha(canonical(release))


def _start(arm, seed, train_digest):
    if arm not in ("A","B") or type(seed) is not int or seed not in model.SEEDS:
        raise ValueError("undeclared acquisition run")
    t = model.initialize(arm,seed)
    return LearnerState(arm,seed,0,t,
        {k:np.zeros_like(v) for k,v in t.items()},
        {k:np.zeros_like(v) for k,v in t.items()},train_digest)


def _step(state, X, y, train_digest):
    if state.update >= 1000 or state.train_digest != train_digest:
        raise PermissionError("update or TRAIN release binding")
    if X.shape != (512,16) or y.shape != (512,) or X.flags.writeable or y.flags.writeable:
        raise ValueError("audited read-only TRAIN release required")
    before = sha(model.checkpoint_bytes(state.arm,state.theta))
    loss,g = model.loss_gradient(state.arm,state.theta,X,y)
    w,m,v = model.adam(state.arm,state.theta,state.m,state.v,g,state.update+1)
    after = sha(model.checkpoint_bytes(state.arm,w))
    nxt = LearnerState(state.arm,state.seed,state.update+1,w,m,v,train_digest)
    # Caller must reserve a unit, retain observation, and commit exactly one transition.
    return nxt,{"arm":state.arm,"seed":state.seed,"update":nxt.update,
        "before":before,"after":after,"loss":loss,"train_rows":512,
        "train_release":train_digest}


def checkpoint(state,binding):
    if (state.arm,state.seed,state.update,state.train_digest) != (
            binding["arm"],binding["seed"],binding["update"],binding["train_release"]):
        raise ValueError("checkpoint/state mismatch")
    return evidence.checkpoint_members(binding,model.checkpoint_bytes(state.arm,state.theta))


def start_live(arm,seed,features,labels,release,authority):
    control.admit_live(authority)  # Always denies in this candidate.
    X,y,digest = train_arrays(features,labels,release)
    return _start(arm,seed,digest),X,y


def step_live(state,X,y,train_digest,authority):
    control.admit_live(authority)
    return _step(state,X,y,train_digest)
