"""NSI01 V01 prediction and verifier-side ledger primitives. No roster generation or live entrypoint."""
import itertools
import hashlib
import numpy as np
from cc03.evidence import canonical, sha, seal_bytes, publish, readback
from cc03.control import Work, Budget, MIB, GIB
# Verifier-only semantics. Learner must never import this module.
TABLE={0:"0001",2:"1101",3:"1011"}
MAP={0:3,2:2,3:1}
COUNT={"TRAIN":384,"TEST":768}
EXPECTED={"TRAIN":(384,384,384,192,0,192),"TEST":(768,768,768,384,768,384)}
CHANGED={"TRAIN":(192,0,192,64,0,0),"TEST":(384,0,384,128,192,0)}
NAMES=("selected","irrelevant","operator","swap","one_role","serialization")
def budget():
    return Budget(Work(5472,2101248,32832,5472,5472,30,64*MIB,1800*10**9),
                  Work(artifact_bytes=MIB,active_ns=60*10**9),2*GIB,4)
def bound_members(kind,binding,members):
    if kind not in ("checkpoint","prediction","verification"): raise ValueError("kind")
    if not isinstance(binding,dict) or not binding or any(not isinstance(v,str) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v) for v in binding.values()): raise ValueError("hash bindings")
    return {"binding.json":canonical({"schema":"icc-nsi01/"+kind+"/1","binding":binding,"members":{k:sha(v) for k,v in members.items()}}),**members}
def seal_publish(root,kind,binding,members,principal,seq,active_ns,reserved):
    m=bound_members(kind,binding,members)
    role={"checkpoint":"learner","prediction":"evaluator","verification":"verifier"}[kind]
    seal=seal_bytes(m,role,principal,seq,active_ns,sha(canonical(binding)))
    result=publish(root,m,seal,reserved)
    if readback(root,seal,reserved)!=m: raise RuntimeError("readback")
    return result
def observed_member(ids,z,u,a):
    n=len(ids)
    if ids.shape!=(n,20) or ids.dtype.kind not in "iu" or np.any((ids<0)|(ids>=20)) or z.shape!=(n,2) or u.shape!=(n,2) or a.shape!=(n,16): raise ValueError("prediction shape")
    # Seal native binary64 observations without coercing a nonfinite value into a valid prediction.
    values=np.column_stack((z,u,a)).astype("<f8",copy=False)
    return {"tokens.bin":ids.astype(np.uint8,copy=False).tobytes(),"observed.bin":values.tobytes(),
            "observed.json":canonical({"rows":n,"columns":["z0","z1","u","v"]+["latent"+str(i) for i in range(16)],"dtype":"<f8"})}
def parse_key(k):
    q,i,j,x,v=k
    if q not in TABLE or i not in range(4) or j not in range(4) or i==j or x not in range(16) or v not in (0,1): raise ValueError("key")
    return q,i,j,x,v
def bit(x,i): return (x>>i)&1
def oracle(k):
    q,i,j,x,v=parse_key(k);return int(TABLE[q][2*bit(x,i)+bit(x,j)])
def typed(k):
    q,i,j,x,v=parse_key(k);a=np.zeros(16,dtype=np.float64);a[:4]=[bit(x,n) for n in range(4)]
    a[4+MAP[q]]=a[8+i]=a[12+j]=1.
    return a
def token_ids(k):
    q,i,j,x,v=parse_key(k)
    hist=[1,9,2,9] if v==0 else [2,9,1,9]
    # Vocabulary: BOS=0,H0=1,H1=2,KEEP=3,RESET=4,A=5..D=8,0=9,1=10,Q0=11..Q3=14,SEP=16,OUT=17.
    cur=[t for r in (range(4) if v==0 else range(3,-1,-1)) for t in (5+r,9+bit(x,r))]
    return bytes([0,*hist,3,*cur,16,11+q,5+i,5+j,16,17])
def classify(a,b):
    qa,i,j,x,v=a;qb,k,l,w,s=b
    if (i,j,x,v)==(k,l,w,s) and qa!=qb:return "operator"
    if (qa,i,j,x)==(qb,k,l,w) and v!=s:return "serialization"
    if (qa,i,j,v)==(qb,k,l,s) and (x^w).bit_count()==1:
        return "selected" if (x^w)&((1<<i)|(1<<j)) else "irrelevant"
    if (qa,x,v)==(qb,w,s):
        if i==l and j==k:return "swap"
        if (i==k)!=(j==l):return "one_role"
    return None
def score_panel(partition,keys,token_bytes,observed_bytes,hard_bits=None):
    n=COUNT[partition]
    if len(keys)!=n or len(set(keys))!=n or len(token_bytes)!=n*20 or len(observed_bytes)!=n*20*8:raise ValueError("incomplete panel")
    arr=np.frombuffer(observed_bytes,dtype="<f8").reshape(n,20)
    if not np.isfinite(arr).all():raise ValueError("invalid nonfinite evidence")
    y=np.array([oracle(k) for k in keys])
    for p,k in enumerate(keys):
        q,i,j,x,v=parse_key(k)
        if ((i^j)==1)!=(partition=="TRAIN") or token_bytes[20*p:20*(p+1)]!=token_ids(k):raise ValueError("split/token binding")
    exact=arr[np.arange(n),y]>arr[np.arange(n),1-y]
    a=arr[:,4:]; tgt=np.stack([typed(k) for k in keys])
    semantic=np.all((a[:,:4]>.5)==tgt[:,:4],axis=1)&np.all(a[:,:4]!=.5,axis=1)
    for i in (4,8,12):
        b=a[:,i:i+4];semantic &= (b==b.max(axis=1,keepdims=True)).sum(axis=1)==1
        semantic &= np.argmax(b,axis=1)==np.argmax(tgt[:,i:i+4],axis=1)
    groups={}
    for p,(q,i,j,x,v) in enumerate(keys):groups.setdefault((q,i,j,x&~((1<<i)|(1<<j))),[]).append(p)
    if len(groups)!=n//8 or any(len(v)!=8 for v in groups.values()):raise ValueError("incomplete groups")
    counts={k:[0,0,0,0] for k in NAMES}
    for i,j in itertools.combinations(range(n),2):
        c=classify(keys[i],keys[j])
        if c is not None:
            d=counts[c]; changed=bool(y[i]!=y[j]);good=bool(exact[i] and exact[j])
            d[0]+=1;d[1]+=changed;d[2]+=good;d[3]+=changed and good
    if tuple(counts[k][0] for k in NAMES)!=EXPECTED[partition] or tuple(counts[k][1] for k in NAMES)!=CHANGED[partition]:raise ValueError("witness denominator")
    per={q:int(exact[[k[0]==q for k in keys]].sum()) for q in TABLE}
    if hard_bits is not None:
        if len(hard_bits)!=n or any(v not in (-1,0,1) for v in hard_bits):raise ValueError("hard evidence")
        hard_correct=int((np.asarray(hard_bits)==y).sum())
    else:hard_correct=None
    return {"rows":n,"binary_correct":int(exact.sum()),"per_operator":per,"groups_exact":sum(bool(exact[v].all()) for v in groups.values()),"semantics_exact":int(semantic.sum()),"hard_correct":hard_correct,"witnesses":counts}
