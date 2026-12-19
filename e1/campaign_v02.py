"""E1 exploration V02 driver (prereg V02): V02-A baselines at 20k steps, V02-B C2 identity variants. DEV only."""
import json
import os
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .campaign import name

REMAINING_CPU_S = (8 - 1.2319489067130618) * 3600
WORKERS = 4
SEEDS = (1001, 1002)


def grid():
    runs = []
    a_steps = 20000
    for c in ({"candidate": "C0", "pe": "abs", "lr": 1e-3}, {"candidate": "C0", "pe": "abs", "lr": 3e-3},
              {"candidate": "C1", "lr": 3e-3}):
        for s in SEEDS:
            runs.append(({**c, "seed": s, "steps": a_steps, "batch": 128,
                          "eval_steps": list(range(0, a_steps + 1, 2000)), "dtype": "float32", "split": "dev",
                          "part": "V02-A"}, 3000))
    for v in ({"shared_q": False, "freeze_id": True}, {"tied": True}, {"tied": True, "freeze_id": True}):
        for s in SEEDS:
            runs.append(({"candidate": "C2", **v, "lr": 1e-2, "seed": s, "steps": 3000, "batch": 128,
                          "eval_steps": list(range(0, 3001, 500)), "dtype": "float32", "split": "dev",
                          "part": "V02-B"}, 1800))
    return runs


def run_name(cfg):
    extra = "".join(f"_{k}{cfg[k]}" for k in ("tied", "freeze_id") if k in cfg)
    return f"{name(cfg)}{extra}_n{cfg['steps']}"


def main(root):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
    lock = threading.Lock()
    state = {"spent_s": 0.0, "reserved_s": 0.0}
    t_start = time.time()

    def launch(item):
        cfg, cap = item
        n = run_name(cfg)
        with lock:
            if state["spent_s"] + state["reserved_s"] + cap > REMAINING_CPU_S:
                return {"run": n, "status": "NOT_LAUNCHED_BUDGET"}
            state["reserved_s"] += cap
        t0 = time.time()
        try:
            p = subprocess.run([sys.executable, "-B", "-m", "e1.run", "--config", json.dumps(cfg),
                                "--out", str(root / n)], env=env, capture_output=True, text=True, timeout=cap)
            status = "COMPLETED" if p.returncode == 0 else f"EXIT_{p.returncode}"
            err = p.stderr[-2000:]
        except subprocess.TimeoutExpired:
            status, err = "TIMEOUT", ""
        wall = time.time() - t0
        with lock:
            state["reserved_s"] -= cap
            state["spent_s"] += wall
        rec = {"run": n, "part": cfg["part"], "status": status, "wall_s": wall, "stderr_tail": err}
        print(json.dumps({k: rec[k] for k in ("run", "status", "wall_s")}), flush=True)
        return rec

    # B (short) first so its results are available early; A runs fill the pool.
    items = sorted(grid(), key=lambda it: it[0]["part"] != "V02-B")
    with ThreadPoolExecutor(WORKERS) as ex:
        recs = list(ex.map(launch, items))
    ledger = {"remaining_at_start_s": REMAINING_CPU_S, "spent_s": state["spent_s"], "cap_cpu_s": REMAINING_CPU_S,
              "campaign_wall_s": time.time() - t_start, "runs": recs}
    (root / "ledger.json").write_text(json.dumps(ledger, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
