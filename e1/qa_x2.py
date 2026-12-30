"""X2 self-QA before lock: Hebbian stage uses no label or error, matches Sanger's rule, touches only its own state."""
import numpy as np

from . import bench
from .x1_hebb import Hebb
from .x2_roles import Roles, build, configs

ep = bench.sample(bench.rng_for(7, "qa-x2"), 64, 4, bench.TRAIN_POOL)
tok, y = ep.tokens(), ep.labels()
for arm in ("S", "R", "S_untied"):
    a, b = Roles(arm, 16, 6, 20, 3.0, 5), Roles(arm, 16, 6, 20, 3.0, 5)
    fixed = [x.copy() for x in (a.E, a.Eq, a.R2, a.b2)]
    P0, w0, x = a.P.copy(), a.w.copy(), Hebb.features(a, tok)[:, :-1]
    h = a.features(tok)
    a.update(tok, y)
    b.update(tok, 1 - y)                               # flipped labels: output weights differ, P and mu must not
    assert np.array_equal(a.P, b.P) and np.array_equal(a.mu, b.mu) and not np.array_equal(a.w, b.w)
    assert all(np.array_equal(p, q) for p, q in zip(fixed, (a.E, a.Eq, a.R2, a.b2)))
    assert np.allclose(a.w - w0, 3.0 * ((y - 0.5) @ h) / (h * h).sum(), atol=1e-6)
    ref = P0.copy()
    if arm != "R":                                     # Sanger, component by component
        xc = x - 0.05 * x.mean(0)
        act = xc @ P0.T
        for i in range(6):
            resid = xc - act[:, :i + 1] @ P0[:i + 1]
            ref[i] = P0[i] + 0.05 * (act[:, i] @ resid) / len(x)
    assert np.allclose(a.P, ref, atol=1e-5), arm
    assert (a.Eq is a.E) == (arm != "S_untied")
n = {k: (lambda m: m.n_fixed() + m.w.size)(build(c, 1)) for k, c in configs()}
assert all(v <= 1e5 for k, v in n.items() if not k.startswith(("N_m1200", "N_m4800")))
print("X2 QA PASS", len(n), "configs; S max params", max(v for k, v in n.items() if k.startswith("S_d")))
