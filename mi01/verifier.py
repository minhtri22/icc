"""MI01 V02 independent raw-token oracle, audit and score. No native model import."""
from collections import Counter, defaultdict
from itertools import product
import math

def require(ok,msg):
    if not ok:
        raise ValueError(msg)

def parse(prompt):
    # Independent grammar reader, only used in verifier.
    p=list(prompt)
    require(p and p[0]==0 and p[-1]==17,"envelope")
    hist=p[1:5]
    require(hist[0::2] in ([1,2],[2,1]) and all(x in (9,10) for x in hist[1::2]),"history")
    h={a:b-9 for a,b in zip(hist[0::2],hist[1::2])}
    r=p[5]-3;require(r in (0,1),"reset")
    off=6
    while off<len(p) and p[off]==19:
        off+=1
    require(off-6 in (0,2),"delay");b=(off-6)//2
    cur=p[off:off+8];require(len(cur)==8 and p[off+8]==16,"current")
    v=int(hist[0]==2)
    require(cur[0::2]==([8,7,6,5] if v else [5,6,7,8]) and all(x in (9,10) for x in cur[1::2]),"serialization")
    x={a:b-9 for a,b in zip(cur[0::2],cur[1::2])}
    ins=p[off+9:-1];require(len(ins) in (4,8,12),"instructions")
    qs=[];roles=[];ans=[];values={**x,1:h[1]*(1-r),2:h[2]*(1-r)}
    for i in range(0,len(ins),4):
        q,a,c,sep=ins[i:i+4];q-=11
        require(q in range(4) and sep==16 and a in values and c in values,"instruction")
        lhs,rhs=values[a],values[c]
        z=int((lhs and rhs) if q==0 else (lhs!=rhs) if q==1 else ((not lhs) or rhs) if q==2 else ((not rhs) or lhs))
        values[15]=z;ans.append(z+9);qs.append(q);roles.append((a,c))
    if len(qs)==1 and all(k in range(5,9) for k in roles[0]):
        family="L";s=0;require(roles[0][0]!=roles[0][1] and not (r or b or any(h.values())),"L")
        train=set(roles[0]) in ({5,6},{7,8})
    elif len(qs)==2:
        family="C";s=0;require(roles==[(5,6),(15,7)] and not (r or b or any(h.values())),"C")
        train=qs[0]%2==qs[1]%2
    elif len(qs)==1:
        family="T";require(roles[0][0]==5 and roles[0][1] in (1,2),"T");s=roles[0][1]-1
        train=(qs[0]+s+b)%2==0
    else:
        family="J";require(len(qs)==3 and qs[0] in (0,1) and qs[1]==1-qs[0] and qs[2] in (0,1)
                            and roles[:2]==[(5,6),(15,7)] and roles[2][0]==15 and roles[2][1] in (1,2),"J")
        s=roles[2][1]-1;train=(qs[0]+qs[2]+s+b)%2==0
    names={1:"H0",2:"H1",5:"A",6:"B",7:"C",8:"D",15:"P"}
    key=(family,tuple(qs),tuple((names[a],names[c]) for a,c in roles),s,r,b,
         (h[1],h[2]),tuple(x[k] for k in range(5,9)),v)
    return key,"TRAIN" if train else "TEST",ans+[18]

def freeze(k):
    return (k[0],tuple(k[1]),tuple(tuple(x) for x in k[2]),k[3],k[4],k[5],tuple(k[6]),tuple(k[7]),k[8])

def exposure(k):
    return "C_EXPOSED" if k[1] in ((0,1),(1,0)) else "C_UNEXPOSED"

def replace(k,i,v):
    a=list(k);a[i]=v;return tuple(a)

def flip(a,i):
    x=list(a);x[i]=1-x[i];return tuple(x)

def witnesses(test):
    # Test mapping key -> correct answer. Unique unordered pairs, ordered base triples.
    classes=defaultdict(set)
    def pair(c,k,j,criterion):
        if j in test and criterion(test[k],test[j]):
            classes[c].add(tuple(sorted((k,j))))
    diff=lambda a,b:a[-2]!=b[-2]
    equal=lambda a,b:a==b
    for k,y in test.items():
        f,qs,rs,s,r,b,h,x,v=k
        if f=="L":
            for a in rs[0]:
                pair("L_operand",k,replace(k,7,flip(x,"ABCD".index(a))),diff)
            for q in range(4):
                if q!=qs[0]:pair("L_operator",k,replace(k,1,(q,)),diff)
            for side in (0,1):
                for a in "ABCD":
                    if a in rs[0]:continue
                    roles=list(rs[0]);roles[side]=a
                    pair("L_role",k,replace(k,2,(tuple(roles),)),diff)
        elif f=="C":
            for i in (0,1):
                pair("C_first",k,replace(k,7,flip(x,i)),diff)
        elif f=="T":
            j=replace(k,6,flip(h,s))
            pair("T_reset_invariance" if r else "T_keep_history",k,j,equal if r else diff)
            pair("T_reset_change",k,replace(k,4,1-r),diff)
        elif f=="J":
            j=replace(k,6,flip(h,s))
            if r:
                pair("J_reset_invariance",k,j,equal)
            elif j in test and diff(y,test[j]):
                for i in (0,1):
                    a=replace(k,7,flip(x,i))
                    if a in test and diff(y,test[a]):
                        classes["J_joint"].add((k,a,j))
    required={"L_operand","L_operator","L_role","C_first","T_reset_invariance","T_keep_history",
              "T_reset_change","J_reset_invariance","J_joint"}
    require(set(classes)==required and all(classes.values()),"empty witness")
    return dict(classes)

