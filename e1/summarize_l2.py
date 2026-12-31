"""L2 exploration summary: independent re-score of every run, prereg §5 adjudication and selection.
python -B -m e1.summarize_l2 <root> <out_json>"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from .campaign_l2 import SEEDS, grid
from .l2_verify import THRESH, check_run

DEPTH = [f"id_d{D}" for D in range(1, 9)] + [f"parity_d{D}" for D in range(1, 9)]


def one(d):
    if not (Path(d) / "run.json").exists():
        return Path(d).name, None
    v, log = check_run(d), json.loads((Path(d) / "run.json").read_text())
    return Path(d).name, {**v, "cpu_s": log["cpu_s"], "params_total": log["params_total"],
                          "terminal": log["terminal"], "train_acc_last200": log["train_acc_last200"]}


def main(root, out):
    root = Path(root)
    cfgs = {}
    for name, c in grid():
        cfgs.setdefault(c["name"], c)
    with ProcessPoolExecutor(4) as ex:
        runs = dict(ex.map(one, [root / f"{n}_s{s}" for n in cfgs for s in SEEDS]))
    rows = {}
    for n, c in cfgs.items():
        per = [runs[f"{n}_s{s}"] for s in SEEDS]
        done = all(p is not None for p in per)
        rows[n] = {**{k: c[k] for k in ("cand", "track", "lr") if k in c}, "complete": done,
                   "seeds": per if done else None,
                   "both_meet": done and all(p["match"] and p["meets"] for p in per),
                   "both_depth": done and all(p["match"] and all(p["metrics"][k] >= THRESH[k] for k in DEPTH) for p in per),
                   "composite": float(np.mean([min(p["metrics"][k] for k in THRESH) for p in per])) if done else None}
    grp = lambda cand, track: {n: r for n, r in rows.items() if r["cand"] == cand and r["track"] == track}
    wh = [p for r in grp("W", "H").values() for p in (r["seeds"] or [])]
    c0 = [p for r in grp("C0fair", "H").values() for p in (r["seeds"] or [])]
    hyp = {"H-L2a": any(r["both_meet"] for r in grp("W", "S").values()),
           "H-L2b": bool(wh) and all(p["metrics"][f"id_d{D}"] < 0.80 for p in wh for D in range(2, 9)),
           "H-L2c": any(r["both_meet"] for r in grp("R", "H").values()),
           "H-L2d": any(r["both_depth"] for r in grp("RO", "H").values()),
           "H-L2e": bool(c0) and any(p["metrics"][f"id_d{D}"] < 0.95 for p in c0 for D in range(4, 9))}
    select = {f"{c}_{t}": max((n for n, r in grp(c, t).items() if r["complete"]), key=lambda n: rows[n]["composite"])
              for c, t in (("W", "S"), ("W", "H"), ("R", "H"), ("RO", "H"), ("C0fair", "H"))}
    P = [p for p in runs.values() if p]
    res = {"trainings_complete": len(P), "cpu_s": sum(p["cpu_s"] for p in P),
           "all_verified": all(p["match"] for p in P), "all_completed": all(p["terminal"] == "COMPLETED" for p in P),
           **hyp, "selected_for_confirmation": select, "rows": rows}
    Path(out).write_text(json.dumps(res, indent=1))
    f = lambda xs: "/".join(f"{x:.3f}" for x in xs)
    for n, r in rows.items():
        if not r["complete"]:
            print(n, "INCOMPLETE")
            continue
        m = [p["metrics"] for p in r["seeds"]]
        g = lambda k: f([x[k] for x in m])
        print(f"{n:22s} id d1 {g('id_d1')} d3 {g('id_d3')} d5 {g('id_d5')} d8 {g('id_d8')} | new d8 {g('newid_d8')} "
              f"| par d3 {g('parity_d3')} d8 {g('parity_d8')} | early {g('pair_early')} order {g('pair_order')} "
              f"irr {g('pair_irr')} | L1id {g('L1/id')} | comp {r['composite']:.3f} {'MEET' if r['both_meet'] else ''}")
    print({k: v for k, v in res.items() if k != "rows"})


if __name__ == "__main__":
    main(*sys.argv[1:3])
