"""D6 V01 native endpoint observer. No CLI, automatic execution or runtime grant.

Implementation candidate for CP89. Scientific evaluation requires separate admission.
No training, gradients, hybrid states, probe or model-source modifications.
"""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

import numpy as np
from mi01 import model, verifier

ROOT = "diagnostics/ICC_F5_DL01_D4_V01"
ACQ = "542c64b6fa21dfcc7b3e4dec7060934c3e7884af1631a377ddb06e8255316d0a"
TRAIN = "e6bf3d2608a7fa28e0baf9b1fdaac62baf522220a06a6d5e4f04d497850ef20b"
SOURCE = {
    "mi01/model.py": "bc2b8f7002b7965c42b679a2a7432dfb20b670d1fb28ca3a27c0c3a83fb6ac23",
    "mi01/verifier.py": "cc810b7e0c45b5cc67ee1ec357fb642f57ba839f2876ab000d64dfe654601259",
}
PINS = {
    "L-113": ("1c1583a47a0c2e83e16adeb9cb1ca4208cc139964eb6eb4c0d71f03509fb14ef",
              "91f37ea8ae36e8fa752e902bc1f01d31abd2c1767017f1d52ee791a0b3715865"),
    "L-227": ("448029c9a77c3fe81cd190a584ed6c33f28366c5da69e3c8f0d13bcd770a6e26",
              "df87224b7e29e3cd5794c8d6bee446831fe2065b60f7a71bfb425566f9048704"),
    "L-349": ("d3835c59c0b1de75671057807e4d3acd8fca19b9c973328995054386539f1d70",
              "b27d202dfdaadc700fd8418f72bb8534fbd756fb37529076637d3d2a82343b4a"),
    "M-113": ("23396f0cc9cc856f4f7e2223f795951015cbbd01b2bce4e9e9f8208f35b22130",
              "a9d61349ebe6dddc5c84043492de0d2a45256bff7c2affaaf1279aac2f26a5b3"),
    "M-227": ("654e3af57bdf5c8d88b2393e50f13c2b5f80692edd131cac3ea8b17c57d8c6ae",
              "51ae1bcaa96627650799dab513673d2705fbed7bbdcb9ec5f3eec7a3cd8ca689"),
    "M-349": ("58e65a7604eb810174414890baf194e1ed9f3030fdcf168695cffe47c68fcd43",
              "74c408a86d998d23b77e0bc7d34b4461194133cb726dd1e22057fa30514944d6"),
}
ATOL = RTOL = 2e-12
PAIR_COUNTS = {(0,False):64,(1,False):64,(2,False):32,(2,True):32,
               (3,False):32,(3,True):32}
DIMS = {"h":16,"x":4,"q":4,"l":4,"r":4,"rho":4,"f":6,
        "pre":32,"a":32,"z":3}
PER = {"forward_rows":512,"recurrent_transitions":10240,"head_rows":512,
       "batches":8,"advance_batch_calls":160,"head_batch_calls":8,
       "pairs":256,"changing":64,"invariant":192,"backward":0,"optimizer":0,
       "test_rows":0,"retries":0}

def require(ok, why):
    if not ok:
        raise ValueError(why)

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def read_pin(path, expected):
    path = Path(path)
    require(path.is_file() and not path.is_symlink(), "missing pinned file")
    raw = path.read_bytes()
    require(digest(raw)==expected, "source/custody pin "+str(path))
    return raw

def close(a,b,why):
    require(np.allclose(a,b,atol=ATOL,rtol=RTOL),why)

def norm(v):
    return float(np.linalg.norm(v))

def near(a,b):
    return bool(abs(a-b)<=ATOL+RTOL*max(abs(a),abs(b)))

def unique_argmax(z):
    z=np.asarray(z)
    return int(np.argmax(z)) if np.count_nonzero(z==z.max())==1 else -1

