"""X4 confirmation driver and adjudicator (contract docs/ICC_F5_X4_CONFIRMATION_CONTRACT_V01_VI.md).

One TEST release, 0 retry:
  python -B -m e1.confirm_x4 run <out_root> <test_seed_file>
  python -B -m e1.confirm_x4 adjudicate <out_root> <test_seed_file>
"""
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import torch

from . import bench
from .run import metrics
from .verify import THRESH, check_run
from .x3_stress import BATCH, STEPS, Stress, Surface, evaluate
from .x4_backprop import CONDS, NAMES, Net, train

SEEDS = (113, 227, 349)
# highest DEV composite per arm and condition, e1/results/x4_exploration_summary.json: (c, r) -> (p, lr)
SELECTED = {"B_sel": {(1, 0): (8, 3e-3), (4, 0): (32, 1e-3), (8, 0): (8, 1e-3),
                      (1, 4): (8, 3e-3), (1, 6): (8, 1e-2), (1, 8): (8, 1e-3)},
            "B_all": {(1, 0): (8, 1e-3), (4, 0): (32, 3e-3), (8, 0): (32, 1e-3),
                      (1, 4): (8, 1e-3), (1, 6): (8, 1e-2), (1, 8): (8, 1e-2)}}
JOB_CAP_S = 600  # wall per (seed, condition) process, both arms


def cfg(arm, c, r):
    p, lr = SELECTED[arm][(c, r)]
    return dict(arm=arm, c=c, r=r, p=p, lr=lr)


def test_sets(seed_text, surface):
    """TEST episodes from the sealed X4 seed; surface tokens drawn from the same sealed seed."""
    sets = bench.eval_sets("test", seed_text, "X4")
    return sets, {k: (surface.render(ep.tokens(), bench.rng_for(seed_text, f"x4/{surface.c}/{surface.r}/{k}")),
                      ep.labels()) for k, ep in sets.items()}


def one_job(root, seed_file, seed, c, r, steps=STEPS):
    torch.set_num_threads(1)
    seed, c, r = int(seed), int(c), int(r)
    surface = Surface(c, r)
    _, rendered = test_sets(Path(seed_file).read_text().strip(), surface)
    nets = {a: Net(seed=seed, **cfg(a, c, r)) for a in SELECTED}
    step0 = {a: metrics(evaluate(n.export(), rendered)) for a, n in nets.items()}
    for a, n in nets.items():                      # export() copied tensors into NumPy; keep them in sync
        n.t = {k: torch.tensor(getattr(n.base, k), requires_grad=n.t[k].requires_grad) for k in NAMES}
        n.opt = torch.optim.Adam([n.t[k] for k in NAMES if n.t[k].requires_grad], lr=n.opt.defaults["lr"])
    acc = train(nets, surface, seed, int(steps))
    canon = {k: surface.canonical(v[0]) for k, v in rendered.items()}
    for a, n in nets.items():
        m = n.export()
        res, d = evaluate(m, rendered), Path(root) / f"{a}_c{c}_r{r}_s{seed}"
        d.mkdir(parents=True, exist_ok=False)
        np.savez_compressed(d / "test_raw.npz", **{f"{k}|tok": canon[k] for k in res},
                            **{f"{k}|logits": v[1] for k, v in res.items()})
        np.savez_compressed(d / "final.npz", **{k: getattr(m, k) for k in NAMES})
        (d / "run.json").write_text(json.dumps({
            "config": {**cfg(a, c, r), "seed": seed, "steps": int(steps), "batch": BATCH, "split": "test",
                       "round": "X4"},
            "params_total": m.n_params(), "train_acc_last200": float(np.mean(acc[a][-200:])),
            "capture": m.capture(), "curve": [{"step": 0, "test": step0[a]}, {"step": int(steps), "test": metrics(res)}]},
            indent=1))


