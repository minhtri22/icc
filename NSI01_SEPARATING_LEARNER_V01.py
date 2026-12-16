"""CP192 learner boundary. Receives only own released tokens/labels, no oracle."""
import numpy as np
import NSI01_MODEL_V01 as n
from lc01 import model as lc
from cc03.evidence import sha,canonical

def need(ok,why):
    if not ok:raise ValueError(why)
def train_arrays(tokens,labels,release):
    need(type(release) is dict and set(release)=={"tokens_sha256","labels_sha256","count"} and type(release["count"]) is int and release["count"]==386,"386 release")
    need(type(tokens) is bytes and len(tokens)==7720 and type(labels) is bytes and len(labels)==386,"release size")
    need(sha(tokens)==release["tokens_sha256"] and sha(labels)==release["labels_sha256"],"release hash")
    ids=np.frombuffer(tokens,dtype=np.uint8).copy().reshape(386,20)
    y=np.frombuffer(labels,dtype=np.uint8).copy()
    need(np.all(ids<20) and np.isin(y,(0,1)).all(),"illegal token/label")
    ids.flags.writeable=False;y.flags.writeable=False
    return ids,y,sha(canonical(release))
def acquire(seed,core_raw,tokens,labels,release,updates,emit,work):
    need(type(seed) is int and seed>=0 and type(updates) is int and 1<=updates<=608,"seed/update")
    need(type(core_raw) is bytes and len(core_raw)==2448,"B306 size")
    ids,y,rd=train_arrays(tokens,labels,release)
    source=sha(core_raw);t,c,m,v=n.start("I",seed,lc.decode_checkpoint("B",core_raw))
    need(set(m)==set(v)==set(t) and sum(w.size for w in m.values())==604,"optimizer membership")
    initial=n.checkpoint(t,c);previous=sha(initial)
    need(initial[4832:]==core_raw,"initial frozen core")
    emit("snapshot",0,initial,{"core_source":source,"train_release":rd})
    for i in range(1,updates+1):
        nt,nc,nm,nv,loss=work(i,lambda:n.step("I",t,c,m,v,ids,y,i))
        after=n.checkpoint(nt,nc);h=sha(after)
        need(after[4832:]==core_raw and all(not w.flags.writeable for w in nc.values()),"frozen core")
        emit("transition",i,None,{"before":previous,"after":h,"loss_fp64le":np.asarray([loss],dtype="<f8").tobytes().hex(),
                                  "train_rows":len(ids),"train_release":rd})
        t,c,m,v=nt,nc,nm,nv;previous=h
    final=n.checkpoint(t,c)
    need(sha(final)==previous and final[4832:]==core_raw,"terminal core")
    emit("snapshot",updates,final,{"core_source":source,"train_release":rd})
    emit("terminal",updates,None,{"initial":sha(initial),"final":sha(final),"core_source":source,
                                  "train_release":rd,"updates":updates,"train_rows":updates*len(ids)})
