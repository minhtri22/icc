"""Read-only LC01 evaluator integration. No learner import, no optimizer state.
Scientific evaluation is denied until separate TEST release is authenticated.
"""
from hashlib import sha256
import numpy as np
from lc01 import model, evidence, control


def _prediction_rows(arm, parameters, released_inputs):
    # Inputs are ordered (raw_key, encoded_X) only; never truth tables/labels.
    if len(released_inputs) != 768:
        raise ValueError("complete released panel required")
    keys, encoded = zip(*released_inputs)
    if tuple(sorted(set(keys))) != tuple(keys):
        raise ValueError("duplicate or out-of-order key")
    if any(type(k) is not tuple or len(k)!=7 or any(type(v) is not int for v in k) for k in keys):
        raise ValueError("invalid raw key")
    if any(type(row) is not bytes or len(row)!=128 for row in encoded):
        raise ValueError("invalid legal input bytes")
    X = np.frombuffer(b"".join(encoded),dtype="<f8").astype(np.float64,copy=True).reshape(768,16)
    model.validate_x(X)
    theta = model.decode_checkpoint(arm,parameters)
    X.flags.writeable = False
    before = model.checkpoint_bytes(arm,theta)
    z,u = model.forward(arm,theta,X)
    if model.checkpoint_bytes(arm,theta)!=before:
        raise RuntimeError("evaluation mutated parameters")
    return tuple((key,sha256(row).hexdigest(),tuple(map(float,(*logit,*route))))
                 for key,row,logit,route in zip(keys,encoded,z,u))


def prediction_members(checkpoint_root, checkpoint_seal, checkpoint_binding, prediction_binding,
                       released_inputs, learner_principal, byte_limit, authority):
    control.admit_live(authority)  # TEST remains locked in this candidate.
    evidence.validate_binding("checkpoint",checkpoint_binding)
    evidence.validate_binding("prediction",prediction_binding)
    for k in ("arm","seed","update","source","runtime","config","journal"):
        if checkpoint_binding[k]!=prediction_binding[k]:
            raise ValueError("checkpoint/prediction provenance discrepancy")
    if evidence.sha(checkpoint_seal)!=prediction_binding["checkpoint_seal"]:
        raise ValueError("checkpoint seal mismatch")
    input_bytes=evidence.canonical([[list(k),v.hex()] for k,v in released_inputs])
    if evidence.sha(input_bytes)!=prediction_binding["released_inputs"]:
        raise ValueError("released input digest mismatch")
    parameters=evidence.read_bound(checkpoint_root,checkpoint_seal,"checkpoint",
                                   checkpoint_binding,learner_principal,byte_limit)
    return evidence.prediction_members(prediction_binding,
        _prediction_rows(prediction_binding["arm"],parameters,released_inputs))
