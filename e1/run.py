"""One E1 run: train a candidate on TRAIN stream, evaluate on DEV (exploration) or DEV+TEST (confirmation)."""
import argparse
import json
import math
import os
import time
from pathlib import Path

import numpy as np
import torch

from . import bench, models

GROUPS_K = {"id": bench.TRAIN_K, "newid": bench.TRAIN_K}


def predict(logits):
    p = np.full(len(logits), -1, dtype=np.int64)  # tie counts as wrong
    p[logits[:, 1] > logits[:, 0]] = 1
    p[logits[:, 1] < logits[:, 0]] = 0
    return p


def run_sets(model, sets, dtype):
    model.eval()
    out = {}
    with torch.no_grad():
        for name, ep in sets.items():
            tok = ep.tokens()
            logits = model(torch.from_numpy(tok)).to(torch.float64).numpy()
            out[name] = (tok, logits, ep.labels())
    model.train()
    return out


def metrics(res):
    m = {}
    ok = {name: predict(lg) == y for name, (tok, lg, y) in res.items()}
    for g in ("id", "newid"):
        cs = [ok[f"{g}/K{K}"] for K in bench.TRAIN_K]
        m[g] = float(np.concatenate(cs).mean())
        for K, c in zip(bench.TRAIN_K, cs):
            m[f"{g}/K{K}"] = float(c.mean())
    for K in bench.LONG_K:
        m[f"longk/K{K}"] = float(ok[f"longk/K{K}"].mean())
    m["longk"] = min(m[f"longk/K{K}"] for K in bench.LONG_K)
    for kind in bench.PAIR_KINDS:
        both = np.concatenate([ok[f"{kind}/K{K}/a"] & ok[f"{kind}/K{K}/b"] for K in bench.TRAIN_K])
        m[f"pair_{kind}"] = float(both.mean())
        if kind in bench.INVARIANT_KINDS:
            same = np.concatenate([predict(res[f"{kind}/K{K}/a"][1]) == predict(res[f"{kind}/K{K}/b"][1])
                                   for K in bench.TRAIN_K])
            m[f"same_{kind}"] = float(same.mean())
    keys = ["id", "newid", "longk/K6", "longk/K8"] + [f"pair_{k}" for k in bench.PAIR_KINDS]
    m["composite"] = min(m[k] for k in keys)
    return m


def rss_mib():
    try:
        import psutil
        return psutil.Process().memory_info().rss / 2**20
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--test-seed-file")
    a = ap.parse_args()
    cfg = json.loads(a.config)
    torch.set_num_threads(1)
    dtype = torch.float64 if cfg.get("dtype") == "float64" else torch.float32
    torch.set_default_dtype(dtype)
    seed = int(cfg["seed"])
    torch.manual_seed(seed)
    model = models.build(cfg).to(dtype)
    opt = torch.optim.Adam(model.parameters(), lr=cfg["lr"], betas=(0.9, 0.999), eps=1e-8)
    sched = None
    if cfg.get("schedule") == "warmup_cosine":  # E2 C0-fair: linear warmup then cosine decay to 0
        wu, tot = int(cfg.get("warmup", 500)), int(cfg["steps"])
        sched = torch.optim.lr_scheduler.LambdaLR(
            opt, lambda s: (s + 1) / wu if s < wu else 0.5 * (1 + math.cos(math.pi * (s - wu) / max(1, tot - wu))))
    rng = bench.rng_for(seed, "train")  # identical TRAIN stream across candidates for a given seed
    steps, batch = int(cfg["steps"]), int(cfg["batch"])
    eval_steps = sorted(set(cfg.get("eval_steps", [0, steps])))

    dev = bench.eval_sets("dev")
    test = None
    if cfg.get("split") == "test":
        test = bench.eval_sets("test", Path(a.test_seed_file).read_text().strip(), cfg.get("round", "E1"))

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    log = {"config": cfg, "params": models.n_params(model), "trainable": models.n_trainable(model), "curve": [], "torch": torch.__version__}
    t0, c0 = time.time(), time.process_time()
    loss_acc, tokens_seen = [], 0
    for step in range(steps + 1):
        if step in eval_steps:
            entry = {"step": step, "dev": metrics(run_sets(model, dev, dtype)),
                     "train_loss": float(np.mean(loss_acc)) if loss_acc else None,
                     "wall": time.time() - t0}
            if test is not None and step in (0, steps):
                res_t = run_sets(model, test, dtype)
                entry["test"] = metrics(res_t)
                if step == steps:
                    np.savez_compressed(out / "test_raw.npz", **{f"{k}|tok": v[0] for k, v in res_t.items()},
                                        **{f"{k}|logits": v[1] for k, v in res_t.items()})
            log["curve"].append(entry)
            loss_acc = []
        if step == steps:
            break
        ep = bench.train_batch(rng, batch)
        tok = torch.from_numpy(ep.tokens())
        y = torch.from_numpy(ep.labels())
        loss = torch.nn.functional.cross_entropy(model(tok), y)
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        if sched is not None:
            sched.step()
        if not torch.isfinite(loss):
            log["terminal"] = "NONFINITE"
            break
        loss_acc.append(loss.item())
        tokens_seen += tok.numel()
    res = run_sets(model, dev, dtype)
    np.savez_compressed(out / "dev_raw.npz", **{f"{k}|tok": v[0] for k, v in res.items()},
                        **{f"{k}|logits": v[1] for k, v in res.items()})
    log.setdefault("terminal", "COMPLETED")
    log.update(wall_s=time.time() - t0, cpu_s=time.process_time() - c0, train_tokens=tokens_seen,
               rss_mib_end=rss_mib(), final_dev=log["curve"][-1]["dev"])
    torch.save(model.state_dict(), out / "final.pt")
    (out / "run.json").write_text(json.dumps(log, indent=1))


if __name__ == "__main__":
    main()
