"""X4 summary: independent re-score, logit reproduction, prereg X4 §3 rule, side by side with X3-S.
python -B -m e1.summarize_x4 <root> <out_json>"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from . import bench
from .verify import THRESH, check_run
from .x3_stress import Stress, Surface, evaluate, render_sets
from .x4_backprop import CONDS, configs


def one(args):
    root, (c, r) = Path(args[0]), args[1]
    rendered, rows = render_sets(bench.eval_sets("dev"), Surface(c, r)), {}
    for name, cfg in configs(c, r).items():
        per = []
        for s in (1001, 1002):
            d = root / f"{name}_s{s}"
            v, log = check_run(d, "dev"), json.loads((d / "run.json").read_text())
            raw, st, m = np.load(d / "dev_raw.npz"), np.load(d / "final.npz"), Stress("S", c, r, cfg["p"], 1.0, s)
            init = {k: getattr(m, k) for k in ("R2", "b2")}
            fixed_ok = cfg["arm"] == "B_all" or all(np.array_equal(init[k], st[k]) for k in init)
            for k in st.files:
                setattr(m, k, st[k])
            diff = max(float(np.abs(raw[f"{k}|logits"] - lg).max()) for k, (_, lg, _) in evaluate(m, rendered).items())
            per.append({"verify": v["match"], "meets": v["meets_thresholds"], "metrics": v["metrics"],
                        "reload_max_diff": diff, "fixed_expansion_ok": fixed_ok, "capture": log["capture"]})
        rows[name] = {**cfg, "total": log["params_total"], "seeds": per, "both_meet": all(p["meets"] for p in per),
                      "composite": float(np.mean([min(p["metrics"][k] for k in THRESH) for p in per]))}
    return rows


def main(root, out):
    rows = {}
    with ProcessPoolExecutor(4) as ex:
        for x in ex.map(one, [(root, cr) for cr in CONDS]):
            rows.update(x)
    x3 = json.loads(Path("e1/results/x3_exploration_summary.json").read_text())["rows"].values()
    led = [json.loads(p.read_text()) for p in Path(root).glob("ledger_*.json")]
    table = {}
    for c, r in CONDS:
        pick = lambda src, arm: max((x for x in src if (x["arm"], x["c"], x["r"]) == (arm, c, r)),
                                    key=lambda x: x["composite"])
        n = lambda arm: [x["both_meet"] for x in rows.values() if (x["arm"], x["c"], x["r"]) == (arm, c, r)]
        table[f"c{c}_r{r}"] = {a: {"meeting": f"{sum(n(a))}/{len(n(a))}" if a != "S" else None, "p": b["p"],
                                   "lr": b["lr"], "total": b["total"],
                                   **{k: [p["metrics"][k] for p in b["seeds"]] for k in THRESH}}
                               for a, b in (("S", pick(x3, "S")), ("B_sel", pick(rows.values(), "B_sel")),
                                            ("B_all", pick(rows.values(), "B_all")))}
    ok = lambda arm: all(any(x["both_meet"] for x in rows.values() if (x["arm"], x["c"], x["r"]) == (arm, c, r))
                         for c, r in CONDS)
    P = [p for r in rows.values() for p in r["seeds"]]
    res = {"cpu_s": sum(x["cpu_s"] for x in led), "fits": sum(x["trainings"] for x in led),
           "all_verified": all(p["verify"] and p["fixed_expansion_ok"] for p in P),
           "max_reload_diff": max(p["reload_max_diff"] for p in P), "X4-a": ok("B_sel"), "X4-b": ok("B_all"),
           "table": table, "rows": rows}
    Path(out).write_text(json.dumps(res, indent=1))
    f = lambda v: "/".join(f"{x:.3f}" for x in v)
    for n, r in rows.items():
        m = [p["metrics"] for p in r["seeds"]]
        lo = min(x[k] for x in m for k in x if k.startswith("pair"))
        print(f"{n:24s} id {f([x['id'] for x in m])} new {f([x['newid'] for x in m])} K8 "
              f"{f([x['longk/K8'] for x in m])} minpair {lo:.3f} {'MEET' if r['both_meet'] else ''}")
    for k, t in table.items():
        print(k, {a: (b["meeting"], f"p{b['p']}", b["total"], "id " + f(b["id"]), "new " + f(b["newid"]),
                      "K8 " + f(b["longk/K8"])) for a, b in t.items()})
    print({k: v for k, v in res.items() if k not in ("rows", "table")})


if __name__ == "__main__":
    main(*sys.argv[1:3])
