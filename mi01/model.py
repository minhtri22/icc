"""MI01 V02 native token model. NumPy FP64, explicit gradients; no data/oracle imports."""
import hashlib
import math
import numpy as np

ANSWER = (9, 10, 18)
COUNTS = {"B":1155, "A":1411, "R":1149}
COMMON = {"E":(20,8), "W_h":(16,16), "W_e":(16,8), "b_h":(16,),
          "w_eos":(16,), "b_eos":(1,)}
CELL = {"P_h":(16,16), "b_p":(16,), "R":(4,4), "M":(32,6),
        "b":(32,), "V":(2,32), "d":(2,)}

def shapes(arm):
    if arm=="R":
        return {**COMMON,"U_r":(30,16),"b_r":(30,),"V_r":(2,30),"d_r":(2,)}
    if arm not in ("A","B"):
        raise ValueError("arm")
    return {**COMMON,**CELL,**({"C":(32,8)} if arm=="A" else {})}

def check(arm,w):
    ss=shapes(arm)
    if tuple(w)!=tuple(ss) or any(w[k].shape!=v or w[k].dtype!=np.float64 or
                                not np.isfinite(w[k]).all() for k,v in ss.items()):
        raise ValueError("parameter binding")
    if sum(x.size for x in w.values())!=COUNTS[arm]:
        raise ValueError("parameter count")

def init(arm,seed):
    if type(seed)!=int or seed<0:
        raise ValueError("seed")
    w={}
    for k,sh in shapes(arm).items():
        if k in ("b_h","b_eos","b_p","b","d","C","b_r","d_r"):
            w[k]=np.zeros(sh,dtype=np.float64)
            continue
        limit=.1 if k=="R" else math.sqrt(6/sum(sh if len(sh)==2 else (1,sh[0])))
        vals=[]
        for i in range(math.prod(sh)):
            d=hashlib.sha256(f"MI01-V01|{seed}|{k}|{i}".encode("utf-8")).digest()
            u=(int.from_bytes(d[:8],"big")>>11)/(1<<53)
            vals.append((2*u-1)*limit)
        w[k]=np.array(vals,dtype=np.float64).reshape(sh)
    check(arm,w)
    return w

def zeros(w):
    return {k:np.zeros_like(v) for k,v in w.items()}

def checkpoint(arm,w):
    check(arm,w)
    return b"".join(v.astype("<f8",copy=False).tobytes(order="C") for v in w.values())

def restore(arm,raw):
    if len(raw)!=8*COUNTS[arm]:
        raise ValueError("checkpoint length")
    w={}; pos=0
    for k,sh in shapes(arm).items():
        n=math.prod(sh)*8
        w[k]=np.frombuffer(raw[pos:pos+n],dtype="<f8").astype(np.float64,copy=True).reshape(sh)
        pos+=n
    check(arm,w)
    return w

def softmax(z):
    a=np.exp(z-z.max(axis=-1,keepdims=True))
    return a/a.sum(axis=-1,keepdims=True)

def softgrad(p,d):
    return p*(d-(d*p).sum(axis=-1,keepdims=True))

def sigmoid(z):
    return np.exp(-np.logaddexp(0.,-z))

def cell(arm,w,x,q,l,r):
    p=softmax(w["R"]); routes=x@p.T
    u=(routes*l).sum(axis=1); v=(routes*r).sum(axis=1)
    f=np.column_stack((u,v,q))
    c=np.column_stack((l,r))
    pre=f@w["M"].T+w["b"]
    if arm=="A":
        pre+=c@w["C"].T
    a=np.maximum(pre,0.)
    return a@w["V"].T+w["d"],(x,q,l,r,p,routes,f,c,pre,a)

