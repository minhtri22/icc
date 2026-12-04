"""Exact arithmetic and deterministic numerical kernels. Import has no execution."""
from fractions import Fraction as F
import math,time,struct,ast,zipfile,hashlib,json
S=1<<149
DEN=1<<596
INF="INF"
def require(ok,reason):
    if not ok: raise ValueError(reason)
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def digest(b):return hashlib.sha256(b).hexdigest()
def dot(a,b):
    require(len(a)==len(b),"dot dimensions")
    return sum(x*y for x,y in zip(a,b))
def mv(A,b):return [dot(a,b) for a in A]
def fp32int(u):
    e=(u>>23)&255;m=u&0x7fffff
    require(e!=255,"nonfinite FP32")
    v=m if e==0 else ((1<<23)|m)<<(e-1)
    return -v if u>>31 else v
def fpints(b):return [fp32int(u[0]) for u in struct.iter_unpack("<I",b)]
def npy(path,name,shape):
    with zipfile.ZipFile(path) as z:
        require(z.namelist().count(name)==1,"NPY member uniqueness")
        b=z.read(name)
    require(b[:6]==b"\x93NUMPY" and len(b)>=10,"NPY magic")
    v=b[6];require(v in (1,2,3) and b[7]==0,"NPY version")
    off=10 if v==1 else 12
    n=struct.unpack_from("<H" if v==1 else "<I",b,8)[0]
    require(n<=65536 and off+n<=len(b),"NPY header size")
    h=ast.literal_eval(b[off:off+n].decode("utf8" if v==3 else "latin1"))
    require(h=={"descr":"<f4","fortran_order":False,"shape":shape},"NPY header")
    b=b[off+n:];require(len(b)==4*math.prod(shape),"NPY payload")
    require(all(((u[0]>>23)&255)!=255 for u in struct.iter_unpack("<I",b)),"nonfinite tensor")
    return b
def gram(X,W,idx):
    n=len(X);require(n==len(idx) and all(any(w) for w in W),"Gram input")
    A=[[0]*n for _ in range(n)]
    WW=[[dot(a,b) for b in W] for a in W]
    for i in range(n):
        for j in range(i,n):
            A[i][j]=A[j][i]=dot(X[i],X[j])*WW[idx[i]][idx[j]]
    require(all(A[i][i]>0 for i in range(n)),"Gram diagonal")
    return A,[[F(v,DEN) for v in r] for r in A],WW
def signed(K,t):return [[v*t[i]*t[j] for j,v in enumerate(r)] for i,r in enumerate(K)]
def num_matrix(K):
    import numpy as np
    A=np.array([[float(v) for v in r] for r in K],dtype=np.float64)
    require(np.isfinite(A).all() and np.array_equal(A,A.T),"Gram numeric conversion")
    err=max(abs(F(float(A[i,j]))-K[i][j]) for i in range(len(K)) for j in range(len(K)))
    return A,err
def cholsolve(C,b):
    import numpy as np
    return np.linalg.solve(C.T,np.linalg.solve(C,b))
def active_set(G,outer_cap=512,solve_cap=2048,seconds=120):
    import numpy as np
    start=time.monotonic();n=len(G);z=np.zeros(n);last=z.copy()
    d=np.sqrt(np.diag(G));require(np.isfinite(d).all() and (d>0).all(),"scaled diagonal")
    H=G/d[:,None]/d[None,:];c=1/d;tau=1e-12*max(1.,float(np.max(abs(c))))
    Fset=[];entries=solves=clips=0;seen=set();status="NUMERICAL_STAGNATION"
    def result(status):
        a=last/d
        return {"status":status,"mapped":a.tolist() if np.isfinite(a).all() else None,
                "outer_entries":entries,"principal_solves":solves,"clips":clips,"seconds":time.monotonic()-start}
    while True:
        if time.monotonic()-start>=seconds:return result("NUMERIC_TIMEOUT")
        key=(tuple(Fset),z.tobytes())
        if key in seen:return result("NUMERICAL_STAGNATION")
        seen.add(key)
        v=c-H@z
        if not np.isfinite(v).all():return result("NONFINITE")
        inactive=[i for i in range(n) if i not in Fset]
        mx=max((float(v[i]) for i in inactive),default=-math.inf)
        ar=max((abs(float(v[i])) for i in Fset),default=0.)
        if mx<=tau:return result("NUMERICAL_KKT" if ar<=tau else "NUMERICAL_STAGNATION")
        if entries>=outer_cap:return result("OUTER_CAP")
        Fset=sorted(Fset+[min(i for i in inactive if float(v[i])==mx)]);entries+=1
        inner_seen=set()
        while Fset:
            if time.monotonic()-start>=seconds:return result("NUMERIC_TIMEOUT")
            if solves>=solve_cap:return result("SOLVE_CAP")
            key=(tuple(Fset),z.tobytes())
            if key in inner_seen:return result("NUMERICAL_STAGNATION")
            inner_seen.add(key)
            solves+=1
            try:
                p=np.zeros(n);p[Fset]=cholsolve(np.linalg.cholesky(H[np.ix_(Fset,Fset)]),c[Fset])
            except np.linalg.LinAlgError:return result("FACTOR_FAILURE")
            if not np.isfinite(p).all():return result("NONFINITE")
            if all(p[i]>0 for i in Fset):
                if time.monotonic()-start>=seconds:return result("NUMERIC_TIMEOUT")
                z=p;last=z.copy();break
            zero=[i for i in Fset if p[i]==0 and z[i]==0]
            if zero:
                Fset=[i for i in Fset if i not in zero];continue
            ratios=[(float(z[i]/(z[i]-p[i])),i) for i in Fset if p[i]<=0 and z[i]-p[i]>0]
            if not ratios:return result("NUMERICAL_STAGNATION")
            r=min(v for v,i in ratios);block={i for v,i in ratios if v==r}
            nz=z+r*(p-z)
            if not np.isfinite(nz).all():return result("NONFINITE")
            bound=-1e-14*max(1.,float(np.max(abs(nz))))
            if any(nz[i]<bound for i in Fset):return result("NEGATIVE_STEP")
            tiny={i for i in Fset if nz[i]<=0};clips+=len(tiny-block)
            block|=tiny
            for i in block:nz[i]=0
            Fset=[i for i in Fset if i not in block];z=nz;last=z.copy()
        if not Fset:z=np.zeros(n);last=z.copy()
