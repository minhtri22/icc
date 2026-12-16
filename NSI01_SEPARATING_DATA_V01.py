"""CP192 separating-contract data and independent verifier. No live entrypoint."""
from collections import Counter, defaultdict
from itertools import product, combinations
import numpy as np
from cc03.evidence import canonical, sha

OPS=(0,2,3)
ARMS=("S","N")
BRIDGES={"S":((2,0,2,3,0),(2,3,1,12,1)),
         "N":((2,0,2,9,0),(2,3,1,9,1))}
NAMES=("selected","irrelevant","operator","swap","left_role_replacement","right_role_replacement","serialization")
DEN={
"S":(386,(162,224),(128,130,128),{1:2,8:48},((384,192),(384,0),(384,192),(192,64),(2,2),(2,2),(192,0))),
"N":(386,(162,224),(128,130,128),{1:2,8:48},((384,192),(384,0),(384,192),(192,64),(2,0),(2,0),(192,0))),
"COMMON":(764,(316,448),(256,252,256),{7:4,8:92},((760,376),(760,0),(760,380),(380,124),(380,94),(380,94),(380,0))),
"PRIMARY":(384,(160,224),(128,128,128),{8:48},((384,192),(384,0),(384,192),(192,64),(0,0),(0,0),(192,0))),
"REVERSE":(192,(80,112),(64,64,64),{8:24},((192,96),(192,0),(192,96),(0,0),(0,0),(0,0),(96,0))),
"BRIDGE":(188,(76,112),(64,60,64),{7:4,8:20},((184,88),(184,0),(184,92),(0,0),(0,0),(0,0),(92,0)))}
def need(ok,why):
    if not ok: raise ValueError(why)
def key_ok(k):
    return len(k)==5 and all(type(a) is int for a in k) and k[0] in OPS and k[1] in range(4) and k[2] in range(4) and k[1]!=k[2] and k[3] in range(16) and k[4] in (0,1)
def tau(k):
    q,i,j,x,v=k
    return q,3-i,3-j,sum(((x>>p)&1)<<(3-p) for p in range(4)),1-v
def keys():
    universe=tuple((q,i,j,x,v) for q,i,j,x,v in product(OPS,range(4),range(4),range(16),range(2)) if i!=j)
    base=tuple(k for k in universe if k[1]^k[2]==1)
    omit=set(BRIDGES["S"]+BRIDGES["N"])
    return {"S":base+BRIDGES["S"],"N":base+BRIDGES["N"],
            "COMMON":tuple(k for k in universe if k[1]^k[2]!=1 and k not in omit)}
def stratum(k):
    i,j=k[1:3]
    if i^j==3:return "PRIMARY"
    if (i,j) in ((2,0),(1,3)):return "REVERSE"
    if (i,j) in ((0,2),(3,1)):return "BRIDGE"
    return "TRAIN_BASE"
def table_label(k):
    q,i,j,x,v=k
    return int({0:"0001",2:"1101",3:"1011"}[q][2*((x>>i)&1)+((x>>j)&1)])
def fresh_token(k):
    need(key_ok(k),"key")
    q,i,j,x,v=k
    order=((0,1,3,2),(3,2,0,1))[v]
    hist=((1,9,2,9),(2,9,1,9))[v]
    return bytes((0,*hist,3,*(t for p in order for t in (5+p,9+((x>>p)&1))),16,11+q,5+i,5+j,16,17))
def fixture_token(k):
    # Deliberately illegal historical AND prospective grammar, NOP at BOS.
    need(key_ok(k),"fixture key")
    return bytes((19,*k,*([19]*14)))
def encode_private(part,mode):
    need(part in ("S","N","COMMON") and mode in ("SCIENTIFIC","SYNTHETIC"),"partition/mode")
    kk=keys()[part]
    enc=fresh_token if mode=="SCIENTIFIC" else fixture_token
    return {"keys.json":canonical(kk),"tokens.bin":b"".join(enc(k) for k in kk),
            "labels.bin":bytes(table_label(k) for k in kk)}
