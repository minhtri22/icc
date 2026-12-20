"""E2 confirmation driver and adjudicator (contract docs/ICC_F5_E2_CONFIRMATION_CONTRACT_V01_VI.md).

Usage (one TEST release, 0 retry):
  python -B -m e1.confirm_e2 plan
  python -B -m e1.confirm_e2 run <out_root> <test_seed_file>
  python -B -m e1.confirm_e2 adjudicate <out_root>
"""
import json
import sys
from pathlib import Path

from .confirm import _execute
from .verify import THRESH, check_run

SEEDS = (113, 227, 349)
CAP_CPU_S = 9 * 3600  # Owner decision 2026-12-20 (exploration report V01 §7)
BASE = {"batch": 128, "dtype": "float32", "split": "test", "round": "E2"}
# prereg E2 §4 selection, e1/results/e2_exploration_summary.json -> (config, steps, per-run cap s)
SELECTED = {
    "C2-min": ({"candidate": "C2", "tied": True, "head": "mlp", "lr": 1e-2}, 3000, 300),
    "C2N": ({"candidate": "C2N", "lr": 1e-3}, 10000, 700),
    "C3": ({"candidate": "C3", "frozen_emb": False, "tied_qk": True, "lr": 1e-3}, 20000, 5100),
    "C0fair": ({"candidate": "C0", "pe": "abs", "layers": 4, "d": 48, "ff": 96, "lr": 1e-3,
                "schedule": "warmup_cosine", "warmup": 500}, 20000, 6500),
}


def plan():
    items = []
    for cand, (cfg, steps, cap) in SELECTED.items():
        assert cfg is not None and cap is not None, f"{cand} not locked"
        for s in SEEDS:
            items.append((f"{cand}_s{s}", {**BASE, **cfg, "seed": s, "steps": steps, "eval_steps": [0, steps]}, cap))
    # longest first: with exploration-measured walls (loaded machine) every run launches within the 9 CPU-h cap;
    # shortest-first would starve one C0-fair seed through cap reservation (contract §4 replay)
    return sorted(items, key=lambda it: -it[2])


def run(root, seed_file):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=False)  # one release, no reuse of an existing root
    recs, spent, wall = _execute(root, plan(), seed_file, CAP_CPU_S)
    (root / "ledger.json").write_text(json.dumps({"dtype": "float32", "cap_cpu_s": CAP_CPU_S, "spent_s": spent,
                                                  "wall_s": wall, "runs": recs}, indent=1))


def adjudicate(root):
    root = Path(root)
    ledger = json.loads((root / "ledger.json").read_text())
    status = {r["run"]: r["status"] for r in ledger["runs"]}
    out = {"candidates": {}}
    for cand in SELECTED:
        seeds = {}
        for s in SEEDS:
            n = f"{cand}_s{s}"
            if status.get(n) != "COMPLETED":
                seeds[s] = {"verdict": "UNRESOLVED", "reason": status.get(n, "MISSING")}
                continue
            log = json.loads((root / n / "run.json").read_text())
            assert log["config"]["round"] == "E2" and log["config"]["split"] == "test"
            v = check_run(root / n, "test")
            step0_id = log["curve"][0]["test"]["id"]
            fails = [k for k, t in THRESH.items() if v["metrics"][k] < t]
            if step0_id >= 0.90:
                fails.append("acquisition_step0_id")
            verdict = "INVALID" if not v["match"] else ("PASS" if not fails else "FAIL")
            seeds[s] = {"verdict": verdict, "failed": fails, "step0_test_id": step0_id, "verifier_match": v["match"],
                        "metrics": v["metrics"]}
        vs = [x["verdict"] for x in seeds.values()]
        agg = ("INVALID" if "INVALID" in vs else "UNRESOLVED" if "UNRESOLVED" in vs
               else "FAIL_SCOPED" if "FAIL" in vs else "PASS_SCOPED")
        out["candidates"][cand] = {"L1": agg, "seeds": seeds}
    c = out["candidates"]

    def l1(cand):
        return "SUPPORTED" if c[cand]["L1"] == "PASS_SCOPED" else c[cand]["L1"]

    c0 = list(c["C0fair"]["seeds"].values())
    h2d = ("INVALID" if any(x["verdict"] == "INVALID" for x in c0)
           else "UNRESOLVED" if any(x["verdict"] == "UNRESOLVED" for x in c0)  # prereg §5: missing seed
           else "SUPPORTED" if any(x["metrics"]["newid"] < 0.95 for x in c0) else "NOT_SUPPORTED")
    out["hypotheses"] = {
        "H-E2a (C2-min, fewer components than full C2, L1 PASS)": l1("C2-min"),
        "H-E2b (C2-N L1 PASS)": l1("C2N"),
        "H-E2c (C3 L1 PASS)": l1("C3"),
        "H-E2d (C0-fair NEWID < .95 on >= 1 seed)": h2d,
    }
    out["spent_cpu_s"] = ledger["spent_s"]
    (root / "adjudication.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v["L1"] for k, v in c.items()}, indent=1), json.dumps(out["hypotheses"], indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "plan":
        for it in plan():
            print(it[0], it[2], json.dumps(it[1]))
        print("sum of caps", sum(it[2] for it in plan()), "total cap", CAP_CPU_S)
    elif sys.argv[1] == "run":
        run(*sys.argv[2:4])
    elif sys.argv[1] == "adjudicate":
        adjudicate(sys.argv[2])
