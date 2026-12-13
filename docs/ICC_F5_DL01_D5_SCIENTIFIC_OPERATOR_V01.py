"""D5 V01 bounded operator-local scientific launcher.
No model execution unless explicitly invoked by Owner with a fresh one-shot envelope.
Qualification already accepted; no qualification rerun, training, TEST or optimizer.
"""
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import sys
import time

ROOT = Path("diagnostics/ICC_F5_DL01_D5_GRADIENT_ALIGNMENT_OPERATOR_V01")
CONFIRM = "OWNER_ADMIT_ICC_D5_GRADIENT_ALIGNMENT_V01"
PINS = {
    "docs/ICC_F5_DL01_D5_FUNCTIONAL_GRADIENT_ALIGNMENT_V01.py":"a553f692e0fc8dacc4a55cc63704457ffb331d6879d7eb203644b97b51e7cd13",
    "mi01/model.py":"bc2b8f7002b7965c42b679a2a7432dfb20b670d1fb28ca3a27c0c3a83fb6ac23",
    "mi01/verifier.py":"cc810b7e0c45b5cc67ee1ec357fb642f57ba839f2876ab000d64dfe654601259",
    "docs/ICC_F5_DL01_D4_EXECUTION_MANIFEST_V01.json":"7eb157b7b961a3b14a156a2e284b5cb943b7f45956e3866c207722f43cdd3367",
    "diagnostics/ICC_D5_QUALIFICATION_OPERATOR_20261213_232934_397.log":"12bab6b9fc3f18797bfb45f023d0644521d6bfbe1b8c08ea30888d6b1565fb91",
}
PER = {"forward_rows":512,"forward_transitions":10752,"forward_heads":1024,
       "backward_sweeps":6,"backward_transitions":64512,"backward_heads":6144,
       "optimizer_updates":0}
CAP = {k:15*v for k,v in PER.items()}
BYTE_CAP = 16*1024*1024
WALL = 180
INNER = 150
THREAD_CAP = 4
RSS_CAP = 2*1024**3

def req(ok, why):
    if not ok:
        raise RuntimeError(why)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def read_pin(path, expected):
    path=Path(path)
    req(path.is_file() and not path.is_symlink(), "file "+str(path))
    raw=path.read_bytes()
    req(sha(raw)==expected, "pin "+str(path))
    return raw

def enc(obj):
    return json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")

