"""D5 V01: frozen Local gradient diagnostic. No import-time model calls, CLI,
optimizer, writes, or runtime authority. A separately admitted caller is required.
"""
from pathlib import Path
import hashlib
import json
import numpy as np
from mi01 import model, verifier

SOURCE = {
    "mi01/model.py": "bc2b8f7002b7965c42b679a2a7432dfb20b670d1fb28ca3a27c0c3a83fb6ac23",
    "mi01/verifier.py": "cc810b7e0c45b5cc67ee1ec357fb642f57ba839f2876ab000d64dfe654601259",
}
ROOT = "diagnostics/ICC_F5_DL01_D4_V01"
ACQ = "542c64b6fa21dfcc7b3e4dec7060934c3e7884af1631a377ddb06e8255316d0a"
TRAIN = "e6bf3d2608a7fa28e0baf9b1fdaac62baf522220a06a6d5e4f04d497850ef20b"
SEEDS = (113, 227, 349)
STEPS = (0, 304, 608)
BLOCKS = {
    "embedding": ("E",),
    "recurrent": ("W_h", "W_e", "b_h"),
    "projection": ("P_h", "b_p"),
    "routing": ("R",),
    "cell": ("M", "b", "V", "d"),
    "eos": ("w_eos", "b_eos"),
}
PAIR_COUNTS = {"operand": 320, "operator": 480, "role_order": 64,
               "nuisance": 512, "serialization": 256}
KINDS = ("B", "G", "E", "F_operand", "F_operator", "F_role_order")
ATOL = 2e-12
RTOL = 2e-12
NORM_FLOOR = 1e-12

def require(ok, label):
    if not ok:
        raise ValueError(label)

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def read_pin(path, expected):
    path = Path(path)
    require(path.is_file() and not path.is_symlink(), "pinned file")
    raw = path.read_bytes()
    require(digest(raw) == expected, "digest " + str(path))
    return raw

def roster_pairs(rows):
    """Verifier-backed Local TRAIN pairs. Functional pairs oriented y=1 -> y=0."""
    require(len(rows) == 512, "TRAIN count")
    keys, labels = [], []
    for prompt, y in rows:
        key, split, answer = verifier.parse(prompt)
        require(key[0] == "L" and split == "TRAIN" and answer == y,
                "Local TRAIN oracle")
        require(len(prompt) == 20 and len(y) == 2, "Local token shape")
        keys.append(key)
        labels.append(y[0] - 9)
    index = {k: i for i, k in enumerate(keys)}
    require(len(index) == len(keys), "unique TRAIN rows")
    q = np.asarray([k[1][0] for k in keys], dtype=np.int64)
    y = np.asarray(labels, dtype=np.int64)
    require(np.bincount(q, minlength=4).tolist() == [128] * 4, "operator strata")
    require([int(y[q == k].sum()) for k in range(4)] == [32, 64, 96, 96],
            "operator prior")
    pairs = {k: set() for k in PAIR_COUNTS}
    def add(name, i, target, change):
        j = index.get(target)
        if j is None or i == j or bool(y[i] != y[j]) != change:
            return
        pair = (i, j) if y[i] == 1 else (j, i)
        if not change:
            pair = tuple(sorted((i, j)))
        pairs[name].add(pair)
    for i, k in enumerate(keys):
        roles, bits = k[2][0], k[7]
        for a in "ABCD":
            j = "ABCD".index(a)
            selected = a in roles
            add("operand" if selected else "nuisance", i,
                verifier.replace(k, 7, verifier.flip(bits, j)), selected)
        for op in range(4):
            if op != k[1][0]:
                add("operator", i, verifier.replace(k, 1, (op,)), True)
        add("role_order", i, verifier.replace(k, 2, (tuple(reversed(roles)),)), True)
        add("serialization", i, verifier.replace(k, 8, 1-k[8]), False)
    require({k: len(v) for k, v in pairs.items()} == PAIR_COUNTS, "pair counts")
    return q, y, {k: np.asarray(sorted(v), dtype=np.int64) for k, v in pairs.items()}

