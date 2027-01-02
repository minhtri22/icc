"""L3 exploration campaign (docs/ICC_F5_L3_PREREG_V01_VI.md). Track H, DEV only.
python -B -m e1.campaign_l3 <root>
3 arms x 2 lr x 2 seeds = 12 runs, single-thread processes, 6 in parallel, RA (longest) first."""
import json
import os
import pickle
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import l3_bench as B3

SEEDS = (1001, 1002)
LRS = (1e-3, 3e-3)
ARMS = {
    "RA": {"cand": "RA", "emb": "fixed", "steps": 20000, "opt": "adamw", "wd": 0.01, "schedule": "warmup_cosine",
           "warmup": 1000, "eval_at": [10000]},
    "RG": {"cand": "RG", "h": 64, "steps": 10000},
    "RS": {"cand": "RS", "h": 64, "steps": 10000},
}
COMMON = {"track": "H", "clip": 1.0, "vocab": B3.VOCAB, "split": "dev"}
CAP_S = 4 * 3600
STOP_MARGIN_S = 3600
JOB_CAP_S = 3600
PARALLEL = 6
ENV = {**os.environ, "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}


def name(arm, lr):
    return f"{arm}_lr{lr:g}"


def cfg(arm, lr, seed, steps=None):
    c = {**COMMON, **ARMS[arm], "lr": lr, "name": name(arm, lr), "seed": seed}
    if steps is not None:                                   # QA dry run only
        c["steps"] = int(steps)
        if "eval_at" in c:
            c["eval_at"] = [int(steps) // 2]
        if "warmup" in c:
            c["warmup"] = max(1, int(steps) // 20)
    return c


def all_jobs(steps=None):
    return [(f"{name(a, lr)}_s{s}", cfg(a, lr, s, steps)) for a in ARMS for lr in LRS for s in SEEDS]


def launch(root, todo, sets_file):
    spent, recs = [0.0], []

    def go(job):
        n, c = job
        if spent[0] > CAP_S - STOP_MARGIN_S:
            return {"name": n, "status": "NOT_LAUNCHED", "wall_s": 0.0, "stderr_tail": ""}
        t = time.time()
        try:
            p = subprocess.run([sys.executable, "-B", "-m", "e1.l3_run", str(root / n), json.dumps(c), str(sets_file)],
                               env=ENV, capture_output=True, text=True, timeout=JOB_CAP_S)
            st, err = ("COMPLETED" if p.returncode == 0 else f"EXIT_{p.returncode}"), p.stderr[-800:]
        except subprocess.TimeoutExpired:
            st, err = "TIMEOUT", ""
        w = time.time() - t
        spent[0] += w
        return {"name": n, "status": st, "wall_s": w, "stderr_tail": err}

    with ThreadPoolExecutor(PARALLEL) as ex:
        for r in ex.map(go, todo):
            recs.append(r)
            print(r["name"], r["status"], round(r["wall_s"]), r["stderr_tail"][-200:], flush=True)
    (root / "ledger.json").write_text(json.dumps({"cap_s": CAP_S, "job_cap_s": JOB_CAP_S, "spent_wall_s": spent[0],
                                                  "jobs": recs}, indent=1))


def main(root, steps=None, sets_file=None):
    """steps / sets_file: QA dry run only (short runs on the private QA sets)."""
    root = Path(root)
    root.mkdir(parents=True, exist_ok=False)
    if sets_file is None:
        sets_file = root / "dev_sets.pkl"
        with open(sets_file, "wb") as f:
            pickle.dump(B3.eval_sets("dev"), f)
    launch(root, all_jobs(steps), sets_file)


if __name__ == "__main__":
    main(*sys.argv[1:])
