"""Read-only independent replay of MI01 CP56. Standard library only, no model import or execution.
No mutation of acquisition or TEST evidence. Emits one JSON receipt to stdout.
"""
import hashlib
import itertools
import json
import math
import struct
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

A=Path("diagnostics/ICC_F5_MI01_ACQUISITION_V01")
T=Path("diagnostics/ICC_F5_MI01_TEST_V01")
S=(113,227,349)
ARMS=("B","A","R")
F="LCTJ"
ANS=(9,10,18)
START=time.monotonic()
CHECKS=Counter()
ISSUES=[]
FILES={}

def req(ok,why):
    if not ok:raise ValueError(why)

def compare(ok,why):
    CHECKS["comparisons"]+=1
    if not ok:ISSUES.append(why)

def digest(b):return hashlib.sha256(b).hexdigest()

def load(p,h=None):
    p=Path(p)
    req(p.is_file() and not p.is_symlink(),"not regular file: "+str(p))
    b=p.read_bytes();d=digest(b)
    if h is not None:req(d==h,"hash mismatch: "+str(p))
    FILES[str(p)]={"sha256":d,"bytes":len(b)}
    return b

def obj(p,h=None):return json.loads(load(p,h))
def arr(x):return tuple(arr(y) if isinstance(y,list) else y for y in x)
def eq(a,b):return json.dumps(a,sort_keys=True)==json.dumps(b,sort_keys=True)

def interpret(p):
    req(type(p)==list and 20<=len(p)<=30 and p[0]==0 and p[-1]==17,"token envelope")
    req(all(type(x)==int and 0<=x<20 for x in p),"token domain")
    history_order=p[1:5:2];v=int(history_order==[2,1])
    req(history_order==([2,1] if v else [1,2]),"history roles")
    req(all(x in (9,10) for x in p[2:5:2]),"history bits")
    h=dict(zip(history_order,[x-9 for x in p[2:5:2]]))
    r=p[5]-3;req(r in (0,1),"reset")
    off=6
    while p[off]==19:off+=1
    req(off-6 in (0,2),"delay");b=(off-6)//2
    roles=p[off:off+8:2];req(roles==([8,7,6,5] if v else [5,6,7,8]),"current roles")
    req(all(x in (9,10) for x in p[off+1:off+8:2]) and p[off+8]==16,"current bits/SEP")
    x=dict(zip(roles,[z-9 for z in p[off+1:off+8:2]]))
    vals={**x,1:h[1] if not r else 0,2:h[2] if not r else 0}
    ins=p[off+9:-1];req(len(ins) in (4,8,12),"instruction length")
    qs=[];rs=[];y=[]
    for i in range(0,len(ins),4):
        q,l,u,sep=ins[i:i+4];q-=11
        req(q in range(4) and sep==16 and l in vals and u in vals,"instruction")
        z=(vals[l]&vals[u],vals[l]^vals[u],(1-vals[l])|vals[u],vals[l]|(1-vals[u]))[q]
        qs.append(q);rs.append((l,u));y.append(9+z);vals[15]=z
    n=len(qs)
    if n==1 and all(z in range(5,9) for z in rs[0]):
        f="L";s=0;req(rs[0][0]!=rs[0][1] and not(r or b or any(h.values())),"L contract")
        tr=set(rs[0]) in ({5,6},{7,8})
    elif n==2:
        f="C";s=0;req(rs==[(5,6),(15,7)] and not(r or b or any(h.values())),"C contract")
        tr=qs[0]%2==qs[1]%2
    elif n==1:
        f="T";req(rs[0][0]==5 and rs[0][1] in (1,2),"T contract")
        s=rs[0][1]-1;tr=(qs[0]+s+b)%2==0
    else:
        f="J";req(qs[0] in (0,1) and qs[1]==1-qs[0] and qs[2] in (0,1) and rs[:2]==[(5,6),(15,7)] and rs[2][0]==15 and rs[2][1] in (1,2),"J contract")
        s=rs[2][1]-1;tr=(qs[0]+qs[2]+s+b)%2==0
    names={1:"H0",2:"H1",5:"A",6:"B",7:"C",8:"D",15:"P"}
    key=(f,tuple(qs),tuple((names[l],names[u]) for l,u in rs),s,r,b,(h[1],h[2]),tuple(x[i] for i in range(5,9)),v)
    return key,"TRAIN" if tr else "TEST",y+[18]

