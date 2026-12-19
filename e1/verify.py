"""Independent re-score of E1 raw evidence: labels from the token-name oracle, predictions from stored logits.
No model invocation and no use of generator labels or run.metrics."""
import json
import sys
from pathlib import Path

import numpy as np

from .bench import oracle_batch

THRESH = {"id": 0.99, "newid": 0.95, "longk/K6": 0.95, "longk/K8": 0.95,
          "pair_irr": 0.95, "pair_ser": 0.95, "pair_relabel": 0.95, "pair_sel": 0.95, "pair_swap": 0.95}


def rescore(npz_path):
    z = np.load(npz_path)
    names = sorted({k.split("|")[0] for k in z.files})
    correct = {}
    for n in names:
        tok, lg = z[f"{n}|tok"], z[f"{n}|logits"]
        y = oracle_batch(tok)
        pred = np.where(lg[:, 1] > lg[:, 0], 1, np.where(lg[:, 1] < lg[:, 0], 0, -1))
        correct[n] = pred == y
    m = {}
    for g in ("id", "newid"):
        parts = [v for k, v in correct.items() if k.startswith(g + "/")]
        m[g] = float(np.concatenate(parts).mean())
    for K in (6, 8):
        m[f"longk/K{K}"] = float(correct[f"longk/K{K}"].mean())
    for kind in ("irr", "ser", "relabel", "sel", "swap"):
        ks = sorted({k.split("/")[1] for k in correct if k.startswith(kind + "/")})
        both = [correct[f"{kind}/{K}/a"] & correct[f"{kind}/{K}/b"] for K in ks]
        m[f"pair_{kind}"] = float(np.concatenate(both).mean())
    return m


def check_run(run_dir, which="dev"):
    run_dir = Path(run_dir)
    log = json.loads((run_dir / "run.json").read_text())
    reported = log["final_dev"] if which == "dev" else log["curve"][-1]["test"]
    mine = rescore(run_dir / f"{which}_raw.npz")
    diffs = {k: (mine[k], reported[k]) for k in mine if abs(mine[k] - reported[k]) > 1e-12}
    passed = all(mine[k] >= t for k, t in THRESH.items())
    return {"run": run_dir.name, "split": which, "match": not diffs, "diffs": diffs,
            "metrics": mine, "meets_thresholds": passed}


if __name__ == "__main__":
    which = sys.argv[2] if len(sys.argv) > 2 else "dev"
    print(json.dumps(check_run(sys.argv[1], which), indent=1))