def roster_pairs(rows):
    """Independent verifier; labels never passed to model kernels."""
    require(len(rows)==512,"roster cardinality")
    keys=[]; labels=[]; prompts=[]
    for prompt,y in rows:
        k,split,answer=verifier.parse(prompt)
        require(k[0]=="L" and split=="TRAIN" and answer==y and
                len(prompt)==20 and len(y)==2 and y[-1]==18,
                "exact Local TRAIN oracle")
        require(all(type(t)==int and 0<=t<20 for t in prompt),"raw tokens")
        keys.append(k); labels.append(y[0]-9); prompts.append(tuple(prompt))
    index={k:i for i,k in enumerate(keys)}
    require(len(index)==len(set(prompts))==512,"unique roster")
    pairs=[]
    for i,k in enumerate(keys):
        left,right=k[2][0]
        if left>=right:
            continue
        j=index.get(verifier.replace(k,2,((right,left),)))
        require(j is not None,"swap counterpart")
        pp=list(prompts[i]); pp[16],pp[17]=pp[17],pp[16]
        require(tuple(pp)==prompts[j],"only role tokens swapped")
        changed=labels[i]!=labels[j]
        unequal=k[7]["ABCD".index(left)]!=k[7]["ABCD".index(right)]
        require(changed==(k[1][0] in (2,3) and unequal),"swap oracle")
        i0,i1=(j,i) if changed and labels[i]==1 else (i,j)
        pairs.append({"i0":i0,"i1":i1,"changed":changed,"q_truth":k[1][0],
                      "unequal":unequal,"role_pair":left+right,"serialization":k[8]})
    require(Counter((p["q_truth"],p["changed"]) for p in pairs)==PAIR_COUNTS,
            "pair strata")
    require(sorted(i for p in pairs for i in (p["i0"],p["i1"]))==list(range(512)),
            "endpoint coverage")
    return keys,labels,pairs

def prepare(repo):
    """Read-only custody, no model forward/backward."""
    repo=Path(repo).resolve()
    for name,h in SOURCE.items():
        read_pin(repo/name,h)
    require(Path(model.__file__).resolve()==repo/"mi01/model.py" and
            Path(verifier.__file__).resolve()==repo/"mi01/verifier.py","import binding")
    root=repo/ROOT
    acq=json.loads(read_pin(root/"acquisition.json",ACQ))
    require(acq["status"]=="ACQUISITION_COMPLETE" and acq["test_released"] is False,
            "historical acquisition")
    rows=json.loads(read_pin(root/"L.train.json",TRAIN))
    keys,labels,pairs=roster_pairs(rows)
    require(set(acq["runs"])==set(PINS),"six exact models")
    members={}
    for name,(wh,ph) in PINS.items():
        seals=[s for s in acq["runs"][name]["seals"] if s["step"]==608]
        require(len(seals)==1 and seals[0]["weights"]==wh and
                seals[0]["predictions"]==ph,"acquisition binding")
        raw=read_pin(root/(name+"-608.bin"),wh)
        require(len(raw)==9240,"B1155 weights")
        panel=read_pin(root/(name+"-608.pred.jl"),ph)
        batches=[json.loads(line) for line in panel.splitlines()]
        require(len(batches)==8 and all(b["start"]==64*i and len(b["rows"])==64
                for i,b in enumerate(batches)),"historical ordinal coverage")
        ledger=[r for b in batches for r in b["rows"]]
        require(all(len(r)==3 and len(r[0])==2 and len(r[1])>=1 for r in ledger),
                "panel schema")
        tf=np.asarray([r[0][0] for r in ledger],dtype=np.float64)
        fr=np.asarray([r[1][0] for r in ledger],dtype=np.float64)
        require(tf.shape==fr.shape==(512,3) and np.isfinite(tf).all()
                and np.isfinite(fr).all(),"historical logits")
        members[name]=(raw,tf,fr)
    return rows,keys,labels,pairs,members

def capture_batch(w,prompts):
    """One native forward per raw prompt, only first head."""
    require(len(prompts)==64 and all(len(p)==20 for p in prompts),"batch binding")
    tokens=np.asarray(prompts,dtype=np.int64)
    h=np.zeros((64,16),dtype=np.float64)
    for t in range(20):
        h=model.advance(w,h,tokens[:,t])
    z,(native_h,cache)=model.head("B",w,h)
    x,q,l,r,S,rho,f,c,pre,a=cache
    require(np.array_equal(h,native_h),"head state binding")
    close(c,np.column_stack((l,r)),"role cache")
    trace=dict(h=h,x=x,q=q,l=l,r=r,rho=rho,f=f,pre=pre,a=a,z=z)
    return trace,S