def audit(rows):
    require(len(rows)==10240,"cardinality")
    counts=Counter();keys=set();prompts=set();test={};order=[]
    for rec in rows:
        k,p,y=parse(rec["prompt"])
        require(k==freeze(rec["key"]) and p==rec["partition"] and y==rec["answer"],"independent parse/label")
        prompt=tuple(rec["prompt"])
        require(k not in keys and prompt not in prompts,"unique")
        keys.add(k);prompts.add(prompt)
        order.append(("LCTJ".index(k[0]),*k[1:]))
        counts[p,k[0]]+=1
        if p=="TEST":
            test[k]=tuple(y)
            if k[0]=="C":counts[p,exposure(k)]+=1
    # J uses the dependent q2, lex order of q1/q3 unchanged.
    require(order==sorted(order),"canonical order")
    expected={("TRAIN","L"):512,("TEST","L"):1024,("TRAIN","C"):256,("TEST","C"):256,
              ("TRAIN","T"):2048,("TEST","T"):2048,("TRAIN","J"):2048,("TEST","J"):2048,
              ("TEST","C_EXPOSED"):64,("TEST","C_UNEXPOSED"):192}
    require(dict(counts)==expected,"split/strata counts")
    w=witnesses(test)
    return {"counts":{"/".join(k):v for k,v in sorted(counts.items())},
            "witness_counts":{k:len(v) for k,v in sorted(w.items())},"unique":len(keys)}

def decode(logits):
    require(1<=len(logits)<=4,"logit rows")
    tokens=[];tie=False
    for i,z in enumerate(logits):
        require(len(z)==3 and all(math.isfinite(a) for a in z),"logit finite")
        m=max(z);j=z.index(m);tie|=z.count(m)!=1;tokens.append((9,10,18)[j])
        if j==2:
            require(i==len(logits)-1,"rows after EOS")
    require(tokens[-1]==18 or len(tokens)==4,"premature stop")
    return tokens,tie

def score(rows,ledgers,partition):
    """Raw sealed teacher/free logits, ordered rows, no model invocation."""
    selected=[z for z in rows if z["partition"]==partition]
    require(len(selected)==len(ledgers),"ledger count")
    stats=defaultdict(lambda:[0,0]);correct={};loss=0.;nt=0;tc=0;bc=bn=0
    for rec,entry in zip(selected,ledgers):
        k,p,y=parse(rec["prompt"]);require(p==partition and y==rec["answer"],"oracle")
        tf,fr,emitted=entry
        require(len(tf)==len(y),"teacher rows")
        for z,t in zip(tf,y):
            require(len(z)==3 and all(math.isfinite(a) for a in z),"teacher finite")
            m=max(z);loss+=math.log(sum(math.exp(a-m) for a in z))+m-z[(9,10,18).index(t)]
            nt+=1;tc+=int(z.count(m)==1 and (9,10,18)[z.index(m)]==t)
        pred,tie=decode(fr);require(pred==emitted,"emitted token mismatch")
        ok=not tie and pred==y;correct[k]=ok
        for i,t in enumerate(y[:-1]):
            bn+=1
            if i<len(pred) and pred[i]==t and fr[i].count(max(fr[i]))==1:bc+=1
        groups=[k[0]]
        if partition=="TEST":
            if k[0]=="C":groups.append(exposure(k))
            if k[0] in ("T","J"):groups.append(f"{k[0]}_r{k[4]}_b{k[5]}")
        for group in groups:
            stats[group][0]+=int(ok);stats[group][1]+=1
    if partition=="TEST":
        truth={freeze(z["key"]):tuple(z["answer"]) for z in selected}
        for name,ws in witnesses(truth).items():
            stats["witness_"+name]=[sum(all(correct[k] for k in w) for w in ws),len(ws)]
    return {"strict":dict(stats),"teacher_ce":loss/nt,"teacher_correct":tc,"teacher_targets":nt,
            "bit_correct":bc,"bit_targets":bn}

def passes(counts):
    return all(n>0 and 100*c>=95*n for c,n in counts.values())

def seed_verdict(initial,mid,final,test,valid=True,complete=True):
    if not valid:return {"joint":"INVALID"}
    if not complete:return {"joint":"UNRESOLVED"}
    i,m,f,t=[x["strict"] for x in (initial,mid,final,test)]
    require(set(i)==set(m)==set(f)==set("LCTJ"),"TRAIN metrics")
    cp=passes(f) and passes(t)
    reg=all(f[k][1]==m[k][1] and 100*(m[k][0]-f[k][0])<=5*f[k][1] for k in f)
    acq="NOT_ESTABLISHED" if not passes(f) else "UNRESOLVED" if passes(i) else "PASS_SCOPED"
    return {"competence":"PASS_SCOPED" if cp else "FAIL_SCOPED",
            "regression":"PASS_SCOPED" if reg else "FAIL_SCOPED","acquisition":acq,
            "joint":"FAIL_SCOPED" if not cp or not reg else acq}

def arm_verdict(results,invalid=False,incomplete=False):
    if invalid or any(v=="INVALID" for v in results):return "INVALID"
    if incomplete or len(results)!=3:return "UNRESOLVED"
    if "FAIL_SCOPED" in results:return "FAIL_SCOPED"
    if "UNRESOLVED" in results:return "UNRESOLVED"
    require(results==["PASS_SCOPED"]*3,"unknown verdict")
    return "PASS_SCOPED"