def cell_back(arm,w,cache,dz,g):
    x,q,l,r,p,routes,f,c,pre,a=cache
    g["V"]+=dz.T@a; g["d"]+=dz.sum(axis=0)
    dp=(dz@w["V"])*(pre>0.)
    g["M"]+=dp.T@f; g["b"]+=dp.sum(axis=0)
    dc=dp@w["C"] if arm=="A" else np.zeros_like(c)
    if arm=="A":
        g["C"]+=dp.T@c
    df=dp@w["M"]
    dr=df[:,:1]*l+df[:,1:2]*r
    g["R"]+=softgrad(p,dr.T@x)
    return dr@p,df[:,2:],df[:,:1]*routes+dc[:,:4],df[:,1:2]*routes+dc[:,4:]

def head(arm,w,h):
    e=h@w["w_eos"]+w["b_eos"][0]
    if arm=="R":
        pre=h@w["U_r"].T+w["b_r"]; a=np.maximum(pre,0.)
        z=a@w["V_r"].T+w["d_r"]
        cache=(h,pre,a)
    else:
        b=h@w["P_h"].T+w["b_p"]
        x=sigmoid(b[:,:4]); q,l,r=(softmax(b[:,i:i+4]) for i in (4,8,12))
        z,c=cell(arm,w,x,q,l,r); cache=(h,c)
    logits=np.column_stack((z,e))
    if not np.isfinite(logits).all():
        raise ArithmeticError("nonfinite logits")
    return logits,cache

def head_back(arm,w,cache,dz,g):
    h=cache[0]; db=dz[:,:2]; de=dz[:,2]
    g["w_eos"]+=de@h; g["b_eos"]+=de.sum()
    dh=de[:,None]*w["w_eos"]
    if arm=="R":
        _,pre,a=cache
        g["V_r"]+=db.T@a; g["d_r"]+=db.sum(axis=0)
        dp=(db@w["V_r"])*(pre>0.)
        g["U_r"]+=dp.T@h; g["b_r"]+=dp.sum(axis=0)
        return dh+dp@w["U_r"]
    c=cache[1]; x,q,l,r=c[:4]
    dx,dq,dl,dr=cell_back(arm,w,c,db,g)
    d=np.column_stack((dx*x*(1-x),softgrad(q,dq),softgrad(l,dl),softgrad(r,dr)))
    g["P_h"]+=d.T@h; g["b_p"]+=d.sum(axis=0)
    return dh+d@w["P_h"]

def advance(w,h,tok):
    return np.tanh(h@w["W_h"].T+w["E"][tok]@w["W_e"].T+w["b_h"])

def valid_rows(rows):
    if not rows or len(rows)>64:
        raise ValueError("batch size")
    for p,y in rows:
        if not (p and p[-1]==17 and len(p)<=30 and 2<=len(y)<=4 and y[-1]==18 and
                all(type(v)==int and 0<=v<20 for v in p) and
                all(v in (9,10) for v in y[:-1])):
            raise ValueError("raw token contract")

def teacher(arm,w,rows,gradient=False):
    """Teacher forced prediction; one head row per completion target; no padding token."""
    valid_rows(rows); n=len(rows)
    streams=[p+y[:-1] for p,y in rows]
    lengths=[len(s) for s in streams]; h=np.zeros((n,16),dtype=np.float64)
    cache=[]; gathered=[]; coords=[]; target=[]
    for t in range(max(lengths)):
        idx=np.array([i for i,k in enumerate(lengths) if t<k],dtype=np.int64)
        tok=np.array([streams[i][t] for i in idx],dtype=np.int64)
        prev=h[idx].copy()
        out=advance(w,prev,tok)
        h[idx]=out
        if gradient:
            cache.append((idx,tok,prev,out))
        for j,i in enumerate(idx.tolist()):
            k=t-len(rows[i][0])+1
            if 0<=k<len(rows[i][1]):
                gathered.append(out[j]);coords.append((t,i,k));target.append(ANSWER.index(rows[i][1][k]))
    if not gathered:
        raise ValueError("no targets")
    logits,hc=head(arm,w,np.stack(gathered))
    y=np.asarray(target); d=logits-logits.max(axis=1,keepdims=True)
    loss=float(np.mean(np.log(np.exp(d).sum(axis=1))-d[np.arange(len(y)),y]))
    if not math.isfinite(loss):
        raise ArithmeticError("loss")
    pred=[[] for _ in rows]
    for (t,i,k),z in zip(coords,logits):
        if k!=len(pred[i]):
            raise RuntimeError("target order")
        pred[i].append(z.tolist())
    stat={"transitions":sum(lengths),"head_rows":len(target),"targets":len(target)}
    if not gradient:
        return loss,pred,stat
    dz=softmax(logits);dz[np.arange(len(y)),y]-=1.;dz/=len(y)
    g=zeros(w); dh=head_back(arm,w,hc,dz,g)
    add=np.zeros((max(lengths),n,16),dtype=np.float64)
    for (t,i,k),dd in zip(coords,dh):
        add[t,i]+=dd
    flow=np.zeros((n,16),dtype=np.float64)
    for t in range(len(cache)-1,-1,-1):
        idx,tok,prev,out=cache[t]
        da=(flow[idx]+add[t,idx])*(1-out*out)
        g["W_h"]+=da.T@prev;g["W_e"]+=da.T@w["E"][tok]
        g["b_h"]+=da.sum(axis=0)
        np.add.at(g["E"],tok,da@w["W_e"])
        flow[idx]=da@w["W_h"]
    check(arm,g)
    return loss,g,stat

