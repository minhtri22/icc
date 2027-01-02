"""L3 training and evaluation of one configuration (docs/ICC_F5_L3_PREREG_V01_VI.md). Track H only.
python -B -m e1.l3_run <out_dir> <config_json> <sets_pickle> [<test_seed_file>]
Same training loop as l2_run (Adam or AdamW, optional warmup-cosine, clip, BCE at the final OUT), L3 TRAIN stream."""
import json
import math
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import torch

from . import l3_bench as B3
from . import l2_models
from .l2_run import evaluate

BATCH = 128


def score(res, sets):
    ok = {n: np.where(z[:, -1] > 0, 1, np.where(z[:, -1] < 0, 0, -1)) == sets[n].labels() for n, (_, z) in res.items()}
    return B3.metrics_from_correct(ok)


def save(out, model, sets, split, info):
    res = evaluate(model, sets, "H")
    out.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out / f"{split}_raw.npz", **{f"{k}|tok": v[0] for k, v in res.items()},
                        **{f"{k}|logits": v[1] for k, v in res.items()})
    torch.save(model.state_dict(), out / "final.pt")
    (out / "run.json").write_text(json.dumps({**info, f"final_{split}": score(res, sets)}, indent=1))


def main(out, cfg, sets_file, test_seed_file=None):
    torch.set_num_threads(1)
    out, cfg, t0, c0 = Path(out), json.loads(cfg), time.time(), time.process_time()
    assert cfg["track"] == "H" and cfg["vocab"] == B3.VOCAB
    split = "test" if test_seed_file else "dev"
    if split == "test":                                   # the pickle must be the sealed TEST sets
        B3.check_test_seed(Path(test_seed_file).read_text().strip(), cfg["round"])
    with open(sets_file, "rb") as f:
        sets = pickle.load(f)
    out.mkdir(parents=True, exist_ok=False)
    model = l2_models.build(cfg)
    params = [p for p in model.parameters() if p.requires_grad]
    if cfg.get("opt") == "adamw":
        opt = torch.optim.AdamW(params, lr=cfg["lr"], weight_decay=cfg["wd"])
    else:
        opt = torch.optim.Adam(params, lr=cfg["lr"])
    eval_at = set(int(x) for x in cfg.get("eval_at", ()))
    steps = int(cfg["steps"])
    sched = None
    if cfg.get("schedule") == "warmup_cosine":
        wu = int(cfg["warmup"])
        sched = torch.optim.lr_scheduler.LambdaLR(
            opt, lambda s: (s + 1) / wu if s < wu else 0.5 * (1 + math.cos(math.pi * (s - wu) / max(1, steps - wu))))
    rng, acc = B3.rng_for(int(cfg["seed"]), "l3/train/H"), []
    for step in range(steps):
        ch = B3.train_batch(rng, BATCH)
        L, outs = B3.B.layout(ch.K, ch.D, "H")
        z = model(torch.from_numpy(B3.B.tokens(ch, "H")), outs)
        yt = torch.from_numpy(ch.labels()[:, None].astype(np.float32))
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
        if step + 1 in eval_at and step + 1 < steps:
            save(out / f"step{step + 1}", model, sets, split,
                 {"config": cfg, "step": step + 1, "train_acc_last200": float(np.mean(acc[-200:]))})
    save(out, model, sets, split, {
        "config": cfg, "params_total": l2_models.n_params(model), "trainable": l2_models.n_trainable(model),
        "terminal": "COMPLETED" if len(acc) == steps else "NONFINITE", "train_acc_last200": float(np.mean(acc[-200:])),
        "cpu_s": time.process_time() - c0, "wall_s": time.time() - t0})


if __name__ == "__main__":
    main(*sys.argv[1:])
