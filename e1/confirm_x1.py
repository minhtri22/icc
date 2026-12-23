"""X1 confirmation driver and adjudicator (contract docs/ICC_F5_X1_CONFIRMATION_CONTRACT_V01_VI.md).

One TEST release, 0 retry:
  python -B -m e1.confirm_x1 run <out_root> <test_seed_file>
  python -B -m e1.confirm_x1 adjudicate <out_root> <test_seed_file>
"""
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from . import bench
from .qa_e2_confirm import per_op
from .run import metrics
from .verify import THRESH, check_run
from .x1_hebb import Hebb, evaluate, train

SEEDS = (113, 227, 349)
STEPS, BATCH = 10000, 128
SELECTED = {"F": dict(arm="F", d=128, m=200, lr=10.0),          # highest DEV composite per arm,
            "W_on": dict(arm="W_on", d=128, m=200, lr=30.0)}    # e1/results/x1_exploration_summary.json
SEED_CAP_S = 600  # wall per seed process (both arms); 3 processes -> 1800 s = 0.5 CPU-h total cap


def one_seed(root, seed_file, seed, steps=STEPS):
    root, seed = Path(root), int(seed)
    test = bench.eval_sets("test", Path(seed_file).read_text().strip(), "X1")
    models = {a: Hebb(seed=seed, **c) for a, c in SELECTED.items()}
    step0 = {a: metrics(evaluate(m, test)) for a, m in models.items()}
    acc = train(models, seed, steps, BATCH)
    for a, m in models.items():
        res, d = evaluate(m, test), root / f"{a}_s{seed}"
        d.mkdir(parents=True, exist_ok=False)
        np.savez_compressed(d / "test_raw.npz", **{f"{k}|tok": v[0] for k, v in res.items()},
                            **{f"{k}|logits": v[1] for k, v in res.items()})
        np.savez_compressed(d / "final.npz", w=m.w)
        (d / "run.json").write_text(json.dumps({
            "config": {**SELECTED[a], "seed": seed, "steps": steps, "batch": BATCH, "split": "test", "round": "X1"},
            "params_total": m.n_fixed() + m.w.size, "learned": int(m.w.size),
            "train_acc_last200": float(np.mean(acc[a][-200:])),
            "curve": [{"step": 0, "test": step0[a]}, {"step": steps, "test": metrics(res)}]}, indent=1))


def run(root, seed_file):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=False)  # one release, no reuse of an existing root
    env = {**os.environ, "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}

    def go(s):
        t = time.time()
        try:
            p = subprocess.run([sys.executable, "-B", "-m", "e1.confirm_x1", "seed", str(root), seed_file, str(s)],
                               env=env, capture_output=True, text=True, timeout=SEED_CAP_S)
            st, err = ("COMPLETED" if p.returncode == 0 else f"EXIT_{p.returncode}"), p.stderr[-1500:]
        except subprocess.TimeoutExpired:
            st, err = "TIMEOUT", ""
        return {"seed": s, "status": st, "wall_s": time.time() - t, "stderr_tail": err}

    with ThreadPoolExecutor(3) as ex:
        recs = list(ex.map(go, SEEDS))
    (root / "ledger.json").write_text(json.dumps({"cap_s": SEED_CAP_S * len(SEEDS),
                                                  "spent_s": sum(r["wall_s"] for r in recs), "seeds": recs}, indent=1))
    print([(r["seed"], r["status"], round(r["wall_s"], 1), r["stderr_tail"][-90:]) for r in recs])


def adjudicate(root, seed_file):
    root = Path(root)
    status = {r["seed"]: r["status"] for r in json.loads((root / "ledger.json").read_text())["seeds"]}
    test = bench.eval_sets("test", Path(seed_file).read_text().strip(), "X1")
    pool_ok = True
    for name, ep in test.items():
        r = np.arange(ep.n)
        q = np.zeros_like(ep.ids, dtype=bool)
        q[r, ep.li] = q[r, ep.ri] = True
        want = bench.TEST_NEW_POOL if name.startswith("newid") else bench.TRAIN_POOL
        pool_ok &= bool(np.isin(ep.ids[q], want).all() and np.isin(ep.ids[~q], bench.TRAIN_POOL).all())
    out = {"pool_contract_ok": pool_ok, "test_rows": sum(ep.n for ep in test.values()), "candidates": {}}
    for a, cfg in SELECTED.items():
        seeds = {}
        for s in SEEDS:
            if status.get(s) != "COMPLETED":
                seeds[s] = {"verdict": "UNRESOLVED", "reason": status.get(s, "MISSING")}
                continue
            d = root / f"{a}_s{s}"
            log, v = json.loads((d / "run.json").read_text()), check_run(d, "test")
            raw, m = np.load(d / "test_raw.npz"), Hebb(seed=s, **cfg)
            m.w = np.load(d / "final.npz")["w"]
            reload_ok = all(np.array_equal(raw[f"{k}|tok"], t) and np.array_equal(raw[f"{k}|logits"], lg)
                            for k, (t, lg, _) in evaluate(m, test).items())
            locked = all(log["config"][k] == x for k, x in {**cfg, "seed": s, "batch": BATCH, "round": "X1"}.items())
            step0 = log["curve"][0]["test"]["id"]
            fails = [k for k, t in THRESH.items() if v["metrics"][k] < t] + (["step0_id"] if step0 >= 0.90 else [])
            valid = v["match"] and reload_ok and locked and pool_ok
            ks = [f"id/K{K}" for K in bench.TRAIN_K]
            seeds[s] = {"verdict": "INVALID" if not valid else "FAIL" if fails else "PASS", "failed": fails,
                        "verifier_match": v["match"], "reload_bitwise": reload_ok, "config_locked": locked,
                        "steps": log["config"]["steps"], "step0_test_id": step0, "metrics": v["metrics"],
                        "per_op": per_op([raw[f"{k}|tok"] for k in ks], [raw[f"{k}|logits"].argmax(1) for k in ks])}
        vs = [x["verdict"] for x in seeds.values()]
        out["candidates"][a] = {"seeds": seeds, "L1": "INVALID" if "INVALID" in vs else "UNRESOLVED"
                                if "UNRESOLVED" in vs else "FAIL_SCOPED" if "FAIL" in vs else "PASS_SCOPED"}
    (root / "adjudication.json").write_text(json.dumps(out, indent=1))
    print("pool", pool_ok, "rows", out["test_rows"])
    for a, c in out["candidates"].items():
        print(a, c["L1"])
        for s, x in c["seeds"].items():
            print(" ", s, x["verdict"], x.get("reason", ""), {k: round(z, 4) for k, z in x.get("metrics", {}).items()},
                  "step0", round(x.get("step0_test_id", -1), 3), x.get("verifier_match"), x.get("reload_bitwise"),
                  x.get("config_locked"), x.get("steps"))


if __name__ == "__main__":
    {"run": run, "seed": one_seed, "adjudicate": adjudicate}[sys.argv[1]](*sys.argv[2:])
