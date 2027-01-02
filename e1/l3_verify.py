"""Independent re-score of L3 raw evidence (A08). Labels come from a token-name oracle with its own name table and
truth table; predictions come from stored logits. No model, no generator labels, no l3_bench code path.
Raw layout per set name n ("group/dD/KK"): n|tok (final sequences), n|logits (one logit per OUT, track H: one)."""
import json
import sys
from pathlib import Path

import numpy as np

NAME = {0: "PAD", 1: "BOS", 2: "SEP", 3: "OUT", 4: "Q0", 5: "Q1", 6: "Q2", 7: "Q3", 8: "0", 9: "1"}
NAME.update({10 + k: f"ID{k}" for k in range(256)})
TRUTH = {"Q0": "0001", "Q1": "0110", "Q2": "1101", "Q3": "1011"}
GROUPS, KS, DS = ("id", "newid", "allnew"), (4, 8, 16, 32), (1, 4, 8)


def oracle(seq):
    """Final answer of an L3 track-H sequence, parsed from token names."""
    nm = [NAME[int(t)] for t in seq]
    assert nm[0] == "BOS" and nm[-1] == "OUT" and nm.count("OUT") == 1
    k, bind = nm.index("SEP"), {}
    for p in range(1, k, 2):
        assert nm[p].startswith("ID") and nm[p + 1] in ("0", "1") and nm[p] not in bind
        bind[nm[p]] = nm[p + 1]
    p, prev = k + 1, None
    while nm[p] != "OUT":
        op = nm[p]
        if prev is None:
            a, b = bind[nm[p + 1]], bind[nm[p + 2]]
            p += 3
        else:
            a, b = prev, bind[nm[p + 1]]
            p += 2
        prev = TRUTH[op][int(a + b, 2)]
    assert p == len(nm) - 1
    return int(prev)


def shape_ok(name, tok):
    """The sequence must have exactly the (K, D) the set name claims."""
    g, d, kk = name.split("/")
    D, K = int(d[1:]), int(kk[1:])
    return tok.shape[1] == 2 * K + 2 * D + 4 and g in GROUPS      # BOS, K pairs, SEP, Q a b, (Q c) x (D-1), OUT


def rescore(npz_path):
    z = np.load(npz_path)
    names = sorted({k.split("|")[0] for k in z.files})
    m, shapes = {}, True
    for n in names:
        tok, lg = z[f"{n}|tok"], z[f"{n}|logits"]
        shapes &= bool(shape_ok(n, tok)) and lg.shape == (len(tok), 1)
        y = np.array([oracle(row) for row in tok])
        pred = np.where(lg[:, -1] > 0, 1, np.where(lg[:, -1] < 0, 0, -1))
        g, d, kk = n.split("/")
        m[f"{g}_{d}_{kk}"] = float((pred == y).mean())
    expected = {f"{g}_d{D}_K{K}" for g in GROUPS for K in KS for D in DS}
    return m, shapes and set(m) == expected


THRESH16 = {f"{g}_d{D}_K{K}": 0.95 for g in GROUPS for K in KS if K <= 16 for D in DS}
THRESH32 = {f"{g}_d{D}_K{K}": 0.95 for g in GROUPS for K in KS for D in DS}


def check_run(run_dir, which="dev"):
    run_dir = Path(run_dir)
    reported = json.loads((run_dir / "run.json").read_text())[f"final_{which}"]
    mine, complete = rescore(run_dir / f"{which}_raw.npz")
    diffs = {k: (mine.get(k), reported.get(k)) for k in set(mine) | set(reported)
             if k not in mine or k not in reported or abs(mine[k] - reported[k]) > 1e-12}
    return {"run": run_dir.name, "match": not diffs and complete, "diffs": diffs, "complete": complete, "metrics": mine,
            "meets16": complete and all(mine[k] >= t for k, t in THRESH16.items()),
            "meets32": complete and all(mine[k] >= t for k, t in THRESH32.items()),
            "failed16": [k for k, t in THRESH16.items() if mine.get(k, 0) < t],
            "failed32": [k for k, t in THRESH32.items() if mine.get(k, 0) < t],
            "composite16": min(mine.get(k, 0) for k in THRESH16)}


if __name__ == "__main__":
    print(json.dumps(check_run(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "dev"), indent=1))