def groups(k,part):
    f,qs,rs,s,r,b,h,x,v=k;out=[f]
    if part=="TEST":
        if f=="C":out+=["C_EXPOSED" if qs in ((0,1),(1,0)) else "C_UNEXPOSED"]
        if f in "TJ":out+=[f"{f}_r{r}_b{b}"]
    return out

def alter(k,i,value):return k[:i]+(value,)+k[i+1:]
def flip(x,i):return x[:i]+(1-x[i],)+x[i+1:]

def witnesses(rows):
    y={k:tuple(a) for k,p,a in rows};w=defaultdict(set)
    def pair(name,k,j,same=False):
        if j in y and ((y[k]==y[j]) if same else (y[k][-2]!=y[j][-2])):
            w[name].add(tuple(sorted((k,j))))
    for k in y:
        f,qs,rs,s,r,b,h,x,v=k
        if f=="L":
            for a in rs[0]:pair("L_operand",k,alter(k,7,flip(x,"ABCD".index(a))))
            for q in range(4):
                if q!=qs[0]:pair("L_operator",k,alter(k,1,(q,)))
            for side in (0,1):
                for a in "ABCD":
                    if a not in rs[0]:
                        rr=list(rs[0]);rr[side]=a;pair("L_role",k,alter(k,2,(tuple(rr),)))
        elif f=="C":
            for i in (0,1):pair("C_first",k,alter(k,7,flip(x,i)))
        elif f=="T":
            pair("T_reset_invariance" if r else "T_keep_history",k,alter(k,6,flip(h,s)),bool(r))
            pair("T_reset_change",k,alter(k,4,1-r))
        else:
            j=alter(k,6,flip(h,s))
            if r:pair("J_reset_invariance",k,j,True)
            elif j in y and y[k][-2]!=y[j][-2]:
                for i in (0,1):
                    a=alter(k,7,flip(x,i))
                    if a in y and y[k][-2]!=y[a][-2]:w["J_joint"].add((k,a,j))
    return w

def logits(z):
    req(isinstance(z,list) and len(z)==3 and all(type(x) in (float,int) and math.isfinite(x) for x in z),"nonfinite/malformed logits")
    m=max(z);return ANS[z.index(m)],z.count(m)!=1

def grade(rows,panels,part,w):
    req(len(rows)==len(panels),"panel row count")
    strict=defaultdict(lambda:[0,0]);correct={};ce=0.;nt=tc=bc=bn=trans=heads=0
    for (k,p,y),(tf,fr,em) in zip(rows,panels):
        req(len(tf)==len(y) and 1<=len(fr)<=4 and len(em)==len(fr),"mode row count")
        for z,a in zip(tf,y):
            tok,tie=logits(z);m=max(z)
            ce+=math.log(sum(math.exp(x-m) for x in z))+m-z[ANS.index(a)]
            nt+=1;tc+=int(tok==a and not tie)
        decoded=[];ties=[]
        for z in fr:
            a,tie=logits(z);decoded.append(a);ties.append(tie)
        req(decoded==em and (18 not in em[:-1]) and (em[-1]==18 or len(em)==4),"emission/stop contract")
        ok=em==y and not any(ties);correct[k]=ok
        for i,a in enumerate(y[:-1]):
            bn+=1;bc+=int(i<len(em) and em[i]==a and not ties[i])
        for g in groups(k,part):
            strict[g][0]+=int(ok);strict[g][1]+=1
        trans+=2*len(p)+len(y)+len(em)-2;heads+=len(y)+len(em)
    if part=="TEST":
        for g,ws in w.items():strict["witness_"+g]=[sum(all(correct[k] for k in z) for z in ws),len(ws)]
    return {"strict":dict(strict),"teacher_ce":ce/nt,"teacher_correct":tc,"teacher_targets":nt,"bit_correct":bc,"bit_targets":bn}, {"transitions":trans,"head_rows":heads}

