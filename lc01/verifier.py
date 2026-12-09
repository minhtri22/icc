"""Independent LC01 functional verifier. Does not import learner or custodian."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import isfinite, exp, fsum, isclose
from struct import pack, unpack
from itertools import product

MATCH = {(1,2):0,(3,4):0,(1,3):1,(2,4):1,(1,4):2,(2,3):2}


def audit_assignment(tables, assignment):
    if len(tables) != 4 or len(set(tables)) != 4 or len(assignment) != 4:
        raise ValueError("invalid assignment")
    if any(type(a) is not int for a in assignment) or set(assignment) != {0,1,2}:
        raise ValueError("split coverage")
    sym = 0
    for t in tables:
        if type(t) is not str or len(t) != 4 or set(t) != {"0","1"}:
            raise ValueError("non-binary or constant")
        if t[:2] == t[2:] or (t[0] == t[1] and t[2] == t[3]):
            raise ValueError("function not genuinely bivariate")
        sym += int(t[1] == t[2])
    if sym != 2:
        raise ValueError("symmetry quota")


def raw(key, tables):
    if type(key) is not tuple or len(key) != 7 or any(type(k) is not int for k in key):
        raise ValueError("raw key")
    q, i, j, *bits = key
    if not 0 <= q < 4 or not 1 <= i <= 4 or not 1 <= j <= 4 or i == j or any(x not in (0,1) for x in bits):
        raise ValueError("illegal input")
    x = [float(b) for b in bits] + [0.] * 12
    x[4+q], x[7+i], x[11+j] = 1., 1., 1.
    pair = (bits[i-1], bits[j-1])
    target = int(tables[q][((0,0),(0,1),(1,0),(1,1)).index(pair)])
    return target, pack("<16d", *x)


def audit_roster(records, tables, assignment):
    audit_assignment(tables, assignment)
    if len(records) != 768:
        raise ValueError("domain quota")
    groups, labels, exposure = Counter(), Counter(), defaultdict(set)
    last = ()
    for key, part, encoded, stored in records:
        target, expected = raw(key, tables)
        q, i, j, *x = key
        pair = tuple(sorted((i,j)))
        expected_part = "TEST" if MATCH[pair] == assignment[q] else "TRAIN"
        if key <= last or part != expected_part or encoded != expected or type(stored) is not int or stored != target:
            raise ValueError("key, partition, encoder or target discrepancy")
        last = key
        groups[part,q,pair] += 1
        labels[part,q,target] += 1
        if part == "TRAIN":
            exposure[q].add((i,j,x[i-1],x[j-1]))
    if len(groups) != 24 or set(groups.values()) != {32}:
        raise ValueError("group quota")
    if sum(n for (p,_,_),n in groups.items() if p == "TRAIN") != 512:
        raise ValueError("TRAIN quota")
    for q in range(4):
        e = exposure[q]
        if ({i for i,j,a,b in e} != {1,2,3,4} or {j for i,j,a,b in e} != {1,2,3,4}
                or { (a,b) for i,j,a,b in e} != set(product(range(2), repeat=2))):
            raise ValueError("atomic coverage")
    return {"groups":dict(groups), "labels":dict(labels)}


def score_row(key, tables, input_sha, payload):
    target, encoded = raw(key, tables)
    if sha256(encoded).hexdigest() != input_sha or type(payload) is not bytes or len(payload) != 32:
        raise ValueError("prediction/input binding")
    z0,z1,ui,uj = unpack("<4d", payload)
    if not all(map(isfinite,(z0,z1,ui,uj))) or not (0. <= ui <= 1.+1e-14 and 0. <= uj <= 1.+1e-14):
        raise ValueError("invalid numerical prediction")
    z = z0,z1
    q,i,j,*bits = key
    return {"target":target,"correct":z[target]>z[1-target],"tie":z0==z1,
            "routes":((i,tuple(bits),ui),(j,tuple(bits),uj))}


def route_summary(scored):
    values = {}
    for s in scored.values():
        for role,bits,u in s["routes"]:
            k = role,bits
            if k in values and pack("<d",values[k]) != pack("<d",u):
                raise ValueError("inconsistent duplicate routing")
            values[k] = u
    if len(values) != 64:
        raise ValueError("incomplete routing")
    correct = sum((u > .5 if bits[role-1] else u < .5) for (role,bits),u in values.items())
    return {"correct":correct,"total":64,"exact":correct==64}


def contrast_rows(scored, partitions):
    if set(scored) != set(partitions) or len(scored) != 768:
        raise ValueError("complete panel required")
    rows = []
    for k,s in sorted(scored.items()):
        q,i,j,*bits = k
        neighbors = [("swap",(q,j,i,*bits))]
        for ix in range(4):
            if ix+1 not in (i,j):
                v = bits.copy()
                v[ix] ^= 1
                neighbors.append(("irrelevant",(q,i,j,*v)))
        for kind,other in neighbors:
            if k >= other:
                continue
            t = scored[other]
            if partitions[k] != partitions[other]:
                raise ValueError("crossed partition")
            changed = s["target"] != t["target"]
            if kind == "irrelevant" and changed:
                raise ValueError("oracle irrelevant-bit inconsistency")
            rows.append({"kind":kind,"left":k,"right":other,"partition":partitions[k],
                         "changed":changed,"correct":s["correct"] and t["correct"]})
    counts = Counter((r["kind"],r["partition"]) for r in rows)
    if counts != {("swap","TRAIN"):256,("swap","TEST"):128,
                  ("irrelevant","TRAIN"):512,("irrelevant","TEST"):256}:
        raise ValueError("contrast quota")
    return rows


def verify_route_binding(scored, sealed_R):
    """Independently recompute router from the sealed checkpoint's R values.
    The numerical tolerance is a provenance check, not a competence tolerance.
    Must be qualified against the pinned vectorized runtime before TEST.
    """
    if len(sealed_R) != 4 or any(len(row) != 4 or not all(map(isfinite,row)) for row in sealed_R):
        raise ValueError("invalid sealed R")
    weights = []
    for row in sealed_R:
        m = max(row)
        e = [exp(v-m) for v in row]
        weights.append(tuple(v/fsum(e) for v in e))
    for score in scored.values():
        for role,bits,u in score["routes"]:
            expected = fsum(p*x for p,x in zip(weights[role-1],bits))
            if not isclose(expected,u,rel_tol=0.,abs_tol=2e-15):
                raise ValueError("route/checkpoint provenance discrepancy")
            if (expected > .5, expected < .5) != (u > .5, u < .5):
                raise ValueError("ambiguous numerical threshold provenance")
    return {"diagonal":[weights[i][i] for i in range(4)],
            "margin":[weights[i][i]-.5 for i in range(4)],
            "weights":weights}


def score_panel(records, tables, assignment, predictions, sealed_R):
    """Only after independent authority and seal readback. No prediction mutation."""
    audit_roster(records,tables,assignment)
    if len(predictions) != len(records):
        raise ValueError("prediction count")
    scored,parts = {},{}
    for (key,part,_,_), (pkey,digest,payload) in zip(records,predictions):
        if pkey != key or key in scored:
            raise ValueError("prediction key/order")
        scored[key] = score_row(key,tables,digest,payload)
        parts[key] = part
    route_binding = verify_route_binding(scored,sealed_R)
    contrasts = contrast_rows(scored,parts)
    return {"TRAIN":sum(s["correct"] for k,s in scored.items() if parts[k]=="TRAIN"),
            "TEST":sum(s["correct"] for k,s in scored.items() if parts[k]=="TEST"),
            "route":route_summary(scored), "route_binding":route_binding,
            "contrasts_correct":sum(r["correct"] for r in contrasts),
            "rows":scored,"contrast_rows":contrasts}
