"""Focused NON-SCIENTIFIC fixture checks for CP192 successor. No live roster."""
import json,tempfile
from pathlib import Path
import numpy as np
from cc03.evidence import sha,canonical
import NSI01_SEPARATING_DATA_V01 as d
import NSI01_SEPARATING_LEARNER_V01 as l
import NSI01_SEPARATING_FLOW_V01 as f
import NSI01_EVIDENCE_V01 as e

def self_qa():
    checks=[]
    def passed(name,ok):
        if not ok:raise AssertionError(name)
        checks.append(name)
    def denied(name,fn):
        try:fn()
        except (ValueError,PermissionError):checks.append(name)
        else:raise AssertionError("unexpected success: "+name)
    denied("live_no_grant",lambda:f.run_scientific("0"*64,"0"*64,"0"*64))
    denied("premature_closure",lambda:f.acquisition_complete(f.SYN,None,None,None,{},{},{},{},{}))
    passed("scientific_cap_arithmetic",f.caps(f.SCI)=={"updates":3648,"train_rows":1408128,"native_rows":13800,"score_passes":12,"hard_rows":0,"reference_rows":0})
    p={a:d.encode_private(a,"SYNTHETIC") for a in ("S","N","COMMON")}
    v=d.verify_split(p,"SYNTHETIC")
    passed("fixture_disjoint_and_non_scientific",all(row[0]==19 for a in v for row in v[a][1]))
    rel=d.release(p["S"]);r=json.loads(rel["release.json"]);t=rel["tokens.bin"];y=rel["labels.bin"]
    ids,yy,rd=l.train_arrays(t,y,r)
    passed("386_adapter",ids.shape==(386,20) and yy.shape==(386,) and not ids.flags.writeable and not yy.flags.writeable and rd==sha(rel["release.json"]))
    denied("wrong_count",lambda:l.train_arrays(t,y,{**r,"count":384}))
    denied("wrong_hash",lambda:l.train_arrays(t,y,{**r,"tokens_sha256":"0"*64}))
    bad=bytes([20])+t[1:]
    denied("illegal_id",lambda:l.train_arrays(bad,y,{**r,"tokens_sha256":sha(bad)}))
    bady=bytes([2])+y[1:]
    denied("illegal_label",lambda:l.train_arrays(t,bady,{**r,"labels_sha256":sha(bady)}))
    denied("wrong_arm_custody",lambda:d.verify_private("N",p["S"],"SYNTHETIC"))
    denied("scientific_grammar_rejects_fixture",lambda:d.decode_token(t[:20],"SCIENTIFIC"))
    z=np.zeros((386,2));z[np.arange(386),yy]=1.;z[0]=0.
    nat=e.observed_member(ids,z,np.zeros((386,2)),np.zeros((386,16)))
    score=d.score("S",p["S"],nat,"SYNTHETIC")
    passed("tie_wrong_and_exact_witness_denominators",score["strata"]["S"]["correct"]==385 and score["strata"]["S"]["ties"]==1 and score["joins"]==1540)
    z[0,0]=np.nan
    denied("nonfinite_invalid",lambda:d.score("S",p["S"],e.observed_member(ids,z,np.zeros((386,2)),np.zeros((386,16))),"SYNTHETIC"))
    root=Path(tempfile.mkdtemp(prefix="NSI01-SEPARATING-QA-",dir="diagnostics"))
    receipt=f.run_fixture(root)
    passed("six_fixture_runs",receipt["acquisitions"]==6 and receipt["snapshots"]==12 and receipt["verified_panels"]==24)
    passed("fixture_counts",receipt["counts"]==f.caps(f.SYN) and receipt["joins"]==64080)
    passed("fixture_only",receipt["mode"]=="SYNTHETIC")
    return {"checks":checks,"pass":len(checks),"fixture_root":str(root),"fixture_receipt":receipt,
            "scientific_calls":0,"scientific_updates":0,"scientific_roster_rows":0}
if __name__=="__main__":
    print(json.dumps(self_qa(),sort_keys=True))
