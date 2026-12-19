"""E2 pre-run self-QA (prereg E2 §3). Non-scientific seeds; no TEST data."""
import json
import sys
from pathlib import Path

import numpy as np
import torch

from . import bench, models
from .campaign_e2 import grid

V01 = Path("D:/WORK/RESEARCH/ICC/diagnostics/ICC_F5_E1_EXPLORATION_V01")
V02 = Path("D:/WORK/RESEARCH/ICC/diagnostics/ICC_F5_E1_EXPLORATION_V02")


def memorize(cfg, steps, lr):
    torch.manual_seed(0)
    m = models.build(cfg)
    opt = torch.optim.Adam([p for p in m.parameters() if p.requires_grad], lr)
    ep = bench.sample(bench.rng_for(424242, "e2-memo"), 128, 4, bench.TRAIN_POOL)
    X, y = torch.from_numpy(ep.tokens()), torch.from_numpy(ep.labels())
    frozen = {n: p.detach().clone() for n, p in m.named_parameters() if not p.requires_grad}
    for _ in range(steps):
        loss = torch.nn.functional.cross_entropy(m(X), y)
        opt.zero_grad()
        loss.backward()
        opt.step()
    for n, p in m.named_parameters():
        if n in frozen:
            assert torch.equal(p, frozen[n]), n
    return float((m(X).argmax(1) == y).float().mean()), len(frozen)


def main():
    torch.set_num_threads(1)
    res = {"params": {}, "memorize": {}}
    for n, cfg, cap in grid():
        if cfg["seed"] == 1001:
            m = models.build(cfg)
            res["params"][n] = [models.n_params(m), models.n_trainable(m)]
            assert models.n_params(m) <= 100_000, n
    for cfg, steps, lr in (({"candidate": "C2N"}, 800, 3e-3), ({"candidate": "C3"}, 600, 1e-3),
                           ({"candidate": "C3", "frozen_emb": False}, 600, 1e-3),
                           ({"candidate": "C0", "layers": 4, "d": 48, "ff": 96}, 600, 1e-3),
                           ({"candidate": "C2", "shared_q": False, "head": "mlp"}, 800, 1e-2)):
        acc, nfrozen = memorize(cfg, steps, lr)
        res["memorize"][json.dumps(cfg)] = {"train_acc": acc, "frozen_tensors_unchanged": nfrozen}
        if cfg["candidate"] != "C2":  # generic learners must fit; constrained C2 ablations are reported only
            assert acc == 1.0, cfg
    m = models.build({"candidate": "C3"})
    assert all(b.k is None for b in m.blocks) and not m.emb.weight.requires_grad
    # E1 configurations unchanged: reproduce stored DEV logits bitwise
    dev = bench.eval_sets("dev")
    rows = 0
    for root, run, cfg in ((V02, "C2_lr0.01_s1001_tiedTrue_freeze_idTrue_n3000",
                            {"candidate": "C2", "tied": True, "freeze_id": True}),
                           (V01, "C2_shared_qFalse_lr0.01_s1001", {"candidate": "C2", "shared_q": False}),
                           (V01, "C0_peabs_lr0.001_s1001", {"candidate": "C0", "pe": "abs"}),
                           (V01, "C1_lr0.003_s1001", {"candidate": "C1"})):
        mm = models.build(cfg)
        mm.load_state_dict(torch.load(root / run / "final.pt"))
        mm.eval()
        z = np.load(root / run / "dev_raw.npz")
        with torch.no_grad():
            for key in ("id/K4", "newid/K5", "longk/K8", "swap/K3/a"):
                lg = mm(torch.from_numpy(dev[key].tokens())).double().numpy()
                assert np.array_equal(lg, z[f"{key}|logits"]), (run, key)
                rows += len(lg)
    res["e1_reproduction_rows"] = rows
    for rnd, seed in (("E2", open("D:/WORK/RESEARCH/ICC/diagnostics/E1_TEST_CUSTODY/test_seed.hex").read().strip()),
                      ("E1", "deadbeef")):
        try:
            bench.eval_sets("test", seed, rnd)
            raise AssertionError(rnd)
        except PermissionError:
            pass
    res["test_guard"] = "E1 seed rejected for E2; wrong seed rejected for E1"
    res["result"] = "PASS"
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    sys.exit(main())
