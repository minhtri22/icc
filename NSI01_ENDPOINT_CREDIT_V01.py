"""CP163 fixed-cache credit observation. No training or optimizer entrypoint."""
import numpy as np
import NSI01_MODEL_V01 as n
from NSI01_CAUSAL_READOUT_V01 import need

BLOCKS=(("X",slice(0,4)),("L",slice(8,16)),("Q",slice(4,8)))
FIELDS=(("a",16),("z",2),("uv",2),("dz",2),("j",6),("df",6),("rho",4),("common",4),("diff",4),("da",16),("dg",16),("seeds",36),("xcommon",4),("xdiff",4))
ATOL=RTOL=1e-12
def close(a,b,why):
    need(a.shape==b.shape and np.isfinite(a).all() and np.isfinite(b).all() and np.allclose(a,b,atol=ATOL,rtol=RTOL),why)
    return float(np.max(np.abs(a-b))) if a.size else 0.
def fp(a):return np.asarray(a,dtype="<f8").tobytes(order="C")
def flat(d,keys):return np.concatenate([d[k].ravel() for k in keys])
def local(a,cache,df):
    x,l,r,S,rho,f,pre,hh=cache
    du,dv=df[:,:1],df[:,1:2];common=(du+dv)*(l+r)/2;diff=(du-dv)*(l-r)/2
    da=np.concatenate(((du*l+dv*r)@S,df[:,2:],du*rho,dv*rho),axis=1)
    dg=activation(a,da)
    xc=(common@S)*x*(1-x);xd=(diff@S)*x*(1-x)
    close(xc+xd,dg[:,:4],"common differential parity")
    for d,p,g in ((du,l,dg[:,8:12]),(dv,r,dg[:,12:16])):
        bound=np.abs(d[:,0])*np.ptp(rho,axis=1)*np.minimum(.5,2*(1-p.max(1)))
        need(np.all(np.abs(g).sum(1)<=bound+ATOL),"role bound")
    return da,dg,common,diff,xc,xd
def activation(a,da):
    dg=np.empty_like(a);dg[:,:4]=da[:,:4]*a[:,:4]*(1-a[:,:4])
    for j in (4,8,12):
        p=a[:,j:j+4];d=da[:,j:j+4];dg[:,j:j+4]=p*(d-(p*d).sum(1,keepdims=True))
    return dg
def split(t,ids,h,seeds):
    N=len(ids);G=np.zeros((N,3,396));backnorm=np.empty((N,3,21));dhnorm=np.empty((N,3,20))
    row=np.arange(N)
    for b in range(3):
        back=seeds[:,b,:].copy();backnorm[:,b,0]=np.linalg.norm(back,axis=1)
        we=G[:,b,:240].reshape(N,12,20);wh=G[:,b,240:384].reshape(N,12,12);bh=G[:,b,384:]
        for k,i in enumerate(range(19,-1,-1)):
            dh=back*(1-h[i+1]**2);dhnorm[:,b,k]=np.linalg.norm(dh,axis=1)
            wh+=dh[:,:,None]*h[i][:,None,:];bh+=dh
            we[row,:,ids[:,i]]+=dh
            back=dh@t["W_h"];backnorm[:,b,k+1]=np.linalg.norm(back,axis=1)
    return G,backnorm,dhnorm
def reference(t,ids,h,dg):
    dt={k:np.zeros_like(v) for k,v in t.items()}
    dt["W_g"]=dg.T@h[-1];dt["b_g"]=dg.sum(0);back=dg@t["W_g"]
    for i in range(19,-1,-1):
        dh=back*(1-h[i+1]**2)
        dt["W_h"]+=dh.T@h[i];dt["b_h"]+=dh.sum(0)
        np.add.at(dt["W_e"].T,ids[:,i],dh)
        back=dh@t["W_h"]
    return flat(dt,n.SHAPES)