def run(root, seed_file):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=False)  # one release, no reuse of an existing root
    env = {**os.environ, "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}

    def go(job):
        s, c, r = job
        t = time.time()
        try:
            p = subprocess.run([sys.executable, "-B", "-m", "e1.confirm_x4", "job", str(root), seed_file, str(s),
                                str(c), str(r)], env=env, capture_output=True, text=True, timeout=JOB_CAP_S)
            st, err = ("COMPLETED" if p.returncode == 0 else f"EXIT_{p.returncode}"), p.stderr[-1500:]
        except subprocess.TimeoutExpired:
            st, err = "TIMEOUT", ""
        return {"seed": s, "c": c, "r": r, "status": st, "wall_s": time.time() - t, "stderr_tail": err}

    jobs = [(s, c, r) for c, r in CONDS for s in SEEDS]
    with ThreadPoolExecutor(6) as ex:
        recs = list(ex.map(go, jobs))
    (root / "ledger.json").write_text(json.dumps({"job_cap_s": JOB_CAP_S, "spent_s": sum(x["wall_s"] for x in recs),
                                                  "jobs": recs}, indent=1))
    print([(x["seed"], x["c"], x["r"], x["status"], round(x["wall_s"]), x["stderr_tail"][-60:]) for x in recs])


def adjudicate(root, seed_file, steps=STEPS):
    root, seed_text = Path(root), Path(seed_file).read_text().strip()
    status = {(x["seed"], x["c"], x["r"]): x["status"] for x in json.loads((root / "ledger.json").read_text())["jobs"]}
    out, pool_ok = {"conditions": {}}, True
    for c, r in CONDS:
        sets, rendered = test_sets(seed_text, Surface(c, r))
        for name, ep in sets.items():
            idx, q = np.arange(ep.n), np.zeros_like(ep.ids, dtype=bool)
            q[idx, ep.li] = q[idx, ep.ri] = True
            want = bench.TEST_NEW_POOL if name.startswith("newid") else bench.TRAIN_POOL
            pool_ok &= bool(np.isin(ep.ids[q], want).all() and np.isin(ep.ids[~q], bench.TRAIN_POOL).all())
        for arm in SELECTED:
            k, seeds = cfg(arm, c, r), {}
            for s in SEEDS:
                if status.get((s, c, r)) != "COMPLETED":
                    seeds[s] = {"verdict": "UNRESOLVED", "reason": status.get((s, c, r), "MISSING")}
                    continue
                d = root / f"{arm}_c{c}_r{r}_s{s}"
                log, v = json.loads((d / "run.json").read_text()), check_run(d, "test")
                raw, st, m = np.load(d / "test_raw.npz"), np.load(d / "final.npz"), Stress("S", c, r, k["p"], 1.0, s)
                fixed_ok = arm == "B_all" or all(np.array_equal(getattr(m, x), st[x]) for x in ("R2", "b2"))
                for x in st.files:
                    setattr(m, x, st[x])
                canon = {kk: Surface(c, r).canonical(vv[0]) for kk, vv in rendered.items()}
                reload_ok = all(np.array_equal(raw[f"{kk}|tok"], canon[kk]) and np.array_equal(raw[f"{kk}|logits"], lg)
                                for kk, (_, lg, _) in evaluate(m, rendered).items())
                locked = log["config"] == {**k, "seed": s, "steps": steps, "batch": BATCH, "split": "test",
                                           "round": "X4"}
                fails = [x for x, t in THRESH.items() if v["metrics"][x] < t]
                fails += ["step0_id"] if log["curve"][0]["test"]["id"] >= 0.90 else []
                valid = v["match"] and reload_ok and locked and fixed_ok
                seeds[s] = {"verdict": "INVALID" if not valid else "FAIL" if fails else "PASS", "failed": fails,
                            "verifier_match": v["match"], "reload_bitwise": reload_ok, "config_locked": locked,
                            "fixed_expansion_ok": fixed_ok, "metrics": v["metrics"], "capture": log["capture"]}
            vs = [x["verdict"] for x in seeds.values()]
            out["conditions"][f"{arm}_c{c}_r{r}"] = {
                **k, "seeds": seeds, "L1": "INVALID" if "INVALID" in vs else "UNRESOLVED" if "UNRESOLVED" in vs
                else "FAIL_SCOPED" if "FAIL" in vs else "PASS_SCOPED"}
    if not pool_ok:
        for x in out["conditions"].values():
            x["L1"] = "INVALID"
    cond = out["conditions"]
    hyp = lambda arm: (lambda vs: "INVALID" if "INVALID" in vs else "UNRESOLVED" if "UNRESOLVED" in vs
                       else "SUPPORTED" if set(vs) == {"PASS_SCOPED"} else "NOT_SUPPORTED")(
        [x["L1"] for x in cond.values() if x["arm"] == arm])
    out.update({"pool_contract_ok": pool_ok, "H-X4a (B_sel PASS_SCOPED in all 6 conditions)": hyp("B_sel"),
                "H-X4b (B_all PASS_SCOPED in all 6 conditions)": hyp("B_all")})
    (root / "adjudication.json").write_text(json.dumps(out, indent=1))
    print("pool", pool_ok, {k: v for k, v in out.items() if k.startswith("H-")})
    for n, x in cond.items():
        print(f"{n:16s} {x['L1']:12s}", [(s, y["verdict"], *(round(y["metrics"][z], 4) for z in ("id", "newid", "longk/K8")),
                                          round(min(v for z, v in y["metrics"].items() if z.startswith("pair")), 4),
                                          y["verifier_match"], y["reload_bitwise"], y["config_locked"])
                                         if "metrics" in y else (s, y["verdict"], y["reason"])
                                         for s, y in x["seeds"].items()])


if __name__ == "__main__":
    {"run": run, "job": one_job, "adjudicate": adjudicate}[sys.argv[1]](*sys.argv[2:])
