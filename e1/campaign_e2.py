"""E2 exploration driver (docs/ICC_F5_E2_PREREG_V01_VI.md §3). DEV only."""
import json
import os
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CAP_CPU_S = 6 * 3600
WORKERS = 4
SEEDS = (1001, 1002)


def evals(steps, every):
    return list(range(0, steps + 1, every))


def grid():
    g = []
    base = {"batch": 128, "dtype": "float32", "split": "dev", "round": "E2"}
    for name, v in (("A_tied_freeze_mlp", {"tied": True, "freeze_id": True, "head": "mlp"}),
                    ("A_tied_mlp", {"tied": True, "head": "mlp"}),
                    ("A_freeze_mlp", {"shared_q": False, "freeze_id": True, "head": "mlp"}),
                    ("A_mlp", {"shared_q": False, "head": "mlp"}),
                    ("A_tied_freeze_routed_cos", {"tied": True, "freeze_id": True, "match": "cosine"}),
                    ("A_tied_routed_cos", {"tied": True, "match": "cosine"})):
        for s in SEEDS:
            g.append((f"{name}_s{s}", {**base, "candidate": "C2", **v, "lr": 1e-2, "seed": s, "steps": 3000,
                                       "eval_steps": evals(3000, 500), "part": "A"}, 600))
    for lr in (1e-3, 3e-3, 1e-2):
        for s in SEEDS:
            g.append((f"B_C2N_lr{lr}_s{s}", {**base, "candidate": "C2N", "lr": lr, "seed": s, "steps": 10000,
                                             "eval_steps": evals(10000, 1000), "part": "B"}, 1800))
    for name, v in (("C_C3_frozen_tied", {"frozen_emb": True, "tied_qk": True}),
                    ("C_C3_tied", {"frozen_emb": False, "tied_qk": True})):
        for s in SEEDS:
            g.append((f"{name}_s{s}", {**base, "candidate": "C3", **v, "lr": 1e-3, "seed": s, "steps": 20000,
                                       "eval_steps": evals(20000, 2000), "part": "C"}, 4500))
    for s in SEEDS:
        g.append((f"D_C0fair_s{s}", {**base, "candidate": "C0", "pe": "abs", "layers": 4, "d": 48, "ff": 96,
                                     "lr": 1e-3, "schedule": "warmup_cosine", "warmup": 500, "seed": s,
                                     "steps": 20000, "eval_steps": evals(20000, 2000), "part": "D"}, 6000))
    return g


SUPPLEMENT = ("C_C3_tied_s1001", "C_C3_tied_s1002", "B_C2N_lr0.001_s1001", "B_C2N_lr0.003_s1001",
              "B_C2N_lr0.003_s1002", "B_C2N_lr0.01_s1001", "B_C2N_lr0.01_s1002")
SUPPLEMENT_CAP_CPU_S = 3.5 * 3600  # Owner decision 2026-12-20, exploration report V01 §7


def main(root, supplement=False):
    root = Path(root)
    if supplement:  # same root, same configs and per-run caps; only the 7 runs needed by prereg §4
        assert root.is_dir() and not (root / "ledger_supplement.json").exists()
        assert not any((root / n).exists() for n in SUPPLEMENT)
        cap_total, ledger_name = SUPPLEMENT_CAP_CPU_S, "ledger_supplement.json"
        todo = [it for it in grid() if it[0] in SUPPLEMENT]
        assert len(todo) == len(SUPPLEMENT)
    else:
        root.mkdir(parents=True, exist_ok=False)
        cap_total, ledger_name, todo = CAP_CPU_S, "ledger.json", grid()
    env = {**os.environ, "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
    lock, st = threading.Lock(), {"spent": 0.0, "reserved": 0.0}

    def launch(item):
        n, cfg, cap = item
        while True:
            with lock:
                if st["spent"] + st["reserved"] + cap <= cap_total:
                    st["reserved"] += cap
                    break
                if st["reserved"] == 0:
                    return {"run": n, "part": cfg["part"], "status": "NOT_LAUNCHED_BUDGET", "wall_s": 0.0}
            time.sleep(5)
        t0 = time.time()
        try:
            p = subprocess.run([sys.executable, "-B", "-m", "e1.run", "--config", json.dumps(cfg),
                                "--out", str(root / n)], env=env, capture_output=True, text=True, timeout=cap)
            status, err = ("COMPLETED" if p.returncode == 0 else f"EXIT_{p.returncode}"), p.stderr[-2000:]
        except subprocess.TimeoutExpired:
            status, err = "TIMEOUT", ""
        wall = time.time() - t0
        with lock:
            st["reserved"] -= cap
            st["spent"] += wall
        print(json.dumps({"run": n, "status": status, "wall_s": round(wall, 1)}), flush=True)
        return {"run": n, "part": cfg["part"], "status": status, "wall_s": wall, "stderr_tail": err}

    t = time.time()
    items = sorted(todo, key=lambda it: -it[2])  # longest first so short runs fill in
    with ThreadPoolExecutor(WORKERS) as ex:
        recs = list(ex.map(launch, items))
    (root / ledger_name).write_text(json.dumps({"cap_cpu_s": cap_total, "spent_s": st["spent"],
                                                  "wall_s": time.time() - t, "workers": WORKERS,
                                                  "runs": recs}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], supplement="--supplement" in sys.argv[2:])