def prepare(repo):
    """Read-only binding: all 18 weights/panels before any model evaluation."""
    repo = Path(repo).resolve()
    for name, expected in SOURCE.items():
        read_pin(repo / name, expected)
    require(Path(model.__file__).resolve() == (repo / "mi01/model.py").resolve()
            and Path(verifier.__file__).resolve() == (repo / "mi01/verifier.py").resolve(),
            "import source binding")
    root = repo / ROOT
    a = json.loads(read_pin(root / "acquisition.json", ACQ))
    require(a["status"] == "ACQUISITION_COMPLETE" and a["test_released"] is False,
            "historical acquisition")
    rows = json.loads(read_pin(root / "L.train.json", TRAIN))
    q, y, pairs = roster_pairs(rows)
    runs = {f"{r}-{s}" for r in ("L", "M") for s in SEEDS}
    require(set(a["runs"]) == runs, "run coverage")
    members = {}
    for name in sorted(runs):
        seals = a["runs"][name]["seals"]
        require([s["step"] for s in seals] == list(STEPS), "snapshot roster")
        for s in seals:
            stem = f"{name}-{s['step']}"
            w = read_pin(root / (stem + ".bin"), s["weights"])
            require(len(w) == 9240, "B1155 checkpoint bytes")
            raw = read_pin(root / (stem + ".pred.jl"), s["predictions"])
            batches = [json.loads(line) for line in raw.splitlines()]
            require(len(batches) == 8 and all(b["start"] == 64*i
                    and len(b["rows"]) == 64 for i, b in enumerate(batches)), "panel coverage")
            expected = np.asarray([r[0] for b in batches for r in b["rows"]], dtype=np.float64)
            require(expected.shape == (512, 2, 3) and np.isfinite(expected).all(), "teacher panel")
            members[stem] = (w, expected, s["weights"], s["predictions"])
    for seed in SEEDS:
        l, m = members[f"L-{seed}-0"], members[f"M-{seed}-0"]
        require(l[2:] == m[2:] and l[0] == m[0] and np.array_equal(l[1], m[1]),
                "paired initial identity")
    require(len({v[2] for v in members.values()}) == 15, "unique weight count")
    return rows, q, y, pairs, members

def capture(w, rows):
    """Adapter for the exact MI01 teacher order. Reuse advance/head; retain cache."""
    model.valid_rows(rows)
    n = len(rows)
    streams = [p+y[:-1] for p, y in rows]
    lengths = [len(s) for s in streams]
    h = np.zeros((n, 16), dtype=np.float64)
    cache, gathered, coords = [], [], []
    for t in range(max(lengths)):
        idx = np.array([i for i, k in enumerate(lengths) if t < k], dtype=np.int64)
        tok = np.array([streams[i][t] for i in idx], dtype=np.int64)
        prev = h[idx].copy()
        out = model.advance(w, prev, tok)
        h[idx] = out
        cache.append((idx, tok, prev, out))
        for j, i in enumerate(idx.tolist()):
            k = t-len(rows[i][0])+1
            if 0 <= k < len(rows[i][1]):
                gathered.append(out[j])
                coords.append((t, i, k))
    z, hc = model.head("B", w, np.stack(gathered))
    dense = np.empty((n, 2, 3), dtype=np.float64)
    for (t, i, k), value in zip(coords, z):
        dense[i, k] = value
    require(len(coords) == 2*n, "head coverage")
    return dense, (cache, coords, hc, n), sum(lengths)

