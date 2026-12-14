"""NSI01 exact design V01. Pure kernels; no live execution grant, no roster/oracle."""
import hashlib
import math
import numpy as np
from lc01 import model as lc, control
from cc03.reference import bias_divisors
from cc03.evidence import sha, canonical
SHAPES={"W_e":(12,20),"W_h":(12,12),"b_h":(12,),"W_g":(16,12),"b_g":(16,)}
SEEDS=(113,227,349)
ARMS=("I","R","J")
def validate(t):
    if set(t)!=set(SHAPES): raise ValueError("interface keys")
    for k,s in SHAPES.items():
        v=t[k]
        if v.shape!=s or v.dtype!=np.float64 or not np.isfinite(v).all(): raise ValueError("interface tensor")
def init(seed):
    if type(seed)!=int or seed<0: raise ValueError("seed")
    t={}
    for k,s in SHAPES.items():
        if len(s)==1: t[k]=np.zeros(s,dtype=np.float64); continue
        lim=math.sqrt(6/sum(s))
        t[k]=np.array([(2*((int.from_bytes(hashlib.sha256(f"ICC-F5-NSI01-V01|{seed}|{k}|{i}".encode("ascii")).digest()[:8],"big")>>11)/2**53)-1)*lim for i in range(math.prod(s))],dtype=np.float64).reshape(s)
    validate(t)
    return t
def soft(a):
    z=np.exp(a-a.max(axis=1,keepdims=True))
    return z/z.sum(axis=1,keepdims=True)
def sigmoid(a):
    return np.exp(-np.logaddexp(0.,-a))
def encode(t,ids):
    validate(t)
    if not isinstance(ids,np.ndarray) or ids.ndim!=2 or ids.shape[1]!=20 or not len(ids) or ids.dtype.kind not in "iu" or np.any((ids<0)|(ids>=20)): raise ValueError("token input")
    h=[np.zeros((len(ids),12),dtype=np.float64)]
    for i in range(20): h.append(np.tanh(h[-1]@t["W_h"].T+t["W_e"][:,ids[:,i]].T+t["b_h"]))
    g=h[-1]@t["W_g"].T+t["b_g"]
    if not np.isfinite(g).all(): raise ArithmeticError("nonfinite encoder")
    a=np.concatenate([sigmoid(g[:,:4])]+[soft(g[:,i:i+4]) for i in (4,8,12)],axis=1)
    return a,h
def core_forward(c,a):
    lc.check_params("B",c)
    if a.ndim!=2 or a.shape[1]!=16 or not len(a) or a.dtype!=np.float64 or not np.isfinite(a).all() or np.any((a<0)|(a>1)): raise ValueError("continuous interface")
    if any(not np.allclose(a[:,i:i+4].sum(axis=1),1.,rtol=0,atol=2e-15) for i in (4,8,12)): raise ValueError("simplex")
    x,q,l,r=np.split(a,4,axis=1)
    S=soft(c["R"]); rho=x@S.T
    u=np.column_stack(((rho*l).sum(axis=1),(rho*r).sum(axis=1)))
    f=np.concatenate((u,q),axis=1)
    pre=f@c["M"].T+c["b"]; h=np.maximum(pre,0.)
    z=h@c["V"].T+c["d"]
    if not all(np.isfinite(v).all() for v in (S,rho,u,f,pre,h,z)): raise ArithmeticError("nonfinite core")
    return z,u,(x,l,r,S,rho,f,pre,h)
def core_backward(c,cache,dz):
    x,l,r,S,rho,f,pre,h=cache
    dh=(dz@c["V"])*(pre>0.)
    df=dh@c["M"]
    du,dv=df[:,:1],df[:,1:2]
    drho=du*l+dv*r
    dS=drho.T@x
    dc={"R":S*(dS-(S*dS).sum(axis=1,keepdims=True)),"M":dh.T@f,"b":dh.sum(axis=0),"V":dz.T@h,"d":dz.sum(axis=0)}
    da=np.concatenate((drho@S,df[:,2:],du*rho,dv*rho),axis=1)
    return da,dc
def loss_gradient(t,c,ids,y):
    a,h=encode(t,ids); z,u,cache=core_forward(c,a)
    if y.shape!=(len(ids),) or y.dtype.kind not in "iu" or not np.isin(y,(0,1)).all(): raise ValueError("labels")
    zz=z-z.max(axis=1,keepdims=True); e=np.exp(zz); den=e.sum(axis=1,keepdims=True)
    loss=float(np.mean(np.log(den[:,0])-zz[np.arange(len(y)),y]))
    dz=e/den; dz[np.arange(len(y)),y]-=1.; dz/=len(y)
    da,dc=core_backward(c,cache,dz)
    dg=np.empty_like(a); dg[:,:4]=da[:,:4]*a[:,:4]*(1.-a[:,:4])
    for i in (4,8,12):
        p=a[:,i:i+4]; d=da[:,i:i+4]; dg[:,i:i+4]=p*(d-(p*d).sum(axis=1,keepdims=True))
    dt={k:np.zeros_like(v) for k,v in t.items()}
    dt["W_g"]=dg.T@h[-1]; dt["b_g"]=dg.sum(axis=0)
    back=dg@t["W_g"]
    for i in range(19,-1,-1):
        dh=back*(1.-h[i+1]**2)
        dt["W_h"]+=dh.T@h[i]; dt["b_h"]+=dh.sum(axis=0)
        np.add.at(dt["W_e"].T,ids[:,i],dh)
        back=dh@t["W_h"]
    validate(dt); lc.check_params("B",dc)
    if not math.isfinite(loss): raise ArithmeticError("nonfinite loss")
    return loss,dt,dc
