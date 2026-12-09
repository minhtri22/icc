"""Independent verification of sealed LC01 prediction and router checkpoint evidence.
No learner, model or custodian import. Live access requires future separate authority.
"""
from struct import unpack
from lc01 import evidence, verifier, control


def verify_panel(checkpoint_root, checkpoint_seal, checkpoint_binding, learner_principal,
                 prediction_root, prediction_seal, prediction_binding, evaluator_principal,
                 records, tables, assignment, byte_limit, authority):
    control.admit_live(authority)
    try:
        for k in ("arm","seed","update","source","config","runtime","journal"):
            if checkpoint_binding[k] != prediction_binding[k]:
                raise ValueError("checkpoint/prediction scope discrepancy")
        if evidence.sha(checkpoint_seal) != prediction_binding["checkpoint_seal"]:
            raise ValueError("checkpoint seal mismatch")
        parameters=evidence.read_bound(checkpoint_root,checkpoint_seal,"checkpoint",
                                       checkpoint_binding,learner_principal,byte_limit)
        predictions=evidence.read_bound(prediction_root,prediction_seal,"prediction",
                                       prediction_binding,evaluator_principal,byte_limit)
        # R is the first 16 binary64 values in the frozen V01 checkpoint format.
        r=unpack("<16d",parameters[:128])
        sealed_R=tuple(r[i:i+4] for i in range(0,16,4))
        result=verifier.score_panel(records,tables,assignment,predictions,sealed_R)
        # Keep all raw-row and contrast records; no independent-sample inference.
        result["rows"]=[{"key":key,**row} for key,row in sorted(result["rows"].items())]
        result["status"]="VALID"
    except (ValueError,TypeError,KeyError,ArithmeticError,OSError) as exc:
        result={"status":"INVALID","reason":str(exc)}
    result["prediction_seal"]=evidence.sha(prediction_seal)
    result["checkpoint_seal"]=evidence.sha(checkpoint_seal)
    result["binding"]=prediction_binding
    return evidence.canonical(result)