def oracle(k):
    q,i,j,x,v=k
    a=(x//(2**i))%2;b=(x//(2**j))%2
    if q==0:return a*b
    if q==2:return int(a<=b)
    if q==3:return int(b<=a)
    raise ValueError("operator")
def decode_token(raw,mode):
    need(type(raw) is bytes and len(raw)==20 and max(raw)<20,"token bytes")
    if mode=="SYNTHETIC":
        need(raw[0]==19 and raw[6:]==bytes([19]*14),"fixture grammar")
        k=tuple(raw[1:6]);need(key_ok(k),"fixture coordinates")
        return k
    need(mode=="SCIENTIFIC" and raw[0]==0 and raw[5]==3 and raw[14]==raw[18]==16 and raw[19]==17,"fresh grammar")
    ids=tuple(raw[p] for p in (6,8,10,12))
    if ids==(5,6,8,7):v=0;need(raw[1:5]==bytes((1,9,2,9)),"history")
    elif ids==(8,7,5,6):v=1;need(raw[1:5]==bytes((2,9,1,9)),"history")
    else:raise ValueError("old/illegal serialization")
    need(all(raw[p] in (9,10) for p in (7,9,11,13)),"payload bits")
    x=sum((raw[p+1]-9)*(2**(raw[p]-5)) for p in (6,8,10,12))
    k=(raw[15]-11,raw[16]-5,raw[17]-5,x,v);need(key_ok(k),"decoded key")
    return k
def verify_private(part,payload,mode):
    import json
    need(set(payload)=={"keys.json","tokens.bin","labels.bin"},"private members")
    kk=tuple(tuple(k) for k in json.loads(payload["keys.json"]))
    need(all(key_ok(k) for k in kk) and canonical(kk)==payload["keys.json"],"keys encoding")
    # Independent role-pair construction and order, no custodian keys() call.
    base=sorted((q,i,j,x,v) for i,j in ((0,1),(1,0),(2,3),(3,2))
                for q in OPS for x in range(16) for v in (0,1))
    cross=sorted((q,i,j,x,v) for i in range(4) for j in range(4)
                 if (i//2)!=(j//2) for q in OPS for x in range(16) for v in (0,1))
    expected=tuple(base)+BRIDGES[part] if part in ARMS else tuple(k for k in cross if k not in BRIDGES["S"]+BRIDGES["N"])
    need(part in ("S","N","COMMON") and kk==expected and len(set(kk))==len(kk)==DEN[part][0],"partition/order")
    t=payload["tokens.bin"];y=payload["labels.bin"]
    need(type(t) is bytes and type(y) is bytes and len(t)==20*len(kk) and len(y)==len(kk),"member size")
    seen=set()
    for p,k in enumerate(kk):
        row=t[p*20:p*20+20]
        need(decode_token(row,mode)==k and y[p]==oracle(k) and row not in seen,"independent token/label")
        seen.add(row)
    index=set(kk)
    need(all(tau(k) in index and oracle(tau(k))==oracle(k) for k in kk),"reflection closure")
    if mode=="SCIENTIFIC":
        perm=bytes((0,2,1,3,4,8,7,6,5,9,10,11,12,13,14,15,16,17,18,19))
        bykey={k:t[p*20:p*20+20] for p,k in enumerate(kk)}
        need(all(bytes(perm[b] for b in row)==bykey[tau(k)] for k,row in bykey.items()),"token reflection")
    return kk,seen
def verify_split(private,mode):
    need(set(private)=={"S","N","COMMON"},"partition inventory")
    v={p:verify_private(p,b,mode) for p,b in private.items()}
    for dim in (0,1):
        s,n,e=(set(v[p][dim]) for p in ("S","N","COMMON"))
        need(len(s&n)==384 and len(s|n)==388 and not ((s|n)&e) and len(s|n|e)==1152,"union/common disjointness")
    return v
def release(payload):
    t,y=payload["tokens.bin"],payload["labels.bin"]
    return {"tokens.bin":t,"labels.bin":y,"release.json":canonical({"count":len(y),"tokens_sha256":sha(t),"labels_sha256":sha(y)})}
def family(a,b):
    q,i,j,x,v=a;Q,I,J,X,V=b
    if (i,j,x,v)==(I,J,X,V) and q!=Q:return "operator"
    if (q,i,j,x)==(Q,I,J,X) and v!=V:return "serialization"
    d=x^X
    if (q,i,j,v)==(Q,I,J,V) and d and not d&(d-1):
        return "selected" if d&((1<<i)|(1<<j)) else "irrelevant"
    if (q,x,v)==(Q,X,V):
        if i==J and j==I:return "swap"
        if i!=I and j==J:return "left_role_replacement"
        if i==I and j!=J:return "right_role_replacement"
    return None
def score(part,private,native,mode):
    kk,_=verify_private(part,private,mode)
    need(set(native)=={"tokens.bin","observed.bin","observed.json"} and native["tokens.bin"]==private["tokens.bin"],"native input")
    need(native["observed.json"]==canonical({"rows":len(kk),"columns":["z0","z1","u","v"]+["latent"+str(i) for i in range(16)],"dtype":"<f8"}),"native schema")
    raw=native["observed.bin"];need(len(raw)==160*len(kk),"native bytes")
    z=np.frombuffer(raw,dtype="<f8").reshape(-1,20)
    need(np.isfinite(z).all(),"nonfinite")
    y=np.frombuffer(private["labels.bin"],dtype=np.uint8)
    good=z[np.arange(len(kk)),y]>z[np.arange(len(kk)),1-y]
    groups=defaultdict(list);inds=defaultdict(list)
    for p,k in enumerate(kk):
        q,i,j,x,v=k
        groups[(q,i,j,x&~((1<<i)|(1<<j)))].append(p)
        if part=="COMMON":inds[stratum(k)].append(p)
    inds[part]=list(range(len(kk)))
    summaries={}
    for tag,indices in inds.items():
        allowed=set(indices);gg=[g for g in groups.values() if g[0] in allowed]
        need(all(set(g)<=allowed for g in gg),"group stratum")
        d=DEN[tag]
        need(len(indices)==d[0] and tuple(int((y[indices]==b).sum()) for b in (0,1))==d[1],"label denominator")
        per={str(q):[sum(kk[p][0]==q for p in indices),sum(kk[p][0]==q and bool(good[p]) for p in indices)] for q in OPS}
        hist=dict(Counter(map(len,gg)))
        need(tuple(v[0] for v in per.values())==d[2] and hist==d[3],"operator/group denominator")
        summaries[tag]={"rows":len(indices),"correct":int(good[indices].sum()),"ties":int((z[indices,0]==z[indices,1]).sum()),
                         "by_operator":per,"complete_groups":sum(len(g)==8 for g in gg),
                         "exact_groups":sum(len(g)==8 and bool(good[g].all()) for g in gg),
                         "incomplete_groups":sum(len(g)!=8 for g in gg),"group_size_histogram":{str(k):v for k,v in hist.items()},
                         "witnesses":{f:[0,0,0,0] for f in NAMES}}
    between={}
    for a,b in combinations(range(len(kk)),2):
        f=family(kk[a],kk[b])
        if f is None:continue
        changed=int(y[a]!=y[b]);both=int(good[a] and good[b]);inc=(1,changed,both,changed*both)
        targets=[summaries[part]["witnesses"][f]]
        if part=="COMMON":
            sa,sb=stratum(kk[a]),stratum(kk[b])
            if sa==sb:targets.append(summaries[sa]["witnesses"][f])
            else:targets.append(between.setdefault("|".join(sorted((sa,sb)))+"|"+f,[0,0,0,0]))
        for t in targets:
            for i,n in enumerate(inc):t[i]+=n
    for tag,r in summaries.items():
        need(tuple(tuple(r["witnesses"][f][:2]) for f in NAMES)==DEN[tag][4],"witness denominator")
    return {"strata":summaries,"between_strata_witnesses":between,
            "joins":sum(v[0] for v in summaries[part]["witnesses"].values())}
