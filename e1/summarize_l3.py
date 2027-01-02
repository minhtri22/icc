"""L3 summary and adjudication against the pre-locked stop rule (docs/ICC_F5_L3_PREREG_V01_VI.md §6).
python -B -m e1.summarize_l3 <root> <out_json>"""
import json
import sys
from pathlib import Path

import numpy as np

from .campaign_l3 import ARMS, LRS, SEEDS, name
from .l3_verify import DS, GROUPS, KS, check_run


def points(arm, log=None):
    """Evidence points: the final one plus every intermediate checkpoint the run's own locked config asked for."""
    c = log["config"] if log else ARMS[arm]
    return ["final"] + [f"step{n}" for n in c.get("eval_at", ())]


def main(root, out_json):
    root = Path(root)
    status = {j["name"]: j["status"] for j in json.loads((root / "ledger.json").read_text())["jobs"]}
    rows, verified, cpu = {}, True, 0.0
    for arm in ARMS:
        for lr in LRS:
            n, seeds = name(arm, lr), {}
            for s in SEEDS:
                d = root / f"{n}_s{s}"
                if status.get(d.name) != "COMPLETED":
                    seeds[s] = {"status": status.get(d.name, "MISSING")}
                    continue
                log = json.loads((d / "run.json").read_text())
                cpu += log["cpu_s"]
                pts = {}
                for p in points(arm, log):
                    v = check_run(d if p == "final" else d / p, "dev")
                    verified &= v["match"]
                    pts[p] = {k: v[k] for k in ("match", "meets16", "meets32", "failed16", "failed32", "composite16",
                                                "metrics")}
                seeds[s] = {"status": "COMPLETED", "terminal": log["terminal"], "cpu_s": log["cpu_s"],
                            "train_acc_last200": log["train_acc_last200"], "trainable": log["trainable"],
                            "points": pts}
            done = all(x["status"] == "COMPLETED" and x["terminal"] == "COMPLETED" for x in seeds.values())
            pn = next((list(x["points"]) for x in seeds.values() if "points" in x), points(arm))
            at = lambda p, key: done and all(x["points"][p][key] and x["points"][p]["match"] for x in seeds.values())
            rows[n] = {"arm": arm, "lr": lr, "complete": done,
                       "meets16": any(at(p, "meets16") for p in pn),
                       "meets32": any(at(p, "meets32") for p in pn),
                       "meets16_at": [p for p in pn if at(p, "meets16")],
                       "composite16": {p: float(np.mean([x["points"][p]["composite16"] for x in seeds.values()]))
                                       for p in pn} if done else None,
                       "seeds": seeds}
    passes = {a: any(r["meets16"] for r in rows.values() if r["arm"] == a) for a in ARMS}
    best = {}
    for a in ARMS:                                  # representative lr: highest mean final composite16, ties first lr
        ok = [lr for lr in LRS if rows[name(a, lr)]["complete"]]
        best[a] = max(ok, key=lambda lr: (rows[name(a, lr)]["composite16"]["final"], -LRS.index(lr))) if ok else None
    profile = {}
    for a, lr in best.items():                      # descriptive: per K, mean over seeds of each group's min over D
        if lr is None:
            continue
        sd = rows[name(a, lr)]["seeds"].values()
        profile[a] = {f"K{K}": {g: round(float(np.mean([min(x["points"]["final"]["metrics"][f"{g}_d{D}_K{K}"]
                                                             for D in DS) for x in sd])), 4) for g in GROUPS}
                      for K in KS}
    outcome = "A" if passes["RA"] else "B" if passes["RG"] else "C" if passes["RS"] else "D"
    res = {"runs_completed": sum(x.get("status") == "COMPLETED" for r in rows.values() for x in r["seeds"].values()),
           "cpu_s": cpu, "all_verified": verified, "passes_L3_H16": passes, "representative_lr": best,
           "L3-a (RA fails L3-H16)": not passes["RA"],
           "L3-b (RG fails L3-H16)": not passes["RG"],
           "L3-c (RS meets L3-H16)": passes["RS"],
           "L3-d (no configuration meets L3-H32)": not any(r["meets32"] for r in rows.values()),
           "outcome": outcome, "profile_final_min_over_D": profile, "rows": rows}
    Path(out_json).write_text(json.dumps(res, indent=1))
    print({k: v for k, v in res.items() if k not in ("rows", "profile_final_min_over_D")})
    for a, p in profile.items():
        print(a, f"lr {best[a]:g}", p)
    for n, r in rows.items():
        if not r["complete"]:
            print(f"{n:12s} incomplete", {s: x.get("status") for s, x in r["seeds"].items()})
            continue
        print(f"{n:12s} meets16 {r['meets16']!s:5s} {r['meets16_at']} meets32 {r['meets32']!s:5s} composite16",
              {p: round(c, 4) for p, c in r["composite16"].items()}, "| train",
              "/".join(f"{x['train_acc_last200']:.3f}" for x in r["seeds"].values()))


if __name__ == "__main__":
    main(*sys.argv[1:3])
