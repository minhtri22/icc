"""L2 training and evaluation of one configuration (prereg §5).
python -B -m e1.l2_run <out_dir> <config_json> <sets_pickle> [<test_seed_file>]"""
import json
import math
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import torch

from . import bench
from . import l2_bench as B
from . import l2_models
from .run import metrics as l1_metrics

BATCH = 128


@torch.no_grad()
def evaluate(model, sets, track):
    """Track S runs free: the result token after OUT_t is the model's own output. Returns name -> (tok, logits)."""
    model.eval()
    res = {}
    for name, ch in sets.items():
        L, outs = B.layout(ch.K, ch.D, track)
        tok = B.tokens(ch, track, results=np.zeros((ch.n, ch.D), dtype=np.int64))
        if track == "S":
            tok[:, outs[:-1] + 1] = bench.PAD                               # nothing true is ever placed there
            z = np.zeros((ch.n, len(outs)), dtype=np.float32)
            for t in range(len(outs)):
                zt = model(torch.from_numpy(tok[:, :outs[t] + 1]), outs[t:t + 1]).numpy()[:, 0]
                z[:, t] = zt
                if t < len(outs) - 1:
                    tok[:, outs[t] + 1] = bench.V_TOK[0] + (zt > 0)
        else:
            z = model(torch.from_numpy(tok), outs).numpy()
        res[name] = (tok, z)
    model.train()
    return res


@torch.no_grad()
def evaluate_l1(model, sets):
    model.eval()
    res = {}
    for name, ep in sets.items():
        tok = ep.tokens()
        z = model(torch.from_numpy(tok), [tok.shape[1] - 1]).numpy()[:, 0]
        res[name] = (tok, np.stack([np.zeros_like(z), z], 1), ep.labels())
    model.train()
    return res


def score(res, sets):
    ok = {n: np.where(z[:, -1] > 0, 1, np.where(z[:, -1] < 0, 0, -1)) == sets[n].labels() for n, (_, z) in res.items()}
    return B.metrics_from_correct(ok)


def main(out, cfg, sets_file, test_seed_file=None):
    torch.set_num_threads(1)
    out, cfg, t0, c0 = Path(out), json.loads(cfg), time.time(), time.process_time()
    split = "test" if test_seed_file else "dev"
    with open(sets_file, "rb") as f:
        sets, l1_sets = pickle.load(f)
    if split == "test":                                   # the pickle must be the sealed TEST sets
        seed_text = Path(test_seed_file).read_text().strip()
        bench.eval_sets("test", seed_text, cfg["round"])
    out.mkdir(parents=True, exist_ok=False)
    model = l2_models.build(cfg)
    params = [p for p in model.parameters() if p.requires_grad]
    if cfg.get("opt") == "adamw":
        opt = torch.optim.AdamW(params, lr=cfg["lr"], weight_decay=cfg["wd"])
    else:
        opt = torch.optim.Adam(params, lr=cfg["lr"])
    eval_at = set(int(x) for x in cfg.get("eval_at", ()))
    steps, track = int(cfg["steps"]), cfg["track"]
    sched = None
    if cfg.get("schedule") == "warmup_cosine":
        wu = int(cfg["warmup"])
        sched = torch.optim.lr_scheduler.LambdaLR(
            opt, lambda s: (s + 1) / wu if s < wu else 0.5 * (1 + math.cos(math.pi * (s - wu) / max(1, steps - wu))))
    rng, acc = bench.rng_for(int(cfg["seed"]), f"l2/train/{track}"), []
    for step in range(steps):
        ch = B.train_batch(rng, BATCH)
        L, outs = B.layout(ch.K, ch.D, track)
        y = ch.step_labels() if track == "S" else ch.labels()[:, None]
        z = model(torch.from_numpy(B.tokens(ch, track)), outs)
        yt = torch.from_numpy(y.astype(np.float32))
        loss = torch.nn.functional.binary_cross_entropy_with_logits(z, yt)
        opt.zero_grad()
        loss.backward()
        if cfg.get("clip"):
            torch.nn.utils.clip_grad_norm_(params, cfg["clip"])
        opt.step()
        if sched is not None:
            sched.step()
        if not torch.isfinite(loss):
            break
        acc.append(float(((z[:, -1] > 0) == (yt[:, -1] > 0.5)).float().mean()))
        if step + 1 in eval_at and step + 1 < steps:        # intermediate checkpoint, same evidence layout
            save(out / f"step{step + 1}", model, sets, l1_sets, track, split,
                 {"config": cfg, "step": step + 1, "train_acc_last200": float(np.mean(acc[-200:]))})
    save(out, model, sets, l1_sets, track, split, {
        "config": cfg, "params_total": l2_models.n_params(model), "trainable": l2_models.n_trainable(model),
        "terminal": "COMPLETED" if len(acc) == steps else "NONFINITE", "train_acc_last200": float(np.mean(acc[-200:])),
        "cpu_s": time.process_time() - c0, "wall_s": time.time() - t0})


def save(out, model, sets, l1_sets, track, split, info):
    res, res1 = evaluate(model, sets, track), evaluate_l1(model, l1_sets)
    m = score(res, sets)
    m.update({f"L1/{k}": v for k, v in l1_metrics(res1).items()})
    out.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out / f"{split}_raw.npz", **{f"{k}|tok": v[0] for k, v in res.items()},
                        **{f"{k}|logits": v[1] for k, v in res.items()})
    np.savez_compressed(out / f"{split}_l1_raw.npz", **{f"{k}|tok": v[0] for k, v in res1.items()},
                        **{f"{k}|logits": v[1] for k, v in res1.items()})
    torch.save(model.state_dict(), out / "final.pt")
    (out / "run.json").write_text(json.dumps({**info, f"final_{split}": m}, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
