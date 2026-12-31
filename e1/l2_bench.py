"""ICC-Bench L2 — dependent query chains (docs/ICC_F5_L2_PREREG_V01_VI.md).

Episode: BOS (ID v)xK SEP  Q1 ID_i ID_j [OUT r1]  Q2 ID_k [OUT r2] ... QD ID_m OUT
  y_1 = op_1(v_i, v_j);  y_t = op_t(y_{t-1}, v_k)  (previous result is the left operand).
Track "S": every step ends with OUT followed by the result token (teacher-forced in TRAIN, the model's own output
in evaluation). Track "H": a single OUT after the last step.
Generator labels use bench.TABLES (integer path); the independent oracle lives in l2_verify.py.
"""
import numpy as np

from . import bench
from .bench import BOS, ID0, OUT, PAD, Q_TOK, SEP, TABLES, TRAIN_POOL, V_TOK, rng_for
from .verify import THRESH as L1_THRESH

TAB = np.array([TABLES[k] for k in range(4)])
TRAIN_D = (1, 2, 3)
EVAL_D = tuple(range(1, 9))
PAIR_D = (4, 8)
PAIR_KINDS = ("early", "irr", "order")
SIZES = {"dev": dict(per_dk=400, long=1000, pairs=200), "test": dict(per_dk=800, long=2000, pairs=400)}
XOR = 1


class Chains:
    """n episodes with fixed K and D. sel[:, 0], sel[:, 1] are the records of step 1; sel[:, t + 1] the record of
    step t + 1 (0-based t >= 1)."""

    def __init__(self, ids, vals, ops, sel):
        self.ids, self.vals, self.ops, self.sel = ids, vals, ops, sel

    n = property(lambda s: len(s.ops))
    K = property(lambda s: s.ids.shape[1])
    D = property(lambda s: s.ops.shape[1])

    def step_labels(self):
        r, y = np.arange(self.n), []
        v = lambda c: self.vals[r, self.sel[:, c]]
        y.append(TAB[self.ops[:, 0], 2 * v(0) + v(1)])
        for t in range(1, self.D):
            y.append(TAB[self.ops[:, t], 2 * y[-1] + v(t + 1)])
        return np.stack(y, 1)

    def labels(self):
        return self.step_labels()[:, -1]

    def copy(self):
        return Chains(self.ids.copy(), self.vals.copy(), self.ops.copy(), self.sel.copy())

    def take(self, idx):
        return Chains(self.ids[idx], self.vals[idx], self.ops[idx], self.sel[idx])


def layout(K, D, track):
    """Sequence length and OUT positions (the result token of step t sits at out[t] + 1 in track S)."""
    p, outs = 2 * K + 2 + 3, []
    for t in range(D):
        if t:
            p += 2
        if track == "S" or t == D - 1:
            outs.append(p)
            p += 2 if (track == "S" and t < D - 1) else 1
    return p, np.array(outs)


def tokens(ch, track, results=None):
    """Render; results (n, D) fills the result tokens in track S (defaults to the true step labels)."""
    n, K, D = ch.n, ch.K, ch.D
    L, outs = layout(K, D, track)
    t = np.full((n, L), PAD, dtype=np.int64)
    t[:, 0] = BOS
    t[:, 1:2 * K + 1:2] = ID0 + ch.ids
    t[:, 2:2 * K + 2:2] = V_TOK[0] + ch.vals
    t[:, 2 * K + 1] = SEP
    r, y = np.arange(n), ch.step_labels() if results is None else results
    p = 2 * K + 2
    for s in range(D):
        t[:, p] = Q_TOK[0] + ch.ops[:, s]
        if s == 0:
            t[:, p + 1], t[:, p + 2] = ID0 + ch.ids[r, ch.sel[:, 0]], ID0 + ch.ids[r, ch.sel[:, 1]]
            p += 3
        else:
            t[:, p + 1] = ID0 + ch.ids[r, ch.sel[:, s + 1]]
            p += 2
        if track == "S" or s == D - 1:
            t[:, p] = OUT
            if track == "S" and s < D - 1:
                t[:, p + 1] = V_TOK[0] + y[:, s]
                p += 2
            else:
                p += 1
    assert p == L and (t[:, outs] == OUT).all()
    return t


def _raw(rng, n, K, D, pool, read=None, parity=False):
    """read: records the steps may read (default all). Step 1 reads two distinct records."""
    pool = np.asarray(pool)
    ids = np.stack([rng.choice(pool, K, replace=False) for _ in range(n)])
    vals = rng.integers(0, 2, (n, K))
    ops = np.full((n, D), XOR) if parity else rng.integers(0, 4, (n, D))
    sel = np.empty((n, D + 1), dtype=np.int64)
    for k in range(n):
        allowed = np.arange(K) if read is None else np.asarray(read[k])
        sel[k, :2] = rng.choice(allowed, 2, replace=False)
        sel[k, 2:] = rng.choice(allowed, D - 1)
    return Chains(ids, vals, ops, sel)


