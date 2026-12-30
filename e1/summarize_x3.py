"""X3 summary: independent re-score, logit and capture reproduction, prereg X3 §4 rule.
python -B -m e1.summarize_x3 <root> <out_json>"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from . import bench
from .verify import THRESH, check_run
from .x3_stress import CONDS, Stress, Surface, configs, evaluate, render_sets


def one(args):
    root, (c, r) = Path(args[0]), args[1]
    rendered, rows = render_sets(bench.eval_sets("dev"), Surface(c, r)), {}
    for name, cfg in configs(c, r).items():
        per = []
        for s in (1001, 1002):
            d = root / f"{name}_s{s}"
            v, log = check_run(d, "dev"), json.loads((d / "run.json").read_text())
            raw, st, m = np.load(d / "dev_raw.npz"), np.load(d / "final.npz"), Stress(seed=s, **cfg)
            for k in st.files:
                setattr(m, k, st[k])
            diff = max(float(np.abs(raw[f"{k}|logits"] - lg).max()) for k, (_, lg, _) in evaluate(m, rendered).items())
            per.append({"verify": v["match"], "meets": v["meets_thresholds"], "metrics": v["metrics"],
                        "reload_max_diff": diff, "capture_match": m.capture() == log["capture"],
                        "capture": log["capture"]})
        rows[name] = {**cfg, "total": log["params_total"], "seeds": per, "both_meet": all(p["meets"] for p in per),
                      "composite": float(np.mean([min(p["metrics"][k] for k in THRESH) for p in per]))}
    return rows


def main(root, out):
    rows = {}
    with ProcessPoolExecutor(4) as ex:
        for x in ex.map(one, [(root, cr) for cr in CONDS]):
            rows.update(x)
    led = [json.loads(p.read_text()) for p in Path(root).glob("ledger_*.json")]
    sel = lambda **q: [r for r in rows.values() if all(r[k] == v for k, v in q.items())]
    met = lambda **q: any(r["both_meet"] for r in sel(**q))
    cap = lambda keys, **q: [p["capture"][k] for r in sel(**q) for p in r["seeds"] for k in keys]
    ALL, BIT = ("right", "left", "op"), ("right", "left")
    res = {"cpu_s": sum(x["cpu_s"] for x in led), "fits": sum(x["trainings"] for x in led),
           "all_verified": all(p["verify"] and p["capture_match"] for r in rows.values() for p in r["seeds"]),
           "max_reload_diff": max(p["reload_max_diff"] for r in rows.values() for p in r["seeds"]),
           "X3-a": met(arm="S", c=1, r=0, p=8),
           "X3-b": all(not met(arm="S", r=r, p=8) and max(cap(("op",), arm="S", r=r, p=8)) < 0.2 for r in (6, 8))
           and all(met(arm="O", c=1, r=r, p=8) for r in (0, 2, 4, 6, 8)),
           "X3-c": all(not met(arm="S", c=c, p=8) and max(cap(BIT, arm="S", c=c, p=8)) < 0.5 for c in (4, 8)),
           "X3-d": min(min(cap(ALL, arm="S", c=1, r=r, p=16)) for r in (0, 2, 4, 6, 8)) >= 0.9
           and min(cap(ALL, arm="S", c=4, p=32)) >= 0.9, "rows": rows}
    Path(out).write_text(json.dumps(res, indent=1))
    for n, r in rows.items():
        f = lambda k: "/".join(f"{p['metrics'][k]:.3f}" for p in r["seeds"])
        g = lambda k: "/".join(f"{p['capture'][k]:.2f}" for p in r["seeds"])
        print(f"{n:18s} id {f('id')} new {f('newid')} K8 {f('longk/K8')} comp {r['composite']:.3f} "
              f"cap R {g('right')} L {g('left')} op {g('op')} {'MEET' if r['both_meet'] else ''}")
    print({k: v for k, v in res.items() if k != "rows"})


if __name__ == "__main__":
    main(*sys.argv[1:3])
