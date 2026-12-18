"""CP192 matched acquisition kernel for KF-RB01. No executable entrypoint.
Only own released TRAIN tokens/labels enter the learner. No verifier or TEST.
"""
import numpy as np
import ICC_KF_RB01_MODEL_V01 as rb
from NSI01_SEPARATING_LEARNER_V01 import train_arrays, need
from cc03.reference import bias_divisors
from cc03.evidence import sha


def step(t, c, m, v, ids, y, index):
    """Same full-batch output-only CE/Adam as NSI01 I; only 180 trainable scalars."""
    need(type(index) is int and 1 <= index <= 608, "budget")
    need(set(t)==set(m)==set(v)==set(rb.SHAPES), "optimizer membership")
    for block in (t,m,v):
        rb.validate(block)
    need(all(not x.flags.writeable for x in c.values()), "freeze")
    loss, grad = rb.loss_gradient(t,c,ids,y)
    d1,d2 = bias_divisors(index)
    nm = {k:.9*m[k]+(1.-.9)*grad[k] for k in t}
    nv = {k:.999*v[k]+(1.-.999)*grad[k]**2 for k in t}
    nt = {k:t[k]-.01*(nm[k]/d1)/(np.sqrt(nv[k]/d2)+1e-8) for k in t}
    for block in (nt,nm,nv):
        rb.validate(block)
    return nt,nm,nv,loss


def acquire(seed, core_raw, tokens, labels, release, updates, emit, work):
    need(type(seed) is int and seed in rb.B306_SHA256 and type(updates) is int and updates==608, "exact acquisition")
    ids,y,rd = train_arrays(tokens,labels,release)
    c = rb.load_b306(seed,core_raw)
    t = rb.init(seed)
    m,v = ({k:np.zeros_like(x) for k,x in t.items()} for _ in range(2))
    need(sum(x.size for x in t.values())==180, "optimizer count")
    source=sha(core_raw); initial=rb.checkpoint(t,c); previous=sha(initial)
    need(initial[1440:]==core_raw, "initial frozen core")
    emit("snapshot",0,initial,{"core_source":source,"train_release":rd})
    for i in range(1,updates+1):
        nt,nm,nv,loss=work(i,lambda:step(t,c,m,v,ids,y,i))
        after=rb.checkpoint(nt,c); h=sha(after)
        need(after[1440:]==core_raw and all(not x.flags.writeable for x in c.values()), "frozen core")
        emit("transition",i,None,{"before":previous,"after":h,
             "loss_fp64le":np.asarray([loss],dtype="<f8").tobytes().hex(),
             "train_rows":len(ids),"train_release":rd})
        t,m,v,previous=nt,nm,nv,h
    final=rb.checkpoint(t,c)
    need(sha(final)==previous and final[1440:]==core_raw, "terminal core")
    emit("snapshot",updates,final,{"core_source":source,"train_release":rd})
    emit("terminal",updates,None,{"initial":sha(initial),"final":sha(final),"core_source":source,
        "train_release":rd,"updates":updates,"train_rows":updates*len(ids)})
