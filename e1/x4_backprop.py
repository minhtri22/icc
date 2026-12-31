"""X4: the X2/X3 architecture S with its hand-chosen learning rules replaced by one general rule, backpropagation
(docs/ICC_F5_X4_PREREG_V01_VI.md). Same store, inputs, sizes, initial values, TRAIN stream and DEV sets as X3.

Forward (identical to x3_stress.Stress, arm S):  z = relu(((x - mu) P^T) R2 + b2) . w + w0 ,  x = reads + raw tokens.
  B_sel  backprop trains P, mu and w; the random expansion R2, b2 stays fixed (only the selection rule changes).
  B_all  backprop also trains R2, b2.
Token embeddings (hence keys, queries and the Hebbian store) stay fixed random in both arms.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

from . import bench
from .run import metrics
from .x3_stress import BATCH, STEPS, Stress, Surface, evaluate, render_sets

LRS = (1e-3, 3e-3, 1e-2)
CONDS = [(1, 0), (4, 0), (8, 0), (1, 4), (1, 6), (1, 8)]
NAMES = ("P", "mu", "R2", "b2", "w")


def configs(c, r):
    return {f"{a}_c{c}_r{r}_p{p}_lr{lr:g}": dict(arm=a, c=c, r=r, p=p, lr=lr)
            for a in ("B_sel", "B_all") for p in ((8, 32) if c > 1 else (8,)) for lr in LRS}


class Net:
    def __init__(self, arm, c, r, p, lr, seed):
        self.base = Stress("S", c, r, p, lr, seed)       # supplies embeddings, inputs() and the initial values
        trained = ("P", "mu", "w") if arm == "B_sel" else NAMES
        self.t = {k: torch.tensor(getattr(self.base, k), requires_grad=k in trained) for k in NAMES}
        self.opt = torch.optim.Adam([self.t[k] for k in trained], lr=lr)

    def forward(self, x):
        t = self.t
        return torch.relu(((x - t["mu"]) @ t["P"].T) @ t["R2"] + t["b2"]) @ t["w"][:-1] + t["w"][-1]

    def update(self, x, y):
        z = self.forward(x)
        loss = torch.nn.functional.binary_cross_entropy_with_logits(z, y)
        self.opt.zero_grad()
        loss.backward()
        self.opt.step()
        return float(((z > 0) == (y > 0.5)).float().mean())

    def export(self):
        """Copy the learned values into the NumPy model so that evaluation and capture reuse the X3 code."""
        for k, v in self.t.items():
            setattr(self.base, k, v.detach().numpy().copy())
        return self.base


def train(nets, surface, seed, steps, report=None):
    rng, srng = bench.rng_for(seed, "train"), bench.rng_for(seed, f"x3/train/{surface.c}/{surface.r}")
    first, acc = next(iter(nets.values())).base, {n: [] for n in nets}
    for step in range(steps):
        ep = bench.train_batch(rng, BATCH)
        x = torch.from_numpy(first.inputs(surface.render(ep.tokens(), srng)))  # same embeddings for every net
        y = torch.from_numpy(ep.labels().astype(np.float32))
        for n, m in nets.items():
            acc[n].append(m.update(x, y))
        if report and (step + 1) % report == 0:
            print(step + 1, {n: round(float(np.mean(a[-200:])), 3) for n, a in acc.items()}, flush=True)
    return acc


def run(root, seed, c, r, steps=STEPS):
    torch.set_num_threads(1)
    root, seed, c, r, t0 = Path(root), int(seed), int(c), int(r), time.process_time()
    cfgs, surface = configs(c, r), Surface(c, r)
    nets = {n: Net(seed=seed, **cfg) for n, cfg in cfgs.items()}
    acc, rendered = train(nets, surface, seed, int(steps)), render_sets(bench.eval_sets("dev"), surface)
    canon = {k: surface.canonical(v[0]) for k, v in rendered.items()}
    for n, net in nets.items():
        m = net.export()
        res, d = evaluate(m, rendered), root / f"{n}_s{seed}"
        d.mkdir(parents=True, exist_ok=False)
        np.savez_compressed(d / "dev_raw.npz", **{f"{k}|tok": canon[k] for k in res},
                            **{f"{k}|logits": v[1] for k, v in res.items()})
        np.savez_compressed(d / "final.npz", **{k: getattr(m, k) for k in NAMES})
        (d / "run.json").write_text(json.dumps({
            "config": {**cfgs[n], "seed": seed, "steps": int(steps), "batch": BATCH, "split": "dev"},
            "params_total": m.n_params(), "train_acc_last200": float(np.mean(acc[n][-200:])),
            "capture": m.capture(), "final_dev": metrics(res)}, indent=1))
    (root / f"ledger_s{seed}_c{c}_r{r}.json").write_text(
        json.dumps({"cpu_s": time.process_time() - t0, "trainings": len(cfgs)}))


if __name__ == "__main__":
    run(*sys.argv[1:5])