def frozen_copy(c):
    lc.check_params("B",c)
    out={k:v.copy() for k,v in c.items()}
    for v in out.values(): v.flags.writeable=False
    return out
def start(arm,seed,c):
    if arm not in ARMS: raise ValueError("arm")
    t=init(seed)
    c={k:v.copy() for k,v in c.items()} if arm=="J" else frozen_copy(c)
    lc.check_params("B",c)
    train={**t,**({"core."+k:v for k,v in c.items()} if arm=="J" else {})}
    return t,c,{k:np.zeros_like(v) for k,v in train.items()},{k:np.zeros_like(v) for k,v in train.items()}
def step(arm,t,c,m,v,ids,y,index):
    if arm not in ARMS or type(index)!=int or not 1<=index<=608: raise ValueError("budget")
    train={**t,**({"core."+k:w for k,w in c.items()} if arm=="J" else {})}
    if set(train)!=set(m) or set(train)!=set(v): raise ValueError("optimizer membership")
    if arm!="J" and any(w.flags.writeable for w in c.values()): raise ValueError("freeze")
    loss,dt,dc=loss_gradient(t,c,ids,y)
    grad={**dt,**({"core."+k:w for k,w in dc.items()} if arm=="J" else {})}
    d1,d2=bias_divisors(index)
    nm={k:.9*m[k]+(1.-.9)*grad[k] for k in train}
    nv={k:.999*v[k]+(1.-.999)*grad[k]**2 for k in train}
    w={k:train[k]-.01*(nm[k]/d1)/(np.sqrt(nv[k]/d2)+1e-8) for k in train}
    nt={k:w[k] for k in SHAPES}; nc={k:w["core."+k] for k in lc.SHAPES} if arm=="J" else c
    validate(nt);lc.check_params("B",nc)
    return nt,nc,nm,nv,loss
def checkpoint(t,c):
    validate(t)
    return b"".join(t[k].astype("<f8",copy=False).tobytes(order="C") for k in SHAPES)+lc.checkpoint_bytes("B",c)
def decode(b):
    if type(b)!=bytes or len(b)!=910*8: raise ValueError("checkpoint size")
    t={};p=0
    for k,s in SHAPES.items():
        n=8*math.prod(s);t[k]=np.frombuffer(b[p:p+n],dtype="<f8").astype(np.float64,copy=True).reshape(s);p+=n
    validate(t);return t,lc.decode_checkpoint("B",b[p:])
def predict(t,c,ids):
    a,_=encode(t,ids);z,u,_=core_forward(c,a);return z,u,a
def hard(a):
    if a.ndim!=2 or a.shape[1]!=16 or not np.isfinite(a).all(): raise ValueError("bad latent")
    out=np.zeros_like(a); out[:,:4]=a[:,:4]>.5
    ok=np.all(a[:,:4]!=.5,axis=1)
    for i in (4,8,12):
        b=a[:,i:i+4]; arg=np.argmax(b,axis=1)
        ok &= (b==b.max(axis=1,keepdims=True)).sum(axis=1)==1
        out[np.arange(len(a)),i+arg]=1.
    ok &= np.argmax(out[:,8:12],axis=1)!=np.argmax(out[:,12:16],axis=1)
    return out,ok
# Reuse LC01 fail-closed stage boundary and CC03 evidence serialization.
# No launcher/roster or TEST release path is installed in implementation-only V01.
def train_arrays(tokens,labels,release):
    if set(release)!={"tokens_sha256","labels_sha256","count"} or release["count"]!=384 or type(tokens)!=bytes or len(tokens)!=7680 or type(labels)!=bytes or len(labels)!=384: raise ValueError("TRAIN release")
    if sha(tokens)!=release["tokens_sha256"] or sha(labels)!=release["labels_sha256"]: raise ValueError("release digest")
    ids=np.frombuffer(tokens,dtype=np.uint8).copy().reshape(384,20);y=np.frombuffer(labels,dtype=np.uint8).copy()
    if np.any(ids>=20) or not np.isin(y,(0,1)).all(): raise ValueError("illegal inputs")
    ids.flags.writeable=False;y.flags.writeable=False
    return ids,y,sha(canonical(release))
def start_live(*args,**kwargs): control.admit_live()
def step_live(*args,**kwargs): control.admit_live()
def evaluate_live(*args,**kwargs): control.admit_live()