def save(out,name,obj):
    raw=enc(obj)
    used=sum(p.stat().st_size for p in out.iterdir() if p.is_file())
    req(used+len(raw)<=BYTE_CAP, "evidence cap")
    path=out/name
    with path.open("xb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    req(path.read_bytes()==raw, "evidence readback")
    return sha(raw)

def qa(a,result):
    # Independent arithmetic check from retained vectors; no additional model calls.
    g=result["raw_gradients"]
    names=tuple(a.model.shapes("B"))
    sizes={k:math.prod(v) for k,v in a.model.shapes("B").items()}
    req(set(g)==set(a.KINDS)|{"L"}, "gradient coverage")
    for d in g.values():
        req(set(d)==set(names), "gradient keys")
        req(all(len(d[k])==sizes[k] and all(math.isfinite(x) for x in d[k])
                for k in names), "gradient size/finite")
    close=lambda x,y: math.isclose(x,y,rel_tol=2e-12,abs_tol=2e-12)
    for k in names:
        req(all(close(l,(b+c+e)/2) for l,b,c,e in
                zip(g["L"][k],g["B"][k],g["G"][k],g["E"][k])), "L component parity")
    def flat(d,keys):
        return [x for k in keys for x in d[k]]
    def dot(x,y):
        return math.fsum(i*j for i,j in zip(x,y))
    for fk in a.KINDS[3:]:
        group=result["alignment"][fk]
        for block,keys in {"global":names,**a.BLOCKS}.items():
            v=group[block]
            gl,gf=flat(g["L"],keys),flat(g[fk],keys)
            d=dot(gl,gf)
            nl,nf=math.sqrt(dot(gl,gl)),math.sqrt(dot(gf,gf))
            req(close(d,v["dot"]) and close(nl,v["norm_L"]) and close(nf,v["norm_F"]),
                "raw dot/norm parity")
            req(v["parameters"]==len(gl) and close(v["rms_L"],nl/math.sqrt(len(gl)))
                and close(v["rms_F"],nf/math.sqrt(len(gl))), "raw RMS parity")
            if min(nl,nf)<=a.NORM_FLOOR:
                req(v["cosine"] is None and v["cosine_state"]=="UNDEFINED", "undefined cosine")
            else:
                c=max(-1.,min(1.,d/(nl*nf)))
                req(close(c,v["cosine"]), "raw cosine parity")
            for k in ("B","G","E"):
                req(close(dot(flat(g[k],keys),gf),v["component_dots"][k]), "component dots")
        req(group["eos"]["norm_F"]==0. and group["eos"]["cosine"] is None, "EOS structural zero")
    req(result["counts"]==PER, "per-checkpoint budget")
    req({k:v["pairs"] for k,v in result["pair_report"].items()}==a.PAIR_COUNTS,"pair counts")

def main():
    start=time.monotonic()
    req(sys.argv[1:]==[CONFIRM], "explicit Owner invocation required")
    req(ROOT.is_dir() and not ROOT.is_symlink(), "fresh operator envelope required")
    req((ROOT/"owner_admission.txt").read_bytes()==CONFIRM.encode("ascii"), "Owner marker")
    out=ROOT/"evidence"
    out.mkdir(exist_ok=False)
    counts={k:0 for k in CAP}
    attempted=[]
    results={}
    try:
        req(Path.cwd().name.upper()=="ICC","ICC workspace")
        for name,h in PINS.items():
            read_pin(name,h)
        manifest=json.loads(read_pin("docs/ICC_F5_DL01_D4_EXECUTION_MANIFEST_V01.json",
                                     PINS["docs/ICC_F5_DL01_D4_EXECUTION_MANIFEST_V01.json"]))
        rt=manifest["runtime"]
        req(Path(sys.executable).resolve()==Path(rt["python_exe"]).resolve(),"Python path")
        read_pin(sys.executable,rt["python_exe_sha256"])
        req(sys.version.split()[0]==rt["python_version"],"Python version")
        for k,v in rt["thread_environment"].items():
            req(os.environ.get(k)==v,"thread env "+k)
        sys.dont_write_bytecode=True
        sys.path.insert(0,str(Path.cwd()))
        import numpy as np
        import numpy._core._multiarray_umath as ext
        from threadpoolctl import threadpool_limits,threadpool_info
        req(np.__version__==rt["numpy_version"],"NumPy version")
        read_pin(ext.__file__,rt["numpy_extension_sha256"])
        for lib in rt["blas_libraries"]:
            read_pin(Path(np.__file__).parent.parent/"numpy.libs"/lib["name"],lib["sha256"])
        spec=importlib.util.spec_from_file_location("icc_d5_assay",
            "docs/ICC_F5_DL01_D5_FUNCTIONAL_GRADIENT_ALIGNMENT_V01.py")
        a=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(a)
        with threadpool_limits(limits=1):
            pools=threadpool_info()
            req(pools and all(p["num_threads"]==1 for p in pools)
                and any(Path(p["filepath"]).name==rt["blas_libraries"][0]["name"] for p in pools),
                "BLAS thread limit")
            rows,q,y,pairs,members=a.prepare(Path.cwd())
            order=[f"L-{s}-0" for s in a.SEEDS]+[
                f"{r}-{s}-{t}" for t in (304,608) for s in a.SEEDS for r in ("L","M")]
            aliases={f"M-{s}-0":f"L-{s}-0" for s in a.SEEDS}
            req(len(order)==15 and len(members)==18 and len({members[k][2] for k in order})==15,
                "unique checkpoint roster")
            binding={k:{"weight":v[2],"panel":v[3]} for k,v in members.items()}
            intent=save(out,"intent.json",{"scope":"OWNER_LOCAL_D5_ONE_SHOT",
                "owner_marker":CONFIRM,"argv":sys.argv,"argv_sha256":sha(enc(sys.argv)),
                "launcher_sha256":sha(Path(__file__).read_bytes()),"source_pins":PINS,
                "bindings":binding,"order":order,"aliases":aliases,"caps":CAP,
                "wall_s":WALL,"inner_s":INNER,"rss_bytes":RSS_CAP,"sampled_threads":THREAD_CAP,
                "evidence_bytes":BYTE_CAP,"new_test_rows":0,"retries":0,"blas":pools})
            for name in order:
                req(time.monotonic()-start<INNER,"terminal reserve")
                req(all(counts[k]+PER[k]<=CAP[k] for k in CAP),"prospective budget")
                attempted.append(name)
                save(out,name+".attempt.json",{"name":name,"reserved":PER,"weight":members[name][2]})
                result=a.evaluate_checkpoint(rows,q,y,pairs,members[name])
                qa(a,result)
                req(result["weight_sha256"]==binding[name]["weight"] and
                    result["panel_sha256"]==binding[name]["panel"],"result binding")
                h=save(out,name+".json",result)
                results[name]=h
                for k,v in PER.items():
                    counts[k]+=v
                req(time.monotonic()-start<INNER,"terminal reserve")
                print(json.dumps({"checkpoint":name,"sha256":h,"completed":len(results)}),flush=True)
            req(counts==CAP and len(results)==15,"closure budget")
            # Read-only post-run seal check; no model invocation.
            _,_,_,_,after=a.prepare(Path.cwd())
            req(all(after[k][2:]==members[k][2:] for k in members),"historical seal parity")
            req(all(sha((out/(k+".json")).read_bytes())==v for k,v in results.items()),
                "result readback")
            req(time.monotonic()-start<INNER,"terminal reserve")
            terminal={"status":"COMPLETE","intent_sha256":intent,"counts":counts,
                "unique_checkpoints":15,"historical_members":18,"initial_aliases":aliases,
                "results":results,"new_test_rows":0,"optimizer_updates":0,"retries":0,
                "raw_gradient_qa":"PASS","postrun_seals":"PASS","elapsed_s":time.monotonic()-start,
                "physical_assurance":"OUTER_OPERATOR_MONITOR_REQUIRED"}
            h=save(out,"terminal.json",terminal)
            print(json.dumps({"D5_TERMINAL":"COMPLETE","sha256":h,"counts":counts}),flush=True)
    except BaseException as exc:
        try:
            save(out,"partial.json",{"status":"NOT_ACCEPTED","attempted":attempted,
                "completed":results,"confirmed_completed_counts":counts,"error":repr(exc)})
        except Exception:
            pass
        raise

if __name__=="__main__":
    main()
