"""X2 confirmation driver and adjudicator (contract docs/ICC_F5_X2_CONFIRMATION_CONTRACT_V01_VI.md).

One TEST release, 0 retry:
  python -B -m e1.confirm_x2 run <out_root> <test_seed_file>
  python -B -m e1.confirm_x2 adjudicate <out_root> <test_seed_file>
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
from .summarize_x2 import SLOTS
from .verify import THRESH, check_run
from .x1_hebb import evaluate, train
from .x2_roles import build, learned_state

SEEDS = (113, 227, 349)
STEPS, BATCH = 10000, 128
CFG = dict(arm="S", d=64, p=8, m=400, lr=30.0)  # highest DEV composite, e1/results/x2_exploration_summary.json
SEED_CAP_S = 600


def one_seed(root, seed_file, seed, steps=STEPS):
    seed, d = int(seed), Path(root) / f"S_s{seed}"
    test = bench.eval_sets("test", Path(seed_file).read_text().strip(), "X2")
    model = build(CFG, seed)
    step0 = metrics(evaluate(model, test))
    acc = train({"S": model}, seed, steps, BATCH)["S"]
    res = evaluate(model, test)
    d.mkdir(parents=True, exist_ok=False)
    np.savez_compressed(d / "test_raw.npz", **{f"{k}|tok": v[0] for k, v in res.items()},
                        **{f"{k}|logits": v[1] for k, v in res.items()})
    np.savez_compressed(d / "final.npz", **learned_state(model))
    (d / "run.json").write_text(json.dumps({
        "config": {**CFG, "seed": seed, "steps": steps, "batch": BATCH, "split": "test", "round": "X2"},
        "params_total": model.n_fixed() + model.w.size, "train_acc_last200": float(np.mean(acc[-200:])),
        "curve": [{"step": 0, "test": step0}, {"step": steps, "test": metrics(res)}]}, indent=1))


def run(root, seed_file):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=False)  # one release, no reuse of an existing root
    env = {**os.environ, "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}

    def go(s):
        t = time.time()
        try:
            p = subprocess.run([sys.executable, "-B", "-m", "e1.confirm_x2", "seed", str(root), seed_file, str(s)],
                               env=env, capture_output=True, text=True, timeout=SEED_CAP_S)
            st, err = ("COMPLETED" if p.returncode == 0 else f"EXIT_{p.returncode}"), p.stderr[-1500:]
        except subprocess.TimeoutExpired:
            st, err = "TIMEOUT", ""
        return {"seed": s, "status": st, "wall_s": time.time() - t, "stderr_tail": err}

    with ThreadPoolExecutor(3) as ex:
        recs = list(ex.map(go, SEEDS))
    (root / "ledger.json").write_text(json.dumps({"cap_s": SEED_CAP_S * len(SEEDS),
                                                  "spent_s": sum(r["wall_s"] for r in recs), "seeds": recs}, indent=1))
    print([(r["seed"], r["status"], round(r["wall_s"], 1), r["stderr_tail"][-60:]) for r in recs])


def adjudicate(root, seed_file, steps=STEPS):
    root = Path(root)
    status = {r["seed"]: r["status"] for r in json.loads((root / "ledger.json").read_text())["seeds"]}
    test = bench.eval_sets("test", Path(seed_file).read_text().strip(), "X2")
    pool_ok = True
    for name, ep in test.items():
        r, q = np.arange(ep.n), np.zeros_like(ep.ids, dtype=bool)
        q[r, ep.li] = q[r, ep.ri] = True
        want = bench.TEST_NEW_POOL if name.startswith("newid") else bench.TRAIN_POOL
        pool_ok &= bool(np.isin(ep.ids[q], want).all() and np.isin(ep.ids[~q], bench.TRAIN_POOL).all())
    seeds = {}
    for s in SEEDS:
        if status.get(s) != "COMPLETED":
            seeds[s] = {"verdict": "UNRESOLVED", "reason": status.get(s, "MISSING")}
            continue
        d = root / f"S_s{s}"
        log, v = json.loads((d / "run.json").read_text()), check_run(d, "test")
        raw, st, m = np.load(d / "test_raw.npz"), np.load(d / "final.npz"), build(CFG, s)
        for k in st.files:
            setattr(m, k, st[k])
        reload_ok = all(np.array_equal(raw[f"{k}|tok"], t) and np.array_equal(raw[f"{k}|logits"], lg)
                        for k, (t, lg, _) in evaluate(m, test).items())
        locked = log["config"] == {**CFG, "seed": s, "steps": steps, "batch": BATCH, "split": "test", "round": "X2"}
        fails = [k for k, t in THRESH.items() if v["metrics"][k] < t]
        fails += ["step0_id"] if log["curve"][0]["test"]["id"] >= 0.90 else []
        ks = [f"id/K{K}" for K in bench.TRAIN_K]
        e = (st["P"].reshape(CFG["p"], 8, CFG["d"]) ** 2).sum(2)[:5].sum(0)
        seeds[s] = {"verdict": "INVALID" if not (v["match"] and reload_ok and locked and pool_ok)
                    else "FAIL" if fails else "PASS", "failed": fails, "verifier_match": v["match"],
                    "reload_bitwise": reload_ok, "config_locked": locked, "metrics": v["metrics"],
                    "per_op": per_op([raw[f"{k}|tok"] for k in ks], [raw[f"{k}|logits"].argmax(1) for k in ks]),
                    "slot_energy_top5": {k: float(x) for k, x in zip(SLOTS, e / e.sum())}}
    vs = [x["verdict"] for x in seeds.values()]
    out = {"L1": "INVALID" if "INVALID" in vs else "UNRESOLVED" if "UNRESOLVED" in vs
           else "FAIL_SCOPED" if "FAIL" in vs else "PASS_SCOPED",
           "pool_contract_ok": pool_ok, "test_rows": sum(ep.n for ep in test.values()), "seeds": seeds}
    (root / "adjudication.json").write_text(json.dumps(out, indent=1))
    print(out["L1"], "pool", pool_ok, "rows", out["test_rows"])
    for s, x in seeds.items():
        print(s, x["verdict"], x.get("reason", ""), {k: round(z, 4) for k, z in x.get("metrics", {}).items()},
              x.get("verifier_match"), x.get("reload_bitwise"), x.get("config_locked"),
              {k: round(z, 3) for k, z in x.get("slot_energy_top5", {}).items()}, x.get("per_op"))


if __name__ == "__main__":
    {"run": run, "seed": one_seed, "adjudicate": adjudicate}[sys.argv[1]](*sys.argv[2:])
