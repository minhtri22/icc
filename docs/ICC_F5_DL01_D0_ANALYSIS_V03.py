"""DL01 D0 exact read-only retrospective diagnostic. No model invocation."""
import time
START=time.monotonic()
import ast
import hashlib
import json
import math
import sys
import types
from collections import Counter, defaultdict
from pathlib import Path

DESIGN="7c1b308fe54d0f2b78bde792daeb31e129c6dd8f"
OWNER="92500f198f84d02f18ea47fb333793f43a82d4e8"
A="diagnostics/ICC_F5_MI01_ACQUISITION_V01/"
T="diagnostics/ICC_F5_MI01_TEST_V01/"
OUT=Path("diagnostics/ICC_F5_DL01_D0_V03")
PINS={"MI01_TEST_MANIFEST_V01.json":[4369,"059512cbc36d620c2f8a0015818efbff0f2a803ab830e8bba3e565a7434b4f59"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/A-113-0.pred.jl":[2032713,"fa2b99bc190dba2dd60d96b2c17ce303ede062509e2d03810f7aa7a24d48b211"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/A-113-304.pred.jl":[1734213,"b62ac03ffac33ac3f72e22ec35387a296cb1ebb022aeeec4e62d4996ca98670a"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/A-113-608.pred.jl":[1725690,"5b394176f3f20f736fa44e4173dcbf60426e2c00b115e1b981f88d9c33e121d9"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/A-227-0.pred.jl":[1900338,"2b96997627c92e64c8e699f2076cb5786390b6910a02e0309b84fff3b0da5cf8"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/A-227-304.pred.jl":[1733251,"933f6bed8773e5af21c68c6407ff0ecbf39dad755ca85c1fb2cd484752980584"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/A-227-608.pred.jl":[1728201,"ce22cd4e65bdf17ff60199284b18b94c86e11e98fd0792dcfd77da3a79c3adc0"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/A-349-0.pred.jl":[1493206,"cac1942d9fc0c6c54b7848ebc797f185fef8c08ef39d97643dc10622dd1eb6b2"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/A-349-304.pred.jl":[1724805,"d2c52ae8ea29d751e4c235298e45621a5e01f5780587fb3219c753bc25f6cb05"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/A-349-608.pred.jl":[1719232,"0687f5f60c8ac915f6cc508a7fdde3db3fca6ff5b1f9ffe37a5a151e5cb8c22e"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/B-113-0.pred.jl":[2032713,"fa2b99bc190dba2dd60d96b2c17ce303ede062509e2d03810f7aa7a24d48b211"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/B-113-304.pred.jl":[1747743,"739700afc0de15e305b74f99cba68711b479a2bad253fbd966bf453c02601f74"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/B-113-608.pred.jl":[1738002,"28776b4612a226f884ca4c8a9ec786d2c063b5ae8c6f304c86f143881cbe7173"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/B-227-0.pred.jl":[1900338,"2b96997627c92e64c8e699f2076cb5786390b6910a02e0309b84fff3b0da5cf8"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/B-227-304.pred.jl":[1751315,"3bb8f72af6f06a1a06e8d2b1da9333ef5dc71ec7765d6924d2a8fbab7780f3a6"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/B-227-608.pred.jl":[1732590,"310cbf5bcbc8bb9f06143f364dce23a7ce8bd64dd965cfd251e58ab1f777d149"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/B-349-0.pred.jl":[1493206,"cac1942d9fc0c6c54b7848ebc797f185fef8c08ef39d97643dc10622dd1eb6b2"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/B-349-304.pred.jl":[1733626,"9c9c6349bda1bd514a2f6162a9cdd3d944358f4e99cb35115027a9f19686607e"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/B-349-608.pred.jl":[1722709,"1a5f41ad1f62d4dc4a0e0c95fbad2afc95b42f68df6b8efad7e94bf2f9d6c116"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/R-113-0.pred.jl":[2152809,"5ed98a319c134882d2f9d614a849a474a9b26ba0374d0dabe0f61e05fe20569e"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/R-113-304.pred.jl":[1719116,"af9b400bcf73bbbab3b7447326a346feef9d8c116301960695579e788afc5319"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/R-113-608.pred.jl":[1714647,"29e2909946dca80ee77e0fa9ac5d4a22f70a47172f6440e33982c3d656eadc13"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/R-227-0.pred.jl":[2087694,"4adfd5b81dfd812a27ed602956cfa1d8332002638f6be0639bd5068e0f2bb5c3"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/R-227-304.pred.jl":[1720487,"2f0687a4a840899d8eee0cae3596051a6e7a62482572d64f05b932e3a406ea03"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/R-227-608.pred.jl":[1715680,"4ed51b48c6da78aeb64ade2b9e5818d4575b23739d6d8db3996f1398d8977d3a"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/R-349-0.pred.jl":[1572037,"9277e1f49761de5aa913aff10ee917fbf80f3c47cc22d2ecc388efec78e256ad"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/R-349-304.pred.jl":[1719972,"a90557093629e70779bf2cba938e04ba12db05470ccb022950581f406c71d2d2"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/R-349-608.pred.jl":[1718007,"1c99019a2c72db13cdd87a7eded925929007e9d879f56ebc40f149df899a040c"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/acquisition.json":[5481,"4df6f48848f3b88ca1a9e321d8e425e470d0b662a4cc33442b904c8ce7becd00"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/custody.json":[601,"a4358cbdea5a873f8d13a57920dabbde9b8109c5ef92ffa30c1c39f6457fa369"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/private_roster.json":[1766245,"b5c4d06a13aeaed73bcafa4cd1cd20f6873b447dee699e9c3d8d554000152f2f"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/train.json":[353957,"5543cd2094fb7ef0d2a13923cd8548c30647d8b6d8a092e8f96d65fbc668801a"],"diagnostics/ICC_F5_MI01_ACQUISITION_V01/train_audit.json":[5849,"5e3b842bf1849a206e58ce0a9ac01302471f374df590a048201292a9c68205cd"],"diagnostics/ICC_F5_MI01_TEST_V01/A-113-608.free.jl":[962288,"ca31c98afd294a704df29df053821fe162e0b31c62bfcbca11f755317ae5f0c3"],"diagnostics/ICC_F5_MI01_TEST_V01/A-113-608.teacher.jl":[899840,"7a27fc3cc91091ffecb6640f6d0ab77b858c82f3173def76a3a6d1f68e57187a"],"diagnostics/ICC_F5_MI01_TEST_V01/A-227-608.free.jl":[962798,"2ae4b650bd8a5b41878353ef568abc9edf9f34f14d929b7b069a87efb79c335b"],"diagnostics/ICC_F5_MI01_TEST_V01/A-227-608.teacher.jl":[902374,"bbe5aa3349da17408b8d319adaa1058e3a2a7036317e2d04f27cc1c9d69314a2"],"diagnostics/ICC_F5_MI01_TEST_V01/A-349-608.free.jl":[958810,"4ca4357c5d9527332608f458511f5c7ecdfdf35b10a06f5d56ac73c790364b8f"],"diagnostics/ICC_F5_MI01_TEST_V01/A-349-608.teacher.jl":[896888,"59bbb3e45e43a83ea1d5f6ebf2cee9491ed4f24a0aac3a25ddf15a1060af0019"],"diagnostics/ICC_F5_MI01_TEST_V01/B-113-608.free.jl":[968595,"256eebbd682e09b0750d3baf701af05a8924c608b3db05cf21abc524f1c26c31"],"diagnostics/ICC_F5_MI01_TEST_V01/B-113-608.teacher.jl":[906305,"aa60da4a399ac7625fd86cdfc1fec6eb650b5bcdf47b78f2c7ff061383dd0237"],"diagnostics/ICC_F5_MI01_TEST_V01/B-227-608.free.jl":[965158,"1438015ac8c3318cedbf1f66b467dbcb058897f81312281e4330c3f5dd89ed5d"],"diagnostics/ICC_F5_MI01_TEST_V01/B-227-608.teacher.jl":[905153,"45e07205611b1c4018d8c068b5893bbe61b81bcf4d54c9a053c6fe43fccbd3e6"],"diagnostics/ICC_F5_MI01_TEST_V01/B-349-608.free.jl":[960854,"2ef297a30193d1b0560b83336c158324114b92f735a2fa308c9b969a6ca8ce40"],"diagnostics/ICC_F5_MI01_TEST_V01/B-349-608.teacher.jl":[898171,"1ccb805427ed4e0cf4b438ce2a28ed82f8a215b2090e9adbe6b3a0b589d341b4"],"diagnostics/ICC_F5_MI01_TEST_V01/R-113-608.free.jl":[956664,"1e5ea2295ec7ca24d29bc3b015b3094d5b110555ca66e80af93843f7655b316a"],"diagnostics/ICC_F5_MI01_TEST_V01/R-113-608.teacher.jl":[894302,"57a509aaa8ab050449efec366d83a578889ef1922370e1b439bbe64d6365a3ab"],"diagnostics/ICC_F5_MI01_TEST_V01/R-227-608.free.jl":[957518,"75391aff45d5ec76d5ae211c767bd4d3d76aefa6f5e7826d96c3f9e862c76395"],"diagnostics/ICC_F5_MI01_TEST_V01/R-227-608.teacher.jl":[894876,"213b513394ca94af656a24be17084122c6db907dbeb877bdc5700480b6bd8e20"],"diagnostics/ICC_F5_MI01_TEST_V01/R-349-608.free.jl":[958146,"2d7e3b19cd38c8fee477895a253609266df8e103b21b4cb12d4980fabb108e7e"],"diagnostics/ICC_F5_MI01_TEST_V01/R-349-608.teacher.jl":[896579,"5ad8bfc88e8f79705bc0fadb6f73774571cc9a0ae9739cfdd0c812b50ae97f6e"],"diagnostics/ICC_F5_MI01_TEST_V01/free.json":[2243,"ca0f8bd901dd8a14002dac8a35def30ea6b6011b7e67a7a8603b886e45e291e9"],"diagnostics/ICC_F5_MI01_TEST_V01/prompts.json":[322305,"caa63b3408f06ab1a384fff79909251bfcdb6759cd6456c18a699f2b7daa65da"],"diagnostics/ICC_F5_MI01_TEST_V01/release.json":[691,"86e4d1a55e41757f9add5c80b0672ad4aa9a94cd1d820057c6e282e4ff53b402"],"diagnostics/ICC_F5_MI01_TEST_V01/teacher.json":[383425,"8d129687d9ddecd63c992d1dda4e32f7653b729887a61dfc1e8452351eaf7e55"],"diagnostics/ICC_F5_MI01_TEST_V01/teacher.json.receipt":[2254,"dd852d400262c36e141d02476ba4f1a4a5633737d5501f4bbfb09d39f6ca48ec"],"diagnostics/ICC_F5_MI01_TEST_V01/terminal.json":[210,"5d22da98b29320ad05fdf187af709d221f21bf923e755a22f5fea15832831559"],"diagnostics/ICC_F5_MI01_TEST_V01/test_result.json":[9968,"70dc1e1479d2b8d1e7c1e5b4bb727610f709b8815a06c0f95ded5f8fdfdfa0a7"]}
REPLAY="docs/ICC_F5_MI01_DISTINCT_RAW_REPLAY_V01.py"
PROBE="lc01/qualify_supervised.py"
INPUT_CAP=134734514
OUTPUT_CAP=8*1024**2
F="LCTJ"
ANS=(9,10,18)
S=(113,227,349)
ARMS=("B","A","R")
READS=Counter()
READ_BYTES=0
PEAK={"rss":0,"threads":0,"samples":0}
COMPLETED={}
TOTAL=Counter()
SNAPS={}
MON=None
OBS={"contract":"PA1-PA6","first":None,"last":None,"candidate_samples":0,"older_non_descendant_samples":0,"stop":None,"outcomes":{},"candidate_observations":[],"role_attribution":"NOT_ATTESTED","hard_descendant_exclusion":False}
OBS_KEYS={}
class Stop(Exception):pass
class Invalid(Exception):pass

def req(ok,why):
    if not ok:raise Invalid(why)
def sha(b):return hashlib.sha256(b).hexdigest()
def classify_identity(worker_created,candidate_created,identity_verified):
    if not identity_verified or worker_created is None or candidate_created is None:
        return "UNRESOLVED_IDENTITY"
    if candidate_created<worker_created:
        return "OLDER_NON_DESCENDANT"
    return "POSSIBLE_DESCENDANT"

class IdentityProbe:
    """D0-local extension of existing Win32 probe; no process creation or control."""
    def __init__(self,P):
        self.P=P
        self.base=P.WorkerResourceProbe()
        self.k=self.base.k
        self.pid=self.base.pid
        C=P.C;W=P.W
        for name,args,ret in (
            ("OpenProcess",[W.DWORD,W.BOOL,W.DWORD],W.HANDLE),
            ("GetProcessTimes",[W.HANDLE,C.POINTER(W.FILETIME),C.POINTER(W.FILETIME),C.POINTER(W.FILETIME),C.POINTER(W.FILETIME)],W.BOOL),
            ("GetProcessId",[W.HANDLE],W.DWORD),
            ("QueryFullProcessImageNameW",[W.HANDLE,W.DWORD,W.LPWSTR,C.POINTER(W.DWORD)],W.BOOL)):
            f=getattr(self.k,name);f.argtypes=args;f.restype=ret
    def identity(self,handle,pid):
        P=self.P;C=P.C;W=P.W;k=self.k
        P.win(k.GetProcessId(handle)==pid,"process identity PID")
        created,exited,kernel,user=(W.FILETIME() for _ in range(4))
        P.win(k.GetProcessTimes(handle,C.byref(created),C.byref(exited),C.byref(kernel),C.byref(user)),"GetProcessTimes")
        buf=C.create_unicode_buffer(32768);n=W.DWORD(len(buf))
        P.win(k.QueryFullProcessImageNameW(handle,0,buf,C.byref(n)),"QueryFullProcessImageNameW")
        return {"pid":pid,"image":buf.value,"created":(int(created.dwHighDateTime)<<32)|int(created.dwLowDateTime),"exited":(int(exited.dwHighDateTime)<<32)|int(exited.dwLowDateTime)}
    def snapshot(self):
        P=self.P;C=P.C;k=self.k
        snap=k.CreateToolhelp32Snapshot(0x2,0)
        P.win(snap not in (None,C.c_void_p(-1).value),"CreateToolhelp32Snapshot")
        entries=[]
        try:
            entry=P.ProcessEntry();entry.dwSize=C.sizeof(entry)
            ok=k.Process32FirstW(snap,C.byref(entry))
            while ok:
                if entry.th32ProcessID==self.pid or entry.th32ParentProcessID==self.pid:
                    entries.append({"pid":int(entry.th32ProcessID),"parent":int(entry.th32ParentProcessID),"threads":int(entry.cntThreads),"image":entry.szExeFile})
                ok=k.Process32NextW(snap,C.byref(entry))
            P.require(C.get_last_error()==18,"incomplete process snapshot")
        finally:P.win(k.CloseHandle(snap),"CloseHandle snapshot")
        P.require(len({e["pid"] for e in entries})==len(entries),"ambiguous snapshot PID")
        return entries
    def read(self):
        P=self.P;C=P.C;k=self.k
        # Retain the original observation's fail-closed predicates and complete enumeration.
        rss,n,children=self.base.read()
        sample={"rss":rss,"threads":n,"legacy_child_predicate":children,"worker_pid":self.pid,"candidates":[]}
        if not children:
            sample["decision"]="NO_CANDIDATE"
            return rss,n,sample
        handles=[]
        try:
            worker=self.identity(self.base.handle,self.pid);sample["worker"]=worker
            entries=self.snapshot();own=[e for e in entries if e["pid"]==self.pid]
            req(len(own)==1 and Path(own[0]["image"]).name.casefold()==Path(worker["image"]).name.casefold() and worker["exited"]==0,"worker snapshot identity")
            candidates=[e for e in entries if e["parent"]==self.pid]
            req(bool(candidates),"candidate disappeared after initial sample")
            for e in candidates:
                record=dict(e);sample["candidates"].append(record)
                h=k.OpenProcess(0x1000,False,e["pid"])
                P.win(bool(h),"OpenProcess limited query");handles.append(h)
                ident=self.identity(h,e["pid"]);record["identity"]=ident
                req(ident["exited"]==0 and Path(ident["image"]).name.casefold()==Path(e["image"]).name.casefold(),"candidate snapshot identity")
                record["classification"]=classify_identity(worker["created"],ident["created"],True)
            # Hold handles across a second complete enumeration; require same candidate identity set.
            after=self.snapshot()
            req({(e["pid"],e["parent"],e["image"].casefold()) for e in after}=={(e["pid"],e["parent"],e["image"].casefold()) for e in entries},"snapshot association changed")
            req(self.identity(self.base.handle,self.pid)==worker,"worker identity changed")
            for record,h in zip(sample["candidates"],handles):
                req(self.identity(h,record["pid"])==record["identity"],"candidate identity changed")
            sample["decision"]="OLDER_NON_DESCENDANTS_ONLY" if all(e["classification"]=="OLDER_NON_DESCENDANT" for e in sample["candidates"]) else "POSSIBLE_DESCENDANT"
        except Exception as e:
            sample["decision"]="UNRESOLVED_IDENTITY";sample["error"]=repr(e)
        finally:
            for h in handles:
                if not k.CloseHandle(h):
                    sample["decision"]="UNRESOLVED_IDENTITY";sample["error"]="CloseHandle identity query"
        return rss,n,sample

def observe():
    if time.monotonic()-START>=105:raise Stop("prospective terminal reserve")
    req(not any(k in sys.modules for k in ("mi01.model","lc01.model","numpy")),"forbidden model/runtime import")
    if MON is not None:
        try:rss,n,sample=MON.read()
        except Exception as e:
            OBS["stop"]={"decision":"MONITOR_LOSS","error":repr(e)}
            raise Invalid("monitor loss")
        PEAK["rss"]=max(PEAK["rss"],rss);PEAK["threads"]=max(PEAK["threads"],n);PEAK["samples"]+=1
        if OBS["first"] is None:OBS["first"]=sample
        OBS["last"]=sample
        if sample["legacy_child_predicate"]:OBS["candidate_samples"]+=1
        if sample["decision"]=="OLDER_NON_DESCENDANTS_ONLY":OBS["older_non_descendant_samples"]+=1
        if not (0<n<=4 and rss<=2*1024**3):
            OBS["stop"]=sample;raise Invalid("sampled RSS/thread ceiling violation")
        decision=sample["decision"]
        OBS["outcomes"][decision]=OBS["outcomes"].get(decision,0)+1
        if sample["legacy_child_predicate"]:
            # Preserve each distinct observed candidate/identity outcome, not an executable allowlist.
            key=json.dumps({"candidates":sample.get("candidates",[]),"decision":decision,"error":sample.get("error")},sort_keys=True,separators=(",",":"))
            if key not in OBS_KEYS:
                if len(OBS_KEYS)>=64:
                    OBS["stop"]=sample;raise Stop("prospective observation evidence bound")
                OBS_KEYS[key]=len(OBS["candidate_observations"])
                OBS["candidate_observations"].append({"sample":sample,"count":0})
            OBS["candidate_observations"][OBS_KEYS[key]]["count"]+=1
            # Same-interpreter descendant is evidence of a possible additional analysis worker.
            # Do not certify any other process as benign; role attribution remains unverified.
            worker_image=sample.get("worker",{}).get("image","").casefold()
            for candidate in sample.get("candidates",[]):
                ident=candidate.get("identity",{})
                image=ident.get("image","").casefold()
                if candidate.get("classification")!="OLDER_NON_DESCENDANT" and worker_image and image==worker_image:
                    OBS["stop"]=sample;raise Invalid("possible additional analysis interpreter")
        # PA4: attribution alone is diagnostic. Native Core admission/safety remains authoritative.
        # Base monitor loss and sampled resource violations above remain fail-closed.

def module(path,digest,name):
    p=Path(path);req(p.is_file() and not p.is_symlink(),"helper path")
    b=p.read_bytes();req(sha(b)==digest,"helper hash")
    ast.parse(b,filename=path)
    m=types.ModuleType(name);m.__file__=path
    exec(compile(b,path,"exec"),m.__dict__)
    return m

def load(path,h=None):
    global READ_BYTES
    name=Path(path).as_posix();req(name in PINS,"unbound historical path "+name)
    size,digest=PINS[name]
    req(h is None or h==digest,"receipt hash reference "+name)
    p=Path(name);req(not p.is_symlink(),"unsafe input "+name)
    if not p.is_file():raise Stop("missing evidence "+name)
    req(p.stat().st_size==size,"input size "+name)
    req(READS[name]<2 and READ_BYTES+size<=INPUT_CAP,"read ceiling")
    observe();b=p.read_bytes();READS[name]+=1;READ_BYTES+=len(b)
    req(len(b)==size and sha(b)==digest,"input hash "+name)
    return b

def obj(p,h=None):return json.loads(load(p,h))
def plain(x):return {k:dict(v) if isinstance(v,Counter) else v for k,v in x.items()}
def binary(z,y):
    i=ANS.index(y);a,b=z[i],z[1-i]
    return "C" if a>b else "W" if a<b else "T"
def order(z):
    return tuple((z[i]>z[j])-(z[i]<z[j]) for i,j in ((0,1),(0,2),(1,2)))
def outcome(z,y):
    m=max(z)
    if z.count(m)>1:return "TIE_MAX"
    a=ANS[z.index(m)]
    return "UNIQUE_CORRECT" if a==y else "UNIQUE_EOS" if a==18 else "UNIQUE_OTHER_BIT"
def end_state(z):
    m=max(z)
    if z[2]==m:return "EOS_UNIQUE" if z.count(m)==1 else "EOS_TIE"
    return "OTHER_UNIQUE" if z.count(m)==1 else "OTHER_TIE"
def fault(z,y):
    if outcome(z,y)=="UNIQUE_CORRECT":return None
    if y==18:return "TERMINATION_FAILURE"
    if binary(z,y)!="C":return "BIT_RANK_FAILURE"
    return "EOS_COMPETITION_FAILURE"

def conditional(k,j,prev):
    f,qs,rs,s,r,b,h,x,v=k
    vals=dict(zip("ABCD",x));vals.update({"H0":h[0]*(1-r),"H1":h[1]*(1-r),"P":prev-9})
    a,b=(vals[n] for n in rs[j]);return 9+(a&b,a^b,(1-a)|b,a|(1-b))[qs[j]]

def group_names(k,part):
    f,qs,rs,s,r,b,h,x,v=k
    out=[f,f+"/ser="+str(v)]
    if f=="L":out.extend([f+"/q="+str(qs[0]),f+"/roles="+"".join(rs[0])])
    elif f=="C":
        out.append(f+"/q="+"-".join(map(str,qs)))
        if part=="TEST":out.append(f+"/exposure="+("EXPOSED" if qs in ((0,1),(1,0)) else "UNEXPOSED"))
    else:out.extend([f+"/reset_delay="+str(r)+"-"+str(b),f+"/s="+str(s),f+"/q="+"-".join(map(str,qs))])
    return out

def merge_counter(dest,source):
    for k,v in source.items():dest[k]+=v

def grade_panel(E,rows,panel,part,w,anchor,ident):
    # Existing E10 grader on the same in-memory rows; not a second file read or replay invocation.
    score,ct=E.grade(rows,panel,part,w)
    E.compare_score(score,anchor,ident)
    req(not E.ISSUES,"accepted receipt score mismatch "+ident)
    by=defaultdict(Counter);pos=defaultdict(Counter);wdata={};serial=defaultdict(list)
    maxdev=defaultdict(lambda:{"abs":0.0,"scaled":0.0})
    flags=[];residuals=[]
    for idx,((k,p,y),(tf,fr,em)) in enumerate(zip(rows,panel)):
        if idx%256==0:observe()
        f=k[0];g=group_names(k,part);n=len(y)-1
        ties=[E.logits(z)[1] for z in fr]
        exact=em==y and not any(ties)
        first=next((j for j,z in enumerate(fr[:len(y)]) if fault(z,y[j]) is not None),None)
        req((first is None)==exact,"first-fault partition "+ident)
        label="EXACT" if exact else fault(fr[first],y[first])
        row=Counter(N=1,teacher_rows=len(tf),free_rows=len(fr))
        row["first/"+label]+=1
        if first is not None:row["first_position/"+str(first+1)+"/"+label]+=1
        if label=="EOS_COMPETITION_FAILURE":
            row["first_eos/"+outcome(fr[first],y[first])]+=1
        row["length/"+str(len(em))]+=1
        if em[-1]==18:
            row["stop/"+("EARLY" if len(em)<len(y) else "ON_TIME" if len(em)==len(y) else "LATE")]+=1
            row["stop_eos_tied"]+=int(ties[-1])
        else:row["stop/CAP_NO_EOS"]+=1
        fb=binary(fr[0],y[0])=="C";tb=binary(tf[0],y[0])=="C"
        row["first_binary/free/"+binary(fr[0],y[0])]+=1;row["first_binary/teacher/"+binary(tf[0],y[0])]+=1
        row["teacher_all_bits_binary_correct"]+=int(all(binary(z,a)=="C" for z,a in zip(tf[:-1],y[:-1])))
        row["teacher_eos_correct"]+=int(end_state(tf[-1])=="EOS_UNIQUE")
        for j,a in enumerate(y):
            pc=Counter(N=1)
            isbit=j<n
            if isbit:
                pc["teacher/"+binary(tf[j],a)+"/"+outcome(tf[j],a)]+=1
            else:pc["teacher_end/"+end_state(tf[j])]+=1
            if j>=len(fr):
                pc["free/MISSING"]+=1
                if first is not None and j>first:pc["after_first_fault/MISSING"]+=1
            else:
                z=fr[j];match=em[:j]==y[:j];strict=match and not any(ties[:j]);ctx="STRICT" if strict else "TOKEN_ONLY" if match else "DIVERGENT"
                pc["context/"+ctx]+=1
                if isbit:
                    pc["free/"+ctx+"/"+binary(z,a)+"/"+outcome(z,a)]+=1
                else:pc["free_end/"+ctx+"/"+end_state(z)]+=1
                if match:
                    dev=max(abs(u-v) for u,v in zip(z,tf[j]))
                    scaled=max(abs(u-v)/(1+max(abs(u),abs(v))) for u,v in zip(z,tf[j]))
                    rk=order(z)==order(tf[j])
                    pc["compare/matched"]+=1;pc["compare/numeric_residual"]+=int(scaled>1e-10);pc["compare/ranking_residual"]+=int(not rk)
                    pc["compare/fully_comparable"]+=int(scaled<=1e-10 and rk)
                    if isbit:
                        pc["matched_binary/"+ctx+"/"+binary(tf[j],a)+"/"+binary(z,a)]+=1
                    else:pc["matched_end/"+ctx+"/"+end_state(tf[j])+"/"+end_state(z)]+=1
                    for gn in g:
                        key=gn+"/"+str(j+1)
                        maxdev[key]["abs"]=max(maxdev[key]["abs"],dev);maxdev[key]["scaled"]=max(maxdev[key]["scaled"],scaled)
                    if scaled>1e-10 or not rk:residuals.append([idx,j+1,dev,scaled,rk])
                if isbit and j>=1 and f in ("C","J"):
                    req(em[j-1] in (9,10),"prior token for conditional")
                    c=conditional(k,j,em[j-1])
                    req(em[j-1]!=y[j-1] or c==a,"conditional oracle same predecessor")
                    pc["conditional_binary/"+ctx+"/"+str(int(binary(z,a)=="C"))+str(int(binary(z,c)=="C"))]+=1
                    pc["conditional_emit/"+ctx+"/"+str(int(em[j]==a and not ties[j]))+str(int(em[j]==c and not ties[j]))]+=1
                if first is not None and j>first:
                    pc["after_first_fault/"+ctx+"/strict_correct"]+=int(em[j]==a and not ties[j])
                    pc["after_first_fault/"+ctx+"/observed"]+=1
            for gn in g:merge_counter(pos[gn+"/"+str(j+1)],pc)
        for gn in g:merge_counter(by[gn],row)
        flags.append((exact,fb))
        final=n-1;eligible=final<len(fr) and em[:final]==y[:final]
        wdata[k]=(exact,binary(tf[final],y[final])=="C",eligible,eligible and binary(fr[final],y[final])=="C",final<len(fr))
        serial[k[:-1]].append((k[-1],tuple(y),exact,fb,tuple(em),binary(fr[0],y[0])))
    for gn,c in by.items():
        req(sum(v for k,v in c.items() if k.startswith("first/"))==c["N"],"first-fault total "+gn)
        req(sum(v for k,v in c.items() if k.startswith("stop/"))==c["N"],"stop total "+gn)
    ser=defaultdict(Counter)
    for k,pair in serial.items():
        req(len(pair)==2 and {z[0] for z in pair}=={0,1},"serialization pair")
        u,v=pair;req(u[1]==v[1],"serialization gold")
        c=ser[k[0]];c["N"]+=1;c["gold_agreement"]+=1
        c["both_exact"]+=int(u[2] and v[2]);c["both_binary"]+=int(u[3] and v[3]);c["exact_status_agreement"]+=int(u[2]==v[2]);c["emitted_agreement"]+=int(u[4]==v[4]);c["binary_status_agreement"]+=int(u[5]==v[5])
    wc={}
    if part=="TEST":
        for name,ws in w.items():
            c=Counter(N=len(ws))
            for members in ws:
                v=[wdata[k] for k in members]
                c["strict_all"]+=int(all(z[0] for z in v));c["teacher_binary_all"]+=int(all(z[1] for z in v));c["eligible_all"]+=int(all(z[2] for z in v));c["free_binary_all"]+=int(all(z[3] for z in v));c["observed_members"]+=sum(z[4] for z in v);c["eligible_members"]+=sum(z[2] for z in v);c["members"]+=len(v)
            req(c["strict_all"]==score["strict"]["witness_"+name][0],"witness anchor")
            wc[name]=dict(c)
    l=by["L"];n=l["N"];h0=100*l["first_binary/free/C"]>=95*n
    primary={"correct":l["first_binary/free/C"],"n":n,"H0":("PASS_SCOPED" if h0 else "FAIL_SCOPED") if ident.endswith("-608") else "NOT_ASSESSED","U":"PASS_SCOPED" if l["first_binary/free/C"]==n else "FAIL_SCOPED","teacher_correct":l["first_binary/teacher/C"]}
    TOTAL["paired_rows"]+=len(rows);TOTAL["teacher_rows"]+=sum(by[f]["teacher_rows"] for f in F);TOTAL["free_rows"]+=sum(by[f]["free_rows"] for f in F);TOTAL["serialization_pairs"]+=len(serial);TOTAL["witness_joins"]+=sum(x["N"] for x in wc.values());TOTAL["paired_panels"]+=1;TOTAL["comparability_residuals"]+=len(residuals)
    return {"part":part,"original_score":score,"primary_L":primary,"groups":plain(by),"positions":plain(pos),"max_deviation":dict(maxdev),"comparability_residuals":residuals,"serialization":plain(ser),"witnesses":wc},flags

def main():
    global MON
    req(len(sys.argv)==2 and sha(Path(__file__).read_bytes())==sys.argv[1],"exact source binding")
    req(len(PINS)==58 and sum(x[0] for x in PINS.values())==67367257,"input ledger cardinality")
    req(sha(Path(sys.executable).read_bytes())=="4d6f5f81a4bca11191c4c7c6b43632694d0a4ce74e068619d8fdc161d469859a","interpreter pin")
    E=module(REPLAY,"1d91807920484e2d4da9d3bd3666ecce85fddb0a72cf35e26c3631b004c9cf37","dl01_e10")
    P=module(PROBE,"08d558d913cf1b60366ac5257274e48a8494604da5f8dcad16d25313cc0cb1c6","dl01_probe")
    MON=IdentityProbe(P);observe()
    E.load=load
    m=obj("MI01_TEST_MANIFEST_V01.json");ac=obj(A+"acquisition.json");ta=obj(A+"train_audit.json");c=obj(A+"custody.json")
    result=obj(T+"test_result.json");term=obj(T+"terminal.json");rel=obj(T+"release.json");free=obj(T+"free.json",result["free_receipt_sha256"]);teacher=obj(T+"teacher.json.receipt",result["teacher_receipt_sha256"])
    req(ac["custody_sha256"]==PINS[A+"custody.json"][1] and term["result_sha256"]==PINS[T+"test_result.json"][1],"receipt binding")
    roster=obj(A+"private_roster.json",c["roster"]);rows={"TRAIN":[],"TEST":[]};keys=set();prompts=set();order_keys=[];counts=Counter()
    for z in roster:
        k,part,y=E.interpret(z["prompt"])
        req(k==E.arr(z["key"]) and part==z["partition"] and y==z["answer"],"roster oracle")
        req(k not in keys and tuple(z["prompt"]) not in prompts,"roster duplicate")
        keys.add(k);prompts.add(tuple(z["prompt"]));order_keys.append((F.index(k[0]),)+k[1:])
        rows[part].append((k,z["prompt"],y))
        for g in E.groups(k,part):
            if g in F or g.startswith("C_"):counts[part+"/"+g]+=1
    req(len(keys)==10240 and order_keys==sorted(order_keys) and dict(counts)==c["audit"]["counts"],"roster coverage")
    req(len(rows["TRAIN"])==4864 and len(rows["TEST"])==5376,"partition")
    tr=obj(A+"train.json",c["train"]);tp=obj(T+"prompts.json",rel["prompt_sha256"]);tt=obj(T+"teacher.json",rel["teacher_sha256"])
    req(tr==[[p,y] for k,p,y in rows["TRAIN"]] and tp==[p for k,p,y in rows["TEST"]] and tt==[[p,y] for k,p,y in rows["TEST"]],"release exact")
    w=E.witnesses(rows["TEST"]);req({k:len(v) for k,v in w.items()}==c["audit"]["witness_counts"]==result["audit"]["witness_counts"] and sum(map(len,w.values()))==4320,"witness sets")
    req([(s["arm"],s["seed"],s["step"]) for s in ac["seals"]]==[(a,s,n) for s in S for a in ARMS for n in (0,304,608)],"snapshot identity")
    for s in ac["seals"]:
        ident=f"{s['arm']}-{s['seed']}-{s['step']}";p,_=E.read_panel(A+ident+".pred.jl",s["predictions"],4864)
        key=ident+"/TRAIN"
        COMPLETED[key],SNAPS[ident]=grade_panel(E,rows["TRAIN"],p,"TRAIN",{},ta["results"][ident],ident)
        print("D0_PANEL",key,flush=True)
    final=[s for s in ac["seals"] if s["step"]==608]
    req(final==m["final_seals"]==result["final_seals"] and len(free["members"])==len(teacher["members"])==9,"final seal references")
    for s,fm,tm in zip(final,free["members"],teacher["members"]):
        a=s["arm"];seed=s["seed"];ident=f"{a}-{seed}-608"
        req(all(x["arm"]==a and x["seed"]==seed and x["weights"]==s["weights"] for x in (fm,tm)),"test panel identity")
        f,_=E.read_panel(T+ident+".free.jl",fm["panel"],5376);t,_=E.read_panel(T+ident+".teacher.jl",tm["panel"],5376)
        p=[[z,l,e] for z,(l,e) in zip(t,f)]
        key=ident+"/TEST";COMPLETED[key],_=grade_panel(E,rows["TEST"],p,"TEST",w,result["results"][ident],ident)
        print("D0_PANEL",key,flush=True)
    transitions={}
    for s in S:
        for a in ARMS:
            for x,y in ((0,304),(304,608),(0,608)):
                c=defaultdict(Counter)
                for (k,_,_),v,z in zip(rows["TRAIN"],SNAPS[f"{a}-{s}-{x}"],SNAPS[f"{a}-{s}-{y}"]):
                    for i,name in enumerate(("whole","first_binary")):c[k[0]][name+"/"+str(int(v[i]))+str(int(z[i]))]+=1
                transitions[f"{a}-{s}/{x}-{y}"]=plain(c)
    expect={"paired_panels":36,"paired_rows":179712,"teacher_rows":516096,"free_rows":515615,"serialization_pairs":89856,"witness_joins":38880}
    req(all(TOTAL[k]==n for k,n in expect.items()),"global counts")
    req(len(READS)==58 and all(n==1 for n in READS.values()),"first pass coverage")
    for p in sorted(PINS):load(p)
    req(READ_BYTES==INPUT_CAP and all(n==2 for n in READS.values()),"two-pass accounting")
    verdicts={}
    for a in ARMS:
        six=[COMPLETED[f"{a}-{s}-608/{part}"]["primary_L"] for s in S for part in ("TRAIN","TEST")]
        verdicts[a]={k:"PASS_SCOPED" if all(v[k]=="PASS_SCOPED" for v in six) else "FAIL_SCOPED" for k in ("H0","U")}
    observe()
    return {"status":"COMPLETE","verdicts":verdicts,"snapshot_transitions":transitions}

def save(out):
    out.update({"design":DESIGN,"owner":OWNER,"panels":COMPLETED,"counts":dict(TOTAL),"historical_read_bytes":READ_BYTES,"historical_reads":dict(READS),"resources":PEAK,"model_invocations":0,"optimizer_updates":0,"train_test_invocations":0,"new_roster_rows":0,"elapsed":time.monotonic()-START})
    out["process_observation"]=OBS
    b=json.dumps(out,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    if len(b)>OUTPUT_CAP-65536:
        # Pre-breach stop: preserve exact aggregate/primary results; detailed output is incomplete.
        out={"status":"UNRESOLVED","error":"prospective diagnostic evidence cap","design":DESIGN,"owner":OWNER,"counts":dict(TOTAL),"historical_read_bytes":READ_BYTES,"resources":PEAK,"model_invocations":0,"optimizer_updates":0,"train_test_invocations":0,"primary_L":{k:v["primary_L"] for k,v in COMPLETED.items()},"completed_panel_ids":list(COMPLETED),"elapsed":time.monotonic()-START}
        out["process_observation"]=OBS
        b=json.dumps(out,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    req(len(b)<=OUTPUT_CAP-65536,"diagnostic evidence cap")
    p=OUT/"result.json"
    with p.open("xb") as f:f.write(b);f.flush()
    req(p.read_bytes()==b,"diagnostic readback")
    req(time.monotonic()-START<=120,"actual wall ceiling")
    summary={"status":out["status"],"sha256":sha(b),"bytes":len(b),"counts":dict(TOTAL),"read_bytes":READ_BYTES,"resources":PEAK,"elapsed":time.monotonic()-START,"verdicts":out.get("verdicts"),"error":out.get("error"),"L":{k:v["primary_L"] for k,v in COMPLETED.items() if "-608/" in k},"family":{k:{f:{z:n for z,n in v["groups"][f].items() if z=="N" or z.startswith(("first/","stop/","first_binary/"))} for f in F} for k,v in COMPLETED.items() if "-608/" in k}}
    summary["process_observation"]=OBS
    line="D0_RESULT "+json.dumps(summary,sort_keys=True,separators=(",",":"),allow_nan=False)
    req(len(line.encode())+len(b)<OUTPUT_CAP-4096,"stdout evidence cap")
    print(line,flush=True)
    return out["status"]

if __name__=="__main__":
    OUT.mkdir(parents=True,exist_ok=False)
    try:out=main()
    except Stop as e:out={"status":"UNRESOLVED","error":str(e)}
    except Invalid as e:out={"status":"INVALID","error":str(e)}
    except Exception as e:out={"status":"UNRESOLVED_TECHNICAL","error":repr(e)}
    status=save(out)
    sys.exit(0 if status=="COMPLETE" else 2)
