"""X2: why does N_on fail? Readout capacity versus missing query roles (docs/ICC_F5_X2_PREREG_V01_VI.md).

All arms use the X1 N_on inputs: ungated adjacent-pair Hebbian store with fixed random tied keys, on-arrival reads of
the 4 tokens in the causal window at OUT, plus those 4 raw tokens (8d input). No slot is marked as query or operator.
  N        X1 N_on readout (fixed random ReLU expansion of the 8d input + delta rule), larger expansion m.
  N_ridge  same features, output layer solved in closed form (diagnostic upper bound; not a local rule).
  S        unsupervised Hebbian stage first: Sanger's rule learns p directions of the centred 8d input from input
           statistics only (no label, no error), then a fixed random expansion of those p numbers + delta rule.
  R        S with the p directions left at their random initial values (control: is the Hebbian stage needed?).
  S_untied S with an independent query embedding (control: is tying needed?).
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

from . import bench
from .run import metrics
from .x1_hebb import Hebb, evaluate, train

LRS = (3.0, 10.0, 30.0)
RIDGE_BATCHES, RIDGE_LAMBDA = 2000, 1e-4


class Roles(Hebb):
    def __init__(self, arm, d, p, m, lr, seed, eta=0.05, tau=1000.0):
        super().__init__("N_on", d, 1, lr, seed)
        rng = bench.rng_for(seed, f"x2/init/{d}/{p}/{m}")
        self.kind, self.eta, self.tau, self.t = arm, eta, tau, 0
        if arm == "S_untied":
            q = rng.standard_normal((bench.VOCAB, d))
            self.Eq = (q / np.linalg.norm(q, axis=1, keepdims=True)).astype(np.float32)
        P = rng.standard_normal((p, self.nin))
        self.P = (P / np.linalg.norm(P, axis=1, keepdims=True)).astype(np.float32)
        self.mu = np.zeros(self.nin, dtype=np.float32)
        self.R2 = rng.standard_normal((p, m)).astype(np.float32)
        self.b2 = rng.standard_normal(m).astype(np.float32)
        self.R = None                                    # Hebb.features now returns the raw 8d input (+ const)
        self.w = np.zeros(m + 1, dtype=np.float32)

    def n_fixed(self):
        return int(self.E.size + (self.Eq.size if self.Eq is not self.E else 0) + self.R2.size + self.b2.size
                   + self.P.size + self.mu.size)         # P, mu are learned without labels; counted here

    def expand(self, x):
        h = np.maximum(((x - self.mu) @ self.P.T) @ self.R2 + self.b2, 0.0)
        return np.concatenate([h, np.ones((len(x), 1), dtype=np.float32)], 1)

    def features(self, tok):
        return self.expand(super().features(tok)[:, :-1])

    def update(self, tok, y):
        x = super().features(tok)[:, :-1]
        h = self.expand(x)
        z = h @ self.w
        err = y - 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))
        self.w += (self.lr * (err @ h) / np.einsum("bi,bi->", h, h)).astype(np.float32)
        eta = self.eta / (1.0 + self.t / self.tau)       # input statistics only: y, err never enter below
        self.t += 1
        self.mu += eta * (x.mean(0) - self.mu)
        if self.kind != "R":
            xc = x - self.mu
            a = xc @ self.P.T
            self.P += (eta * (a.T @ xc - np.tril(a.T @ a) @ self.P) / len(x)).astype(np.float32)
        return float(np.mean((z > 0) == (y == 1)))


def configs():
    out = [(f"N_m{m}_lr{lr:g}", dict(arm="N", d=32, m=m, lr=lr)) for m in (300, 1200, 4800) for lr in LRS]
    out += [(f"S_d{d}_p{p}_lr{lr:g}", dict(arm="S", d=d, p=p, m=400, lr=lr))
            for d in (32, 64) for p in (8, 16) for lr in LRS]
    out += [(f"{a}_d64_p16_lr{lr:g}", dict(arm=a, d=64, p=16, m=400, lr=lr)) for a in ("R", "S_untied") for lr in LRS]
    return out


def build(cfg, seed):
    if cfg["arm"] in ("N", "N_ridge"):
        return Hebb("N_on", cfg["d"], cfg["m"], cfg.get("lr", 0.0), seed)
    return Roles(seed=seed, **cfg)


def learned_state(m):
    return {k: getattr(m, k) for k in ("w", "P", "mu") if hasattr(m, k)}


def save(root, name, cfg, model, seed, steps, step0, res, extra):
    d = Path(root) / f"{name}_s{seed}"
    d.mkdir(parents=True, exist_ok=False)
    np.savez_compressed(d / "dev_raw.npz", **{f"{k}|tok": v[0] for k, v in res.items()},
                        **{f"{k}|logits": v[1] for k, v in res.items()})
    np.savez_compressed(d / "final.npz", **learned_state(model))
    (d / "run.json").write_text(json.dumps({
        "config": {**cfg, "seed": seed, "steps": steps, "batch": 128, "split": "dev"},
        "params_total": model.n_fixed() + model.w.size, "step0_dev": step0, "final_dev": metrics(res), **extra},
        indent=1))


def run(root, seed, prefix, steps=10000):
    """Train every config whose name starts with one of the comma-separated prefixes."""
    seed, c0 = int(seed), time.process_time()
    cfgs = {n: c for n, c in configs() if n.startswith(tuple(prefix.split(",")))}
    models, sets = {n: build(c, seed) for n, c in cfgs.items()}, bench.eval_sets("dev")
    step0 = {n: metrics(evaluate(m, sets)) for n, m in models.items()}
    acc = train(models, seed, int(steps), 128)
    for n, m in models.items():
        save(root, n, cfgs[n], m, seed, int(steps), step0[n], evaluate(m, sets),
             {"train_acc_last200": float(np.mean(acc[n][-200:]))})
    (Path(root) / f"ledger_s{seed}_{prefix.replace(',', '+')}.json").write_text(
        json.dumps({"cpu_s": time.process_time() - c0, "trainings": len(cfgs)}))


def ridge(root, seed, m):
    seed, m, c0 = int(seed), int(m), time.process_time()
    model, rng = Hebb("N_on", 32, m, 0.0, seed), bench.rng_for(seed, "train")
    G, c = np.zeros((m + 1, m + 1), dtype=np.float32), np.zeros(m + 1, dtype=np.float32)
    for _ in range(RIDGE_BATCHES // 8):
        eps = [bench.train_batch(rng, 128) for _ in range(8)]
        h = np.concatenate([model.features(e.tokens()) for e in eps])
        G += h.T @ h
        c += h.T @ (2.0 * np.concatenate([e.labels() for e in eps]) - 1.0).astype(np.float32)
    sets = bench.eval_sets("dev")
    step0 = metrics(evaluate(model, sets))
    A = G.astype(np.float64)
    A[np.diag_indices(m + 1)] += RIDGE_LAMBDA * np.trace(A) / (m + 1)
    model.w = np.linalg.solve(A, c.astype(np.float64)).astype(np.float32)
    save(root, f"N_ridge_m{m}", dict(arm="N_ridge", d=32, m=m), model, seed, RIDGE_BATCHES, step0,
         evaluate(model, sets), {})
    (Path(root) / f"ledger_s{seed}_ridge{m}.json").write_text(
        json.dumps({"cpu_s": time.process_time() - c0, "trainings": 1}))


if __name__ == "__main__":
    {"run": run, "ridge": ridge}[sys.argv[1]](*sys.argv[2:])
