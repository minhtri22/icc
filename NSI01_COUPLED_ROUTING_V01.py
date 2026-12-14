"""CP152 routing-only kernel. No encoder, labels, optimizer or model import."""
import itertools
import math
import numpy as np
from NSI01_CAUSAL_READOUT_V01 import need

NEW=("D010","D011","D100","D101")
ALL=tuple("D"+''.join(map(str,b)) for b in itertools.product((0,1),repeat=3))

def check(a):
    need(a.ndim==2 and a.shape[1]==16 and len(a)>0 and a.dtype==np.float64 and np.isfinite(a).all(),"latent shape/finite")
    need(np.all((a>=0)&(a<=1)),"latent range")
    for i in (4,8,12):
        need(np.allclose(a[:,i:i+4].sum(axis=1),1.,rtol=0,atol=2e-15),"simplex")

def route(raw,n,t,old_n,old_t):
    check(n);check(t);need(n.shape==t.shape,"matched latent shape")
    need(type(raw) is bytes and len(raw)==2448,"core bytes")
    a=np.frombuffer(raw,dtype="<f8");need(np.isfinite(a).all(),"core finite")
    R=a[:16].reshape(4,4);S=np.exp(R-R.max(axis=1,keepdims=True));S=S/S.sum(axis=1,keepdims=True)
    rho=[b[:,:4]@S.T for b in (n,t)]
    def pair(x,l):
        return np.column_stack(((rho[x]*l[:,8:12]).sum(axis=1),(rho[x]*l[:,12:16]).sum(axis=1)))
    nn=pair(0,n);tt=pair(1,t)
    need(old_n.shape==old_t.shape==nn.shape and np.isfinite(old_n).all() and np.isfinite(old_t).all(),"endpoint shape")
    need(np.allclose(nn,old_n,atol=1e-12,rtol=1e-12) and np.allclose(tt,old_t,atol=1e-12,rtol=1e-12),"endpoint parity")
    mixed={"01":pair(0,t),"10":pair(1,n)}
    need(all(np.isfinite(v).all() for v in mixed.values()),"finite mixed")
    # Separate scalar algebra verifier: same rho, role ordering independently indexed.
    for k,p in mixed.items():
        r=rho[int(k[0])];l=t if k[1]=="1" else n
        for j in range(len(r)):
            for side in range(2):
                v=math.fsum(float(r[j,i])*float(l[j,8+4*side+i]) for i in range(4))
                need(math.isclose(v,float(p[j,side]),rel_tol=1e-12,abs_tol=1e-12),"ordered role parity")
    return mixed,{"native_max_abs":float(np.max(np.abs(nn-old_n))),"typed_max_abs":float(np.max(np.abs(tt-old_t)))}

def make_input(cond,pair,n,t):
    need(cond in NEW and pair.shape==(len(n),2) and n.shape==t.shape,"condition shape")
    f=np.concatenate((pair,(t if cond[-1]=="1" else n)[:,4:8]),axis=1)
    verify_input(cond,f,pair,n,t)
    return f

def verify_input(cond,f,pair,n,t):
    need(cond in NEW and f.shape==(len(n),6) and f.dtype==np.float64 and np.isfinite(f).all(),"input shape")
    need(f[:,:2].tobytes()==pair.tobytes(),"route changed")
    need(f[:,2:].tobytes()==(t if cond[-1]=="1" else n)[:,4:8].tobytes(),"operator changed")

def factorial(v,binary):
    need(set(v)==set(ALL) and len({len(a) for a in v.values()})==1 and len(v["D000"])>0,"factorial layout")
    need(all(math.isfinite(float(x)) for a in v.values() for x in a),"finite")
    def summarize(a):
        need(all(math.isfinite(float(x)) for x in a),"finite contrast")
        return {"sum":sum(a),"mean":sum(a)/len(a),"positive":sum(x>0 for x in a),"negative":sum(x<0 for x in a),"zero":sum(x==0 for x in a)}
    out={"edges":{},"pair_interactions":{}}
    for k in ALL:
        for i,axis in enumerate("XLQ",1):
            if k[i]=="0":
                b=k[:i]+"1"+k[i+1:];d=[y-x for x,y in zip(v[k],v[b])]
                r=summarize(d)
                if binary:r.update(rescue=sum(x==1 for x in d),damage=sum(x==-1 for x in d),net=sum(d))
                out["edges"][axis+":"+k+"->"+b]=r
    for i,j in ((1,2),(1,3),(2,3)):
        for k in ALL:
            if k[i]==k[j]=="0":
                a=list(k);a[i]="1";b=list(k);b[j]="1";c=list(a);c[j]="1"
                out["pair_interactions"]["XLQ"[i-1]+"XLQ"[j-1]+":"+k]=summarize([d-b-c+a for a,b,c,d in zip(v[k],v["".join(a)],v["".join(b)],v["".join(c)])])
    out["three_way"]=summarize([sum((1 if k.count("1")%2 else -1)*x for k,x in zip(ALL,row)) for row in zip(*(v[k] for k in ALL))])
    if binary:out["patterns"]={p:sum(1 for _ in g) for p,g in itertools.groupby(sorted("".join(map(str,row)) for row in zip(*(v[k] for k in ALL))))}
    return out