def compare_score(a,b,ident):
    compare(set(a)==set(b),"score keys "+ident)
    for k in a:
        if k=="teacher_ce":compare(math.isclose(a[k],b[k],rel_tol=1e-12,abs_tol=1e-12),"CE "+ident)
        else:compare(eq(a[k],b[k]),k+" "+ident)

def read_panel(p,h,n):
    out=[];chunks=[]
    for line in load(p,h).splitlines():
        j=json.loads(line)
        req(j["start"]==len(out) and 0<len(j["rows"])<=64,"panel order "+str(p))
        out.extend(j["rows"]);chunks.append(j)
    req(len(out)==n and all(len(j["rows"])==64 for j in chunks),"panel cardinality "+str(p))
    return out,chunks

def passes(x):return bool(x) and all(d>0 and 100*n>=95*d for n,d in x.values())
def plus(a,b):return {k:a[k]+b[k] for k in a}

def main():
    req(digest(Path(__file__).read_bytes())==sys.argv[1],"replay source hash")
    m=obj("MI01_TEST_MANIFEST_V01.json","059512cbc36d620c2f8a0015818efbff0f2a803ab830e8bba3e565a7434b4f59")
    for p,h in m["source"].items():load(p,h)
    ac=obj(A/"acquisition.json","4df6f48848f3b88ca1a9e321d8e425e470d0b662a4cc33442b904c8ce7becd00")
    ta=obj(A/"train_audit.json","5e3b842bf1849a206e58ce0a9ac01302471f374df590a048201292a9c68205cd")
    c=obj(A/"custody.json","a4358cbdea5a873f8d13a57920dabbde9b8109c5ef92ffa30c1c39f6457fa369")
    result=obj(T/"test_result.json","70dc1e1479d2b8d1e7c1e5b4bb727610f709b8815a06c0f95ded5f8fdfdfa0a7")
    term=obj(T/"terminal.json","5d22da98b29320ad05fdf187af709d221f21bf923e755a22f5fea15832831559")
    rel=obj(T/"release.json","86e4d1a55e41757f9add5c80b0672ad4aa9a94cd1d820057c6e282e4ff53b402")
    free=obj(T/"free.json",result["free_receipt_sha256"]);teacher=obj(T/"teacher.json.receipt",result["teacher_receipt_sha256"])
    roster=obj(A/"private_roster.json",c["roster"])
    rows={"TRAIN":[],"TEST":[]};keys=set();prompts=set();order=[];counts=Counter()
    for z in roster:
        k,p,y=interpret(z["prompt"])
        req(k==arr(z["key"]) and p==z["partition"] and y==z["answer"],"roster oracle")
        req(k not in keys and tuple(z["prompt"]) not in prompts,"roster duplicate")
        keys.add(k);prompts.add(tuple(z["prompt"]));order.append((F.index(k[0]),)+k[1:])
        rows[p].append((k,z["prompt"],y))
        for g in groups(k,p):
            if g in F or g.startswith("C_"):counts[p+"/"+g]+=1
    req(len(keys)==10240 and order==sorted(order),"roster coverage/order")
    req(len(rows["TRAIN"])==4864 and len(rows["TEST"])==5376,"partition cardinality")
    compare(dict(counts)==c["audit"]["counts"],"roster counts")
    w=witnesses(rows["TEST"]);wc={k:len(v) for k,v in w.items()}
    compare(wc==c["audit"]["witness_counts"]==result["audit"]["witness_counts"],"witness denominators")
    tr=obj(A/"train.json",c["train"]);tp=obj(T/"prompts.json",rel["prompt_sha256"]);tt=obj(T/"teacher.json",rel["teacher_sha256"])
    req(tr==[[p,y] for k,p,y in rows["TRAIN"]] and tp==[p for k,p,y in rows["TEST"]] and tt==[[p,y] for k,p,y in rows["TEST"]],"release payload exact")
    req(sum(len(y) for _,_,y in rows["TRAIN"])==14080 and sum(len(y) for _,_,y in rows["TEST"])==15104,"target count")
    expected=[(a,s,n) for s in S for a in ARMS for n in (0,304,608)]
    req([(x["arm"],x["seed"],x["step"]) for x in ac["seals"]]==expected,"snapshot identity")
    train_scores={};train_counts={}
    for s in ac["seals"]:
        a=s["arm"];i=f"{a}-{s['seed']}-{s['step']}"
        raw=load(A/(i+".bin"),s["weights"]);n={"A":1411,"B":1155,"R":1149}[a]
        req(len(raw)==8*n and all(math.isfinite(z) for z in struct.unpack("<"+"d"*n,raw)),"weight binary "+i)
        CHECKS["weight_seals"]+=1
        p,_=read_panel(A/(i+".pred.jl"),s["predictions"],4864)
        score,ct=grade(rows["TRAIN"],p,"TRAIN",{});compare_score(score,ta["results"][i],i)
        train_scores[i]=score;train_counts[i]=ct
        CHECKS["train_panels"]+=1;CHECKS["train_rows"]+=len(p)
    final=[x for x in ac["seals"] if x["step"]==608]
    req(final==m["final_seals"]==result["final_seals"] and len(free["members"])==len(teacher["members"])==9,"final seal set")
    test_scores={};test_counts={"transitions":0,"head_rows":0};free_ct={"transitions":0,"head_rows":0};seed_verdicts={}
    for s,fm,tm in zip(final,free["members"],teacher["members"]):
        a=s["arm"];seed=s["seed"];i=f"{a}-{seed}-608"
        req(all(x["arm"]==a and x["seed"]==seed and x["weights"]==s["weights"] for x in (fm,tm)),"TEST seal identity "+i)
        f,fc=read_panel(T/(i+".free.jl"),fm["panel"],5376)
        t,tc=read_panel(T/(i+".teacher.jl"),tm["panel"],5376)
        for chunks,mode,member in ((fc,"free",fm),(tc,"teacher",tm)):
            total={"transitions":0,"head_rows":0}
            for j in chunks:
                start=j["start"];batch=rows["TEST"][start:start+len(j["rows"])]
                lengths=[len(z[1]) if mode=="free" else len(z) for z in j["rows"]]
                ct={"transitions":sum(len(p)+n-1 for (_,p,_),n in zip(batch,lengths)),"head_rows":sum(lengths)}
                compare(ct==j["counts"],"chunk accounting "+i+" "+mode+" "+str(start))
                total=plus(total,ct)
            compare(total==member["counts"],"member accounting "+i+" "+mode)
            if mode=="free":free_ct=plus(free_ct,total)
        p=[[z,l,e] for z,(l,e) in zip(t,f)]
        score,ct=grade(rows["TEST"],p,"TEST",w);compare_score(score,result["results"][i],i)
        test_scores[i]=score;test_counts=plus(test_counts,ct)
        CHECKS["test_free_panels"]+=1;CHECKS["test_teacher_panels"]+=1;CHECKS["test_rows_each_mode"]+=len(p)
        initial,mid,fin=[train_scores[f"{a}-{seed}-{n}"]["strict"] for n in (0,304,608)]
        cp=passes(fin) and passes(score["strict"])
        reg=all(100*(mid[k][0]-fin[k][0])<=5*fin[k][1] for k in F)
        aq="NOT_ESTABLISHED" if not passes(fin) else "UNRESOLVED" if passes(initial) else "PASS_SCOPED"
        v={"competence":"PASS_SCOPED" if cp else "FAIL_SCOPED","regression":"PASS_SCOPED" if reg else "FAIL_SCOPED","acquisition":aq,"joint":"FAIL_SCOPED" if not cp or not reg else aq}
        seed_verdicts[i]=v;compare(v==result["seed_verdicts"][i],"seed verdict "+i)
    arms={a:("FAIL_SCOPED" if any(seed_verdicts[f"{a}-{s}-608"]["joint"]=="FAIL_SCOPED" for s in S) else "UNRESOLVED" if any(seed_verdicts[f"{a}-{s}-608"]["joint"]=="UNRESOLVED" for s in S) else "PASS_SCOPED") for a in ARMS}
    compare(arms==result["arm_verdicts"],"arm verdict")
    compare(test_counts==result["test_counts"]==teacher["counts"] and free_ct==free["counts"],"TEST mode accounting")
    # Independently reconstruct each expected TRAIN update's exposure from frozen canonical rows.
    journal=[json.loads(x) for x in load(A/"acquisition.jl").splitlines()]
    events=iter(journal);begin=next(events);req(begin["event"]=="begin","journal begin")
    total={"updates":0,"presentations":0,"targets":0,"transitions":0,"head_rows":0}
    def snapshot(a,s,n):
        e=next(events);ident=f"{a}-{s}-{n}";ct=train_counts[ident]
        for k in ct:total[k]+=ct[k]
        ref=next(x for x in ac["seals"] if (x["arm"],x["seed"],x["step"])==(a,s,n))
        req(e["event"]=="snapshot" and all(e[k]==ref[k] for k in ref),"snapshot journal identity")
        compare(total==e["counts"],"snapshot counts "+ident)
    for s in S:
        for a in ARMS:
            snapshot(a,s,0);step=0
            for ep in range(1,9):
                order=sorted(range(len(tr)),key=lambda i:(hashlib.sha256(f"MI01-V01|order|{s}|{ep}|{i}".encode()).digest(),i))
                for at in range(0,len(tr),64):
                    e=next(events);step+=1
                    req((e["event"],e["arm"],e["seed"],e["step"],e["epoch"])==("update",a,s,step,ep),"update journal identity")
                    req(math.isfinite(e["loss"]) and math.isfinite(e["gradient_norm"]),"journal nonfinite")
                    batch=[tr[j] for j in order[at:at+64]];n=sum(len(y) for p,y in batch)
                    d={"updates":1,"presentations":len(batch),"targets":n,"transitions":sum(len(p)+len(y)-1 for p,y in batch),"head_rows":n}
                    total=plus(total,d);compare(total==e["counts"],f"update accounting {a}-{s}-{step}")
                    CHECKS["journal_updates"]+=1
                    if step in (304,608):snapshot(a,s,step)
    req(next(events,None) is None,"extra journal events")
    compare(total==ac["counts"]==m["base"],"acquisition cumulative accounting")
    aggregate={k:total[k]+test_counts.get(k,0) for k in total}
    compare(aggregate==result["aggregate_counts"] and all(aggregate[k]<=m["limits"][k] for k in aggregate),"aggregate budget")
    compare(ac["test_released"] is False and ta["test_released"] is False and result["updates"]==0 and term["test_once_consumed"] is True,"release flags")
    before=sum(p.stat().st_size for root in (A,T) for p in root.rglob("*") if p.is_file())
    compare(before<=128*1024**2,"evidence ceiling")
    # Recheck hashes of every reviewed source/evidence file, not merely receipt references.
    for name,v in FILES.items():req(digest(Path(name).read_bytes())==v["sha256"],"post-read hash "+name)
    return {"status":"PASS_SCOPED" if not ISSUES else "HOLD_MISMATCH","issues_count":len(ISSUES),"issues":ISSUES[:40],
            "checks":dict(CHECKS),"roster_rows":len(keys),"witness_counts":wc,"train_criteria_pass":sum(100*n>=95*d for z in train_scores.values() for n,d in z["strict"].values()),"final_train_criteria_pass":sum(100*n>=95*d for i,z in train_scores.items() if i.endswith("-608") for n,d in z["strict"].values()),
            "test_criteria_pass":sum(100*n>=95*d for z in test_scores.values() for n,d in z["strict"].values()),"test_criteria_total":sum(len(z["strict"]) for z in test_scores.values()),
            "train_scores":train_scores,"test_scores":test_scores,"seed_verdicts":seed_verdicts,"arm_verdicts":arms,
            "acquisition_counts":total,"test_counts":test_counts,"aggregate_counts":aggregate,"evidence_bytes":before,
            "files":FILES,"scientific_model_invocations":0,"optimizer_updates":0,"elapsed":time.monotonic()-START}

if __name__=="__main__":
    try:
        out=main();print(json.dumps(out,sort_keys=True,separators=(",",":"),allow_nan=False),flush=True)
        sys.exit(0 if out["status"]=="PASS_SCOPED" else 2)
    except Exception as exc:
        print(json.dumps({"status":"HOLD_REPLAY_EXCEPTION","error":repr(exc),"checks":dict(CHECKS),"issues_count":len(ISSUES),"issues":ISSUES[:20],"files_verified":len(FILES),"scientific_model_invocations":0,"optimizer_updates":0},sort_keys=True),flush=True)
        raise
