"""LC01 evidence bindings; reuses the CC03 exclusive publish/readback primitive.
No live runner or role/custody grant. External authenticated supervisor owns those.
"""
import json
import math
import re
from struct import pack
from cc03.evidence import canonical, sha, seal_bytes, publish, readback

DIGEST = re.compile(r"^[0-9a-f]{64}$")
SCIENTIFIC_SEEDS = (113,227,349)
COMMON = {"arm","seed","update","source","runtime","config","authority","role_binding"}
FIELDS = {"checkpoint":COMMON | {"train_release","journal"},
          "prediction":COMMON | {"checkpoint_seal","roster","released_inputs","acquisition_closure","test_release","journal"}}


def validate_binding(kind, binding):
    if kind not in FIELDS or set(binding) != FIELDS[kind]:
        raise ValueError("missing binding")
    if binding["arm"] not in ("A","B") or type(binding["seed"]) is not int or binding["seed"] not in SCIENTIFIC_SEEDS:
        raise ValueError("undeclared arm or seed")
    if type(binding["update"]) is not int or binding["update"] not in (0,1000):
        raise ValueError("undeclared snapshot")
    for k in FIELDS[kind]-{"arm","seed","update"}:
        if not isinstance(binding[k],str) or not DIGEST.fullmatch(binding[k]):
            raise ValueError("missing binding digest")


def checkpoint_members(binding, params):
    validate_binding("checkpoint",binding)
    n = {"A":562,"B":306}[binding["arm"]]
    if type(params) is not bytes or len(params)!=8*n:
        raise ValueError("checkpoint size")
    from struct import unpack
    if not all(map(math.isfinite,unpack("<"+"d"*n,params))):
        raise ValueError("nonfinite checkpoint")
    meta={"schema":"icc-lc01/checkpoint/1","binding":binding,"count":n,"dtype":"<f8","data_sha256":sha(params)}
    return {"checkpoint.json":canonical(meta),"parameters.bin":params}


def prediction_members(binding, rows):
    validate_binding("prediction",binding)
    if len(rows)!=768:
        raise ValueError("panel row count")
    entries=[]
    prev=()
    for key,input_sha,values in rows:
        if type(key) is not tuple or len(key)!=7 or key<=prev or any(type(v) is not int for v in key):
            raise ValueError("prediction key/order")
        if not isinstance(input_sha,str) or not DIGEST.fullmatch(input_sha):
            raise ValueError("missing input digest")
        # Store observed IEEE754 bytes before scoring, including nonfinite values.
        # Independent verifier classifies invalid values rather than dropping rows.
        entries.append([list(key),input_sha,pack("<4d",*values).hex()])
        prev=key
    data=canonical(entries)
    meta={"schema":"icc-lc01/prediction/1","binding":binding,"count":768,
          "dtype":"<f8","shape":[768,4],"columns":["z0","z1","ui","uj"],"data_sha256":sha(data)}
    return {"prediction.json":canonical(meta),"rows.json":data}


def publish_bound(root, kind, binding, members, principal, sequence, active_ns, reserved_bytes):
    validate_binding(kind,binding)
    role={"checkpoint":"learner","prediction":"evaluator"}[kind]
    seal=seal_bytes(members,role,principal,sequence,active_ns,sha(canonical(binding)))
    return seal,publish(root,members,seal,reserved_bytes)


def read_bound(root, seal, kind, binding, principal, byte_limit):
    validate_binding(kind,binding)
    role={"checkpoint":"learner","prediction":"evaluator"}[kind]
    index=json.loads(seal)
    if index["role"]!=role or index["principal"]!=principal or index["binding"]!=sha(canonical(binding)):
        raise ValueError("seal provenance")
    members=readback(root,seal,byte_limit)
    if kind=="checkpoint":
        if set(members)!={"checkpoint.json","parameters.bin"} or checkpoint_members(binding,members["parameters.bin"])!=members:
            raise ValueError("checkpoint member mismatch")
        return members["parameters.bin"]
    if set(members)!={"prediction.json","rows.json"}:
        raise ValueError("prediction member mismatch")
    data=members["rows.json"]
    meta=json.loads(members["prediction.json"])
    expected={"schema":"icc-lc01/prediction/1","binding":binding,"count":768,
              "dtype":"<f8","shape":[768,4],"columns":["z0","z1","ui","uj"],"data_sha256":sha(data)}
    if canonical(expected)!=members["prediction.json"] or meta!=expected:
        raise ValueError("prediction binding")
    decoded=json.loads(data)
    if canonical(decoded)!=data or len(decoded)!=768:
        raise ValueError("prediction row encoding")
    rows=[]
    prev=()
    for key,digest,value in decoded:
        key=tuple(key)
        if len(key)!=7 or key<=prev or any(type(v) is not int for v in key) or not DIGEST.fullmatch(digest) or not re.fullmatch("[0-9a-f]{64}",value):
            raise ValueError("invalid prediction row")
        rows.append((key,digest,bytes.fromhex(value)))
        prev=key
    return tuple(rows)
