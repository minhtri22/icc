"""X4 self-QA before lock: same function and initial state as X3-S, only the intended tensors are trained."""
import numpy as np
import torch

from . import bench
from .x3_stress import Stress, Surface
from .x4_backprop import NAMES, Net

torch.set_num_threads(1)
rng = bench.rng_for(4, "qa-x4")
for c, r, p in ((1, 0, 8), (4, 0, 32), (1, 8, 8)):
    for arm in ("B_sel", "B_all"):
        ref, net, s = Stress("S", c, r, p, 1.0, 21), Net(arm, c, r, p, 1e-2, 21), Surface(c, r)
        ep = bench.train_batch(rng, 64)
        tok = s.render(ep.tokens(), rng)
        x, y = torch.from_numpy(ref.inputs(tok)), torch.from_numpy(ep.labels().astype(np.float32))
        assert all(np.array_equal(getattr(ref, k), net.t[k].detach().numpy()) for k in NAMES)
        for _ in range(5):
            net.update(x, y)
        m = net.export()
        assert np.allclose(m.logit(tok), net.forward(x).detach().numpy(), atol=1e-4)      # NumPy == torch forward
        changed = {k for k in NAMES if not np.array_equal(getattr(ref, k), getattr(m, k))}
        assert changed == ({"P", "mu", "w"} if arm == "B_sel" else set(NAMES)), changed
        assert np.array_equal(m.E, ref.E) and m.n_params() == ref.n_params()
print("X4 QA PASS")
