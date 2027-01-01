"""X6 summary and adjudication against the pre-locked stop rule (docs/ICC_F5_X6_PREREG_V01_VI.md §5).
python -B -m e1.summarize_x6 <root> <out_json>"""
import json
import sys
from pathlib import Path

import numpy as np

from .campaign_x6 import BASE, LRS, SEEDS, name
from .l2_verify import THRESH, check_run

KEYS = ("id_d8", "newid_d4", "newid_d8", "parity_d4", "parity_d5", "parity_d6", "parity_d8", "pair_early", "longk_K8",
        "L1/newid")


def main(root, out_json):
    root = Path(root)
    led = json.loads((root / "ledger.json").read_text())
    status = {j["name"]: j["status"] for j in led["jobs"]}
    sel = led["selection"]
    configs = [(f, "learned", lr, 1) for f in ("T", "GLA", "RA") for lr in LRS[f]]
    configs += [(f, "fixed", sel[f]["best_lr"], 2) for f in ("T", "GLA", "RA") if sel[f]["best_lr"] is not None]
    rows, verified, runs = {}, True, 0
    for fam, emb, lr, stage in configs:
        n, seeds = name(fam, emb, lr), {}
        for s in SEEDS:
            d = root / f"{n}_s{s}"
            if status.get(d.name) != "COMPLETED":
                seeds[s] = {"status": status.get(d.name, "MISSING")}
                continue
            runs += 1
            ck = {}
            for tag, sub in (("20k", d), ("10k", d / f"step{BASE['eval_at'][0]}")):
                v = check_run(sub, "dev")
                verified &= v["match"]
                ck[tag] = {"match": v["match"], "meets": v["meets"], "failed": v["failed"],
                           "composite": min(v["metrics"][k] for k in THRESH),
                           "key": {k: v["metrics"][k] for k in KEYS}}
            log = json.loads((d / "run.json").read_text())
            seeds[s] = {"status": "COMPLETED", "terminal": log["terminal"], "cpu_s": log["cpu_s"],
                        "train_acc_last200": log["train_acc_last200"], "trainable": log["trainable"], **ck}
        done = all(x["status"] == "COMPLETED" for x in seeds.values())
        meets = lambda tag: done and all(x[tag]["meets"] and x[tag]["match"] and x["terminal"] == "COMPLETED"
                                         for x in seeds.values())
        rows[n] = {"family": fam, "emb": emb, "lr": lr, "stage": stage, "complete": done, "meets_20k": meets("20k"),
                   "meets_10k": meets("10k"),
                   "composite_20k": float(np.mean([x["20k"]["composite"] for x in seeds.values()])) if done else None,
                   "seeds": seeds}
    met = lambda pred: any(r["meets_20k"] for r in rows.values() if pred(r))
    outcome = ("A" if met(lambda r: r["stage"] == 1) else "B" if met(lambda r: r["stage"] == 2) else "C")
    res = {"runs_completed": runs, "cpu_s": sum(x.get("cpu_s", 0) for r in rows.values() for x in r["seeds"].values()),
           "all_verified": verified, "selection": sel,
           "X6-a (no T configuration meets L2-H)": not met(lambda r: r["family"] == "T"),
           "X6-b (no GLA configuration meets L2-H)": not met(lambda r: r["family"] == "GLA"),
           "X6-c (some RA configuration meets L2-H)": met(lambda r: r["family"] == "RA"),
           "outcome": outcome, "rows": rows}
    Path(out_json).write_text(json.dumps(res, indent=1))
    print({k: v for k, v in res.items() if k not in ("rows",)})
    for n, r in rows.items():
        if not r["complete"]:
            print(f"{n:22s} incomplete", {s: x["status"] for s, x in r["seeds"].items()})
            continue
        print(f"{n:22s} st{r['stage']} meets20k {r['meets_20k']!s:5s} meets10k {r['meets_10k']!s:5s} "
              f"comp {r['composite_20k']:.3f} |", " ".join(
                  f"{k}={'/'.join(f'{x['20k']['key'][k]:.3f}' for x in r['seeds'].values())}" for k in KEYS),
              "| train", "/".join(f"{x['train_acc_last200']:.3f}" for x in r["seeds"].values()))


if __name__ == "__main__":
    main(*sys.argv[1:3])
