"""L2 pre-lock QA on TRAIN-distribution data only (depth 1-3, TRAIN identities; no DEV, no depth > 3).
python -B -m e1.qa_l2 <cand> <track> : memorise a fixed set, then a short pilot on the TRAIN stream."""
import sys
import time

import numpy as np
import torch

from . import bench
from . import l2_bench as B
from . import l2_models

PILOT = {"W": dict(p=8, lr=3e-3), "R": dict(h=64, lr=3e-3), "RO": dict(h=64, lr=3e-3), "C1": dict(h=64, lr=3e-3),
         "C0fair": dict(lr=1e-3), "RL": dict(h=32, lr=1e-3), "RG": dict(h=32, lr=1e-3), "RK": dict(h=32, lr=1e-3)}


def fit(model, batches, track, steps, lr, clip):
    params = [p for p in model.parameters() if p.requires_grad]
    opt, acc = torch.optim.Adam(params, lr=lr), []
    for s in range(steps):
        ch = batches(s)
        L, outs = B.layout(ch.K, ch.D, track)
        y = torch.from_numpy((ch.step_labels() if track == "S" else ch.labels()[:, None]).astype(np.float32))
        z = model(torch.from_numpy(B.tokens(ch, track)), outs)
        loss = torch.nn.functional.binary_cross_entropy_with_logits(z, y)
        opt.zero_grad()
        loss.backward()
        if clip:
            torch.nn.utils.clip_grad_norm_(params, clip)
        opt.step()
        acc.append(float(((z[:, -1] > 0) == (y[:, -1] > 0.5)).float().mean()))
    return acc


def main(cand, track):
    torch.set_num_threads(1)
    cfg = dict(cand=cand, seed=9001, **PILOT[cand])
    clip = None if cand == "W" else 1.0
    fixed = [B.sample(bench.rng_for(9001, f"qa/fixed/{D}"), 128, 4, D) for D in (1, 2, 3)]
    acc = fit(l2_models.build(cfg), lambda s: fixed[s % 3], track, 1500, cfg["lr"], clip)
    mem = np.mean(acc[-30:])
    rng, t = bench.rng_for(9001, f"qa/pilot/{track}"), time.process_time()
    model = l2_models.build(cfg)
    acc = fit(model, lambda s: B.train_batch(rng, 128), track, 1500, cfg["lr"], clip)
    per_step = (time.process_time() - t) / 1500
    fresh = {D: B.sample(bench.rng_for(9001, f"qa/fresh/{D}"), 600, 4, D) for D in (1, 2, 3)}
    with torch.no_grad():
        fr = {D: float((((model(torch.from_numpy(B.tokens(ch, track)), B.layout(4, D, track)[1])[:, -1] > 0).numpy())
                        == ch.labels()).mean()) for D, ch in fresh.items()}
    print(f"{cand:6s} {track} memorise {mem:.3f} | pilot 1500 steps: train acc {np.mean(acc[-200:]):.3f} "
          f"fresh TRAIN-dist d1-3 {[round(v, 3) for v in fr.values()]} | {per_step * 1e3:.1f} ms/step", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:3])