def check_trace(w,t,S,n):
    """Arithmetic verification only, not a second head/cell invocation."""
    require(set(t)==set(DIMS),"trace schema")
    require(all(v.shape==(n,DIMS[k]) and v.dtype==np.float64
                and np.isfinite(v).all() for k,v in t.items()),"finite trace")
    require(S.shape==(4,4) and np.isfinite(S).all() and (S>=0).all(),"S")
    require((np.abs(t["h"])<=1).all() and (t["x"]>=0).all()
            and (t["x"]<=1).all(),"state ranges")
    close(S.sum(axis=1),np.ones(4),"routing simplex")
    close(S,model.softmax(w["R"]),"routing matrix arithmetic")
    p=t["h"]@w["P_h"].T+w["b_p"]
    close(t["x"],model.sigmoid(p[:,:4]),"value projection arithmetic")
    for k,i in (("q",4),("l",8),("r",12)):
        require((t[k]>=0).all() and (t[k]<=1).all(),"projection range")
        close(t[k].sum(axis=1),np.ones(n),"projection simplex")
        close(t[k],model.softmax(p[:,i:i+4]),"projection arithmetic "+k)
    rho=t["x"]@S.T
    close(t["rho"],rho,"route arithmetic")
    close(t["f"],np.column_stack(((rho*t["l"]).sum(axis=1),
                                  (rho*t["r"]).sum(axis=1),t["q"])),"f arithmetic")
    close(t["pre"],t["f"]@w["M"].T+w["b"],"pre arithmetic")
    close(t["a"],np.maximum(t["pre"],0.),"relu arithmetic")
    close(t["z"][:,:2],t["a"]@w["V"].T+w["d"],"binary arithmetic")
    close(t["z"][:,2],t["h"]@w["w_eos"]+w["b_eos"][0],"eos arithmetic")

def swap_geometry(a,b):
    require(a.ndim==1 and a.shape==b.shape and len(a)%2==0,"slot dimensions")
    s=np.concatenate(np.split(a,2)[::-1])
    fixed,swapped=norm(b-a),norm(b-s)
    return {"unchanged_distance":fixed,"swapped_distance":swapped,
            "strict":"CLOSER" if swapped<fixed else "FARTHER" if swapped>fixed else "SAME",
            "tolerance_tie":near(swapped,fixed)}

def endpoint_slots(t):
    d=t["l"]-t["r"]
    rho=t["rho"]
    spread=float(np.max(rho)-np.min(rho))
    gap=float(t["f"][0]-t["f"][1])
    bound=spread*float(np.abs(d).sum())/2
    close(gap,float(d@rho),"slot gap parity")
    require(abs(gap)<=bound+ATOL+RTOL*abs(bound),"slot bound")
    return {"role_l1":float(np.abs(d).sum()),"role_l2":norm(d),
            "rho_range":spread,"u_minus_v":gap,"bound":bound}

