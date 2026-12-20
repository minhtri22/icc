"""E2 exploration summary: independent re-score and prereg E2 §4 selection (C2-min reuses E1 V01/V02 runs)."""
import json
import sys
from collections import defaultdict
from pathlib import Path

from .verify import THRESH, check_run

V01 = Path("D:/WORK/RESEARCH/ICC/diagnostics/ICC_F5_E1_EXPLORATION_V01")
V02 = Path("D:/WORK/RESEARCH/ICC/diagnostics/ICC_F5_E1_EXPLORATION_V02")
KEYS = list(THRESH) + ["composite"]
REUSED = {  # prereg E2 §3: same seeds 1001/1002, lr 1e-2, 3000 steps
    "tied+freeze+routed": [V02 / f"C2_lr0.01_s{s}_tiedTrue_freeze_idTrue_n3000" for s in (1001, 1002)],
    "tied+routed": [V02 / f"C2_lr0.01_s{s}_tiedTrue_n3000" for s in (1001, 1002)],
    "freeze+routed": [V02 / f"C2_shared_qFalse_lr0.01_s{s}_freeze_idTrue_n3000" for s in (1001, 1002)],
    "routed": [V01 / f"C2_shared_qFalse_lr0.01_s{s}" for s in (1001, 1002)],
}
NEW_A = {"tied+freeze": "A_tied_freeze_mlp", "tied": "A_tied_mlp", "freeze": "A_freeze_mlp", "": "A_mlp",
         "tied+freeze+routed+cosine": "A_tied_freeze_routed_cos", "tied+routed+cosine": "A_tied_routed_cos"}


def row(d):
    log = json.loads((d / "run.json").read_text())
    v = check_run(d, "dev")
    return {"run": d.name, "params": log["params"], "wall_s": log["wall_s"], "verify": v["match"],
            "meets": v["meets_thresholds"], **{k: log["final_dev"][k] for k in KEYS}}


def agg(rows):
    return {"n": len(rows), "params": rows[0]["params"], "both_meet": all(r["meets"] for r in rows),
            "verify": all(r["verify"] for r in rows), **{k: sum(r[k] for r in rows) / len(rows) for k in KEYS},
            "per_seed_newid": [r["newid"] for r in rows], "runs": [r["run"] for r in rows]}


def main(root, out):
    root = Path(root)
    ledger = json.loads((root / "ledger.json").read_text())
    sup = root / "ledger_supplement.json"  # Owner decision 2026-12-20: 7-run supplement, same root
    if sup.exists():
        extra = json.loads(sup.read_text())
        new = {r["run"]: {**r, "supplement": True} for r in extra["runs"]}
        ledger["runs"] = [new.get(r["run"], r) for r in ledger["runs"]]
        ledger["supplement"] = {k: v for k, v in extra.items() if k != "runs"}
        ledger["spent_s"] += extra["spent_s"]
        ledger["cap_cpu_s"] += extra["cap_cpu_s"]
    status = {r["run"]: r["status"] for r in ledger["runs"]}
    groups = defaultdict(list)
    for name, ds in REUSED.items():
        groups[("C2", name)] = [row(d) for d in ds]
    for comp, prefix in NEW_A.items():
        groups[("C2", comp)] = [row(root / f"{prefix}_s{s}") for s in (1001, 1002)
                                if status.get(f"{prefix}_s{s}") == "COMPLETED"]
    for r in ledger["runs"]:
        if r["part"] in "BCD" and r["status"] == "COMPLETED":
            cfg = json.loads((root / r["run"] / "run.json").read_text())["config"]
            key = r["run"].rsplit("_s", 1)[0]
            groups[({"B": "C2N", "C": "C3", "D": "C0fair"}[r["part"]], key)].append(row(root / r["run"]))
    table = {f"{c}|{k}": agg(v) for (c, k), v in groups.items() if v}
    sel = {}
    # C2-min: fewest components among subsets of {tied, freeze, routed} (no cosine) with both seeds meeting L1
    c2 = [(k, a) for k, a in table.items() if k.startswith("C2|") and "cosine" not in k and a["n"] == 2
          and a["both_meet"]]
    ncomp = lambda k: len([x for x in k.split("|")[1].split("+") if x])
    best = min(c2, key=lambda ka: (ncomp(ka[0]), -ka[1]["composite"], ka[1]["params"]))
    sel["C2-min"] = {"key": best[0], "components": ncomp(best[0]), **best[1]}
    # determinate iff every non-cosine subset with <= components is either fully run or already fails a run seed
    sel["C2-min"]["determinate"] = all(a["n"] == 2 or not a["both_meet"] for k, a in table.items()
                                       if k.startswith("C2|") and "cosine" not in k
                                       and ncomp(k) <= sel["C2-min"]["components"])
    expected = {"C2N": 3, "C3": 2, "C0fair": 1}  # prereg E2 §3 grid: configs per candidate, 2 seeds each
    for cand in ("C2N", "C3", "C0fair"):
        opts = [(k, a) for k, a in table.items() if k.startswith(cand + "|") and a["n"] == 2]
        if opts:
            steps = lambda k: json.loads((root / table[k]["runs"][0] / "run.json").read_text())["config"]["steps"]
            b = max(opts, key=lambda ka: (ka[1]["composite"], -steps(ka[0]), -ka[1]["params"]))
            sel[cand] = {"key": b[0], **b[1], "determinate": len(opts) == expected[cand]}
        else:
            sel[cand] = None
    res = {"spent_cpu_s": ledger["spent_s"], "cap_cpu_s": ledger["cap_cpu_s"], "ledger_status": status,
           "all_verified": all(a["verify"] for a in table.values()), "configs": table, "selection": sel}
    Path(out).write_text(json.dumps(res, indent=1))
    for k, a in sorted(table.items()):
        print(f"{k:42s} n={a['n']} p={a['params']:6d} newid={[round(x, 3) for x in a['per_seed_newid']]} "
              f"comp={a['composite']:.4f} meet={a['both_meet']} verify={a['verify']}")
    print("SELECTION", json.dumps({k: (v["key"], v["determinate"]) if v else None for k, v in sel.items()}))
    print("spent h", ledger["spent_s"] / 3600)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