def observe(t,c,ids,y,expected=None):
    N=len(ids);need(ids.shape==(N,20) and y.shape==(N,) and N>0 and np.isin(y,(0,1)).all(),"panel shape")
    before=n.checkpoint(t,c)
    a,h=n.encode(t,ids);z,uv,cache=n.core_forward(c,a)
    obs=np.column_stack((z,uv,a));err=0.
    if expected is not None:
        err=close(obs,expected,"stored forward parity")
        need(np.array_equal(np.sign(z[:,1]-z[:,0]),np.sign(expected[:,1]-expected[:,0])),"strict class/tie parity")
    zz=z-z.max(1,keepdims=True);ex=np.exp(zz);den=ex.sum(1,keepdims=True)
    dz=ex/den;dz[np.arange(N),y]-=1;dz/=N
    pre=cache[6];mask=pre>0;J=(mask*(c["V"][1]-c["V"][0]))@c["M"]
    df=((dz@c["V"])*mask)@c["M"]
    close(df,dz[:,1:2]*J,"residual factorization")
    da,dg,common,diff,xc,xd=local(a,cache,df)
    da_ref,_=n.core_backward(c,cache,dz);dg_ref=activation(a,da_ref)
    le=close(da,da_ref,"local source parity");close(dg,dg_ref,"activation parity")
    seeds=np.stack([dg[:,sl]@t["W_g"][sl] for _,sl in BLOCKS],axis=1)
    close(seeds.sum(1),dg@t["W_g"],"seed sum")
    G,bn,dhn=split(t,ids,h,seeds);sums=G.sum(0)
    ref=reference(t,ids,h,dg_ref)
    # Disjoint head blocks, assembled independently from row outer products.
    wg=np.zeros_like(t["W_g"]);bg=np.zeros_like(t["b_g"])
    for _,sl in BLOCKS:
        wg[sl]=np.sum(dg[:,sl,None]*h[-1][:,None,:],axis=0);bg[sl]=np.sum(dg[:,sl],axis=0)
    full=np.concatenate((sums.sum(0),wg.ravel(),bg.ravel()))
    ge=close(full,ref,"604 split reference parity")
    matrix=np.column_stack((a,z,uv,dz,J,df,cache[4],common,diff,da,dg,seeds.reshape(N,36),xc,xd))
    need(matrix.shape==(N,122) and n.checkpoint(t,c)==before,"schema/mutation")
    payload={"local.bin":fp(matrix),"hidden.bin":fp(np.stack(h,axis=1)),"shared.bin":fp(G),"back-norm.bin":fp(bn),"dh-norm.bin":fp(dhn),"mask.bin":mask.astype(np.uint8).tobytes(),"split-sums.bin":fp(sums),"reference.bin":fp(ref)}
    need(all(np.isfinite(v).all() for v in (matrix,G,bn,dhn,ref)),"nonfinite")
    return payload,{"forward_max_abs":err,"local_max_abs":le,"gradient_max_abs":ge}
def unpack(payload,N):
    specs={"local.bin":(N,122),"hidden.bin":(N,21,12),"shared.bin":(N,3,396),"back-norm.bin":(N,3,21),"dh-norm.bin":(N,3,20),"split-sums.bin":(3,396),"reference.bin":(604,)}
    need(set(payload)==set(specs)|{"mask.bin"},"payload inventory")
    out={}
    for k,s in specs.items():
        x=np.frombuffer(payload[k],dtype="<f8");need(x.size==int(np.prod(s)) and np.isfinite(x).all(),"array "+k);out[k]=x.reshape(s)
    mask=np.frombuffer(payload["mask.bin"],dtype=np.uint8);need(mask.size==N*32 and np.isin(mask,(0,1)).all(),"mask")
    out["mask.bin"]=mask.reshape(N,32)
    return out
def ratio(a,b):
    return None if b==0 else float(a/b)
def describe(x):
    x=np.asarray(x,dtype=np.float64).ravel();need(np.isfinite(x).all(),"summary finite")
    if not len(x):return {"n":0}
    q=np.quantile(x,[0,.25,.5,.75,1],method="linear")
    return {"n":len(x),"min":float(q[0]),"p25":float(q[1]),"median":float(q[2]),"p75":float(q[3]),"max":float(q[4]),"mean":float(x.mean()),"zero":int((x==0).sum()),"positive":int((x>0).sum()),"negative":int((x<0).sum())}
def cancellation(G):
    row=np.linalg.norm(G,axis=2);s=G.sum(0);M=row.sum(0);A=np.linalg.norm(s,axis=1);T=float(np.linalg.norm(s.sum(0)))
    need(np.all(A<=M+ATOL+RTOL*M) and T<=A.sum()+ATOL+RTOL*A.sum(),"triangle")
    out={"mass":M.tolist(),"norm":A.tolist(),"total_norm":T,"within":[ratio(a,m) for a,m in zip(A,M)],"within_all":ratio(A.sum(),M.sum()),"between":ratio(T,A.sum()),"total":ratio(T,M.sum()),"pairs":{}}
    if M.sum()>0 and A.sum()>0:need(abs(out["total"]-out["within_all"]*out["between"])<=ATOL,"retention product")
    for i,j in ((0,1),(0,2),(1,2)):
        dot=float(s[i]@s[j]);rd=np.sum(G[:,i]*G[:,j],axis=1)
        den=row[:,i]*row[:,j];valid=den>0
        out["pairs"][BLOCKS[i][0]+BLOCKS[j][0]]={"dot":dot,"cosine":ratio(dot,A[i]*A[j]),"row_dot":describe(rd),"row_cosine":describe(rd[valid]/den[valid]),"undefined":int((~valid).sum())}
    close(np.array([T*T]),np.array([float(np.sum(A*A))+2*sum(p["dot"] for p in out["pairs"].values())]),"norm identity")
    return out
