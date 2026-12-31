"""X5 summary: independent re-score, prereg adjudication, write-gate selectivity, side by side with L2 arm R.
python -B -m e1.summarize_x5 <root> <out_json>"""
import json
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import torch

from . import l2_bench as B
from . import l2_models
from .campaign_x5 import SEEDS, grid
from .l2_verify import THRESH, check_run


def gate_stats(run_dir, cfg, sets):
    """Mean write strength of record pairs (ID -> value), query-part pairs, and all other pairs."""
    if cfg["cand"] == "RK":
        return None
    m = l2_models.build(cfg)
    m.load_state_dict(torch.load(Path(run_dir) / "final.pt"))
    out = {}
    with torch.no_grad():
        for name in ("id/d8/K5", "newid/d8/K5"):
            ch = sets[name]
            g = m.write_strength(torch.from_numpy(B.tokens(ch, "H"))).numpy()
            K, L1 = ch.K, g.shape[1]
            rec = np.arange(1, 2 * K, 2)
            qry = np.arange(2 * K + 2, L1)
            other = np.setdiff1d(np.arange(L1), np.concatenate([rec, qry]))
            out[name] = {"record": float(g[:, rec].mean()), "query": float(g[:, qry].mean()),
                         "other": float(g[:, other].mean()), "query_max": float(g[:, qry].max())}
    return out


def one(args):
    root, name, cfg = args
    d = Path(root) / name
    if not (d / "run.json").exists():
        return name, None
    with open(Path(root) / "dev_sets.pkl", "rb") as f:
        sets = pickle.load(f)[0]
    torch.set_num_threads(1)
    v, log = check_run(d), json.loads((d / "run.json").read_text())
    return name, {**v, "cpu_s": log["cpu_s"], "params_total": log["params_total"], "terminal": log["terminal"],
                  "gate": gate_stats(d, cfg, sets)}


def main(root, out):
    with ProcessPoolExecutor(4) as ex:
        runs = dict(ex.map(one, [(root, n, c) for n, c in grid()]))
    cfgs = {}
    for n, c in grid():
        cfgs.setdefault(c["name"], c)
    rows = {}
    for n, c in cfgs.items():
        per = [runs[f"{n}_s{s}"] for s in SEEDS]
        done = all(per)
        rows[n] = {"cand": c["cand"], "h": c["h"], "lr": c["lr"], "complete": done, "seeds": per,
                   "both_meet": done and all(p["match"] and p["meets"] for p in per),
                   "composite": float(np.mean([min(p["metrics"][k] for k in THRESH) for p in per])) if done else None}
    best = lambda cand: max((n for n, r in rows.items() if r["cand"] == cand and r["complete"]),
                            key=lambda n: rows[n]["composite"])
    sel = lambda n: all(p["gate"][s]["record"] >= 0.9 and p["gate"][s]["query"] <= 0.1
                        for p in rows[n]["seeds"] for s in ("id/d8/K5", "newid/d8/K5"))
    anym = lambda cand: any(r["both_meet"] for r in rows.values() if r["cand"] == cand)
    P = [p for p in runs.values() if p]
    l2 = json.loads(Path("e1/results/l2_exploration_summary.json").read_text())["rows"]
    res = {"trainings_complete": len(P), "cpu_s": sum(p["cpu_s"] for p in P), "all_verified": all(p["match"] for p in P),
           "all_completed": all(p["terminal"] == "COMPLETED" for p in P),
           "X5-a": anym("RL"), "X5-b": anym("RG") and not anym("RK"),
           "X5-c": sel(best("RL")) and sel(best("RG")), "best": {c: best(c) for c in ("RL", "RG", "RK")},
           "rows": rows, "reference_L2_R": {n: {"composite": r["composite"], "both_meet": r["both_meet"]}
                                            for n, r in l2.items() if n.startswith("R_H")}}
    Path(out).write_text(json.dumps(res, indent=1))
    f = lambda xs: "/".join(f"{x:.3f}" for x in xs)
    for n, r in rows.items():
        m = [p["metrics"] for p in r["seeds"]]
        g = lambda k: f([x[k] for x in m])
        gs = " ".join(f"{s.split('/')[0]} rec {p['gate'][s]['record']:.2f} qry {p['gate'][s]['query']:.2f}"
                      for p in r["seeds"] if p["gate"] for s in ("id/d8/K5", "newid/d8/K5"))
        print(f"{n:18s} id d8 {g('id_d8')} new d6 {g('newid_d6')} d8 {g('newid_d8')} | par d6 {g('parity_d6')} "
              f"d7 {g('parity_d7')} d8 {g('parity_d8')} | early {g('pair_early')} | comp {r['composite']:.3f} "
              f"{'MEET' if r['both_meet'] else ''} | {gs}")
        for s, p in zip(SEEDS, r["seeds"]):
            if p["failed"]:
                print("    ", s, {k: round(p["metrics"][k], 3) for k in p["failed"]})
    print({k: v for k, v in res.items() if k not in ("rows",)})


if __name__ == "__main__":
    main(*sys.argv[1:3])
