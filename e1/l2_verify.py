"""Independent re-score of L2 raw evidence (A08). Labels come from a token-name oracle with its own truth table;
predictions come from stored logits. No model, no generator labels, no l2_bench metric code path for labels.

Raw file layout per set name n: n|tok (final sequences, track S holding the model's own result tokens),
n|logits (one logit per OUT position, in order). L1 regression sets use the E1 layout (n|tok, n|logits [B, 2])."""
import json
import sys
from pathlib import Path

import numpy as np

from .verify import THRESH as L1_THRESH
from .verify import rescore as l1_rescore

NAME = {0: "PAD", 1: "BOS", 2: "SEP", 3: "OUT", 4: "Q0", 5: "Q1", 6: "Q2", 7: "Q3", 8: "0", 9: "1"}
NAME.update({10 + k: f"ID{k}" for k in range(32)})
TRUTH = {"Q0": "0001", "Q1": "0110", "Q2": "1101", "Q3": "1011"}


def oracle(seq):
    """Returns (true answer of every step, result tokens the sequence carries after non-final OUTs)."""
    nm = [NAME[int(t)] for t in seq]
    assert nm[0] == "BOS" and nm[-1] == "OUT"
    k, bind = nm.index("SEP"), {}
    for p in range(1, k, 2):
        assert nm[p].startswith("ID") and nm[p + 1] in "01" and nm[p] not in bind
        bind[nm[p]] = nm[p + 1]
    p, prev, answers, carried = k + 1, None, [], []
    while p < len(nm):
        op = nm[p]
        assert op in TRUTH
        if prev is None:
            a, b = bind[nm[p + 1]], bind[nm[p + 2]]
            p += 3
        else:
            a, b = prev, bind[nm[p + 1]]
            p += 2
        prev = TRUTH[op][int(a + b, 2)]
        answers.append(int(prev))
        if p < len(nm) and nm[p] == "OUT":
            p += 1
            if p < len(nm):                       # a result token follows a non-final OUT (track S)
                assert nm[p] in "01"
                carried.append(int(nm[p]))
                p += 1
    return answers, carried


def rescore(npz_path):
    z = np.load(npz_path)
    names = sorted({k.split("|")[0] for k in z.files if not k.startswith("L1:")})
    ok, consistent = {}, True
    for n in names:
        tok, lg = z[f"{n}|tok"], z[f"{n}|logits"]
        res = [oracle(row) for row in tok]
        y = np.array([a[-1] for a, _ in res])
        pred = np.where(lg[:, -1] > 0, 1, np.where(lg[:, -1] < 0, 0, -1))
        ok[n] = pred == y
        if lg.shape[1] > 1:                       # track S: carried result tokens must be the model's own outputs
            carried = np.array([c for _, c in res])
            consistent &= bool((carried == (lg[:, :-1] > 0)).all())
    m = {}
    for g in ("id", "newid", "parity"):
        for D in range(1, 9):
            m[f"{g}_d{D}"] = float(np.concatenate([ok[f"{g}/d{D}/K{K}"] for K in (3, 4, 5)]).mean())
    for K in (6, 8):
        m[f"longk_K{K}"] = float(ok[f"longk/d3/K{K}"].mean())
    for kind in ("early", "irr", "order"):
        m[f"pair_{kind}"] = float(np.concatenate([ok[f"{kind}/d{D}/K{K}/a"] & ok[f"{kind}/d{D}/K{K}/b"]
                                                  for D in (4, 8) for K in (3, 4, 5)]).mean())
    return m, consistent


THRESH = {**{f"id_d{D}": (0.99 if D <= 3 else 0.95) for D in range(1, 9)},
          **{f"newid_d{D}": 0.95 for D in range(1, 9)}, **{f"parity_d{D}": 0.95 for D in range(1, 9)},
          "pair_early": 0.95, "pair_irr": 0.95, "pair_order": 0.95, "longk_K6": 0.95, "longk_K8": 0.95,
          **{f"L1/{k}": v for k, v in L1_THRESH.items()}}


def check_run(run_dir, which="dev"):
    run_dir = Path(run_dir)
    log = json.loads((run_dir / "run.json").read_text())
    reported = log[f"final_{which}"]
    mine, consistent = rescore(run_dir / f"{which}_raw.npz")
    mine.update({f"L1/{k}": v for k, v in l1_rescore(run_dir / f"{which}_l1_raw.npz").items()})
    diffs = {k: (mine[k], reported.get(k)) for k in mine if reported.get(k) is None or abs(mine[k] - reported[k]) > 1e-12}
    return {"run": run_dir.name, "match": not diffs and consistent, "diffs": diffs, "free_running_consistent": consistent,
            "metrics": mine, "meets": all(mine[k] >= t for k, t in THRESH.items()),
            "failed": [k for k, t in THRESH.items() if mine[k] < t]}


if __name__ == "__main__":
    print(json.dumps(check_run(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "dev"), indent=1))
