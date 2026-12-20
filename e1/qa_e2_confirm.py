"""Author self-QA of the E2 confirmation (not independent acceptance).

python -B -m e1.qa_e2_confirm <confirm_root> <test_seed_file> <out_json>
Checks: locked configs, ledger, verifier, step-0 acquisition, checkpoint reload -> stored TEST logits bitwise,
TEST pool contract, TEST/DEV episode disjointness, per-operator TEST accuracy (operator-prior baseline)."""
import json
import sys
from pathlib import Path

import numpy as np
import torch

from . import bench, models
from .confirm_e2 import plan
from .run import run_sets
from .verify import check_run


def per_op(tok_by_k, pred_by_k):
    acc = {o: [] for o in range(4)}
    for t, p in zip(tok_by_k, pred_by_k):
        K = (t.shape[1] - 6) // 2
        for n in range(len(t)):
            val = {t[n, 1 + 2 * r]: t[n, 2 + 2 * r] - bench.V_TOK[0] for r in range(K)}
            o, i, j = t[n, 2 + 2 * K] - bench.Q_TOK[0], t[n, 3 + 2 * K], t[n, 4 + 2 * K]
            acc[o].append(p[n] == bench.TABLES[o][2 * val[i] + val[j]])
    return {int(o): float(np.mean(v)) for o, v in acc.items()}


def main(root, seed_file, out):
    torch.set_num_threads(1)
    root = Path(root)
    ledger = json.loads((root / "ledger.json").read_text())
    test = bench.eval_sets("test", Path(seed_file).read_text().strip(), "E2")
    dev = bench.eval_sets("dev")
    res = {"runs": {}}
    # pool contract (prereg §2 / bench): ID and pair sets use 0-23 only; NEWID queries 28-31, other records 0-23
    pool = {}
    for name, ep in test.items():
        ids = ep.ids  # identity indices 0-31 (tokens are ID0 + index)
        r = np.arange(ep.n)
        qi, qj = ids[r, ep.li], ids[r, ep.ri]
        others = ids.copy()
        others[r, ep.li] = -1
        others[r, ep.ri] = -1
        others = others[others >= 0]
        if name.startswith("newid"):
            ok = np.isin(qi, bench.TEST_NEW_POOL).all() and np.isin(qj, bench.TEST_NEW_POOL).all() \
                and np.isin(others, bench.TRAIN_POOL).all()
        else:
            ok = np.isin(ids, bench.TRAIN_POOL).all()
        pool[name] = bool(ok)
    res["pool_contract_ok"] = all(pool.values())
    res["pool_bad_sets"] = [k for k, v in pool.items() if not v]
    dev_rows = {tuple(row) for ep in dev.values() for row in ep.tokens()}
    res["test_dev_overlap_rows"] = sum(tuple(row) in dev_rows for ep in test.values() for row in ep.tokens())
    res["test_rows"] = sum(ep.n for ep in test.values())
    planned = {n: cfg for n, cfg, _ in plan()}
    status = {r["run"]: r["status"] for r in ledger["runs"]}
    for n, cfg in planned.items():
        d = root / n
        log = json.loads((d / "run.json").read_text())
        v = check_run(d, "test")
        m = models.build(log["config"]).to(torch.float32)
        m.load_state_dict(torch.load(d / "final.pt"))
        torch.set_default_dtype(torch.float32)
        again = run_sets(m, test, torch.float32)
        raw = np.load(d / "test_raw.npz")
        bitwise = all(np.array_equal(raw[f"{k}|logits"], again[k][1]) and np.array_equal(raw[f"{k}|tok"], again[k][0])
                      for k in again)
        ids_k = [f"id/K{K}" for K in bench.TRAIN_K]
        res["runs"][n] = {
            "status": status[n], "config_locked": log["config"] == cfg, "terminal": log["terminal"],
            "verifier_match": v["match"], "step0_test_id": log["curve"][0]["test"]["id"],
            "reload_bitwise": bool(bitwise), "params": log["params"], "trainable": log["trainable"],
            "per_op_test_id": per_op([raw[f"{k}|tok"] for k in ids_k], [raw[f"{k}|logits"].argmax(1) for k in ids_k]),
            "wall_s": log["wall_s"],
        }
    rr = res["runs"].values()
    # informational: ID/pair sets of DEV and TEST are drawn i.i.d. from the same TRAIN-pool distribution (as is the
    # TRAIN stream); prereg claims no DEV/TEST disjointness there, and DEV never feeds training
    res["all_ok"] = bool(res["pool_contract_ok"]
                         and all(r["status"] == "COMPLETED" and r["config_locked"] and r["verifier_match"]
                                 and r["reload_bitwise"] and r["step0_test_id"] < 0.90 for r in rr))
    Path(out).write_text(json.dumps(res, indent=1))
    for n, r in res["runs"].items():
        print(n, r["config_locked"], r["verifier_match"], r["reload_bitwise"], round(r["step0_test_id"], 3),
              {o: round(a, 3) for o, a in r["per_op_test_id"].items()})
    print("pool", res["pool_contract_ok"], res["pool_bad_sets"], "overlap", res["test_dev_overlap_rows"], "/",
          res["test_rows"], "ALL_OK", res["all_ok"])


if __name__ == "__main__":
    main(*sys.argv[1:4])