def sample(rng, n, K, D, pool=TRAIN_POOL, new_pool=None, parity=False):
    """Final label balanced 50/50 by rejection. new_pool: min(K, |new_pool|) records get unseen identities and every
    step reads only those records."""
    out, need = [], {0: n // 2, 1: n - n // 2}
    while need[0] or need[1]:
        m = 2 * n + 16
        if new_pool is None:
            ch = _raw(rng, m, K, D, pool, parity=parity)
        else:
            q = min(K, len(new_pool))
            ch = _raw(rng, m, K, D, pool, read=[np.arange(q)] * m, parity=parity)
            for k in range(m):
                ch.ids[k, :q] = rng.choice(np.asarray(new_pool), q, replace=False)
                ch.ids[k, q:] = rng.choice(np.asarray(pool), K - q, replace=False)
                perm = rng.permutation(K)
                inv = np.argsort(perm)
                ch.ids[k], ch.vals[k], ch.sel[k] = ch.ids[k, perm], ch.vals[k, perm], inv[ch.sel[k]]
        y = ch.labels()
        for c in (0, 1):
            idx = np.flatnonzero(y == c)[:need[c]]
            need[c] -= len(idx)
            out.append(ch.take(idx))
    allc = Chains(*(np.concatenate([getattr(c, f) for c in out]) for f in ("ids", "vals", "ops", "sel")))
    return allc.take(rng.permutation(allc.n))


def train_batch(rng, batch):
    K, D = int(rng.choice(bench.TRAIN_K)), int(rng.choice(TRAIN_D))
    return sample(rng, batch, K, D)


def make_pairs(rng, kind, n, K, D):
    """(base, variant). early: flip the record read only at step 1 or only at step ceil(D/2), answer changes.
    irr: flip a record no step reads, answer unchanged. order: swap two adjacent single-operand steps with different
    operators, answer changes."""
    base, var = [], []
    while len(base) < n:
        if kind == "irr":
            u = int(rng.integers(K))
            e = _raw(rng, 1, K, D, TRAIN_POOL, read=[[p for p in range(K) if p != u]])
            v = e.copy()
            v.vals[0, u] ^= 1
        else:
            e = _raw(rng, 1, K, D, TRAIN_POOL)
            v = e.copy()
            sel = e.sel[0]
            if kind == "early":
                cols = [int(rng.integers(2))] if rng.random() < 0.5 else [(D + 1) // 2]   # step 1 or step ceil(D/2)
                c = cols[0]
                rec = sel[c]
                if (sel == rec).sum() != 1:
                    continue
                v.vals[0, rec] ^= 1
            else:
                t = int(rng.integers(1, D - 1))          # steps t and t+1 (0-based), both single-operand
                if e.ops[0, t] == e.ops[0, t + 1]:
                    continue
                v.ops[0, [t, t + 1]] = e.ops[0, [t + 1, t]]
                v.sel[0, [t + 1, t + 2]] = sel[[t + 2, t + 1]]
            if v.labels()[0] == e.labels()[0]:
                continue
        base.append(e)
        var.append(v)
    cat = lambda rows: Chains(*(np.concatenate([getattr(r, f) for r in rows]) for f in ("ids", "vals", "ops", "sel")))
    return cat(base), cat(var)


def eval_sets(split, seed=None, round_="L2"):
    """Fixed (K, D) chain sets. DEV uses a public seed; TEST needs the sealed seed (hash checked in bench)."""
    if split == "dev":
        seed, new_pool = "L2-DEV-V01", bench.DEV_NEW_POOL
    else:
        bench.eval_sets("test", seed, round_)            # raises unless the sealed seed matches the committed hash
        new_pool = bench.TEST_NEW_POOL
    sz, sets = SIZES[split], {}
    for D in EVAL_D:
        for K in bench.TRAIN_K:
            sets[f"id/d{D}/K{K}"] = sample(rng_for(seed, f"l2/id/{D}/{K}"), sz["per_dk"], K, D)
            sets[f"newid/d{D}/K{K}"] = sample(rng_for(seed, f"l2/newid/{D}/{K}"), sz["per_dk"], K, D,
                                              new_pool=new_pool)
            sets[f"parity/d{D}/K{K}"] = sample(rng_for(seed, f"l2/parity/{D}/{K}"), sz["per_dk"], K, D, parity=True)
    for K in bench.LONG_K:
        sets[f"longk/d3/K{K}"] = sample(rng_for(seed, f"l2/longk/{K}"), sz["long"], K, 3)
    for kind in PAIR_KINDS:
        for D in PAIR_D:
            for K in bench.TRAIN_K:
                a, b = make_pairs(rng_for(seed, f"l2/{kind}/{D}/{K}"), kind, sz["pairs"], K, D)
                sets[f"{kind}/d{D}/K{K}/a"], sets[f"{kind}/d{D}/K{K}/b"] = a, b
    return sets


# ---------------- thresholds (prereg §4) ----------------

def thresholds():
    t = {f"id_d{D}": (0.99 if D <= 3 else 0.95) for D in EVAL_D}
    t.update({f"newid_d{D}": 0.95 for D in EVAL_D})
    t.update({f"parity_d{D}": 0.95 for D in EVAL_D})
    t.update({f"pair_{k}": 0.95 for k in PAIR_KINDS})
    t.update({"longk_K6": 0.95, "longk_K8": 0.95})
    t.update({f"L1/{k}": v for k, v in L1_THRESH.items()})
    return t


def metrics_from_correct(ok):
    """ok: name -> bool array of correct final answers (pairs: per side). Returns the L2 metric dict."""
    m = {}
    for g in ("id", "newid", "parity"):
        for D in EVAL_D:
            m[f"{g}_d{D}"] = float(np.concatenate([ok[f"{g}/d{D}/K{K}"] for K in bench.TRAIN_K]).mean())
    for K in bench.LONG_K:
        m[f"longk_K{K}"] = float(ok[f"longk/d3/K{K}"].mean())
    for kind in PAIR_KINDS:
        m[f"pair_{kind}"] = float(np.concatenate([ok[f"{kind}/d{D}/K{K}/a"] & ok[f"{kind}/d{D}/K{K}/b"]
                                                  for D in PAIR_D for K in bench.TRAIN_K]).mean())
    return m