def backward(w, cached, dense_cot):
    """MI01 recurrent adjoint loop unchanged in algebra; inject arbitrary cotangent."""
    cache, coords, hc, n = cached
    require(dense_cot.shape == (n, 2, 3) and np.isfinite(dense_cot).all(), "cotangent")
    dz = np.stack([dense_cot[i, k] for t, i, k in coords])
    g = model.zeros(w)
    dh = model.head_back("B", w, hc, dz, g)
    add = np.zeros((len(cache), n, 16), dtype=np.float64)
    for (t, i, k), dd in zip(coords, dh):
        add[t, i] += dd
    flow = np.zeros((n, 16), dtype=np.float64)
    for t in range(len(cache)-1, -1, -1):
        idx, tok, prev, out = cache[t]
        da = (flow[idx]+add[t, idx])*(1-out*out)
        g["W_h"] += da.T@prev
        g["W_e"] += da.T@w["E"][tok]
        g["b_h"] += da.sum(axis=0)
        np.add.at(g["E"], tok, da@w["W_e"])
        flow[idx] = da@w["W_h"]
    model.check("B", g)
    return g

def center(m, q):
    out = m.copy()
    for k in range(4):
        mask = q == k
        out[mask] -= m[mask].mean()
    return out

def objectives(z, q, y, pairs):
    """Return six scalar objectives and logit cotangents, normalized over full roster."""
    n = len(y)
    require(z.shape == (n, 2, 3), "logit shape")
    b = z[:, 0, :2]
    e = z[:, 0, 2]
    lse = np.logaddexp(b[:, 0], b[:, 1])
    p = model.softmax(b)
    pe = model.sigmoid(e-lse)
    cot = {k: np.zeros_like(z) for k in KINDS}
    loss = {"B": float(np.mean(lse-b[np.arange(n), y])),
            "G": float(np.mean(np.logaddexp(0., e-lse))),
            "E": float(np.mean(np.logaddexp(np.logaddexp(z[:,1,0], z[:,1,1]),
                                           z[:,1,2])-z[:,1,2]))}
    cot["B"][:,0,:2] = p
    cot["B"][np.arange(n),0,y] -= 1.
    cot["B"] /= n
    cot["G"][:,0,:2] = -pe[:,None]*p/n
    cot["G"][:,0,2] = pe/n
    cot["E"][:,1,:] = model.softmax(z[:,1,:])
    cot["E"][:,1,2] -= 1.
    cot["E"] /= n
    margin = b[:,1]-b[:,0]
    report = {}
    for name in ("operand", "operator", "role_order"):
        ii, jj = pairs[name].T
        require(np.all(y[ii] == 1) and np.all(y[jj] == 0), "pair orientation")
        x = center(margin, q) if name == "operator" else margin
        delta = x[ii]-x[jj]
        kind = "F_"+name
        loss[kind] = float(np.mean(np.logaddexp(0., -delta)))
        d = -model.sigmoid(-delta)/len(ii)
        dm = np.zeros_like(margin)
        np.add.at(dm, ii, d)
        np.add.at(dm, jj, -d)
        if name == "operator":
            dm = center(dm, q)  # Centering is an orthogonal, self-adjoint projection.
        cot[kind][:,0,0] = -dm
        cot[kind][:,0,1] = dm
        report[name] = {"pairs": len(ii), "separation_positive": int((delta>0).sum()),
                        "raw_separation_positive": int((margin[ii]>margin[jj]).sum()),
                        "both_binary_correct": int(((margin[ii]>0)&(margin[jj]<0)).sum()),
                        "mean_separation": float(delta.mean())}
    for name in ("nuisance", "serialization"):
        ii, jj = pairs[name].T
        gap = np.abs(margin[ii]-margin[jj])
        report[name] = {"pairs": len(ii), "mean_abs_gap": float(gap.mean()),
                        "max_abs_gap": float(gap.max())}
    # Exact logit-cotangent identity against native completion CE; no seventh model sweep.
    direct = model.softmax(z)
    direct[np.arange(n),0,y] -= 1.
    direct[:,1,2] -= 1.
    direct /= 2*n
    combined = (cot["B"]+cot["G"]+cot["E"])/2
    require(np.allclose(combined, direct, atol=ATOL, rtol=RTOL), "CE cotangent parity")
    require(all(np.isfinite(v) for v in loss.values()), "finite loss")
    return loss, cot, report

