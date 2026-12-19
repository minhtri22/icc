"""Summarize E1 exploration: per-run final DEV metrics, independent re-score, prereg §5 selection rule."""
import json
import sys
from collections import defaultdict
from pathlib import Path

from .verify import check_run

KEYS = ["id", "newid", "longk/K6", "longk/K8", "pair_irr", "pair_ser", "pair_relabel", "pair_sel", "pair_swap",
        "composite"]


def main(root, out_json):
    root = Path(root)
    ledger = json.loads((root / "ledger.json").read_text())
    rows, by_cfg = [], defaultdict(list)
    for rec in ledger["runs"]:
        d = root / rec["run"]
        if rec["status"] != "COMPLETED":
            rows.append({"run": rec["run"], "status": rec["status"]})
            continue
        log = json.loads((d / "run.json").read_text())
        v = check_run(d, "dev")
        cfg = log["config"]
        key = json.dumps({k: cfg[k] for k in ("candidate", "pe", "shared_q", "lr") if k in cfg}, sort_keys=True)
        fin = log["final_dev"]
        row = {"run": rec["run"], "status": log["terminal"], "cfg": key, "params": log["params"],
               "wall_s": round(log["wall_s"], 1), "verify_match": v["match"],
               "step0_id": log["curve"][0]["dev"]["id"], **{k: fin[k] for k in KEYS},
               "curve_composite": [(c["step"], round(c["dev"]["composite"], 4)) for c in log["curve"]]}
        rows.append(row)
        by_cfg[key].append(row)
    cfg_mean = {}
    for key, rs in by_cfg.items():
        cfg_mean[key] = {"n": len(rs), "params": rs[0]["params"],
                         **{k: sum(r[k] for r in rs) / len(rs) for k in KEYS}}
    selection = {}
    for cand in ("C0", "C1", "C2"):
        opts = [(k, m) for k, m in cfg_mean.items() if json.loads(k)["candidate"] == cand and m["n"] == 2]
        if opts:
            best = max(opts, key=lambda km: (km[1]["composite"], -km[1]["params"]))
            selection[cand] = {"cfg": json.loads(best[0]), "mean_composite": best[1]["composite"]}
    out = {"spent_cpu_s": ledger["spent_s"], "cap_cpu_s": ledger["cap_cpu_s"],
           "campaign_wall_s": ledger.get("campaign_wall_s"), "all_verified": all(r.get("verify_match") for r in rows
                                                                                 if "verify_match" in r),
           "runs": rows, "config_means": cfg_mean, "selection_for_confirmation": selection}
    Path(out_json).write_text(json.dumps(out, indent=1))
    print(json.dumps({"selection": selection, "spent_cpu_h": ledger["spent_s"] / 3600,
                      "all_verified": out["all_verified"]}, indent=1))
    for key, m in sorted(cfg_mean.items()):
        print(key, " ".join(f"{k}={m[k]:.3f}" for k in KEYS))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
