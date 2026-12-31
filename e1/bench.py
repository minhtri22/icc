"""ICC-Bench L1 — binding under per-episode symbol randomization (E1 prereg V01).

Generator labels come from TABLES (integer path). The independent oracle
`oracle_tokens` parses token names with a separate string table (A08).
"""
import hashlib
import numpy as np

PAD, BOS, SEP, OUT = 0, 1, 2, 3
Q_TOK = (4, 5, 6, 7)
V_TOK = (8, 9)
ID0, NID = 10, 32
VOCAB = ID0 + NID  # 42

TABLES = {0: (0, 0, 0, 1), 1: (0, 1, 1, 0), 2: (1, 1, 0, 1), 3: (1, 0, 1, 1)}  # index 2a+b
ASYM_OPS = (2, 3)

TRAIN_POOL = tuple(range(0, 24))
DEV_NEW_POOL = tuple(range(24, 28))
TEST_NEW_POOL = tuple(range(28, 32))
TRAIN_K = (3, 4, 5)
LONG_K = (6, 8)
DEV_SEED = "E1-DEV-V01"
TEST_SEED_SHA256 = "b5fddae05151b38394fc6c48186d1dcf5cce27a914fd21807e2e1adb33a5e0a0"
# E2 prereg: new sealed TEST seed (same TEST identity pool, new episodes); E1 TEST is not reused.
TEST_SEED_SHA256_BY_ROUND = {"E1": TEST_SEED_SHA256,
                             "E2": "66c29c85929a19efd362569b742f1f6c21edc306e00ed7515d085b2ed556fabd",
                             "X1": "08b784dc3898a8c354a89e74ff21e94e7dccc821384556f0a39fbe0ab65ffe16",
                             "X2": "0ae96ff674fce23611d04ae7c066bbb17b164a588c1b131c4c691d42b4f01ba6",
                             "X4": "cf69b13dfda3e51ec17f04e7d8e13f1cb29f2ba7f4abf30ed5a8aea1a21faa86"}

SIZES = {
    "dev": dict(per_k=700, long_per_k=1000, pairs_per_k=350),
    "test": dict(per_k=1400, long_per_k=2000, pairs_per_k=700),
}


def rng_for(seed, tag):
    h = hashlib.sha256(f"{seed}|{tag}".encode()).digest()
    return np.random.default_rng(int.from_bytes(h[:8], "little"))


class Episodes:
    """Batch of episodes with fixed K: ids (n,K) identity indices, vals (n,K), op (n,), li/ri record positions."""

    def __init__(self, ids, vals, op, li, ri):
        self.ids, self.vals, self.op, self.li, self.ri = ids, vals, op, li, ri

    @property
    def n(self):
        return len(self.op)

    @property
    def K(self):
        return self.ids.shape[1]

    def labels(self):
        r = np.arange(self.n)
        a = self.vals[r, self.li]
        b = self.vals[r, self.ri]
        tab = np.array([TABLES[k] for k in range(4)])
        return tab[self.op, 2 * a + b]

    def tokens(self):
        n, K = self.n, self.K
        t = np.empty((n, 2 * K + 6), dtype=np.int64)
        t[:, 0] = BOS
        t[:, 1:2 * K + 1:2] = ID0 + self.ids
        t[:, 2:2 * K + 2:2] = V_TOK[0] + self.vals
        t[:, 2 * K + 1] = SEP
        t[:, 2 * K + 2] = Q_TOK[0] + self.op
        r = np.arange(n)
        t[:, 2 * K + 3] = ID0 + self.ids[r, self.li]
        t[:, 2 * K + 4] = ID0 + self.ids[r, self.ri]
        t[:, 2 * K + 5] = OUT
        return t

    def copy(self):
        return Episodes(self.ids.copy(), self.vals.copy(), self.op.copy(), self.li.copy(), self.ri.copy())


def sample(rng, n, K, pool, query_pool=None):
    pool = np.asarray(pool)
    ids = np.empty((n, K), dtype=np.int64)
    li = np.empty(n, dtype=np.int64)
    ri = np.empty(n, dtype=np.int64)
    for k in range(n):
        if query_pool is None:
            ids[k] = rng.choice(pool, K, replace=False)
            a, b = rng.choice(K, 2, replace=False)
        else:
            q = rng.choice(np.asarray(query_pool), 2, replace=False)
            rest = rng.choice(pool, K - 2, replace=False)
            perm = rng.permutation(K)
            row = np.concatenate([q, rest])[perm]
            ids[k] = row
            pos = np.argsort(perm)  # position of original index
            a, b = pos[0], pos[1]
        li[k], ri[k] = a, b
    vals = rng.integers(0, 2, size=(n, K))
    op = rng.integers(0, 4, size=n)
    return Episodes(ids, vals, op, li, ri)


def train_batch(rng, batch):
    K = int(rng.choice(TRAIN_K))
    return sample(rng, batch, K, TRAIN_POOL)