def decompose(w,S,a,b):
    """Algebra on two recorded native endpoints, no calls to model kernels."""
    d={k:b[k]-a[k] for k in DIMS}
    rho_bar=(b["rho"]+a["rho"])/2
    role=np.asarray([d[k]@rho_bar for k in ("l","r")])
    value=np.asarray([((b[k]+a[k])/2)@d["rho"] for k in ("l","r")])
    close(d["rho"],S@d["x"],"delta rho")
    close(d["f"][:2],role+value,"routing decomposition")
    close(d["f"][2:],d["q"],"q boundary")
    D=np.zeros(32,dtype=np.float64)
    np.divide(d["a"],d["pre"],out=D,where=d["pre"]!=0)
    require(np.isfinite(D).all() and (D>=0).all() and (D<=1).all(),"secant range")
    close(d["a"],D*d["pre"],"secant activation")
    gamma=w["V"][1]-w["V"][0]
    K=(gamma*D)@w["M"]
    delta=float((b["z"][1]-b["z"][0])-(a["z"][1]-a["z"][0]))
    terms=[float(K[:2]@role),float(K[:2]@value),float(K[2:]@d["q"])]
    ds=float((d["f"][0]+d["f"][1])/2)
    da=float((d["f"][0]-d["f"][1])/2)
    common=float((K[0]+K[1])*ds)
    anti=float((K[0]-K[1])*da)
    close(delta,float(K@d["f"]),"margin secant")
    close(delta,sum(terms),"role/value/operator decomposition")
    close(delta,common+anti+terms[2],"symmetric decomposition")
    proj=w["P_h"]@d["h"]
    groups=[proj[:4]]+[proj[i:i+4]-proj[i:i+4].mean() for i in (4,8,12)]
    return {
        "delta_norms":{k:norm(d[k]) for k in ("h","x","q","l","r","rho","f")},
        "exact_equal":{k:bool(np.array_equal(a[k],b[k])) for k in ("h","x","q","l","r","f")},
        "near_equal":{k:bool(np.allclose(a[k],b[k],atol=ATOL,rtol=RTOL))
                      for k in ("h","x","q","l","r","f")},
        "projection_delta_gauge_norms":dict(zip(("x","q","l","r"),map(norm,groups))),
        "role_geometry":swap_geometry(np.r_[a["l"],a["r"]],np.r_[b["l"],b["r"]]),
        "routed_geometry":swap_geometry(a["f"][:2],b["f"][:2]),
        "slots":[endpoint_slots(a),endpoint_slots(b)],
        "d_role":role.tolist(),"d_value":value.tolist(),"d_uv":d["f"][:2].tolist(),
        "D":D.tolist(),"K":K.tolist(),"active_mask_changes":int(np.count_nonzero(
            (a["pre"]>0)!=(b["pre"]>0))),
        "margin_delta":delta,"C_role":terms[0],"C_value":terms[1],"C_q":terms[2],
        "signed_sum":sum(terms),"absolute_sum":sum(map(abs,terms)),
        "delta_common_slot":ds,"delta_antisymmetric_slot":da,
        "C_common_slot":common,"C_antisymmetric_slot":anti,
    }

def pair_record(w,S,t,keys,labels,p):
    i,j=p["i0"],p["i1"]
    a,b=({k:v[idx] for k,v in t.items()} for idx in (i,j))
    r=decompose(w,S,a,b)
    ma,mb=[float(v["z"][1]-v["z"][0]) for v in (a,b)]
    pa,pb=[unique_argmax(v["z"][:2]) for v in (a,b)]
    correct=pa==labels[i] and pb==labels[j]
    c_role=[]; c_q=[]
    for idx,v in ((i,a),(j,b)):
        left,right=keys[idx][2][0]
        c_role.append(unique_argmax(v["l"])=="ABCD".index(left) and
                      unique_argmax(v["r"])=="ABCD".index(right))
        c_q.append(unique_argmax(v["q"])==keys[idx][1][0])
    r.update(p,margin0=ma,margin1=mb,binary_predictions=[pa,pb],
             both_correct=bool(correct),canonical_roles=bool(all(c_role)),
             canonical_operator=bool(all(c_q)),
             prediction_preserved=bool(pa>=0 and pa==pb))
    if p["changed"]:
        require(labels[i]==0 and labels[j]==1,"oracle direction")
        even=(ma+mb)/2; odd=(mb-ma)/2; slack=odd-abs(even)
        # Strict correctness is always decided by raw endpoint signs, not tolerance.
        close(slack,min(mb,-ma),"margin slack identity")
        r.update(m_even=even,m_odd=odd,slack=slack,
                 output_class="BOTH_CORRECT" if correct else
                 "WRONG_OR_ZERO_DIRECTION" if odd<=0 else "INSUFFICIENT_MAGNITUDE")
    return r