def dual_value(G,a):return sum(a)-dot(a,mv(G,a))/2
def select_dual(G,mapped):
    n=len(G);require(all(G[i][i]>0 for i in range(n)),"dual diagonal")
    j=min(range(n),key=lambda i:(G[i][i],i));a=[F(0)]*n;a[j]=1/G[j][j]
    candidates=[{"id":"FALLBACK","alpha":a,"L":dual_value(G,a),"valid":True}]
    valid=mapped is not None and len(mapped)==n and all(math.isfinite(x) for x in mapped)
    num=[F(max(0.,float(x))) for x in mapped] if valid else None
    candidates.append({"id":"LAST_FINITE_CLIPPED","alpha":num,"L":dual_value(G,num) if valid else None,"valid":valid,"reason":None if valid else "MISSING_OR_NONFINITE"})
    best=max((v for v in candidates if v["valid"]),key=lambda v:v["L"])
    require(best["L"]>0,"positive fallback")
    return best,candidates,num
def select_primal(G,num,q,t):
    candidates=[]
    for key,b in (("QP",num),("EQUALITY",None if q is None else [v*s for v,s in zip(q,t)])):
        if b is None:candidates.append({"id":key,"valid":False,"reason":"MISSING"});continue
        m=mv(G,b);c=min(m)
        if c<=0:candidates.append({"id":key,"valid":False,"reason":"NONPOSITIVE_MARGIN"});continue
        b=[v/c for v in b];m=mv(G,b);U=dot(b,m)/2
        require(min(m)>=1 and U>0,"primal consistency")
        candidates.append({"id":key,"valid":True,"b":b,"U":U,"minimum_margin":min(m)})
    good=[c for c in candidates if c["valid"]]
    return min(good,key=lambda v:v["U"]) if good else None,candidates
def certify(G,t,mapped,q):
    d,dc,num=select_dual(G,mapped);p,pc=select_primal(G,num,q,t);L=d["L"];U=None if p is None else p["U"]
    require(U is None or L<=U,"L>U certificate consistency")
    return {"dual":d,"dual_candidates":dc,"primal":p,"primal_candidates":pc,"bounds":None if U is None else [L,U],"quality":"UNRESOLVED" if U is None or (U-L)/U>F(1,10**6) else "PASS","J2":None if U is None else [2*L,2*U],"gamma2":None if U is None else [1/(2*U),1/(2*L)]}
def ldl_positive(K,mu):
    n=len(K);L=[[F(0)]*n for _ in range(n)];D=[]
    for i in range(n):
        d=K[i][i]-mu-sum(L[i][k]**2*D[k] for k in range(i))
        if d<=0:return False,D+[d]
        D.append(d);L[i][i]=F(1)
        for j in range(i+1,n):L[j][i]=(K[j][i]-sum(L[j][k]*L[i][k]*D[k] for k in range(i)))/d
    return True,D
def mu_certificate(K):
    attempts=[]
    for k in range(17):
        mu=F(1,1<<(15+k));ok,pivots=ldl_positive(K,mu)
        attempts.append({"mu":mu,"positive":ok,"pivots":pivots})
        if ok:return mu,attempts
    return None,attempts
def energy(K,t,q,mu):
    if q is None:return {"bounds":None,"quality":"UNRESOLVED","reason":"NO_Q"}
    r=[a-b for a,b in zip(t,mv(K,q))];L=2*dot(t,q)-dot(q,mv(K,q))
    U=L if not any(r) else None if mu is None else L+dot(r,r)/mu
    ok=U is not None and 0<L<=U
    return {"q":q,"residual":r,"bounds":[L,U] if ok else None,"quality":"PASS" if ok and (U-L)/U<=F(1,10**6) else "UNRESOLVED","reason":None if ok else "NO_POSITIVE_CERTIFIED_INTERVAL"}
