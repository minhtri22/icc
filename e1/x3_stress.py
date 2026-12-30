"""X3: does the unsupervised Hebbian stage of X2-S survive when relevance no longer means concentrated variance?
(docs/ICC_F5_X3_PREREG_V01_VI.md)

Benchmark variants (same episodes, labels and splits as ICC-Bench L1; only the surface tokens change):
  c  surface codes per logical value: each record shows its bit through one of c interchangeable tokens.
  r  distractors: r extra tokens between the queries and OUT; token k is one of 2 position-specific symbols, a fair
     coin independent of everything else. The supplied window at OUT grows to 4 + r tokens.
Arms:
  S  X2-S unchanged: Sanger directions over all reads and raw tokens of the window. c=1, r=0 is bit-identical to X2.
  O  role oracle: same model but its input is only (read of right query, read of left query, raw operator).
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

from . import bench
from .run import metrics
from .x1_hebb import Hebb

STEPS, BATCH, M, D = 10000, 128, 400, 64
LRS = (10.0, 30.0)
CONDS = [(1, 0), (2, 0), (4, 0), (8, 0), (1, 2), (1, 4), (1, 6), (1, 8)]


class Surface:
    """Maps base token rows (bench.Episodes.tokens) to variant rows and back."""

    def __init__(self, c, r):
        self.c, self.r = c, r
        self.val = np.empty((2, c), dtype=np.int64)
        self.val[:, 0] = bench.V_TOK
        self.val[:, 1:] = bench.VOCAB + np.arange(2 * (c - 1)).reshape(2, c - 1)
        self.dis = bench.VOCAB + 2 * (c - 1) + np.arange(2 * r).reshape(r, 2)
        self.vocab = bench.VOCAB + 2 * (c - 1) + 2 * r

    def render(self, tok, rng):
        if self.c == 1 and self.r == 0:
            return tok
        out, n = tok.copy(), len(tok)
        K = (tok.shape[1] - 6) // 2
        cols = slice(2, 2 * K + 2, 2)
        out[:, cols] = self.val[tok[:, cols] - bench.V_TOK[0], rng.integers(0, self.c, size=(n, K))]
        noise = self.dis[np.arange(self.r)[None], rng.integers(0, 2, size=(n, self.r))]
        return np.concatenate([out[:, :-1], noise.reshape(n, self.r), out[:, -1:]], 1)

    def canonical(self, vtok):
        """Independent inverse used for scoring: drop distractors, map every value code to 0/1 by table lookup."""
        back = {int(t): bench.V_TOK[b] for b in (0, 1) for t in self.val[b]}
        drop = set(self.dis.ravel().tolist())
        return np.array([[back.get(int(t), int(t)) for t in row if int(t) not in drop] for row in vtok])


class Stress:
    def __init__(self, arm, c, r, p, lr, seed, eta=0.05, tau=1000.0):
        self.arm, self.p, self.lr, self.w_len = arm, p, lr, 4 + r
        self.eta, self.tau, self.t = eta, tau, 0
        self.surface = Surface(c, r)
        unit = lambda a: (a / np.linalg.norm(a, axis=1, keepdims=True)).astype(np.float32)
        extra = bench.rng_for(seed, f"x3/codes/{c}/{r}").standard_normal((self.surface.vocab - bench.VOCAB, D))
        self.E = np.concatenate([Hebb("N_on", D, 1, lr, seed).E, unit(extra)]) if len(extra) else \
            Hebb("N_on", D, 1, lr, seed).E
        self.nin = 3 * D if arm == "O" else 2 * self.w_len * D
        rng = bench.rng_for(seed, f"x2/init/{D}/{p}/{M}")
        self.P = unit(rng.standard_normal((p, self.nin)))
        self.R2 = rng.standard_normal((p, M)).astype(np.float32)
        self.b2 = rng.standard_normal(M).astype(np.float32)
        self.mu = np.zeros(self.nin, dtype=np.float32)
        self.w = np.zeros(M + 1, dtype=np.float32)

    def n_params(self):
        return int(sum(a.size for a in (self.E, self.P, self.R2, self.b2, self.mu, self.w)))

    def inputs(self, tok):
        B, L = tok.shape
        r = self.w_len - 4
        slots = np.array([-(r + 2), -(r + 3)]) if self.arm == "O" else -np.arange(1, self.w_len + 1)
        q, key, val = self.E[tok[:, slots]], self.E[tok[:, :-1]], self.E[tok[:, 1:]]
        match = np.einsum("bsd,btd->bst", q, key)
        match = match * (np.arange(L - 1)[None] < (slots % L)[:, None]).astype(np.float32)   # read on arrival
        read = np.einsum("bst,btd->bsd", match, val).reshape(B, -1)
        raw = self.E[tok[:, -(r + 4)]] if self.arm == "O" else q.reshape(B, -1)
        return np.concatenate([read, raw], 1)

    def expand(self, x):
        h = np.maximum(((x - self.mu) @ self.P.T) @ self.R2 + self.b2, 0.0)
        return np.concatenate([h, np.ones((len(x), 1), dtype=np.float32)], 1)

    def logit(self, tok):
        return self.expand(self.inputs(tok)) @ self.w

    def update(self, tok, y):
        x = self.inputs(tok)
        h = self.expand(x)
        z = h @ self.w
        err = y - 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))
        self.w += (self.lr * (err @ h) / np.einsum("bi,bi->", h, h)).astype(np.float32)
        eta = self.eta / (1.0 + self.t / self.tau)
        self.t += 1
        self.mu += eta * (x.mean(0) - self.mu)
        xc = x - self.mu
        a = xc @ self.P.T
        self.P += (eta * (a.T @ xc - np.tril(a.T @ a) @ self.P) / len(x)).astype(np.float32)
        return float(np.mean((z > 0) == (y == 1)))

    def capture(self):
        """Share of each needed direction that lies in span(P): value-bit axis of each read, and the operator codes."""
        Q = np.linalg.qr(self.P.T.astype(np.float64))[0]
        r, n = self.w_len - 4, self.w_len
        pos = {"right": 0, "left": 1, "op": 2} if self.arm == "O" else {"right": r + 1, "left": r + 2, "op": n + r + 3}

        def share(slot, vecs):
            full = np.zeros((len(vecs), self.nin))
            full[:, slot * D:(slot + 1) * D] = vecs
            return float(((full @ Q) ** 2).sum() / (full ** 2).sum())
        v = self.E[self.surface.val].astype(np.float64)
        axis = (v[1].mean(0) - v[0].mean(0))[None]
        ops = self.E[list(bench.Q_TOK)].astype(np.float64)
        return {"right": share(pos["right"], axis), "left": share(pos["left"], axis),
                "op": share(pos["op"], ops - ops.mean(0))}


def configs(c, r):
    """p and arms per condition: the c axis needs up to 2(2c-1)+3 directions, the r axis 5 + r."""
    grid = [("S", p) for p in ((8, 16, 32) if r == 0 else (8, 16))] + \
           [("O", p) for p in ((8, 16, 32) if r == 0 else (8,))]
    return {f"{a}_c{c}_r{r}_p{p}_lr{lr:g}": dict(arm=a, c=c, r=r, p=p, lr=lr) for a, p in grid for lr in LRS}


def train(models, surface, seed, steps, report=None):
    rng, srng = bench.rng_for(seed, "train"), bench.rng_for(seed, f"x3/train/{surface.c}/{surface.r}")
    acc = {n: [] for n in models}
    for step in range(steps):
        ep = bench.train_batch(rng, BATCH)
        tok, y = surface.render(ep.tokens(), srng), ep.labels()
        for n, m in models.items():
            acc[n].append(m.update(tok, y))
        if report and (step + 1) % report == 0:
            print(step + 1, {n: round(float(np.mean(a[-200:])), 3) for n, a in acc.items()}, flush=True)
    return acc


def render_sets(sets, surface):
    return {k: (surface.render(ep.tokens(), bench.rng_for(bench.DEV_SEED, f"x3/{surface.c}/{surface.r}/{k}")),
                ep.labels()) for k, ep in sets.items()}


def evaluate(model, rendered):
    res = {}
    for k, (vtok, y) in rendered.items():
        z = model.logit(vtok).astype(np.float64)
        res[k] = (vtok, np.stack([np.zeros_like(z), z], 1), y)
    return res


def run(root, seed, c, r, steps=STEPS):
    root, seed, c, r, t0 = Path(root), int(seed), int(c), int(r), time.process_time()
    cfgs, surface = configs(c, r), Surface(c, r)
    models = {n: Stress(seed=seed, **cfg) for n, cfg in cfgs.items()}
    acc, rendered = train(models, surface, seed, int(steps)), render_sets(bench.eval_sets("dev"), surface)
    canon = {k: surface.canonical(v[0]) for k, v in rendered.items()}
    for n, m in models.items():
        res, d = evaluate(m, rendered), root / f"{n}_s{seed}"
        d.mkdir(parents=True, exist_ok=False)
        np.savez_compressed(d / "dev_raw.npz", **{f"{k}|tok": canon[k] for k in res},
                            **{f"{k}|logits": v[1] for k, v in res.items()})
        np.savez_compressed(d / "final.npz", w=m.w, P=m.P, mu=m.mu)
        (d / "run.json").write_text(json.dumps({
            "config": {**cfgs[n], "seed": seed, "steps": int(steps), "batch": BATCH, "split": "dev"},
            "params_total": m.n_params(), "train_acc_last200": float(np.mean(acc[n][-200:])),
            "capture": m.capture(), "final_dev": metrics(res)}, indent=1))
    (root / f"ledger_s{seed}_c{c}_r{r}.json").write_text(
        json.dumps({"cpu_s": time.process_time() - t0, "trainings": len(cfgs)}))


if __name__ == "__main__":
    run(*sys.argv[1:5])
