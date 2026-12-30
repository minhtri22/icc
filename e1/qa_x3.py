"""X3 self-QA before lock: X2 identity at c=1 r=0, label-preserving surfaces, independent inverse, oracle inputs."""
import numpy as np

from . import bench
from .x2_roles import Roles
from .x3_stress import CONDS, D, Stress, Surface, configs

rng = bench.rng_for(3, "qa-x3")
a, b = Roles("S", 64, 8, 400, 30.0, 11), Stress("S", 1, 0, 8, 30.0, 11)
for _ in range(20):
    ep = bench.train_batch(rng, 64)
    a.update(ep.tokens(), ep.labels()), b.update(ep.tokens(), ep.labels())
assert all(np.array_equal(getattr(a, k), getattr(b, k)) for k in ("E", "P", "mu", "R2", "b2", "w"))
for c, r in CONDS:
    s, ep = Surface(c, r), bench.sample(rng, 400, 5, bench.TRAIN_POOL)
    v = s.render(ep.tokens(), rng)
    assert v.max() < s.vocab and v.shape[1] == 16 + r and np.array_equal(s.canonical(v), ep.tokens())
    assert np.array_equal(bench.oracle_batch(s.canonical(v)), ep.labels())
    assert len(np.unique(v[:, 2:12:2])) == 2 * c and len(np.unique(s.val)) + len(np.unique(s.dis)) == 2 * c + 2 * r
    full, orc = Stress("S", c, r, 8, 30.0, 11).inputs(v), Stress("O", c, r, 8, 30.0, 11).inputs(v)
    n = 4 + r                                  # oracle input = exactly those three slots of the full input
    want = np.concatenate([full[:, k * D:(k + 1) * D] for k in (r + 1, r + 2, n + r + 3)], 1)
    assert np.allclose(orc, want, atol=1e-6)
    near = (orc[:, :D] @ Stress("O", c, r, 8, 30.0, 11).E[s.val.ravel()].T).argmax(1) // c
    assert (near == ep.vals[np.arange(400), ep.ri]).mean() > 0.9    # right read decodes to the right value's bit
sizes = [Stress(seed=1, **cfg).n_params() for c, r in CONDS for cfg in configs(c, r).values()]
assert max(sizes) <= 1e5
print("X3 QA PASS", len(sizes), "configs, max params", max(sizes))
