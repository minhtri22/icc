"""X2 summary: independent re-score, logit reproduction, prereg X2 §4 rule, slot energy of the Hebbian directions.
python -B -m e1.summarize_x2 <root> <out_json>"""
import json
import sys
from pathlib import Path

import numpy as np

from . import bench
from .qa_e2_confirm import per_op
from .verify import THRESH, check_run
from .x1_hebb import evaluate
from .x2_roles import build, configs

X1 = Path("D:/WORK/RESEARCH/ICC/diagnostics/ICC_F5_X1_EXPLORATION_V01")
SLOTS = [f"{k}[{t}]" for k in ("read", "raw") for t in ("OUT", "right", "left", "op")]


def main(root, out):
    root, sets, rows = Path(root), bench.eval_sets("dev"), {}
    cfgs = configs() + [(f"N_ridge_m{m}", dict(arm="N_ridge", d=32, m=m)) for m in (300, 1200, 4800)]
    for name, cfg in cfgs:
        per = []
        for s in (1001, 1002):
            d = root / f"{name}_s{s}"
            v, log, raw, st = check_run(d, "dev"), json.loads((d / "run.json").read_text()), np.load(d / "dev_raw.npz"), \
                np.load(d / "final.npz")
            m = build(cfg, s)
            for k in st.files:
                setattr(m, k, st[k])
            diff = max(float(np.abs(raw[f"{k}|logits"] - lg).max()) for k, (_, lg, _) in evaluate(m, sets).items())
            ks = [f"id/K{K}" for K in bench.TRAIN_K]
            r = {"verify": v["match"], "meets": v["meets_thresholds"], "metrics": v["metrics"], "reload_max_diff": diff,
                 "per_op": per_op([raw[f"{k}|tok"] for k in ks], [raw[f"{k}|logits"].argmax(1) for k in ks])}
            if "P" in st.files:
                e = (st["P"].reshape(cfg["p"], 8, cfg["d"]) ** 2).sum(2)
                r["slot_energy_top5"] = dict(zip(SLOTS, (e[:5].sum(0) / e[:5].sum()).round(3).tolist()))
            if name.startswith("N_m300"):
                x = np.load(X1 / f"N_on_d32_lr{cfg['lr']:g}_s{s}" / "dev_raw.npz")
                r["equals_X1_N_on"] = all(np.array_equal(x[k], raw[k]) for k in raw.files)
            per.append(r)
        rows[name] = {**cfg, "total": log["params_total"], "seeds": per, "both_meet": all(p["meets"] for p in per),
                      "composite": float(np.mean([min(p["metrics"][k] for k in THRESH) for p in per]))}
    led = [json.loads(p.read_text()) for p in root.glob("ledger_*.json")]
    met = lambda *a: [n for n in rows if rows[n]["arm"] in a and rows[n]["both_meet"]]
    res = {"cpu_s": sum(x["cpu_s"] for x in led), "fits": sum(x["trainings"] for x in led),
           "all_verified": all(p["verify"] for r in rows.values() for p in r["seeds"]),
           "max_reload_diff": max(p["reload_max_diff"] for r in rows.values() for p in r["seeds"]),
           "N_m300_equals_X1": all(p.get("equals_X1_N_on", True) for r in rows.values() for p in r["seeds"]),
           "meeting": {a: met(a) for a in ("N", "N_ridge", "S", "R", "S_untied")},
           "X2-a": not met("N"), "X2-b": bool(met("S")), "X2-c": not met("R", "S_untied"), "rows": rows}
    Path(out).write_text(json.dumps(res, indent=1))
    for n, r in rows.items():
        f = lambda k: "/".join(f"{p['metrics'][k]:.3f}" for p in r["seeds"])
        lo = min(p["metrics"][k] for p in r["seeds"] for k in THRESH if k.startswith("pair"))
        print(f"{n:22s} id {f('id')} new {f('newid')} K6 {f('longk/K6')} K8 {f('longk/K8')} minpair {lo:.3f} "
              f"xor {'/'.join(format(p['per_op'][1], '.3f') for p in r['seeds'])} meet {r['both_meet']} p={r['total']}")
    print({k: v for k, v in res.items() if k != "rows"})
    for n in ("S_d64_p8_lr30", "S_d64_p16_lr30", "R_d64_p16_lr30"):
        print(n, [p["slot_energy_top5"] for p in rows[n]["seeds"]])


if __name__ == "__main__":
    main(*sys.argv[1:3])
