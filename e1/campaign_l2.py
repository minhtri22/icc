"""L2 exploration campaign (prereg docs/ICC_F5_L2_PREREG_V01_VI.md §5). DEV only.
python -B -m e1.campaign_l2 <root> [--dry]"""
import json
import os
import pickle
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import bench
from . import l2_bench as B

SEEDS = (1001, 1002)
CAP_S = 5 * 3600          # exploration ceiling, CPU-seconds (one process = one thread)
PARALLEL = 6


def grid():
    g, base = [], {"steps": 10000}
    for lr in (1e-3, 3e-3, 1e-2):
        g.append((f"W_S_p8_lr{lr:g}", {**base, "cand": "W", "track": "S", "p": 8, "lr": lr}))
    g.append(("W_H_p8_lr0.003", {**base, "cand": "W", "track": "H", "p": 8, "lr": 3e-3}))
    for cand in ("R", "C1"):
        for track in ("S", "H"):
            for h in (32, 64):
                for lr in (1e-3, 3e-3):
                    g.append((f"{cand}_{track}_h{h}_lr{lr:g}",
                              {**base, "cand": cand, "track": track, "h": h, "lr": lr, "clip": 1.0}))
    for h in (32, 64):
        g.append((f"RO_H_h{h}_lr0.003", {**base, "cand": "RO", "track": "H", "h": h, "lr": 3e-3, "clip": 1.0}))
    g.append(("C0fair_H", {"cand": "C0fair", "track": "H", "lr": 1e-3, "steps": 20000, "schedule": "warmup_cosine",
                           "warmup": 500, "clip": 1.0}))
    return [(f"{n}_s{s}", {**c, "name": n, "seed": s, "split": "dev"}) for n, c in g for s in SEEDS]


def main(root, dry=False):
    root = Path(root)
    jobs = sorted(grid(), key=lambda j: -j[1]["steps"])       # longest first
    if dry:
        print(len(jobs), "trainings;", jobs[0][0], "...", jobs[-1][0])
        return
    root.mkdir(parents=True, exist_ok=False)
    with open(root / "dev_sets.pkl", "wb") as f:
        pickle.dump((B.eval_sets("dev"), bench.eval_sets("dev")), f)
    env = {**os.environ, "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
    spent, recs = [0.0], []

    def go(job):
        name, cfg = job
        if spent[0] > CAP_S - 1800:                          # keep a reserve for the longest running job
            return {"name": name, "status": "NOT_LAUNCHED"}
        t = time.time()
        p = subprocess.run([sys.executable, "-B", "-m", "e1.l2_run", str(root / name), json.dumps(cfg),
                            str(root / "dev_sets.pkl")], env=env, capture_output=True, text=True, timeout=5400)
        w = time.time() - t
        spent[0] += w
        return {"name": name, "status": "COMPLETED" if p.returncode == 0 else f"EXIT_{p.returncode}", "wall_s": w,
                "stderr_tail": p.stderr[-800:]}

    with ThreadPoolExecutor(PARALLEL) as ex:
        for r in ex.map(go, jobs):
            recs.append(r)
            print(r["name"], r["status"], round(r.get("wall_s", 0)), r.get("stderr_tail", "")[-200:], flush=True)
    (root / "ledger.json").write_text(json.dumps({"cap_s": CAP_S, "spent_wall_s": spent[0], "jobs": recs}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], "--dry" in sys.argv)
