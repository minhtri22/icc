"""E1 exploration campaign driver (prereg §5): 20 DEV-only runs, <=4 concurrent single-thread workers, 8 CPU-hour cap."""
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CAP_CPU_S = 8 * 3600
RUN_TIMEOUT_S = 1800
WORKERS = 4
STEPS, BATCH = 3000, 128
EVAL_STEPS = list(range(0, STEPS + 1, 500))
SEEDS = (1001, 1002)


def grid():
    cfgs = []
    for pe in ("abs", "nope"):
        for lr in (1e-3, 3e-3):
            cfgs.append({"candidate": "C0", "pe": pe, "lr": lr})
    for lr in (1e-3, 3e-3):
        cfgs.append({"candidate": "C1", "lr": lr})
    for lr in (3e-3, 1e-2):
        for sq in (True, False):
            cfgs.append({"candidate": "C2", "shared_q": sq, "lr": lr})
    runs = []
    for c in cfgs:
        for s in SEEDS:
            runs.append({**c, "seed": s, "steps": STEPS, "batch": BATCH, "eval_steps": EVAL_STEPS,
                         "dtype": "float32", "split": "dev"})
    return runs


def name(cfg):
    extra = "".join(f"_{k}{cfg[k]}" for k in ("pe", "shared_q") if k in cfg)
    return f"{cfg['candidate']}{extra}_lr{cfg['lr']}_s{cfg['seed']}"


def main(root):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
    ledger = {"cap_cpu_s": CAP_CPU_S, "spent_s": 0.0, "runs": []}
    runs = grid()
    t_start = time.time()

    def launch(cfg):
        n = name(cfg)
        if ledger["spent_s"] + RUN_TIMEOUT_S > CAP_CPU_S:
            return {"run": n, "status": "NOT_LAUNCHED_BUDGET"}
        t0 = time.time()
        try:
            p = subprocess.run([sys.executable, "-B", "-m", "e1.run", "--config", json.dumps(cfg),
                                "--out", str(root / n)], env=env, capture_output=True, text=True,
                               timeout=RUN_TIMEOUT_S)
            status = "COMPLETED" if p.returncode == 0 else f"EXIT_{p.returncode}"
            err = p.stderr[-2000:]
        except subprocess.TimeoutExpired:
            status, err = "TIMEOUT", ""
        wall = time.time() - t0
        ledger["spent_s"] += wall  # one thread per run
        rec = {"run": n, "status": status, "wall_s": wall, "stderr_tail": err}
        print(json.dumps({k: rec[k] for k in ("run", "status", "wall_s")}), flush=True)
        return rec

    with ThreadPoolExecutor(WORKERS) as ex:
        ledger["runs"] = list(ex.map(launch, runs))
    ledger["campaign_wall_s"] = time.time() - t_start
    (root / "ledger.json").write_text(json.dumps(ledger, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
