"""I04 learner role: raw TRAIN bytes only. No roster, verifier or TEST imports.
Trusted procedural role boundary; no scientific entrypoint authorization.
"""
import numpy as np
import NSI01_MODEL_V01 as n
from cc03.evidence import sha
from lc01 import model as lc

def require(ok,why):
    if not ok: raise ValueError(why)

def acquire(arm,seed,core_raw,tokens,labels,release,updates,emit,work):
    """All data passed by value. emit seals and journals; no evaluator return/feedback."""
    require(type(core_raw) is bytes and len(core_raw)==2448,"B306 input size")
    require(type(updates) is int and 1<=updates<=608,"update limit")
    require(type(seed) is int and seed>=0,"seed")
    ids,y,release_digest=n.train_arrays(tokens,labels,release)
    source_hash=sha(core_raw)
    t,c,m,v=n.start(arm,seed,lc.decode_checkpoint("B",core_raw))
    require(sum(w.size for w in m.values())==(910 if arm=="J" else 604),"optimizer membership")
    initial=n.checkpoint(t,c); previous=sha(initial)
    emit("snapshot",0,initial,{"core_source":source_hash,"train_release":release_digest})
    for i in range(1,updates+1):
        def transition():
            return n.step(arm,t,c,m,v,ids,y,i)
        nt,nc,nm,nv,loss=work(i,transition)
        after=n.checkpoint(nt,nc); after_hash=sha(after)
        require(arm=="J" or sha(lc.checkpoint_bytes("B",nc))==source_hash,"frozen B306 mutation")
        emit("transition",i,None,{"before":previous,"after":after_hash,"loss_fp64le":np.asarray([loss],dtype="<f8").tobytes().hex(),
                                  "train_rows":len(ids),"train_release":release_digest})
        t,c,m,v=nt,nc,nm,nv;previous=after_hash
    final=n.checkpoint(t,c)
    require(sha(final)==previous and sha(core_raw)==source_hash,"terminal/source binding")
    emit("snapshot",updates,final,{"core_source":source_hash,"train_release":release_digest})
    emit("terminal",updates,None,{"initial":sha(initial),"final":sha(final),"core_source":source_hash,
                                  "train_release":release_digest,"updates":updates,"train_rows":updates*len(ids)})