# ---------------- minimal pairs ----------------

def _changes(op, a, b, which):
    t = TABLES[op]
    if which == 0:
        return t[2 * a + b] != t[2 * (1 - a) + b]
    return t[2 * a + b] != t[2 * a + (1 - b)]


def make_pairs(rng, kind, n, K):
    """Return (base, variant) Episodes of size n."""
    base_rows, var_rows = [], []
    while len(base_rows) < n:
        e = sample(rng, 1, K, TRAIN_POOL)
        i, j = int(e.li[0]), int(e.ri[0])
        op, a, b = int(e.op[0]), int(e.vals[0, i]), int(e.vals[0, j])
        v = e.copy()
        if kind == "irr":
            others = [p for p in range(K) if p not in (i, j)]
            p = int(rng.choice(others))
            v.vals[0, p] ^= 1
        elif kind == "ser":
            perm = rng.permutation(K)
            while (perm == np.arange(K)).all():
                perm = rng.permutation(K)
            v.ids[0] = e.ids[0, perm]
            v.vals[0] = e.vals[0, perm]
            inv = np.argsort(perm)
            v.li[0], v.ri[0] = inv[i], inv[j]
        elif kind == "relabel":
            new = rng.choice(np.asarray(TRAIN_POOL), K, replace=False)
            while (new == e.ids[0]).all():
                new = rng.choice(np.asarray(TRAIN_POOL), K, replace=False)
            v.ids[0] = new
        elif kind == "sel":
            opts = [w for w in (0, 1) if _changes(op, a, b, w)]
            if not opts:
                continue
            w = int(rng.choice(opts))
            v.vals[0, i if w == 0 else j] ^= 1
        elif kind == "swap":
            if op not in ASYM_OPS or a == b:
                continue
            v.li[0], v.ri[0] = j, i
        else:
            raise ValueError(kind)
        base_rows.append(e)
        var_rows.append(v)

    def cat(rows):
        return Episodes(*(np.concatenate([getattr(r, f) for r in rows]) for f in ("ids", "vals", "op", "li", "ri")))

    return cat(base_rows), cat(var_rows)


PAIR_KINDS = ("irr", "ser", "relabel", "sel", "swap")
INVARIANT_KINDS = ("irr", "ser", "relabel")


def eval_sets(split, seed=None, round_="E1"):
    """Build evaluation sets. split 'dev' uses public DEV seed; 'test' requires the sealed seed string."""
    if split == "dev":
        seed, new_pool = DEV_SEED, DEV_NEW_POOL
    elif split == "test":
        if seed is None or hashlib.sha256(seed.encode()).hexdigest() != TEST_SEED_SHA256_BY_ROUND[round_]:
            raise PermissionError("TEST seed missing or does not match committed hash")
        new_pool = TEST_NEW_POOL
    else:
        raise ValueError(split)
    sz = SIZES[split]
    sets = {}
    for K in TRAIN_K:
        sets[f"id/K{K}"] = sample(rng_for(seed, f"id/{K}"), sz["per_k"], K, TRAIN_POOL)
        sets[f"newid/K{K}"] = sample(rng_for(seed, f"newid/{K}"), sz["per_k"], K, TRAIN_POOL, new_pool)
        for kind in PAIR_KINDS:
            a, b = make_pairs(rng_for(seed, f"{kind}/{K}"), kind, sz["pairs_per_k"], K)
            sets[f"{kind}/K{K}/a"] = a
            sets[f"{kind}/K{K}/b"] = b
    for K in LONG_K:
        sets[f"longk/K{K}"] = sample(rng_for(seed, f"longk/{K}"), sz["long_per_k"], K, TRAIN_POOL)
    return sets


# ---------------- independent oracle (A08) ----------------

_NAMES = {PAD: "PAD", BOS: "BOS", SEP: "SEP", OUT: "OUT"}
_NAMES.update({Q_TOK[k]: f"Q{k}" for k in range(4)})
_NAMES.update({V_TOK[k]: str(k) for k in range(2)})
_NAMES.update({ID0 + k: f"ID{k}" for k in range(NID)})
_TRUTH = {"Q0": "0001", "Q1": "0110", "Q2": "1101", "Q3": "1011"}


def oracle_tokens(seq):
    names = [_NAMES[int(t)] for t in seq]
    assert names[0] == "BOS" and names[-1] == "OUT"
    k = names.index("SEP")
    binding = {}
    for p in range(1, k, 2):
        ident, val = names[p], names[p + 1]
        assert ident.startswith("ID") and val in ("0", "1") and ident not in binding
        binding[ident] = val
    op, left, right = names[k + 1], names[k + 2], names[k + 3]
    assert names[k + 4] == "OUT" and len(names) == k + 5
    return int(_TRUTH[op][int(binding[left] + binding[right], 2)])


def oracle_batch(tokens):
    return np.array([oracle_tokens(row) for row in tokens], dtype=np.int64)
