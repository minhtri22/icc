"""X5 exploration campaign (prereg docs/ICC_F5_X5_PREREG_V01_VI.md). L2 track H, DEV only.
python -B -m e1.campaign_x5 <root>"""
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
CAP_S = 2 * 3600
PARALLEL = 6


def grid():
    g, base = [], {"track": "H", "steps": 10000, "clip": 1.0}
    for h in (32, 64):
        for lr in (1e-3, 3e-3):
            g.append((f"RL_H_h{h}_lr{lr:g}", {**base, "cand": "RL", "h": h, "lr": lr}))
    for cand in ("RG", "RK"):
        for h in (32, 64):
            g.append((f"{cand}_H_h{h}_lr0.001", {**base, "cand": cand, "h": h, "lr": 1e-3}))
    return [(f"{n}_s{s}", {**c, "name": n, "seed": s, "split": "dev"}) for n, c in g for s in SEEDS]


def main(root):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=False)
    with open(root / "dev_sets.pkl", "wb") as f:
        pickle.dump((B.eval_sets("dev"), bench.eval_sets("dev")), f)
    env = {**os.environ, "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
    spent, recs = [0.0], []

    def go(job):
        name, cfg = job
        if spent[0] > CAP_S - 900:
            return {"name": name, "status": "NOT_LAUNCHED"}
        t = time.time()
        p = subprocess.run([sys.executable, "-B", "-m", "e1.l2_run", str(root / name), json.dumps(cfg),
                            str(root / "dev_sets.pkl")], env=env, capture_output=True, text=True, timeout=1800)
        w = time.time() - t
        spent[0] += w
        return {"name": name, "status": "COMPLETED" if p.returncode == 0 else f"EXIT_{p.returncode}", "wall_s": w,
                "stderr_tail": p.stderr[-800:]}

    with ThreadPoolExecutor(PARALLEL) as ex:
        for r in ex.map(go, grid()):
            recs.append(r)
            print(r["name"], r["status"], round(r.get("wall_s", 0)), r.get("stderr_tail", "")[-200:], flush=True)
    (root / "ledger.json").write_text(json.dumps({"cap_s": CAP_S, "spent_wall_s": spent[0], "jobs": recs}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
