"""X1 self-QA before lock: explicit online store == vectorised read, causality, locality of learning, tie, params."""
import numpy as np

from . import bench
from .x1_hebb import ARMS, Hebb, configs

rng = bench.rng_for(7, "qa-x1")
for arm in ARMS:
    m = Hebb(arm, 16, 40, 3.0, 5)
    ep = bench.sample(rng, 6, 5, bench.TRAIN_POOL)
    tok, y = ep.tokens(), ep.labels()
    slots = [-1, -2, -3, -4] if m.window else [-3, -2]
    got = m.read(tok, slots)
    kt, vt = m.writes(tok)
    for b in range(len(tok)):
        S, snap = np.zeros((16, 16)), []
        for t in range(kt.shape[1]):          # literal Hebbian writes, one at a time
            S = S + np.outer(m.E[vt[b, t]], m.E[kt[b, t]])
            snap.append(S.copy())
        for i, s in enumerate(slots):
            p = s % tok.shape[1]
            ref = snap[p - 1] if m.online else S
            ref = np.zeros_like(S) if arm == "F_nostore" else ref
            assert np.allclose(ref @ m.Eq[tok[b, s]], got[b, i], atol=1e-5), (arm, b, s)
    if not m.ungated:                         # framed arm writes exactly the K (identity -> value) pairs
        assert (kt >= bench.ID0).all() and np.isin(vt, bench.V_TOK).all() and kt.shape[1] == 5
    # delta rule: update equals lr * err * h / |h|^2 and touches only w
    fixed = [a.copy() for a in (m.E, m.Eq, m.R, m.b) if a is not None]
    h, w0 = m.features(tok), m.w.copy()
    err = y - 1 / (1 + np.exp(-(h @ w0)))
    m.update(tok, y)
    assert np.allclose(m.w - w0, 3.0 * (err @ h) / (h * h).sum(), atol=1e-6)
    assert all(np.array_equal(a, b) for a, b in zip(fixed, [a for a in (m.E, m.Eq, m.R, m.b) if a is not None]))
    assert (m.Eq is m.E) == (arm != "F_untied")
tot = {n: (lambda m: m.n_fixed() + m.w.size)(Hebb(seed=1, **c)) for n, c in configs()}
assert max(tot.values()) <= 1e5
print("X1 QA PASS; configs", len(tot), "max params", max(tot.values()))
