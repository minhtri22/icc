"""E1 V02 additional self-QA (prereg V02 §6). No scientific training; uses non-scientific seeds and V01 artifacts read-only."""
import json
import sys
from pathlib import Path

import numpy as np
import torch

from . import bench, models

V01_ROOT = Path("D:/WORK/RESEARCH/ICC/diagnostics/ICC_F5_E1_EXPLORATION_V01")


def main():
    res = {}
    torch.set_num_threads(1)  # runs use one thread; bitwise reproduction depends on reduction order
    # freeze_id keeps identity rows exactly; others move
    torch.manual_seed(3)
    m = models.build({"candidate": "C2", "freeze_id": True, "shared_q": False})
    opt = torch.optim.Adam(m.parameters(), lr=1e-2)
    e0 = m.E.weight.detach().clone()
    rng = bench.rng_for(99, "qa-v02")
    for _ in range(20):
        ep = bench.train_batch(rng, 128)
        loss = torch.nn.functional.cross_entropy(m(torch.from_numpy(ep.tokens())), torch.from_numpy(ep.labels()))
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0)
        opt.step()
    e1w = m.E.weight.detach()
    assert torch.equal(e1w[bench.ID0:bench.ID0 + bench.NID], e0[bench.ID0:bench.ID0 + bench.NID])
    assert not torch.equal(e1w[:bench.ID0], e0[:bench.ID0])
    res["freeze_id"] = "ok"
    # tied has no Wq; param counts
    counts = {}
    for cfg in ({"candidate": "C2", "tied": True}, {"candidate": "C2", "tied": True, "freeze_id": True},
                {"candidate": "C2", "shared_q": False, "freeze_id": True}, {"candidate": "C2", "shared_q": True},
                {"candidate": "C2", "shared_q": False}):
        mm = models.build(cfg)
        counts[json.dumps(cfg)] = models.n_params(mm)
        if cfg.get("tied"):
            assert mm.Wq is None and mm.Wq_r is None
    assert counts['{"candidate": "C2", "shared_q": true}'] == 2819
    assert counts['{"candidate": "C2", "shared_q": false}'] == 3331
    assert counts['{"candidate": "C2", "tied": true}'] == 2819 - 512
    res["params"] = counts
    # V01 defaults unchanged: reload V01 final checkpoints and reproduce stored DEV logits exactly
    dev = bench.eval_sets("dev")
    checked = 0
    for run, cfg in (("C2_shared_qTrue_lr0.01_s1001", {"candidate": "C2", "shared_q": True}),
                     ("C2_shared_qFalse_lr0.01_s1001", {"candidate": "C2", "shared_q": False}),
                     ("C0_peabs_lr0.001_s1001", {"candidate": "C0", "pe": "abs"}),
                     ("C1_lr0.003_s1001", {"candidate": "C1"})):
        mm = models.build(cfg)
        mm.load_state_dict(torch.load(V01_ROOT / run / "final.pt"))
        mm.eval()
        z = np.load(V01_ROOT / run / "dev_raw.npz")
        with torch.no_grad():
            for key in ("id/K4", "newid/K5", "longk/K8"):
                lg = mm(torch.from_numpy(dev[key].tokens())).double().numpy()
                assert np.array_equal(lg, z[f"{key}|logits"]), (run, key)
                checked += len(lg)
    res["v01_reproduction_rows"] = checked
    try:
        bench.eval_sets("test", "x")
        raise AssertionError
    except PermissionError:
        res["test_guard"] = "ok"
    res["result"] = "PASS"
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    sys.exit(main())
