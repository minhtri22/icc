"""E1 confirmation V02 driver and adjudicator (contract docs/ICC_F5_E1_CONFIRMATION_CONTRACT_V02_VI.md).

Usage (only after Owner TEST release):
  python -B -m e1.confirm run <out_root> <test_seed_file> <dtype float64|float32> <cap_cpu_hours>
  python -B -m e1.confirm adjudicate <out_root>
"""
import json
import os
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .verify import THRESH, check_run

SEEDS = (113, 227, 349)
SELECTED = {  # prereg V02 §5 selection, e1/results/exploration_v02_summary.json
    "C0": ({"candidate": "C0", "pe": "nope", "lr": 1e-3}, 3000),
    "C1": ({"candidate": "C1", "lr": 3e-3}, 20000),
    "C2": ({"candidate": "C2", "shared_q": True, "tied": True, "freeze_id": True, "lr": 1e-2}, 3000),
}
RUN_CAP_S = {"float64": {"C0": 1200, "C1": 4200, "C2": 600},
             # Owner decision 2026-12-19: FP32, total cap 2 CPU-h. Caps from V01/V02 FP32 timings
             # (C0 nope 3k ~500 s, C1 20k ~1450 s, C2 3k ~35 s) with margin; sum = 7200 s so no run is budget-starved.
             "float32": {"C0": 900, "C1": 2100, "C2": 300}}


def plan(dtype):
    items = []
    for cand, (cfg, steps) in SELECTED.items():
        for s in SEEDS:
            items.append((f"{cand}_s{s}", {**cfg, "seed": s, "steps": steps, "batch": 128, "eval_steps": [0, steps],
                                           "dtype": dtype, "split": "test"}, RUN_CAP_S[dtype][cand]))
    return sorted(items, key=lambda it: -it[2])  # longest first


def _execute(root, items, seed_file, total):
    env = {**os.environ, "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
    lock, st = threading.Lock(), {"spent": 0.0, "reserved": 0.0}

    def launch(item):
        n, cfg, cap = item
        while True:
            with lock:
                if st["spent"] + st["reserved"] + cap <= total:
                    st["reserved"] += cap
                    break
                if st["reserved"] == 0:
                    return {"run": n, "status": "NOT_LAUNCHED_BUDGET"}
            time.sleep(5)
        t0 = time.time()
        try:
            p = subprocess.run([sys.executable, "-B", "-m", "e1.run", "--config", json.dumps(cfg), "--out",
                                str(root / n), "--test-seed-file", seed_file], env=env, capture_output=True,
                               text=True, timeout=cap)
            status, err = ("COMPLETED" if p.returncode == 0 else f"EXIT_{p.returncode}"), p.stderr[-2000:]
        except subprocess.TimeoutExpired:
            status, err = "TIMEOUT", ""
        wall = time.time() - t0
        with lock:
            st["reserved"] -= cap
            st["spent"] += wall
        print(json.dumps({"run": n, "status": status, "wall_s": round(wall, 1)}), flush=True)
        return {"run": n, "status": status, "wall_s": wall, "stderr_tail": err}

    t = time.time()
    with ThreadPoolExecutor(4) as ex:
        recs = list(ex.map(launch, items))
    return recs, st["spent"], time.time() - t


def run(root, seed_file, dtype, cap_h):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=False)  # one release, no reuse of an existing root
    total = float(cap_h) * 3600
    recs, spent, wall = _execute(root, plan(dtype), seed_file, total)
    (root / "ledger.json").write_text(json.dumps({"dtype": dtype, "cap_cpu_s": total, "spent_s": spent,
                                                  "wall_s": wall, "runs": recs}, indent=1))


def complete(root, seed_file, cap_h):
    """Owner decision 2026-12-19: execute only the planned runs recorded NOT_LAUNCHED_BUDGET, once, same root,
    same locked config/seeds. Completed runs are never touched or repeated."""
    root = Path(root)
    initial = root / "ledger_initial.json"
    if initial.exists():
        raise SystemExit("completion already performed")
    ledger = json.loads((root / "ledger.json").read_text())
    missing = {r["run"] for r in ledger["runs"] if r["status"] == "NOT_LAUNCHED_BUDGET"}
    items = [it for it in plan(ledger["dtype"]) if it[0] in missing]
    assert len(items) == len(missing) and all(not (root / n).exists() for n, _, _ in items)
    initial.write_text(json.dumps(ledger, indent=1))
    total = float(cap_h) * 3600
    recs, spent, wall = _execute(root, items, seed_file, total)
    new = {r["run"]: {**r, "completion": True} for r in recs}
    ledger["runs"] = [new.get(r["run"], r) for r in ledger["runs"]]
    ledger["completion"] = {"cap_cpu_s": total, "spent_s": spent, "wall_s": wall, "runs": sorted(new)}
    ledger["spent_s_total"] = ledger["spent_s"] + spent
    (root / "ledger.json").write_text(json.dumps(ledger, indent=1))


def adjudicate(root):
    root = Path(root)
    ledger = json.loads((root / "ledger.json").read_text())
    status = {r["run"]: r["status"] for r in ledger["runs"]}
    out = {"candidates": {}}
    for cand in SELECTED:
        seeds = {}
        for s in SEEDS:
            n = f"{cand}_s{s}"
            if status.get(n) != "COMPLETED":
                seeds[s] = {"verdict": "UNRESOLVED", "reason": status.get(n, "MISSING")}
                continue
            log = json.loads((root / n / "run.json").read_text())
            v = check_run(root / n, "test")
            step0_id = log["curve"][0]["test"]["id"]
            fails = [k for k, t in THRESH.items() if v["metrics"][k] < t]
            if step0_id >= 0.90:
                fails.append("acquisition_step0_id")
            verdict = "INVALID" if not v["match"] else ("PASS" if not fails else "FAIL")
            seeds[s] = {"verdict": verdict, "failed": fails, "step0_test_id": step0_id, "verifier_match": v["match"],
                        "metrics": v["metrics"]}
        vs = [x["verdict"] for x in seeds.values()]
        # precedence as MI01 R02: INVALID > UNRESOLVED (complete-seed failures still reported) > FAIL > PASS
        agg = ("INVALID" if "INVALID" in vs else "UNRESOLVED" if "UNRESOLVED" in vs
               else "FAIL_SCOPED" if "FAIL" in vs else "PASS_SCOPED")
        out["candidates"][cand] = {"L1": agg, "seeds": seeds}
    c = out["candidates"]
    out["hypotheses"] = {
        "H-E1a (C0 L1 PASS)": "SUPPORTED" if c["C0"]["L1"] == "PASS_SCOPED" else c["C0"]["L1"],
        "H-E1b (C2 L1 PASS)": "SUPPORTED" if c["C2"]["L1"] == "PASS_SCOPED" else c["C2"]["L1"],
        "H-E1c (C1 NEWID<.95 every seed)": (
            "UNRESOLVED" if any(x["verdict"] not in ("PASS", "FAIL") for x in c["C1"]["seeds"].values())
            else "SUPPORTED" if all(x["metrics"]["newid"] < 0.95 for x in c["C1"]["seeds"].values())
            else "NOT_SUPPORTED"),
    }
    out["spent_cpu_s"] = ledger.get("spent_s_total", ledger["spent_s"])
    (root / "adjudication.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v["L1"] for k, v in c.items()}, indent=1), json.dumps(out["hypotheses"], indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(*sys.argv[2:6])
    elif sys.argv[1] == "complete":
        complete(*sys.argv[2:5])
    elif sys.argv[1] == "adjudicate":
        adjudicate(sys.argv[2])