def free(arm,w,prompts):
    """Prompt-only inference. No expected completion length or semantic metadata."""
    if not prompts or len(prompts)>64:
        raise ValueError("batch")
    for p in prompts:
        if not p or p[-1]!=17 or len(p)>30 or any(type(t)!=int or not 0<=t<20 for t in p):
            raise ValueError("prompt")
    n=len(prompts); h=np.zeros((n,16),dtype=np.float64)
    transitions=0;heads=0
    for t in range(max(map(len,prompts))):
        idx=np.array([i for i,p in enumerate(prompts) if t<len(p)],dtype=np.int64)
        tok=np.array([prompts[i][t] for i in idx],dtype=np.int64)
        h[idx]=advance(w,h[idx],tok); transitions+=len(idx)
    active=np.arange(n); result=[[] for _ in prompts]; emitted=[[] for _ in prompts]
    for step in range(4):
        if len(active)==0:
            break
        z,_=head(arm,w,h[active]); heads+=len(active)
        keep=[];next_tokens=[]
        for i,v in zip(active.tolist(),z):
            m=v.max()
            tok=ANSWER[int(np.argmax(v))]
            # Emit deterministic argmax on ties but retain tie for independent scoring.
            result[i].append(v.tolist());emitted[i].append(tok)
            if tok!=18 and step<3:
                keep.append(i); next_tokens.append(tok)
        active=np.asarray(keep,dtype=np.int64)
        if len(active):
            h[active]=advance(w,h[active],np.asarray(next_tokens,dtype=np.int64))
            transitions+=len(active)
    return result,emitted,{"transitions":transitions,"head_rows":heads}

def adam(arm,w,m,v,g,step):
    if not 1<=step<=608:
        raise ValueError("update ceiling")
    norm=float(np.sqrt(sum(float(np.sum(a*a)) for a in g.values())))
    if not math.isfinite(norm):
        raise ArithmeticError("gradient norm")
    scale=1/max(1.,norm)
    b1=b2=1.
    for _ in range(step):
        b1*=.9;b2*=.999
    for k in w:
        a=g[k]*scale
        m[k]=.9*m[k]+(1-.9)*a
        v[k]=.999*v[k]+(1-.999)*a*a
        w[k]-=.003*(m[k]/(1-b1))/(np.sqrt(v[k]/(1-b2))+1e-8)
    check(arm,w);check(arm,m);check(arm,v)
    return norm

def epoch_order(n,seed,epoch):
    if not 1<=epoch<=8:
        raise ValueError("epoch")
    return sorted(range(n),key=lambda i:(hashlib.sha256(
        f"MI01-V01|order|{seed}|{epoch}|{i}".encode("utf-8")).digest(),i))
