"""X6 pre-lock QA (docs/ICC_F5_X6_PREREG_V01_VI.md). No DEV, no TEST: TRAIN-distribution data and a private QA seed.
python -B -m e1.qa_x6 causal                 causality of T / GLA / RA, both embedding kinds
python -B -m e1.qa_x6 fit <cand> <emb> <lr>  memorise a fixed set, then a 1,500-step pilot on the TRAIN stream
python -B -m e1.qa_x6 smoke <root>           l2_run with an intermediate checkpoint on QA sets; verifier on both"""
import json
import pickle
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import torch

from . import bench
from . import l2_bench as B
from . import l2_models
from .l2_verify import check_run

CANDS = ("T", "GLA", "RA")
QA_SEED = "X6-QA-V01"


def causal():
    torch.set_num_threads(1)
    ch = B.sample(bench.rng_for(QA_SEED, "causal"), 64, 5, 4)
    L, _ = B.layout(5, 4, "H")
    tok = torch.from_numpy(B.tokens(ch, "H"))
    worst = {}
    for cand in CANDS:
        for emb in ("learned", "fixed"):
            m = l2_models.build({"cand": cand, "emb": emb, "seed": 7}).eval()
            d = 0.0
            with torch.no_grad():
                base = m(tok, list(range(L)))
                for o in range(L - 1):
                    t2 = tok.clone()
                    t2[:, o + 1:] = torch.randint(0, bench.VOCAB, t2[:, o + 1:].shape, generator=torch.Generator().manual_seed(o))
                    d = max(d, float((m(t2, list(range(o + 1)))[:, :] - base[:, :o + 1]).abs().max()))
            worst[f"{cand}/{emb}"] = d
    print("max |logit change| at or before the edited position:", worst)
    assert all(v == 0.0 for v in worst.values())


def _fit(model, batches, steps, lr, warmup):
    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=lr, weight_decay=0.01)
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min(1.0, (s + 1) / warmup))
    acc = []
    for s in range(steps):
        ch = batches(s)
        L, outs = B.layout(ch.K, ch.D, "H")
        y = torch.from_numpy(ch.labels()[:, None].astype(np.float32))
        z = model(torch.from_numpy(B.tokens(ch, "H")), outs)
        loss = torch.nn.functional.binary_cross_entropy_with_logits(z, y)
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(params, 1.0)
        opt.step()
        sched.step()
        acc.append(float(((z[:, -1] > 0) == (y[:, -1] > 0.5)).float().mean()))
    return acc


def fit(cand, emb, lr):
    torch.set_num_threads(1)
    cfg, lr = {"cand": cand, "emb": emb, "seed": 9001}, float(lr)
    fixed = [B.sample(bench.rng_for(9001, f"qa/fixed/{D}"), 128, 4, D) for D in (1, 2, 3)]
    mem = np.mean(_fit(l2_models.build(cfg), lambda s: fixed[s % 3], 1500, lr, 200)[-30:])
    rng, t = bench.rng_for(9001, "qa/pilot/H"), time.process_time()
    model = l2_models.build(cfg)
    acc = _fit(model, lambda s: B.train_batch(rng, 128), 1500, lr, 200)
    per_step = (time.process_time() - t) / 1500
    fresh = {D: B.sample(bench.rng_for(9001, f"qa/fresh/{D}"), 600, 4, D) for D in (1, 2, 3)}
    with torch.no_grad():
        fr = [float(((model(torch.from_numpy(B.tokens(ch, "H")), B.layout(4, D, "H")[1])[:, -1] > 0).numpy()
                     == ch.labels()).mean()) for D, ch in fresh.items()]
    print(f"{cand:4s} {emb:7s} lr {lr:g} | memorise {mem:.3f} | pilot 1500: train acc {np.mean(acc[-200:]):.3f} "
          f"fresh TRAIN-dist d1-3 {[round(v, 3) for v in fr]} | {per_step * 1e3:.0f} ms/step", flush=True)


def qa_sets():
    """Same names and structure as the DEV sets, drawn from a private QA seed, small."""
    s, sets = QA_SEED, {}
    for D in B.EVAL_D:
        for K in bench.TRAIN_K:
            sets[f"id/d{D}/K{K}"] = B.sample(bench.rng_for(s, f"id/{D}/{K}"), 40, K, D)
            sets[f"newid/d{D}/K{K}"] = B.sample(bench.rng_for(s, f"newid/{D}/{K}"), 40, K, D, new_pool=bench.DEV_NEW_POOL)
            sets[f"parity/d{D}/K{K}"] = B.sample(bench.rng_for(s, f"parity/{D}/{K}"), 40, K, D, parity=True)
    for K in bench.LONG_K:
        sets[f"longk/d3/K{K}"] = B.sample(bench.rng_for(s, f"longk/{K}"), 40, K, 3)
    for kind in B.PAIR_KINDS:
        for D in B.PAIR_D:
            for K in bench.TRAIN_K:
                a, b = B.make_pairs(bench.rng_for(s, f"{kind}/{D}/{K}"), kind, 20, K, D)
                sets[f"{kind}/d{D}/K{K}/a"], sets[f"{kind}/d{D}/K{K}/b"] = a, b
    l1 = {}
    for K in bench.TRAIN_K:
        l1[f"id/K{K}"] = bench.sample(bench.rng_for(s, f"l1/id/{K}"), 40, K, bench.TRAIN_POOL)
        l1[f"newid/K{K}"] = bench.sample(bench.rng_for(s, f"l1/newid/{K}"), 40, K, bench.TRAIN_POOL, bench.DEV_NEW_POOL)
        for kind in bench.PAIR_KINDS:
            a, b = bench.make_pairs(bench.rng_for(s, f"l1/{kind}/{K}"), kind, 20, K)
            l1[f"{kind}/K{K}/a"], l1[f"{kind}/K{K}/b"] = a, b
    for K in bench.LONG_K:
        l1[f"longk/K{K}"] = bench.sample(bench.rng_for(s, f"l1/longk/{K}"), 40, K, bench.TRAIN_POOL)
    return sets, l1


def smoke(root):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=False)
    with open(root / "qa_sets.pkl", "wb") as f:
        pickle.dump(qa_sets(), f)
    for cand in CANDS:
        cfg = {"track": "H", "steps": 60, "clip": 1.0, "cand": cand, "emb": "learned", "lr": 1e-3, "opt": "adamw",
               "wd": 0.01, "schedule": "warmup_cosine", "warmup": 20, "eval_at": [30], "seed": 9001, "split": "dev"}
        d = root / cand
        subprocess.run([sys.executable, "-B", "-m", "e1.l2_run", str(d), json.dumps(cfg), str(root / "qa_sets.pkl")],
                       check=True)
        for sub in (d / "step30", d):
            v = check_run(sub, "dev")
            print(cand, sub.name, "verifier match", v["match"])
            assert v["match"]
        z = dict(np.load(d / "dev_raw.npz"))
        k = "id/d1/K3|logits"
        z[k] = z[k].copy()
        z[k][0, -1] = -z[k][0, -1]
        np.savez_compressed(d / "dev_raw.npz", **z)
        assert not check_run(d, "dev")["match"], "tampered logit must be detected"
        print(cand, "tampered logit detected")


if __name__ == "__main__":
    {"causal": causal, "fit": fit, "smoke": smoke}[sys.argv[1]](*sys.argv[2:])
