"""X1 summary: independent re-score, prereg X1 §4 rule, per-operator accuracy.
python -B -m e1.summarize_x1 <root> <out_json>"""
import json
import sys
from pathlib import Path

import numpy as np

from .qa_e2_confirm import per_op
from .verify import THRESH, check_run
from .x1_hebb import ARMS, configs

SEEDS = (1001, 1002)


def main(root, out):
    root = Path(root)
    rows = {}
    for name, cfg in configs():
        per = []
        for s in SEEDS:
            d = root / f"{name}_s{s}"
            log, v = json.loads((d / "run.json").read_text()), check_run(d, "dev")
            z = np.load(d / "dev_raw.npz")
            ks = [f"id/K{K}" for K in (3, 4, 5)]
            per.append({"verify": v["match"], "metrics": v["metrics"], "step0_id": log["step0_dev"]["id"],
                        "meets": bool(v["meets_thresholds"] and log["step0_dev"]["id"] < 0.90),
                        "per_op": per_op([z[f"{k}|tok"] for k in ks], [z[f"{k}|logits"].argmax(1) for k in ks])})
        rows[name] = {**cfg, "total": log["params_total"], "learned": log["learned"], "seeds": per,
                      "both_meet": all(p["meets"] for p in per),
                      "composite": float(np.mean([min(p["metrics"][k] for k in THRESH) for p in per]))}
    ledgers = [json.loads(p.read_text()) for p in sorted(root.glob("ledger_*.json"))]
    best = {a: max((n for n in rows if rows[n]["arm"] == a), key=lambda n: rows[n]["composite"]) for a in ARMS}
    met = {a: sorted(n for n in rows if rows[n]["arm"] == a and rows[n]["both_meet"]) for a in ARMS}
    controls = [p["metrics"]["id"] for r in rows.values() if r["arm"] in ("F_untied", "F_linear", "F_nostore")
                for p in r["seeds"]]
    res = {"cpu_s": sum(x["cpu_s"] for x in ledgers), "trainings": sum(x["configs"] for x in ledgers),
           "all_verified": all(p["verify"] for r in rows.values() for p in r["seeds"]),
           "best": best, "configs_meeting": met,
           "X1-a": bool(met["F"]), "X1-b": not (met["N"] or met["N_on"]), "X1-c": max(controls) < 0.90, "rows": rows}
    Path(out).write_text(json.dumps(res, indent=1))
    for n, r in sorted(rows.items(), key=lambda kv: (ARMS.index(kv[1]["arm"]), -kv[1]["composite"])):
        m = [p["metrics"] for p in r["seeds"]]
        f = lambda k: "/".join(f"{x[k]:.3f}" for x in m)
        print(f"{n:20s} id {f('id')} new {f('newid')} K6 {f('longk/K6')} K8 {f('longk/K8')} sel {f('pair_sel')} "
              f"swap {f('pair_swap')} minpair {min(x[k] for x in m for k in x if k.startswith('pair')):.3f} "
              f"meet {r['both_meet']}")
    print({k: res[k] for k in ("cpu_s", "trainings", "all_verified", "best", "X1-a", "X1-b", "X1-c")})
    for a in ARMS:
        print(a, [{o: round(x, 3) for o, x in p["per_op"].items()} for p in rows[best[a]]["seeds"]])


if __name__ == "__main__":
    main(*sys.argv[1:3])
