"""Full-size synthetic QA only; never opens historical panels or scientific grant. CP168/7116 delta. Run in an authorized local console with pinned Python. All resource limits remain unchanged."""
import ast,hashlib,json,pathlib,tempfile,time
import NSI01_ENDPOINT_CREDIT_RUNNER_V01 as r
import NSI01_ENDPOINT_CREDIT_V01 as q
import NSI01_MODEL_V01 as n
from lc01 import model as lc
from NSI01_SCIENTIFIC_FLOW_V02 import Store,Journal,disk,DetailedWorkerResourceProbe
from cc03.evidence import canonical
from threadpoolctl import threadpool_limits
import numpy as np
P=pathlib.Path
m=json.loads(P(r.MANIFEST).read_bytes())
assert hashlib.sha256(P(r.MANIFEST).read_bytes()).hexdigest()=="917ca6d916968716a46eea8b3fc6721472ef97253256c2883d05bd955f26eda2"
assert m["limits"]==r.LIMITS and not m["scientific_execution_authorized"]
def rejected(fn):
 try:fn()
 except (ValueError,RuntimeError):return True
 raise AssertionError("expected refusal")
rng=np.random.default_rng(907)
def fixture(N,seed):
 t=n.init(seed);c=lc.decode_checkpoint("B",np.linspace(-.29,.31,306,dtype="<f8").tobytes())
 c["b"][:]=1.5
 ids=rng.integers(0,20,size=(N,20),dtype=np.uint8);ids[:,:4]=19
 y=np.arange(N,dtype=np.uint8)%2
 return t,c,ids,y
assert not P(r.GRANT).exists() and not P(r.ROOT).exists()
with threadpool_limits(limits=1):
 r.runtime(m)
 start=time.monotonic();probe=DetailedWorkerResourceProbe();rss=0;threads=0;total=0
 def sample(stage):
  global rss,threads
  rr,tt,ch=probe.read_detail();bad=[]
  if not 0<=rr<=2<<30:bad.append("RSS")
  if tt is None or not 0<tt<=4:bad.append("THREADS")
  if ch:bad.append("CHILDREN")
  print(json.dumps({"stage":stage,"rss":rr,"threads":tt,"children":ch,"failed":bad},sort_keys=True),flush=True)
  if time.monotonic()-start>=105:bad.append("WALL")
  assert not bad,"resource "+",".join(bad)
  rss=max(rss,rr);threads=max(threads,tt)
 sample("start")
 with tempfile.TemporaryDirectory(prefix="icc-endpoint-credit-synthetic-",dir=".") as td:
  root=P(td);s=Store(root,m["profile"],{"fixture":"synthetic-no-historical-input"});j=Journal(s);refs=[];paired={};prior={}
  for i in range(6):
   t,c,ids,y=fixture(384,908+i)
   b={"fixture_index":i,"rows":384}
   desc=s.put("descriptor-"+str(i),"custodian",b,{"descriptor.json":canonical({"fields":q.FIELDS,"blocks":["X","L","Q"],"shared_order":["W_e","W_h","b_h"],"dtype":"<f8","row_order":"synthetic","batch_scale":384})})
   j.add("WORK_RESERVED",fixture=i,rows=384,descriptor=desc["seal"],recurrent_row_time=30720)
   sample("before-observe-"+str(i));payload,par=q.observe(t,c,ids,y);total+=sum(map(len,payload.values()));sample("after-observe-"+str(i))
   rec=s.put("credit-"+str(i),"evaluator",{**b,"descriptor":desc["seal"]},payload)
   read=s.get(rec,"evaluator",{**b,"descriptor":desc["seal"]})
   sample("after-payload-seal-"+str(i));summary,vals=q.metrics(read,t,c,y);sample("after-metrics-"+str(i))
   # Synthetic membership indices exercise summary sizes without constructing historical keys.
   groups={"correct":np.arange(384),"incorrect":np.arange(384),"exact_group":np.arange(384),"inexact_group":np.arange(384),"selected":np.arange(384),"swap":np.arange(128),"operator":np.arange(384)}
   summary.update(parity=par,baseline={"rows":384,"binary_correct":384,"groups_exact":48},strata={k:{"endpoint_memberships":len(ix),"unique_rows":len(set(ix)),"metrics":{name:q.describe(v[ix]) for name,v in vals.items()}} for k,ix in groups.items()})
   out=s.put("verified-credit-"+str(i),"verifier",{**b,"credit":rec["seal"]},{"metrics.json":canonical(summary)})
   refs.append({"descriptor":desc,"credit":rec,"verified":out})
   if i%2==0:prior=vals
   else:paired[str(i)]=r.summarize_pair(prior,vals)
   j.add("WORK_COMPLETED",fixture=i,rows=384,seal=rec["seal"])
   sample("after-panel-"+str(i))
  assert total==31217664,total
  o=s.put("verification-outcome","verifier",{"panels":6},{"outcome.json":canonical({"panels":refs,"paired":paired,"historical_origin":"UNRESOLVED"})})
  j.add("VERIFICATION_CLOSED",outcome=o["seal"],raw_bytes=total);assert len(j.audit())==13
  sample("verification-closed")
  size=disk(root);assert size+1048576<=33554432
  # Wrong binding and byte tamper, after budget check, in synthetic fixture only.
  assert rejected(lambda:s.get(refs[0]["credit"],"evaluator",{"fixture_index":1,"rows":384,"descriptor":refs[0]["descriptor"]["seal"]}))
  f=root/refs[0]["credit"]["name"]/"mask.bin";raw=f.read_bytes();f.write_bytes(bytes([raw[0]^1])+raw[1:]);assert rejected(lambda:s.get(refs[0]["credit"],"evaluator",{"fixture_index":0,"rows":384,"descriptor":refs[0]["descriptor"]["seal"]}))
 sample("fixture-cleaned")
 elapsed=time.monotonic()-start;assert elapsed<105 and not P(td).exists() and not P(r.GRANT).exists() and not P(r.ROOT).exists()
 print(json.dumps({"status":"ENDPOINT_CREDIT_FULLSIZE_SYNTHETIC_PASS","synthetic_panels":6,"raw_bytes":total,"preterminal_bytes":size,"elapsed_seconds":elapsed,"peak_sampled_rss":rss,"peak_sampled_threads":threads,"fixture_cleaned":True,"historical_rows":0,"updates":0,"scientific_output_absent":True,"grant_absent":True}),flush=True)

