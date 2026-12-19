"""E1 pre-run technical self-QA (prereg §7). Synthetic checks only; no training, no TEST access."""
import inspect
import json
import sys

import numpy as np
import torch

from . import bench, models, run


def main():
    res = {}
    dev = bench.eval_sets("dev")
    # 1. generator labels == independent oracle
    n_checked = 0
    for name, ep in dev.items():
        assert (bench.oracle_batch(ep.tokens()) == ep.labels()).all(), name
        n_checked += ep.n
    rng = bench.rng_for(7, "qa-train")
    tr_ids = []
    for _ in range(200):
        ep = bench.train_batch(rng, 128)
        assert (bench.oracle_batch(ep.tokens()) == ep.labels()).all()
        tr_ids.append(ep.ids.ravel())
        n_checked += ep.n
    res["oracle_agreement_rows"] = n_checked
    # 2. pools
    tr_ids = np.concatenate(tr_ids)
    assert tr_ids.max() < 24 and set(np.unique(tr_ids)) == set(range(24))
    assert not set(bench.DEV_NEW_POOL) & set(bench.TEST_NEW_POOL)
    assert not (set(bench.DEV_NEW_POOL) | set(bench.TEST_NEW_POOL)) & set(bench.TRAIN_POOL)
    for K in bench.TRAIN_K:
        ep = dev[f"newid/K{K}"]
        r = np.arange(ep.n)
        q = np.stack([ep.ids[r, ep.li], ep.ids[r, ep.ri]], 1)
        assert np.isin(q, bench.DEV_NEW_POOL).all()
        mask = np.ones_like(ep.ids, bool)
        mask[r, ep.li] = False
        mask[r, ep.ri] = False
        assert np.isin(ep.ids[mask], bench.TRAIN_POOL).all()
        assert (ep.labels().mean() > 0.3) and (ep.labels().mean() < 0.7)
    for name in [k for k in dev if k.startswith(("id/", "longk/")) or "/a" in k or "/b" in k]:
        assert np.isin(dev[name].ids, bench.TRAIN_POOL).all(), name
    res["pools"] = "ok"
    # 3. minimal pairs
    for kind in bench.PAIR_KINDS:
        for K in bench.TRAIN_K:
            ya, yb = dev[f"{kind}/K{K}/a"].labels(), dev[f"{kind}/K{K}/b"].labels()
            if kind in bench.INVARIANT_KINDS:
                assert (ya == yb).all(), (kind, K)
            else:
                assert (ya != yb).all(), (kind, K)
            ta, tb = dev[f"{kind}/K{K}/a"].tokens(), dev[f"{kind}/K{K}/b"].tokens()
            assert (ta != tb).any(axis=1).all(), (kind, K)
    res["pairs"] = "ok"
    # 4. causal mask of C0, and determinism
    torch.manual_seed(0)
    c0 = models.C0Transformer(pe="abs").double().eval()
    tok = torch.from_numpy(dev["id/K4"].tokens()[:32])
    with torch.no_grad():
        h1 = c0.hidden(tok)
        t2 = tok.clone()
        t2[:, 8:] = bench.ID0 + 5
        h2 = c0.hidden(t2)
    assert torch.allclose(h1[:, :8], h2[:, :8], atol=1e-12, rtol=0) and not torch.allclose(h1[:, 8:], h2[:, 8:])
    res["c0_causal"] = "ok"
    a = bench.train_batch(bench.rng_for(1001, "train"), 128).tokens()
    b = bench.train_batch(bench.rng_for(1001, "train"), 128).tokens()
    assert (a == b).all()
    res["deterministic_train_stream"] = "ok"
    # 5. params, forward shapes, TEST path guarded
    res["params"] = {}
    for cfg in ({"candidate": "C0", "pe": "abs"}, {"candidate": "C0", "pe": "nope"}, {"candidate": "C1"},
                {"candidate": "C2", "shared_q": True}, {"candidate": "C2", "shared_q": False}):
        m = models.build(cfg)
        for K in (3, 5, 8):
            out = m(torch.from_numpy(dev[f"longk/K{K}" if K == 8 else f"id/K{K}"].tokens()[:4]))
            assert out.shape == (4, 2) and torch.isfinite(out).all()
        res["params"][json.dumps(cfg)] = models.n_params(m)
        assert models.n_params(m) <= 100_000
    try:
        bench.eval_sets("test", "not-the-seed")
        raise AssertionError("TEST guard failed")
    except PermissionError:
        res["test_guard"] = "ok"
    assert "test_seed" not in inspect.getsource(bench.train_batch)
    m = run.metrics(run.run_sets(models.build({"candidate": "C2"}), dev, torch.float32))
    res["untrained_c2_dev_id"] = m["id"]
    res["result"] = "PASS"
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    sys.exit(main())