def metrics(a, b):
    na, nb = float(np.linalg.norm(a)), float(np.linalg.norm(b))
    dot = float(a@b)
    require(np.isfinite([na, nb, dot]).all(), "finite metrics")
    cosine = None if min(na,nb) <= NORM_FLOOR else float(np.clip(dot/(na*nb),-1.,1.))
    return {"norm_L":na,"norm_F":nb,"rms_L":na/np.sqrt(len(a)),
            "rms_F":nb/np.sqrt(len(b)),"dot":dot,"cosine":cosine,
            "cosine_state":"UNDEFINED" if cosine is None else
            "NEAR_ORTHOGONAL" if abs(cosine)<=.1 else "ALIGNED" if cosine>0 else "OPPOSED"}

def summarize(w, grads):
    names = tuple(w)
    all_names = [k for v in BLOCKS.values() for k in v]
    require(len(all_names) == len(set(all_names)) and set(all_names)==set(names), "blocks")
    grads["L"] = {k:(grads["B"][k]+grads["G"][k]+grads["E"][k])/2 for k in names}
    def flatten(g, keys):
        return np.concatenate([g[k].ravel() for k in keys])
    report = {}
    for fk in KINDS[3:]:
        group = {}
        for block, keys in {"global":names, **BLOCKS}.items():
            gf = flatten(grads[fk],keys)
            gl = flatten(grads["L"],keys)
            v = metrics(gl,gf)
            terms = {k:float(flatten(grads[k],keys)@gf) for k in ("B","G","E")}
            require(np.isclose(v["dot"],sum(terms.values())/2,atol=ATOL,rtol=RTOL),
                    "component dot parity")
            v["component_dots"] = terms
            v["parameters"] = len(gl)
            group[block] = v
        require(np.isclose(group["global"]["dot"],sum(group[k]["dot"] for k in BLOCKS),
                           atol=ATOL,rtol=RTOL), "block dot parity")
        report[fk] = group
    return report

def evaluate_checkpoint(rows, q, y, pairs, member):
    """Scientific operation: call ONLY under a separate explicit runtime admission."""
    raw, expected, weight_sha, panel_sha = member
    require(digest(raw)==weight_sha, "weight preseal")
    w = model.restore("B",raw)
    for v in w.values():
        v.flags.writeable = False
    caches, chunks = [], []
    transitions = 0
    for i in range(0,512,64):
        z, c, t = capture(w,rows[i:i+64])
        chunks.append(z)
        caches.append(c)
        transitions += t
    z = np.concatenate(chunks)
    require(transitions==10752 and z.shape==(512,2,3), "forward accounting")
    require(np.allclose(z,expected,atol=ATOL,rtol=RTOL), "historical teacher logits")
    parity = float(np.max(np.abs(z-expected)))
    loss, cot, pair_report = objectives(z,q,y,pairs)
    grads = {k:model.zeros(w) for k in KINDS}
    for kind in KINDS:
        for i,c in enumerate(caches):
            g = backward(w,c,cot[kind][64*i:64*(i+1)])
            for k in w:
                grads[kind][k] += g[k]
    for g in grads.values():
        model.check("B",g)
    alignment = summarize(w,grads)
    require(model.checkpoint("B",w)==raw, "weight postseal")
    return {"weight_sha256":weight_sha,"panel_sha256":panel_sha,
            "teacher_max_abs_error":parity,"losses":loss,
            "completion_ce":(loss["B"]+loss["G"]+loss["E"])/2,
            "pair_report":pair_report,"alignment":alignment,
            "raw_gradients":{g:{k:v.ravel().tolist() for k,v in d.items()}
                             for g,d in grads.items()},
            "counts":{"forward_rows":512,"forward_transitions":10752,
                      "forward_heads":1024,"backward_sweeps":6,
                      "backward_transitions":64512,"backward_heads":6144,
                      "optimizer_updates":0}}

# No CLI or automatic execution. A future admitted runner must bind this source,
# enforce physical limits and invoke exactly 15 unique prepared members (no retries).
