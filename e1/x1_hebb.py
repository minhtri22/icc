"""X1: Hebbian fast-weight store with fixed random tied keys and a delta-rule readout. NumPy only, no autograd.

Per episode a store S (d x d) starts at zero and is written once per pair: S += value key^T. Reading is S q.
The only learned weights are one output layer w, updated by the local delta rule  dw = lr * err * h / |h|^2 ,
where h is a FIXED random expansion of the read-out vectors. No error signal passes through h, S or the embeddings.

Arms (docs/ICC_F5_X1_PREREG_V01_VI.md):
  F        framed: only the K record pairs (identity -> value) are written; query slots given.
  F_untied F, but queries use a second independent random embedding (key(ID) != query(ID)).
  F_linear F without the fixed random expansion (delta rule directly on the read-outs).
  F_nostore F with S = 0 (operator prior).
  W        ungated writes: every adjacent token pair (x_{t-1} -> x_t) of the whole sequence; query slots given.
  N        ungated writes, and query slots NOT given: reads S for all 4 tokens of the causal window at OUT and
           sees the 4 raw tokens (same window prior as E2 C2-N).
  W_on/N_on  same as W/N, but S is read when each window token ARRIVES (online: only pairs seen so far are stored)
           instead of after the whole sequence was written.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

from . import bench
from .run import metrics

ARMS = ("F", "F_untied", "F_linear", "F_nostore", "W", "N", "W_on", "N_on")


class Hebb:
    def __init__(self, arm, d, m, lr, seed):
        self.arm, self.d, self.m, self.lr, self.seed = arm, d, m, lr, seed
        self.ungated, self.online, self.window = arm[0] in "WN", arm.endswith("_on"), arm[0] == "N"
        rng = bench.rng_for(seed, f"x1/init/{d}/{m}")
        unit = lambda a: (a / np.linalg.norm(a, axis=1, keepdims=True)).astype(np.float32)
        self.E = unit(rng.standard_normal((bench.VOCAB, d)))
        self.Eq = unit(rng.standard_normal((bench.VOCAB, d))) if arm == "F_untied" else self.E
        self.nin = 8 * d if self.window else 3 * d
        if arm == "F_linear":
            self.R = self.b = None
            nh = self.nin
        else:
            self.R = rng.standard_normal((self.nin, m)).astype(np.float32)
            self.b = rng.standard_normal(m).astype(np.float32)
            nh = m
        self.w = np.zeros(nh + 1, dtype=np.float32)  # learned: output weights + bias

    def n_fixed(self):
        n = self.E.size + (self.Eq.size if self.Eq is not self.E else 0)
        return int(n + (0 if self.R is None else self.R.size + self.b.size))

    def writes(self, tok):
        """(key tokens, value tokens) written to the store, each (B, writes)."""
        if self.ungated:
            return tok[:, :-1], tok[:, 1:]
        K = (tok.shape[1] - 6) // 2
        return tok[:, 1:2 * K + 1:2], tok[:, 2:2 * K + 2:2]

    def read(self, tok, slots):
        """S q for the tokens at the given slots; S q = sum_t value_t (key_t . q), identical to the explicit store."""
        kt, vt = self.writes(tok)
        q = self.Eq[tok[:, slots]]                                   # B,s,d
        if self.arm == "F_nostore":
            return np.zeros_like(q)
        match = np.einsum("bsd,btd->bst", q, self.E[kt])
        if self.online:  # write t stores (x_t -> x_{t+1}) on arrival of x_{t+1}; token at p sees writes t < p
            p = np.asarray(slots)[:, None] % tok.shape[1]
            match = match * (np.arange(kt.shape[1])[None] < p).astype(np.float32)
        return np.einsum("bst,btd->bsd", match, self.E[vt])

    def features(self, tok):
        B = len(tok)
        if self.window:
            slots = [-1, -2, -3, -4]
            x = np.concatenate([self.read(tok, slots).reshape(B, -1), self.E[tok[:, slots]].reshape(B, -1)], 1)
        else:
            x = np.concatenate([self.read(tok, [-3, -2]).reshape(B, -1), self.E[tok[:, -4]]], 1)
        h = x if self.R is None else np.maximum(x @ self.R + self.b, 0.0)
        return np.concatenate([h, np.ones((B, 1), dtype=np.float32)], 1)

    def logit(self, tok):
        return self.features(tok) @ self.w

    def update(self, tok, y):
        h = self.features(tok)
        z = h @ self.w
        err = y - 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))
        self.w += (self.lr * (err @ h) / np.einsum("bi,bi->", h, h)).astype(np.float32)
        return float(np.mean((z > 0) == (y == 1)))


def configs(lrs=(3.0, 10.0, 30.0)):
    out = []
    for arm, sizes in (("F", ((64, 400), (128, 200))), ("W", ((64, 400), (128, 200))), ("N", ((32, 300), (64, 150))),
                       ("W_on", ((64, 400), (128, 200))), ("N_on", ((32, 300), (64, 150))),
                       ("F_untied", ((64, 400),)), ("F_linear", ((64, 0),)), ("F_nostore", ((64, 400),))):
        for d, m in sizes:
            for lr in lrs:
                out.append((f"{arm}_d{d}_lr{lr:g}", dict(arm=arm, d=d, m=m, lr=lr)))
    return out


def train(models, seed, steps, batch, report=None):
    """All models see the same TRAIN stream for a seed (identical to every E1/E2 candidate at that seed)."""
    rng = bench.rng_for(seed, "train")
    acc = {n: [] for n in models}
    for step in range(steps):
        ep = bench.train_batch(rng, batch)
        tok, y = ep.tokens(), ep.labels()
        for n, m in models.items():
            acc[n].append(m.update(tok, y))
        if report and (step + 1) % report == 0:
            print(step + 1, {n: round(float(np.mean(a[-200:])), 3) for n, a in acc.items()}, flush=True)
    return acc


def evaluate(model, sets):
    res = {}
    for name, ep in sets.items():
        tok = ep.tokens()
        z = model.logit(tok).astype(np.float64)
        res[name] = (tok, np.stack([np.zeros_like(z), z], 1), ep.labels())
    return res


def run(root, seed, arms, steps=10000, batch=128):
    root, seed, steps = Path(root), int(seed), int(steps)
    models = {n: Hebb(seed=seed, **c) for n, c in configs() if c["arm"] in arms.split(",")}
    sets = bench.eval_sets("dev")
    step0 = {n: metrics(evaluate(m, sets)) for n, m in models.items()}
    frozen = {n: [a.copy() for a in (m.E, m.Eq, m.R, m.b) if a is not None] for n, m in models.items()}
    c0, t0 = time.process_time(), time.time()
    acc = train(models, seed, steps, batch)
    for n, m in models.items():
        assert all(np.array_equal(a, b) for a, b in
                   zip(frozen[n], [a for a in (m.E, m.Eq, m.R, m.b) if a is not None])), n
        res = evaluate(m, sets)
        d = root / f"{n}_s{seed}"
        d.mkdir(parents=True, exist_ok=False)
        np.savez_compressed(d / "dev_raw.npz", **{f"{k}|tok": v[0] for k, v in res.items()},
                            **{f"{k}|logits": v[1] for k, v in res.items()})
        np.savez_compressed(d / "final.npz", w=m.w)
        (d / "run.json").write_text(json.dumps({
            "config": {**dict(configs())[n], "seed": seed, "steps": steps, "batch": batch, "split": "dev"},
            "params_total": m.n_fixed() + m.w.size, "learned": int(m.w.size), "step0_dev": step0[n],
            "train_acc_last200": float(np.mean(acc[n][-200:])), "final_dev": metrics(res)}, indent=1))
    (root / f"ledger_s{seed}_{arms.replace(',', '+')}.json").write_text(json.dumps({
        "seed": seed, "cpu_s": time.process_time() - c0, "wall_s": time.time() - t0, "configs": len(models)}))


if __name__ == "__main__":
    run(*sys.argv[1:5])
