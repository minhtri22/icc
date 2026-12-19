"""E1 V02 summary: independent re-score of V02 runs and prereg V02 §5 selection over V01+V02 configurations."""
import json
import sys
from collections import defaultdict
from pathlib import Path

from .verify import check_run

KEYS = ["id", "newid", "longk/K6", "longk/K8", "pair_irr", "pair_ser", "pair_relabel", "pair_sel", "pair_swap",
        "composite"]
CFG_KEYS = ("candidate", "pe", "shared_q", "tied", "freeze_id", "lr", "steps")


def collect(root):
    root = Path(root)
    ledger = json.loads((root / "ledger.json").read_text())
    rows = []
    for rec in ledger["runs"]:
        d = root / rec["run"]
        log = json.loads((d / "run.json").read_text())
        cfg = log["config"]
        norm = {k: cfg[k] for k in CFG_KEYS if k in cfg}
        if norm["candidate"] == "C2":
            norm.setdefault("shared_q", True)
            norm.setdefault("tied", False)
            norm.setdefault("freeze_id", False)
        rows.append({"run": rec["run"], "status": log["terminal"], "cfg": json.dumps(norm, sort_keys=True),
                     "params": log["params"], "wall_s": round(log["wall_s"], 1),
                     "verify_match": check_run(d, "dev")["match"],
                     **{k: log["final_dev"][k] for k in KEYS}})
    return ledger, rows


def main(v01_root, v02_root, out_json):
    _, rows1 = collect(v01_root)
    ledger2, rows2 = collect(v02_root)
    by_cfg = defaultdict(list)
    for r in rows1 + rows2:
        by_cfg[r["cfg"]].append(r)
    means = {k: {"n": len(rs), "params": rs[0]["params"], **{m: sum(r[m] for r in rs) / len(rs) for m in KEYS}}
             for k, rs in by_cfg.items()}
    selection = {}
    for cand in ("C0", "C1", "C2"):
        opts = [(k, m) for k, m in means.items() if json.loads(k)["candidate"] == cand and m["n"] == 2]
        best = max(opts, key=lambda km: (km[1]["composite"], -json.loads(km[0])["steps"], -km[1]["params"]))
        selection[cand] = {"cfg": json.loads(best[0]), "mean_dev": best[1]}
    out = {"v02_spent_cpu_s": ledger2["spent_s"], "v02_cap_cpu_s": ledger2["cap_cpu_s"],
           "v02_all_verified": all(r["verify_match"] for r in rows2), "v02_runs": rows2,
           "config_means_v01_v02": means, "selection_for_confirmation_v02": selection}
    Path(out_json).write_text(json.dumps(out, indent=1))
    for c, s in selection.items():
        print(c, json.dumps(s["cfg"]), "composite", round(s["mean_dev"]["composite"], 4))
    print("v02 spent h", ledger2["spent_s"] / 3600, "verified", out["v02_all_verified"])


if __name__ == "__main__":
    main(*sys.argv[1:4])