def summarize(pairs):
    """Preserve per-pair raw evidence plus full prespecified strata."""
    groups=defaultdict(list)
    for p in pairs:
        tag="changing" if p["changed"] else "invariant"
        groups[tag].append(p)
        groups[tag+"/q"+str(p["q_truth"])].append(p)
        key=(tag,p["q_truth"],p["unequal"],p["role_pair"],p["serialization"])
        groups[json.dumps(key,separators=(",",":"))].append(p)
    out={}
    for key,ps in groups.items():
        c=Counter()
        for p in ps:
            c["both_correct"]+=int(p["both_correct"])
            c["canonical_roles"]+=int(p["canonical_roles"])
            c["canonical_operator"]+=int(p["canonical_operator"])
            c["prediction_preserved"]+=int(p["prediction_preserved"])
            for g in ("role_geometry","routed_geometry"):
                c[g+"_"+p[g]["strict"]]+=1
                c[g+"_tolerance_tie"]+=int(p[g]["tolerance_tie"])
            for k,v in p["exact_equal"].items():
                c[k+"_exact_equal"]+=int(v)
            for k,v in p["near_equal"].items():
                c[k+"_near_equal"]+=int(v)
            if p["changed"]:
                c[p["output_class"]]+=1
        out[key]={"n":len(ps),"counts":dict(c),
                  "mean_delta_norms":{k:float(np.mean([p["delta_norms"][k] for p in ps]))
                                     for k in ps[0]["delta_norms"]},
                  "mean_signed":{k:float(np.mean([p[k] for p in ps]))
                                 for k in ("margin_delta","C_role","C_value","C_q",
                                           "C_common_slot","C_antisymmetric_slot")},
                  "mean_abs":{k:float(np.mean([abs(p[k]) for p in ps]))
                              for k in ("margin_delta","C_role","C_value","C_q",
                                        "C_common_slot","C_antisymmetric_slot")}}
    return out

def evaluate_model(name,rows,keys,labels,pairs,member):
    """Requires separate scientific admission. One model, exactly eight batches."""
    require(name in PINS and len(rows)==len(keys)==len(labels)==512 and len(pairs)==256,
            "admitted model roster")
    raw,tf,fr=member
    wh,ph=PINS[name]
    require(digest(raw)==wh,"weight preseal")
    w=model.restore("B",raw)
    for v in w.values():
        v.flags.writeable=False
    chunks=[]; S=None
    counts={k:0 for k in PER}
    for i in range(0,512,64):
        t,s=capture_batch(w,[p for p,_ in rows[i:i+64]])
        if S is None:
            S=s.copy()
        require(np.array_equal(S,s),"fixed S")
        chunks.append(t)
        for k,v in (("forward_rows",64),("recurrent_transitions",1280),
                    ("head_rows",64),("batches",1),("advance_batch_calls",20),
                    ("head_batch_calls",1)):
            counts[k]+=v
    t={k:np.concatenate([v[k] for v in chunks]) for k in DIMS}
    check_trace(w,t,S,512)
    for ref in (tf,fr):
        close(t["z"],ref,"historical first-target parity")
        require(all(unique_argmax(a)==unique_argmax(b) for a,b in zip(t["z"],ref)),
                "historical rank/tie parity")
    records=[]
    for p in pairs:
        records.append(pair_record(w,S,t,keys,labels,p))
        counts["pairs"]+=1
        counts["changing" if p["changed"] else "invariant"]+=1
    require(counts==PER,"budget closure")
    require(model.checkpoint("B",w)==raw,"immutable weights")
    return {"model":name,"weight_sha256":wh,"panel_sha256":ph,
            "ordinals":list(range(512)),"semantic_keys":keys,"labels":labels,
            "trace":{k:v.tolist() for k,v in t.items()},"S":S.tolist(),
            "parameters":{k:w[k].tolist() for k in ("P_h","b_p","R","M","b","V","d")},
            "pairs":records,"summary":summarize(records),"counts":counts,
            "max_teacher_error":float(np.max(np.abs(t["z"]-tf))),
            "max_free_error":float(np.max(np.abs(t["z"]-fr)))}

# No CLI. The later admitted launcher must bind exact sources, call prepare before
# and after, enforce six distinct models/aggregate caps, and preserve partial evidence.
