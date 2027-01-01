"""X6 exploration campaign (prereg docs/ICC_F5_X6_PREREG_V01_VI.md). L2 track H, DEV only.
python -B -m e1.campaign_x6 <root>
Stage 1: learned embeddings, 3 families x 2 lr x 2 seeds. Stage 2: fixed random embeddings at each family's stage-1
best lr (highest mean composite over both seeds at 20k steps, verifier metrics; ties go to the first lr listed)."""
import json
import os
import pickle
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from . import bench
from . import l2_bench as B
from .l2_verify import THRESH, check_run

SEEDS = (1001, 1002)
LRS = {"T": (3e-4, 1e-3), "GLA": (1e-3, 3e-3), "RA": (1e-3, 3e-3)}
BASE = {"track": "H", "steps": 20000, "clip": 1.0, "opt": "adamw", "wd": 0.01, "schedule": "warmup_cosine",
        "warmup": 1000, "eval_at": [10000], "split": "dev"}
CAP_S = 12 * 3600
STOP_MARGIN_S = 5400
JOB_CAP_S = 5400
PARALLEL = 6
ENV = {**os.environ, "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}


def name(fam, emb, lr):
    return f"{fam}_{emb}_lr{lr:g}"


def jobs(fam, emb, lr):
    n = name(fam, emb, lr)
    return [(f"{n}_s{s}", {**BASE, "cand": fam, "emb": emb, "lr": lr, "name": n, "seed": s}) for s in SEEDS]


def launch(root, todo, spent, recs):
    def go(job):
        n, cfg = job
        if spent[0] > CAP_S - STOP_MARGIN_S:
            return {"name": n, "status": "NOT_LAUNCHED"}
        t = time.time()
        try:
            p = subprocess.run([sys.executable, "-B", "-m", "e1.l2_run", str(root / n), json.dumps(cfg),
                                str(root / "dev_sets.pkl")], env=ENV, capture_output=True, text=True, timeout=JOB_CAP_S)
            st, err = ("COMPLETED" if p.returncode == 0 else f"EXIT_{p.returncode}"), p.stderr[-800:]
        except subprocess.TimeoutExpired:
            st, err = "TIMEOUT", ""
        w = time.time() - t
        spent[0] += w
        return {"name": n, "status": st, "wall_s": w, "stderr_tail": err}

    with ThreadPoolExecutor(PARALLEL) as ex:
        for r in ex.map(go, todo):
            recs.append(r)
            print(r["name"], r["status"], round(r.get("wall_s", 0)), r.get("stderr_tail", "")[-200:], flush=True)


def composite(root, n):
    """Mean over both seeds of the minimum thresholded metric at 20k; None unless both seeds completed."""
    vals = []
    for s in SEEDS:
        d = root / f"{n}_s{s}"
        if not (d / "run.json").exists():
            return None
        m = check_run(d, "dev")["metrics"]
        vals.append(min(m[k] for k in THRESH))
    return float(np.mean(vals))


def main(root):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=False)
    with open(root / "dev_sets.pkl", "wb") as f:
        pickle.dump((B.eval_sets("dev"), bench.eval_sets("dev")), f)
    spent, recs = [0.0], []
    stage1 = [j for fam in ("T", "GLA", "RA") for lr in LRS[fam] for j in jobs(fam, "learned", lr)]
    launch(root, stage1, spent, recs)
    sel = {}
    for fam in ("T", "GLA", "RA"):
        comp = {lr: composite(root, name(fam, "learned", lr)) for lr in LRS[fam]}
        ok = {lr: c for lr, c in comp.items() if c is not None}
        sel[fam] = {"composites": {f"{lr:g}": c for lr, c in comp.items()},
                    "best_lr": max(ok, key=lambda lr: (ok[lr], -LRS[fam].index(lr))) if ok else None}
    (root / "stage2_selection.json").write_text(json.dumps(sel, indent=1))
    print("stage 2 selection", sel, flush=True)
    stage2 = [j for fam in ("T", "GLA", "RA") if sel[fam]["best_lr"] is not None
              for j in jobs(fam, "fixed", sel[fam]["best_lr"])]
    launch(root, stage2, spent, recs)
    (root / "ledger.json").write_text(json.dumps({"cap_s": CAP_S, "spent_wall_s": spent[0], "selection": sel,
                                                  "jobs": recs}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
