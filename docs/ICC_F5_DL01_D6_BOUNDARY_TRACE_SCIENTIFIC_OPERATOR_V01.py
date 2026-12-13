"""D6 CP89 bounded native endpoint assay. Owner-local one-shot only.
The scientific evaluator is unchanged from native technical qualification 6820.
"""
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import sys
import time

CONFIRM="OWNER_ADMIT_ICC_D6_BOUNDARY_TRACE_V01"
MANIFEST="docs/ICC_F5_DL01_D6_BOUNDARY_TRACE_OPERATOR_MANIFEST_V01.json"
ROOT=Path("diagnostics/ICC_F5_DL01_D6_BOUNDARY_TRACE_OPERATOR_V01")
ORDER=("L-113","L-227","L-349","M-113","M-227","M-349")
CAP={"forward_rows":3072,"recurrent_transitions":61440,"head_rows":3072,
     "batches":48,"advance_batch_calls":960,"head_batch_calls":48,"pairs":1536,
     "changing":384,"invariant":1152,"backward":0,"optimizer":0,"test_rows":0,"retries":0}
INNER=150
EVIDENCE=16*1024*1024
RESERVE=256*1024

def req(ok,why):
    if not ok:
        raise RuntimeError(why)
def sha(raw):
    return hashlib.sha256(raw).hexdigest()
def read_pin(path,expected):
    path=Path(path)
    req(path.is_file() and not path.is_symlink(),"file binding "+str(path))
    raw=path.read_bytes()
    req(sha(raw)==expected,"hash "+str(path))
    return raw
def enc(obj):
    return json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")
def write(out,name,obj):
    raw=enc(obj)
    used=sum(p.stat().st_size for p in ROOT.rglob("*") if p.is_file())
    req(used+len(raw)<=EVIDENCE-RESERVE,"evidence cap with terminal reserve")
    p=out/name
    with p.open("xb") as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())
    req(p.read_bytes()==raw,"exact evidence readback")
    return sha(raw)

