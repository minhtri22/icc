"""L2 confirmation driver and adjudicator for RG and RL (contract docs/ICC_F5_L2_CONFIRMATION_CONTRACT_V01_VI.md).

One TEST release, 0 retry:
  python -B -m e1.confirm_l2 run <out_root> <test_seed_file>
  python -B -m e1.confirm_l2 adjudicate <out_root> <test_seed_file>
Dry run (DEV in place of TEST, never touches TEST):
  python -B -m e1.confirm_l2 dry <out_root> <steps>
"""
import json
import os
import pickle
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import torch

from . import bench
from . import l2_bench as B
from . import l2_models
from .l2_run import evaluate, evaluate_l1
from .l2_verify import THRESH, check_run

SEEDS = (113, 227, 349)
# highest mean DEV composite per candidate, e1/results/x5_exploration_summary.json "best"
SELECTED = {"RG": {"cand": "RG", "h": 64, "lr": 1e-3}, "RL": {"cand": "RL", "h": 64, "lr": 1e-3}}
BASE = {"track": "H", "steps": 10000, "clip": 1.0}
JOB_CAP_S = 1800
PARALLEL = 6
ENV = {**os.environ, "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}


def cfg(arm, seed, split="test", steps=None):
    c = {**BASE, **SELECTED[arm], "name": f"{arm}_H_h64_lr0.001", "seed": int(seed), "split": split}
    if split == "test":
        c["round"] = "L2"
    if steps is not None:
        c["steps"] = int(steps)
    return c


def sealed_sets(seed_text):
    return B.eval_sets("test", seed_text, "L2"), bench.eval_sets("test", seed_text, "L2")


def launch(root, jobs, seed_file=None):
    """jobs: list of (run_name, config). Each training is its own single-thread process."""
    def go(job):
        name, c = job
        t = time.time()
        args = [sys.executable, "-B", "-m", "e1.l2_run", str(root / name), json.dumps(c), str(root / "sets.pkl")]
        try:
            p = subprocess.run(args + ([seed_file] if seed_file else []), env=ENV, capture_output=True, text=True,
                               timeout=JOB_CAP_S)
            st, err = ("COMPLETED" if p.returncode == 0 else f"EXIT_{p.returncode}"), p.stderr[-1500:]
        except subprocess.TimeoutExpired:
            st, err = "TIMEOUT", ""
        return {"name": name, "status": st, "wall_s": time.time() - t, "stderr_tail": err}

    with ThreadPoolExecutor(PARALLEL) as ex:
        recs = list(ex.map(go, jobs))
    (root / "ledger.json").write_text(json.dumps({"job_cap_s": JOB_CAP_S, "spent_wall_s": sum(x["wall_s"] for x in recs),
                                                  "jobs": recs}, indent=1))
    print([(x["name"], x["status"], round(x["wall_s"]), x["stderr_tail"][-80:]) for x in recs], flush=True)


def run(root, seed_file):
    root, sets = Path(root), sealed_sets(Path(seed_file).read_text().strip())   # refuses a wrong seed first
    root.mkdir(parents=True, exist_ok=False)          # one release, no reuse of an existing root
    with open(root / "sets.pkl", "wb") as f:
        pickle.dump(sets, f)
    launch(root, [(f"{a}_s{s}", cfg(a, s)) for a in SELECTED for s in SEEDS], seed_file)


def pool_ok(sets, l1_sets, new_pool):
    """newid: every record read carries a new identity, exactly min(K, 4) records are new, the rest TRAIN;
    all other sets TRAIN only."""
    ok = True
    for name, ch in sets.items():
        if name.startswith("newid"):
            r = np.arange(ch.n)[:, None]
            read = np.zeros(ch.ids.shape, dtype=bool)
            read[np.repeat(r, ch.sel.shape[1], 1), ch.sel] = True
            new = np.isin(ch.ids, new_pool)
            ok &= bool(new[read].all() and np.isin(ch.ids[~new], bench.TRAIN_POOL).all()
                       and (new.sum(1) == min(ch.K, len(new_pool))).all())
        else:
            ok &= bool(np.isin(ch.ids, bench.TRAIN_POOL).all())
    for name, ep in l1_sets.items():
        idx, q = np.arange(ep.n), np.zeros_like(ep.ids, dtype=bool)
        q[idx, ep.li] = q[idx, ep.ri] = True
        want = new_pool if name.startswith("newid") else bench.TRAIN_POOL
        ok &= bool(np.isin(ep.ids[q], want).all() and np.isin(ep.ids[~q], bench.TRAIN_POOL).all())
    return ok


def judge(root, sets, l1_sets, new_pool, which, expect_cfg):
    """expect_cfg: (arm, seed) -> locked config. Returns the adjudication dict."""
    root = Path(root)
    torch.set_num_threads(1)
    status = {x["name"]: x["status"] for x in json.loads((root / "ledger.json").read_text())["jobs"]}
    pools = pool_ok(sets, l1_sets, new_pool)
    out = {"pool_contract_ok": pools, "arms": {}}
    for arm in SELECTED:
        seeds = {}
        for s in SEEDS:
            name, d = f"{arm}_s{s}", root / f"{arm}_s{s}"
            if status.get(name) != "COMPLETED":
                seeds[s] = {"verdict": "UNRESOLVED", "reason": status.get(name, "MISSING")}
                continue
            log, v = json.loads((d / "run.json").read_text()), check_run(d, which)
            raw, raw1 = np.load(d / f"{which}_raw.npz"), np.load(d / f"{which}_l1_raw.npz")
            want = expect_cfg[(arm, s)]
            model, fresh = l2_models.build(want), l2_models.build(want)
            model.load_state_dict(torch.load(d / "final.pt"))
            fixed_ok = torch.equal(model.E, fresh.E)                    # fixed random embeddings untouched
            res, res1 = evaluate(model, sets, want["track"]), evaluate_l1(model, l1_sets)
            data_ok = all(np.array_equal(raw[f"{n}|tok"], B.tokens(ch, want["track"])) for n, ch in sets.items()) and \
                all(np.array_equal(raw1[f"{n}|tok"], ep.tokens()) for n, ep in l1_sets.items())
            reload_ok = all(np.array_equal(raw[f"{n}|logits"], z) for n, (_, z) in res.items()) and \
                all(np.array_equal(raw1[f"{n}|logits"], z) for n, (_, z, _) in res1.items())
            locked = log["config"] == want
            fails = list(v["failed"]) + ([] if log["terminal"] == "COMPLETED" else ["terminal_" + log["terminal"]])
            valid = v["match"] and reload_ok and data_ok and locked and fixed_ok and pools
            seeds[s] = {"verdict": "INVALID" if not valid else "FAIL" if fails else "PASS", "failed": fails,
                        "verifier_match": v["match"], "free_running_consistent": v["free_running_consistent"],
                        "reload_bitwise": reload_ok, "data_matches_sealed_sets": data_ok, "config_locked": locked,
                        "fixed_embeddings_ok": fixed_ok, "terminal": log["terminal"], "cpu_s": log["cpu_s"],
                        "composite": min(v["metrics"][k] for k in THRESH), "metrics": v["metrics"]}
        vs = [x["verdict"] for x in seeds.values()]
        out["arms"][arm] = {**SELECTED[arm], "seeds": seeds,
                            "L2_H": "INVALID" if "INVALID" in vs else "UNRESOLVED" if "UNRESOLVED" in vs
                            else "FAIL_SCOPED" if "FAIL" in vs else "PASS_SCOPED"}
    hyp = lambda a: {"PASS_SCOPED": "SUPPORTED", "FAIL_SCOPED": "NOT_SUPPORTED"}.get(out["arms"][a]["L2_H"],
                                                                                   out["arms"][a]["L2_H"])
    out["H-L2C-RG (RG PASS_SCOPED on L2-H)"] = hyp("RG")
    out["H-L2C-RL (RL PASS_SCOPED on L2-H)"] = hyp("RL")
    return out


def report(out):
    print("pool", out["pool_contract_ok"], {k: v for k, v in out.items() if k.startswith("H-")})
    for a, x in out["arms"].items():
        print(f"{a}: {x['L2_H']}")
        for s, y in x["seeds"].items():
            if "metrics" not in y:
                print("  ", s, y["verdict"], y["reason"])
                continue
            m = y["metrics"]
            print("  ", s, y["verdict"], "composite", round(y["composite"], 4), "newid_d8", round(m["newid_d8"], 4),
                  "parity_d8", round(m["parity_d8"], 4), "id_d8", round(m["id_d8"], 4), "failed", y["failed"],
                  {k: y[k] for k in ("verifier_match", "reload_bitwise", "data_matches_sealed_sets", "config_locked",
                                     "fixed_embeddings_ok")})


def adjudicate(root, seed_file):
    root, seed_text = Path(root), Path(seed_file).read_text().strip()
    sets, l1_sets = sealed_sets(seed_text)
    out = judge(root, sets, l1_sets, bench.TEST_NEW_POOL, "test", {(a, s): cfg(a, s) for a in SELECTED for s in SEEDS})
    (root / "adjudication.json").write_text(json.dumps(out, indent=1))
    report(out)


def dry(root, steps):
    """DEV stands in for TEST at a short step count; exercises PASS/FAIL, INVALID (tampered logit), UNRESOLVED."""
    root, steps = Path(root), int(steps)
    root.mkdir(parents=True, exist_ok=False)
    sets, l1_sets = B.eval_sets("dev"), bench.eval_sets("dev")
    with open(root / "sets.pkl", "wb") as f:
        pickle.dump((sets, l1_sets), f)
    jobs = [(f"{a}_s{s}", cfg(a, s, "dev", steps)) for a in SELECTED for s in SEEDS if (a, s) != ("RL", 349)]
    launch(root, jobs)
    led = json.loads((root / "ledger.json").read_text())
    led["jobs"].append({"name": "RL_s349", "status": "TIMEOUT", "wall_s": 0.0, "stderr_tail": ""})
    (root / "ledger.json").write_text(json.dumps(led, indent=1))
    z = dict(np.load(root / "RL_s227" / "dev_raw.npz"))
    k = next(n for n in z if n.endswith("|logits"))
    z[k] = z[k].copy()
    z[k][0, -1] = -z[k][0, -1]
    np.savez_compressed(root / "RL_s227" / "dev_raw.npz", **z)
    out = judge(root, sets, l1_sets, bench.DEV_NEW_POOL, "dev",
                {(a, s): cfg(a, s, "dev", steps) for a in SELECTED for s in SEEDS})
    (root / "adjudication.json").write_text(json.dumps(out, indent=1))
    report(out)


if __name__ == "__main__":
    {"run": run, "adjudicate": adjudicate, "dry": dry}[sys.argv[1]](*sys.argv[2:])
