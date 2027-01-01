"""X6 confirmation driver and adjudicator: RG vs RA (fixed embeddings, lr 3e-3)
(contract docs/ICC_F5_X6_CONFIRMATION_CONTRACT_V01_VI.md; stop rule outcome C of docs/ICC_F5_X6_PREREG_V01_VI.md).

One TEST release, 0 retry:
  python -B -m e1.confirm_x6 run <out_root> <test_seed_file>
  python -B -m e1.confirm_x6 adjudicate <out_root> <test_seed_file>
Dry run (never touches TEST):
  python -B -m e1.confirm_x6 dry <out_root> <steps>          # DEV in place of TEST, short runs
  python -B -m e1.confirm_x6 dryfull <out_root> <x5_root> <x6_root>   # fully trained DEV runs renamed in
"""
import json
import os
import pickle
import shutil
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
from .confirm_l2 import pool_ok
from .l2_run import evaluate, evaluate_l1
from .l2_verify import THRESH, check_run

ROUND = "X6C"
SEEDS = (113, 227, 349)
# RG: the config confirmed in L2 (X5 best). RA: the highest mean DEV composite among X6 baselines (stop rule C),
# e1/results/x6_exploration_summary.json rows["RA_fixed_lr0.003"], composite .833.
ARMS = {
    "RG": {"cand": "RG", "h": 64, "lr": 1e-3, "track": "H", "steps": 10000, "clip": 1.0, "name": "RG_H_h64_lr0.001"},
    "RA": {"cand": "RA", "emb": "fixed", "lr": 3e-3, "track": "H", "steps": 20000, "clip": 1.0, "opt": "adamw",
           "wd": 0.01, "schedule": "warmup_cosine", "warmup": 1000, "eval_at": [10000], "name": "RA_fixed_lr0.003"},
}
JOB_CAP_S = 2400
PARALLEL = 6
ENV = {**os.environ, "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}


def cfg(arm, seed, split="test", steps=None):
    c = {**ARMS[arm], "seed": int(seed), "split": split}
    if split == "test":
        c["round"] = ROUND
    if steps is not None:                                  # dry run only
        c["steps"] = int(steps)
        if "eval_at" in c:
            c["eval_at"] = [int(steps) // 2]
    return c


def sealed_sets(seed_text):
    return B.eval_sets("test", seed_text, ROUND), bench.eval_sets("test", seed_text, ROUND)


def launch(root, jobs, seed_file=None):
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
    root.mkdir(parents=True, exist_ok=False)
    with open(root / "sets.pkl", "wb") as f:
        pickle.dump(sets, f)
    # RA first: the longer jobs start at once
    launch(root, [(f"{a}_s{s}", cfg(a, s)) for a in ("RA", "RG") for s in SEEDS], seed_file)


def check_point(d, want, sets, l1_sets, which):
    """One evidence directory (final or step checkpoint): verifier, bitwise reload, data, config, buffers."""
    log, v = json.loads((d / "run.json").read_text()), check_run(d, which)
    raw, raw1 = np.load(d / f"{which}_raw.npz"), np.load(d / f"{which}_l1_raw.npz")
    model, fresh = l2_models.build(want), l2_models.build(want)
    model.load_state_dict(torch.load(d / "final.pt"))
    fixed_ok = all(torch.equal(a, b) for a, b in zip(model.buffers(), fresh.buffers()))   # E, tied keys untouched
    res, res1 = evaluate(model, sets, want["track"]), evaluate_l1(model, l1_sets)
    data_ok = all(np.array_equal(raw[f"{n}|tok"], B.tokens(ch, want["track"])) for n, ch in sets.items()) and \
        all(np.array_equal(raw1[f"{n}|tok"], ep.tokens()) for n, ep in l1_sets.items())
    reload_ok = all(np.array_equal(raw[f"{n}|logits"], z) for n, (_, z) in res.items()) and \
        all(np.array_equal(raw1[f"{n}|logits"], z) for n, (_, z, _) in res1.items())
    return {"meets": not v["failed"], "failed": list(v["failed"]), "verifier_match": v["match"],
            "reload_bitwise": reload_ok, "data_matches_sealed_sets": data_ok, "config_locked": log["config"] == want,
            "buffers_unchanged": fixed_ok, "composite": min(v["metrics"][k] for k in THRESH), "metrics": v["metrics"],
            "log": log}


VALID_KEYS = ("verifier_match", "reload_bitwise", "data_matches_sealed_sets", "config_locked", "buffers_unchanged")


def judge(root, sets, l1_sets, new_pool, which, expect_cfg):
    """A seed PASSes if it meets L2-H at the final point, or (RA only, baseline-favourable) at step eval_at."""
    root = Path(root)
    torch.set_num_threads(1)
    status = {x["name"]: x["status"] for x in json.loads((root / "ledger.json").read_text())["jobs"]}
    pools = pool_ok(sets, l1_sets, new_pool)
    out = {"round": ROUND, "pool_contract_ok": pools, "arms": {}}
    for arm in ARMS:
        seeds = {}
        for s in SEEDS:
            name, d = f"{arm}_s{s}", root / f"{arm}_s{s}"
            if status.get(name) != "COMPLETED":
                seeds[s] = {"verdict": "UNRESOLVED", "reason": status.get(name, "MISSING")}
                continue
            want = expect_cfg[(arm, s)]
            pts = {"final": check_point(d, want, sets, l1_sets, which)}
            for n in want.get("eval_at", ()):
                pts[f"step{n}"] = check_point(d / f"step{n}", want, sets, l1_sets, which)
            term = pts["final"]["log"]["terminal"]
            valid = pools and all(p[k] for p in pts.values() for k in VALID_KEYS) and \
                all(p["log"].get("step", want["steps"]) == int(k[4:]) for k, p in pts.items() if k != "final")
            meets = term == "COMPLETED" and any(p["meets"] for p in pts.values())
            seeds[s] = {"verdict": "INVALID" if not valid else "PASS" if meets else "FAIL", "terminal": term,
                        "cpu_s": pts["final"]["log"].get("cpu_s"),
                        "points": {k: {kk: vv for kk, vv in p.items() if kk != "log"} for k, p in pts.items()}}
        vs = [x["verdict"] for x in seeds.values()]
        out["arms"][arm] = {**ARMS[arm], "seeds": seeds,
                            "L2_H": "INVALID" if "INVALID" in vs else "UNRESOLVED" if "UNRESOLVED" in vs
                            else "FAIL_SCOPED" if "FAIL" in vs else "PASS_SCOPED"}
    rg, ra = out["arms"]["RG"]["L2_H"], out["arms"]["RA"]["L2_H"]
    out["H-X6C-RG (RG PASS_SCOPED)"] = {"PASS_SCOPED": "SUPPORTED", "FAIL_SCOPED": "NOT_SUPPORTED"}.get(rg, rg)
    out["H-X6C-RA (RA FAIL_SCOPED)"] = {"FAIL_SCOPED": "SUPPORTED", "PASS_SCOPED": "NOT_SUPPORTED"}.get(ra, ra)
    bad = {"INVALID", "UNRESOLVED"}
    out["stop_rule"] = ("UNRESOLVED" if rg in bad or ra in bad else
                        "ADVANTAGE_CONFIRMED: propose L3" if (rg, ra) == ("PASS_SCOPED", "FAIL_SCOPED") else
                        "BASELINE_MATCHES: stop ICC architecture branch" if ra == "PASS_SCOPED" else
                        "NEITHER: RG advantage not confirmed, no L3")
    return out


def report(out):
    print("pool", out["pool_contract_ok"], {k: v for k, v in out.items() if k.startswith(("H-", "stop"))})
    for a, x in out["arms"].items():
        print(f"{a}: {x['L2_H']}")
        for s, y in x["seeds"].items():
            if "points" not in y:
                print("  ", s, y["verdict"], y["reason"])
                continue
            for k, p in y["points"].items():
                m = p["metrics"]
                print("  ", s, y["verdict"], k, "composite", round(p["composite"], 4), "newid_d1", round(m["newid_d1"], 4),
                      "newid_d8", round(m["newid_d8"], 4), "parity_d8", round(m["parity_d8"], 4), "failed",
                      p["failed"][:6], "valid", all(p[q] for q in VALID_KEYS))


def adjudicate(root, seed_file):
    root, seed_text = Path(root), Path(seed_file).read_text().strip()
    sets, l1_sets = sealed_sets(seed_text)
    out = judge(root, sets, l1_sets, bench.TEST_NEW_POOL, "test", {(a, s): cfg(a, s) for a in ARMS for s in SEEDS})
    (root / "adjudication.json").write_text(json.dumps(out, indent=1))
    report(out)


def dev_root(root):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=False)
    sets, l1_sets = B.eval_sets("dev"), bench.eval_sets("dev")
    with open(root / "sets.pkl", "wb") as f:
        pickle.dump((sets, l1_sets), f)
    return root, sets, l1_sets


def dry(root, steps):
    """Short DEV runs on the confirmation seeds: FAIL path, INVALID (tampered logit at the RA checkpoint),
    UNRESOLVED (simulated timeout)."""
    root, sets, l1_sets = dev_root(root)
    steps = int(steps)
    launch(root, [(f"{a}_s{s}", cfg(a, s, "dev", steps)) for a in ARMS for s in SEEDS if (a, s) != ("RG", 349)])
    led = json.loads((root / "ledger.json").read_text())
    led["jobs"].append({"name": "RG_s349", "status": "TIMEOUT", "wall_s": 0.0, "stderr_tail": ""})
    (root / "ledger.json").write_text(json.dumps(led, indent=1))
    f = root / "RA_s227" / f"step{steps // 2}" / "dev_raw.npz"
    z = dict(np.load(f))
    k = next(n for n in z if n.endswith("|logits"))
    z[k] = z[k].copy()
    z[k][0, -1] = -z[k][0, -1]
    np.savez_compressed(f, **z)
    out = judge(root, sets, l1_sets, bench.DEV_NEW_POOL, "dev",
                {(a, s): cfg(a, s, "dev", steps) for a in ARMS for s in SEEDS})
    (root / "adjudication.json").write_text(json.dumps(out, indent=1))
    report(out)


def dryfull(root, x5_root, x6_root):
    """Fully trained DEV runs renamed into the frame: RG (X5, should PASS), RA_fixed_lr0.003 (X6, should FAIL),
    one RG run judged against a wrong locked config (should be INVALID)."""
    root, sets, l1_sets = dev_root(root)
    src = {("RG", 113): Path(x5_root) / "RG_H_h64_lr0.001_s1001", ("RG", 227): Path(x5_root) / "RG_H_h64_lr0.001_s1002",
           ("RG", 349): Path(x5_root) / "RG_H_h64_lr0.001_s1001",
           ("RA", 113): Path(x6_root) / "RA_fixed_lr0.003_s1001", ("RA", 227): Path(x6_root) / "RA_fixed_lr0.003_s1002",
           ("RA", 349): Path(x6_root) / "RA_fixed_lr0.003_s1001"}
    expect = {}
    for (a, s), p in src.items():
        shutil.copytree(p, root / f"{a}_s{s}")
        expect[(a, s)] = json.loads((p / "run.json").read_text())["config"]
    expect[("RG", 349)] = {**expect[("RG", 349)], "lr": 3e-3}           # wrong locked config -> INVALID
    (root / "ledger.json").write_text(json.dumps({"jobs": [{"name": f"{a}_s{s}", "status": "COMPLETED"}
                                                           for a, s in src]}))
    out = judge(root, sets, l1_sets, bench.DEV_NEW_POOL, "dev", expect)
    (root / "adjudication.json").write_text(json.dumps(out, indent=1))
    report(out)


if __name__ == "__main__":
    {"run": run, "adjudicate": adjudicate, "dry": dry, "dryfull": dryfull}[sys.argv[1]](*sys.argv[2:])