def main():
    start=time.monotonic()
    req(len(sys.argv)==3 and sys.argv[1]==CONFIRM and len(sys.argv[2])==64,
        "explicit Owner invocation and exact manifest hash required")
    req(Path.cwd().name.upper()=="ICC","ICC root")
    req(ROOT.is_dir() and not ROOT.is_symlink(),"owner envelope missing")
    expected=CONFIRM+"\n"+sys.argv[2]
    req((ROOT/"owner_admission.txt").read_bytes()==expected.encode("ascii"),"owner marker")
    out=ROOT/"evidence"
    out.mkdir(exist_ok=False)
    attempted=[]; results={}; counts=dict.fromkeys(CAP,0)
    try:
        manifest=json.loads(read_pin(MANIFEST,sys.argv[2]))
        req(manifest["scope"]=="D6_OWNER_LOCAL_ONE_SHOT" and
            manifest["order"]==list(ORDER) and manifest["counts"]==CAP and
            manifest["qualification_terminal"]==6820,"manifest contract")
        req(manifest["wall_s"]==180 and manifest["inner_s"]==INNER and
            manifest["sampled_thread_cap"]==4 and manifest["rss_cap"]==2*1024**3 and
            manifest["evidence_cap"]==EVIDENCE,"runtime contract")
        for path,h in manifest["pins"].items():
            read_pin(path,h)
        rt=manifest["runtime"]
        req(Path(sys.executable).resolve()==Path(rt["python_exe"]).resolve(),"python path")
        read_pin(sys.executable,rt["python_exe_sha256"])
        req(sys.version.split()[0]==rt["python_version"],"python version")
        for k,v in rt["thread_environment"].items():
            req(os.environ.get(k)==v,"thread env "+k)
        sys.dont_write_bytecode=True
        sys.path.insert(0,str(Path.cwd()))
        import numpy as np
        import numpy._core._multiarray_umath as ext
        from threadpoolctl import threadpool_limits,threadpool_info
        req(np.__version__==rt["numpy_version"],"numpy version")
        read_pin(ext.__file__,rt["numpy_extension_sha256"])
        for lib in rt["blas_libraries"]:
            read_pin(Path(np.__file__).parent.parent/"numpy.libs"/lib["name"],lib["sha256"])
        source="docs/ICC_F5_DL01_D6_ROLE_ORDER_BOUNDARY_TRACE_V01.py"
        spec=importlib.util.spec_from_file_location("icc_d6_trace",source)
        a=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(a)
        req(set(a.PINS)==set(ORDER) and {k:6*v for k,v in a.PER.items()}==CAP,"evaluator budget")
        # Prevent backward, training and alternative model execution routes.
        def forbidden(*args,**kwargs):
            raise RuntimeError("forbidden computation")
        for name in ("teacher","free","head_back","cell_back","adam","init"):
            setattr(a.model,name,forbidden)
        with threadpool_limits(limits=1):
            pools=threadpool_info()
            req(pools and all(p["num_threads"]==1 for p in pools) and
                any(Path(p["filepath"]).name==rt["blas_libraries"][0]["name"] for p in pools),
                "BLAS limit")
            rows,keys,labels,pairs,members=a.prepare(Path.cwd())
            req(len(rows)==512 and len(pairs)==256 and set(members)==set(ORDER),"roster")
            # Count actual advance/head batch calls and logical rows, not just reported totals.
            observed={"advance_batch_calls":0,"head_batch_calls":0,
                      "recurrent_transitions":0,"head_rows":0}
            orig_advance,orig_head=a.model.advance,a.model.head
            def advance(w,h,tok):
                n=len(h)
                req(n==64 and len(tok)==n,"advance batch")
                req(observed["advance_batch_calls"]<CAP["advance_batch_calls"] and
                    observed["recurrent_transitions"]+n<=CAP["recurrent_transitions"],"advance cap")
                observed["advance_batch_calls"]+=1
                observed["recurrent_transitions"]+=n
                return orig_advance(w,h,tok)
            def head(arm,w,h):
                n=len(h)
                req(arm=="B" and n==64,"head batch")
                req(observed["head_batch_calls"]<CAP["head_batch_calls"] and
                    observed["head_rows"]+n<=CAP["head_rows"],"head cap")
                observed["head_batch_calls"]+=1
                observed["head_rows"]+=n
                return orig_head(arm,w,h)
            a.model.advance=advance
            a.model.head=head
            intent=write(out,"intent.json",{"scope":manifest["scope"],
                "manifest_sha256":sys.argv[2],"owner_marker_sha256":sha(expected.encode("ascii")),
                "argv":sys.argv,"launcher_sha256":sha(Path(__file__).read_bytes()),
                "order":ORDER,"pins":manifest["pins"],"weights_panels":a.PINS,
                "counts":CAP,"qualification_terminal":6820,
                "runtime":{k:manifest[k] for k in ("wall_s","inner_s","sampled_thread_cap","rss_cap","evidence_cap")},
                "blas":pools})
            for name in ORDER:
                req(time.monotonic()-start<INNER,"terminal reserve")
                req(all(counts[k]+a.PER[k]<=CAP[k] for k in CAP),"prospective cap")
                attempted.append(name)
                write(out,name+".attempt.json",{"model":name,"reserved":a.PER,"binding":a.PINS[name]})
                before=dict(observed)
                r=a.evaluate_model(name,rows,keys,labels,pairs,members[name])
                req(r["counts"]==a.PER and
                    all(observed[k]-before[k]==a.PER[k] for k in observed),"observed per-model count")
                req((r["weight_sha256"],r["panel_sha256"])==a.PINS[name],"output binding")
                results[name]=write(out,name+".json",r)
                for k,v in r["counts"].items():
                    counts[k]+=v
                print(json.dumps({"model":name,"sha256":results[name],"completed":len(results)}),flush=True)
            req(counts==CAP and all(observed[k]==CAP[k] for k in observed),"total cap closure")
            # Re-read historical seals and source pins only, no forward or backward.
            a.prepare(Path.cwd())
            for path,h in manifest["pins"].items():
                read_pin(path,h)
            req(all(sha((out/(name+".json")).read_bytes())==h for name,h in results.items()),
                "final result readback")
            req(time.monotonic()-start<INNER,"terminal reserve")
            terminal={"status":"COMPLETE","intent_sha256":intent,"manifest_sha256":sys.argv[2],
                      "models":6,"results":results,"counts":counts,"observed_kernel_counts":observed,
                      "historical_parity":"PASS","postrun_seals":"PASS",
                      "elapsed_s":time.monotonic()-start,"runtime_assurance":"OUTER_MONITOR_REQUIRED"}
            h=write(out,"terminal.json",terminal)
            print(json.dumps({"D6_TERMINAL":"COMPLETE","sha256":h,"counts":counts}),flush=True)
    except BaseException as exc:
        try:
            write(out,"partial.json",{"status":"NOT_ACCEPTED","attempted":attempted,
                "completed":results,"confirmed_completed_counts":counts,"error":repr(exc)})
        except Exception:
            pass
        raise

if __name__=="__main__":
    main()
