"""Minimal outer global deadline only. Nothing runs without exact Owner grant."""
import json, subprocess, sys, time
from pathlib import Path
import ICC_KF_RB01_ASSAY_V01 as a

def main(args=None):
    args=sys.argv[1:] if args is None else args
    if len(args)!=3 or not a.GRANT.is_file():
        raise PermissionError("separate exact KF-RB01 Owner grant required")
    commit,manifest_sha,grant_sha=args
    a.need(all(isinstance(h,str) and len(h)==n and all(c in "0123456789abcdef" for c in h)
               for h,n in ((commit,40),(manifest_sha,64),(grant_sha,64))),"digest syntax")
    a.need(a.digest(a.MANIFEST)==manifest_sha and a.digest(a.GRANT)==grant_sha
           and json.loads(a.GRANT.read_bytes())==a.grant_contract(commit,manifest_sha),"exact Owner grant")
    a.need(subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==commit,"exact package commit")
    m=json.loads(a.MANIFEST.read_bytes())
    a.need(all(a.digest(p)==h for p,h in m["source"].items()),"source pins")
    a.need(not a.ROOT.exists() and not a.OUTER.exists(),"one-shot already reserved; no retry")
    a.OUTER.mkdir(exist_ok=False)
    a.write_new(a.OUTER/"launch.lock",a.canonical(a.launch_contract(commit,manifest_sha,grant_sha)))
    start=time.monotonic(); timed_out=False; code=None
    try:
        with (a.OUTER/"stdout.log").open("xb") as out,(a.OUTER/"stderr.log").open("xb") as err:
            p=subprocess.run([sys.executable,"-B","ICC_KF_RB01_ASSAY_V01.py",*args],
                             stdout=out,stderr=err,timeout=1800,check=False)
            code=p.returncode
    except subprocess.TimeoutExpired:
        timed_out=True
    terminal=a.ROOT/"worker-terminal"/"seal.json"
    finished=code==0 and not timed_out and terminal.is_file()
    receipt={"status":"WORKER_TERMINAL_PRESENT_PENDING_SCIENTIFIC_READBACK" if finished else "HOLD_TECHNICAL",
             "one_shot_consumed":True,"retry_authorized":False,"package_commit":commit,
             "manifest_sha256":manifest_sha,"grant_sha256":grant_sha,"timed_out":timed_out,"exit_code":code,
             "elapsed_seconds":time.monotonic()-start,"worker_terminal_seal":a.digest(terminal) if terminal.is_file() else None,
             "stdout_sha256":a.digest(a.OUTER/"stdout.log"),"stderr_sha256":a.digest(a.OUTER/"stderr.log")}
    a.write_new(a.OUTER/"operator-terminal.json",a.canonical(receipt))
    print(json.dumps(receipt,sort_keys=True),flush=True)
    return 0 if finished else 1

if __name__=="__main__":
    raise SystemExit(main())