def metrics(payload,t,c,y):
    N=len(y);v=unpack(payload,N);mat=v["local.bin"];d={};pos=0
    for k,width in FIELDS:d[k]=mat[:,pos:pos+width];pos+=width
    a,z,uv,J,df,rho,dg=(d[k] for k in ("a","z","uv","j","df","rho","dg"))
    x,q,l,r=np.split(a,4,axis=1);S=n.soft(c["R"])
    # Algebraic local margin derivative, not another model forward.
    unit_da=np.concatenate(((J[:,:1]*l+J[:,1:2]*r)@S,J[:,2:],J[:,:1]*rho,J[:,1:2]*rho),axis=1)
    unit=activation(a,unit_da);G=v["shared.bin"];s=G.sum(0)
    close(s,v["split-sums.bin"],"sealed split sums")
    H=v["hidden.bin"][:,-1,:]
    full=np.concatenate((s.sum(0),(dg.T@H).ravel(),dg.sum(0)))
    close(full,v["reference.bin"],"sealed reference")
    vals={"abs_residual":abs(d["dz"][:,1])*N,"readout_common":J[:,0]+J[:,1],"readout_diff":(J[:,0]-J[:,1])/2,"alpha":df[:,0]+df[:,1],"beta":(df[:,0]-df[:,1])/2,"value_span":np.ptp(rho,axis=1),"role_tv":np.abs(l-r).sum(1)/2,"max_l":l.max(1),"max_r":r.max(1),"max_q":q.max(1),"sigmoid_min":(4*x*(1-x)).min(1),"sigmoid_mean":(4*x*(1-x)).mean(1),"sigmoid_max":(4*x*(1-x)).max(1),"swap_direction":(J[:,0]-J[:,1])*(uv[:,1]-uv[:,0]),"xcommon_dot_xdiff":np.sum(d["xcommon"]*d["xdiff"],1)}
    for k in ("common","diff","xcommon","xdiff"):vals[k+"_norm"]=np.linalg.norm(d[k],axis=1)
    for b,(name,sl) in enumerate(BLOCKS):
        vals[name+"_local"]=np.linalg.norm(dg[:,sl],axis=1);vals[name+"_unit"]=np.linalg.norm(unit[:,sl],axis=1);vals[name+"_shared"]=np.linalg.norm(G[:,b],axis=1);vals[name+"_hidden_seed"]=np.linalg.norm(d["seeds"].reshape(N,3,12)[:,b],axis=1)
    vals["left_local"]=np.linalg.norm(dg[:,8:12],axis=1);vals["right_local"]=np.linalg.norm(dg[:,12:16],axis=1)
    vals["margin"]=z[np.arange(N),y]-z[np.arange(N),1-y]
    row_norm=np.linalg.norm(G,axis=2);row_total=np.linalg.norm(G.sum(1),axis=1);den=row_norm.sum(1)
    row_ratio=np.full(N,np.nan);np.divide(row_total,den,out=row_ratio,where=den>0)
    summary={"rows":{k:describe(x) for k,x in vals.items()},"cancellation":cancellation(G),"row_between":describe(row_ratio[den>0]),"row_between_undefined":int((den==0).sum()),"stage":{},"transfer":{},"head_norms":{}}
    def transfer(name,num,den,scale=None):
        valid=den!=0
        summary["transfer"][name]={"values":describe(num[valid]/den[valid]),"undefined":int((~valid).sum()),"near_zero":int(np.sum(valid&(np.abs(den)<=ATOL*np.maximum(1,np.abs(den if scale is None else scale)))))}
    for b,(name,sl) in enumerate(BLOCKS):
        bn=v["back-norm.bin"][:,b];dn=v["dh-norm.bin"][:,b]
        summary["stage"][name]=[{"back":describe(bn[:,k]),"dh":describe(dn[:,k]),"next":describe(bn[:,k+1]),"tanh_ratio":describe(dn[bn[:,k]>0,k]/bn[bn[:,k]>0,k]),"matrix_ratio":describe(bn[dn[:,k]>0,k+1]/dn[dn[:,k]>0,k]),"tanh_undefined":int((bn[:,k]==0).sum()),"matrix_undefined":int((dn[:,k]==0).sum())} for k in range(20)]
        summary["head_norms"][name]=float(np.linalg.norm(np.concatenate(((dg[:,sl].T@H).ravel(),dg[:,sl].sum(0)))))
    for name,up,pr in (("Xcommon",d["common"],d["xcommon"]),("Xdiff",d["diff"],d["xdiff"])):
        transfer(name,np.linalg.norm(pr,axis=1),.25*np.linalg.norm(S,2)*np.linalg.norm(up,axis=1))
    for name,p,g,up in (("left",l,dg[:,8:12],df[:,0]),("right",r,dg[:,12:16],df[:,1])):
        mag=np.abs(g).sum(1);u=np.abs(up);transfer(name+"_upstream",mag,u);transfer(name+"_bound",mag,u*np.ptp(rho,axis=1)*np.minimum(.5,2*(1-p.max(1))))
    dq=df[:,2:];transfer("Q_centered",np.linalg.norm(dg[:,4:8],axis=1),np.linalg.norm(dq-(q*dq).sum(1,keepdims=True),axis=1))
    return summary,vals
