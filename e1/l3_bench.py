"""ICC-Bench L3 — new-identity binding at scale (docs/ICC_F5_L3_PREREG_V01_VI.md).

Same episodes, operators, layout and token rendering as L2 (l2_bench.Chains / tokens / layout), track H, with
256 identities (token ids 10..265), TRAIN K 3-8 and evaluation at K 4/8/16/32, D 1/4/8. Three evaluation sets:
  id      every record a TRAIN identity;
  newid   K//2 records carry new identities, every step reads only those records, the rest are TRAIN identities;
  allnew  every record carries a new identity.
Generator labels use bench.TABLES (integer path); the independent oracle lives in l3_verify.py.
"""
import hashlib

import numpy as np

from . import bench
from . import l2_bench as B
from .bench import rng_for

NID = 256
VOCAB = bench.ID0 + NID                      # 266
TRAIN_POOL = tuple(range(0, 192))
DEV_NEW_POOL = tuple(range(192, 224))
TEST_NEW_POOL = tuple(range(224, 256))
TRAIN_K = (3, 4, 5, 6, 7, 8)
TRAIN_D = (1, 2, 3)
EVAL_K = (4, 8, 16, 32)
EVAL_D = (1, 4, 8)
GROUPS = ("id", "newid", "allnew")
SIZES = {"dev": 400, "test": 800}
DEV_SEED = "L3-DEV-V01"


def _newid_raw(rng, m, K, D, new_pool):
    q = K // 2
    ch = B._raw(rng, m, K, D, TRAIN_POOL, read=[np.arange(q)] * m)
    for k in range(m):
        ch.ids[k, :q] = rng.choice(np.asarray(new_pool), q, replace=False)
        ch.ids[k, q:] = rng.choice(np.asarray(TRAIN_POOL), K - q, replace=False)
        perm = rng.permutation(K)
        inv = np.argsort(perm)
        ch.ids[k], ch.vals[k], ch.sel[k] = ch.ids[k, perm], ch.vals[k, perm], inv[ch.sel[k]]
    return ch


def sample(rng, n, K, D, group="id", new_pool=DEV_NEW_POOL):
    """Final label balanced 50/50 by rejection."""
    out, need = [], {0: n // 2, 1: n - n // 2}
    while need[0] or need[1]:
        m = 2 * n + 16
        if group == "id":
            ch = B._raw(rng, m, K, D, TRAIN_POOL)
        elif group == "newid":
            ch = _newid_raw(rng, m, K, D, new_pool)
        else:
            assert group == "allnew"
            ch = B._raw(rng, m, K, D, new_pool)
        y = ch.labels()
        for c in (0, 1):
            idx = np.flatnonzero(y == c)[:need[c]]
            need[c] -= len(idx)
            out.append(ch.take(idx))
    allc = B.Chains(*(np.concatenate([getattr(c, f) for c in out]) for f in ("ids", "vals", "ops", "sel")))
    return allc.take(rng.permutation(allc.n))


def train_batch(rng, batch):
    K, D = int(rng.choice(TRAIN_K)), int(rng.choice(TRAIN_D))
    return sample(rng, batch, K, D)


def check_test_seed(seed, round_="L3"):
    if seed is None or hashlib.sha256(seed.encode()).hexdigest() != bench.TEST_SEED_SHA256_BY_ROUND.get(round_):
        raise PermissionError("TEST seed missing or does not match committed hash")


def eval_sets(split, seed=None, round_="L3", size=None):
    """Fixed (group, K, D) cells. DEV uses a public seed; TEST needs the sealed seed (hash checked first)."""
    if split == "dev":
        seed, new_pool = DEV_SEED, DEV_NEW_POOL
    else:
        check_test_seed(seed, round_)
        new_pool = TEST_NEW_POOL
    n = size or SIZES[split]
    return {f"{g}/d{D}/K{K}": sample(rng_for(seed, f"l3/{g}/{D}/{K}"), n, K, D, g, new_pool)
            for g in GROUPS for K in EVAL_K for D in EVAL_D}


def cell(name):
    g, d, k = name.split("/")
    return g, int(d[1:]), int(k[1:])


def metric_name(name):
    g, D, K = cell(name)
    return f"{g}_d{D}_K{K}"


THRESH16 = {f"{g}_d{D}_K{K}": 0.95 for g in GROUPS for K in EVAL_K if K <= 16 for D in EVAL_D}
THRESH32 = {f"{g}_d{D}_K{K}": 0.95 for g in GROUPS for K in EVAL_K for D in EVAL_D}


def metrics_from_correct(ok):
    return {metric_name(n): float(v.mean()) for n, v in ok.items()}