def sqrt_bounds(v):
    v=F(v);require(v>=0,"sqrt domain");n=v.numerator<<256;d=v.denominator
    k=math.isqrt(n//d);return F(k,1<<128),F(k+(k*k*d!=n),1<<128)
def ekey(x):return (1,F(0)) if x==INF else (0,x)
def emin(a):return min(a,key=ekey)
def emedian(a):
    s=sorted(a,key=ekey);n=len(s);require(n>0,"median empty")
    if n%2:return s[n//2]
    x,y=s[n//2-1:n//2+1];return INF if INF in (x,y) else (x+y)/2
def interval_min(a):return [emin([v[0] for v in a]),emin([v[1] for v in a])]
def interval_median(a):return [emedian([v[0] for v in a]),emedian([v[1] for v in a])]
def radius_interval(m,b2,x2,w2,gap2):
    require(m>=1 and gap2>=0,"radius premise")
    bl,bu=sqrt_bounds(b2);_,d=sqrt_bounds(x2*w2*gap2);_,s=sqrt_bounds(w2*gap2)
    lo=max(F(1),m-d);hi=m+d;sl=max(F(0),bl-s);su=bu+s
    r=[lo/su if su else INF,hi/sl if sl else INF]
    require(ekey(r[0])<=ekey(r[1]),"radius order")
    return r
def point_radius(m,b2):
    if m<=0:return [F(0),F(0)]
    if b2==0:return [INF,INF]
    lo,hi=sqrt_bounds(b2);return [m/hi,m/lo if lo else INF]
def radii(X,W,idx,WW,t,cert,rows,G):
    n=len(X);p=cert["primal"];B=cert["bounds"];out=[];slopes=[]
    if B is None:out=[{"radius":[F(0),INF],"reason":"MISSING_CERTIFICATE"} for _ in X]
    else:
        L,U=B;b=p["b"];require(U==p["U"],"witness U")
        for z,w in enumerate(W):
            c=[b[i]*t[i]*F(WW[z][idx[i]],S*S) for i in range(n)]
            beta=[sum(c[i]*F(X[i][j],S) for i in range(n)) for j in range(len(X[0])-1)]
            off=sum(c);b2=dot(beta,beta)
            require(b2>0,"balanced group zero slope")
            slopes.append({"beta":beta,"offset":off,"squared_norm":b2})
        margins=mv(G,b)
        # Verify row-span score using candidate slopes; no model forward.
        for i,m in enumerate(margins):
            s=slopes[idx[i]]
            require(m==t[i]*(dot(s["beta"],[F(v,S) for v in X[i][:-1]])+s["offset"]),"margin parity")
            b2=s["squared_norm"];x2=F(dot(X[i],X[i]),S*S);w2=F(WW[idx[i]][idx[i]],S*S)
            out.append({"margin":m,"slope2":b2,"radius":radius_interval(m,b2,x2,w2,2*(U-L)),"witness_radius":point_radius(m,b2)})
    rr=[v["radius"] for v in out]
    return {"rows":out,"slopes":slopes,"minimum":interval_min(rr),"median":interval_median(rr),"candidate_minima":[interval_min([rr[i] for i in range(n) if idx[i]==z]) for z in range(len(W))],"pair_minima":[{"key":list(k),"radius":interval_min([rr[i] for i,r in enumerate(rows) if (r["family"],r["q"],r["o"])==k])} for k in sorted({(r["family"],r["q"],r["o"]) for r in rows})]}
def compare(a,b,larger=False,equivalent=False):
    if equivalent:return "EXACT_TIE"
    if a is None or b is None:return "UNRESOLVED"
    l,u=map(ekey,a);v,w=map(ekey,b)
    if l==u==v==w:return "EXACT_TIE"
    if (l>w if larger else u<v):return "TRUE_STRICTLY_BETTER"
    if (v>u if larger else w<l):return "CONTROL_STRICTLY_BETTER"
    if (u<=v if larger else w<=l):return "TRUE_STRICT_DOMINANCE_REFUTED_REVERSE_UNRESOLVED"
    return "UNRESOLVED"
def family_status(values):
    if all(v=="TRUE_STRICTLY_BETTER" for v in values):return "ALL_CONTROL_DOMINANCE_SUPPORTED"
    if any(v in ("CONTROL_STRICTLY_BETTER","EXACT_TIE","TRUE_STRICT_DOMINANCE_REFUTED_REVERSE_UNRESOLVED") for v in values):return "STRICT_DOMINANCE_REFUTED"
    return "FAMILY_UNRESOLVED"
def encode(o):
    if isinstance(o,F):return [format(o.numerator,"x"),format(o.denominator,"x")]
    if isinstance(o,dict):return {str(k):encode(v) for k,v in o.items()}
    if isinstance(o,(list,tuple)):return [encode(v) for v in o]
    return o
def jb(o):return (json.dumps(encode(o),sort_keys=True,allow_nan=False,ensure_ascii=True,separators=(",",":"))+"\n").encode("utf8")
