"""Deterministic MI01 V02 custodian. Never imported by the native learner."""
import itertools as it
import json
import hashlib
from pathlib import Path

TOKENS="BOS H0 H1 KEEP RESET A B C D 0 1 Q0 Q1 Q2 Q3 P SEP OUT EOS NOP".split()
ID={x:i for i,x in enumerate(TOKENS)}
TABLES=("0001","0110","1101","1011")
BITS=tuple(it.product((0,1),repeat=4))
HIST=tuple(it.product((0,1),repeat=2))

def canonical(obj):
    return json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def write_once(path,obj):
    raw=canonical(obj);path=Path(path)
    with path.open("xb") as f:
        f.write(raw)
    if path.read_bytes()!=raw:
        raise IOError("readback")
    return sha(raw)

def make(family,qs,roles,s,r,b,h,x,v,train):
    hist=[("H0",h[0]),("H1",h[1])]
    cur=list(zip("ABCD",x))
    if v:
        hist.reverse();cur.reverse()
    prompt=["BOS"]+[t for k,j in hist for t in (k,str(j))]
    prompt+=["RESET" if r else "KEEP"]+["NOP"]*(2*b)
    prompt += [t for k,j in cur for t in (k,str(j))]+["SEP"]
    vals=dict(zip("ABCD",x));vals.update({"H0":0 if r else h[0],"H1":0 if r else h[1]})
    answers=[]
    for q,(a,c) in zip(qs,roles):
        prompt += [f"Q{q}",a,c,"SEP"]
        z=int(TABLES[q][2*vals[a]+vals[c]])
        answers.append(ID[str(z)]);vals["P"]=z
    prompt.append("OUT")
    key=[family,list(qs),[list(x) for x in roles],s,r,b,list(h),list(x),v]
    return {"key":key,"partition":"TRAIN" if train else "TEST",
            "prompt":[ID[t] for t in prompt],"answer":answers+[ID["EOS"]]}

def records():
    # Family then operator, role, selector, reset, delay, bits, serialization.
    for q,i,j in it.product(range(4),"ABCD","ABCD"):
        if i==j:
            continue
        for x,v in it.product(BITS,(0,1)):
            yield make("L",(q,),((i,j),),0,0,0,(0,0),x,v,{i,j} in ({"A","B"},{"C","D"}))
    for q1,q2 in it.product(range(4),repeat=2):
        for x,v in it.product(BITS,(0,1)):
            yield make("C",(q1,q2),(("A","B"),("P","C")),0,0,0,(0,0),x,v,q1%2==q2%2)
    for q,s,r,b in it.product(range(4),(0,1),(0,1),(0,1)):
        for h,x,v in it.product(HIST,BITS,(0,1)):
            yield make("T",(q,),(("A",f"H{s}"),),s,r,b,h,x,v,(q+s+b)%2==0)
    for q1,q3,s,r,b in it.product((0,1),repeat=5):
        for h,x,v in it.product(HIST,BITS,(0,1)):
            yield make("J",(q1,1-q1,q3),(("A","B"),("P","C"),("P",f"H{s}")),s,r,b,h,x,v,(q1+q3+s+b)%2==0)

def partition_rows(records,partition,labels):
    # Ordered row index is implicitly TRAIN-local canonical ordering. No case keys,
    # semantic fields, partition tags, operator labels, or TEST answers released.
    return [[z["prompt"],z["answer"]] if labels else z["prompt"]
            for z in records if z["partition"]==partition]

def commit(root):
    """Call only after qualification under the conditional acquisition grant."""
    from mi01 import verifier
    root=Path(root)
    roster=list(records())
    audit=verifier.audit(roster)
    train=partition_rows(roster,"TRAIN",True)
    # Keep TEST data in the sealed custodian role; no native TEST payload yet.
    rec={"design":"dd9596c49e0563903e863b70cb6c58e159fe5551",
         "roster":write_once(root/"private_roster.json",roster),
         "train":write_once(root/"train.json",train),
         "audit":audit,"test_release":False}
    write_once(root/"custody.json",rec)
    return rec
