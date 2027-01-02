"""L3 pre-lock QA (docs/ICC_F5_L3_PREREG_V01_VI.md). No DEV outcome, no TEST: structure checks, a private QA seed
and the TRAIN stream only.
python -B -m e1.qa_l3 bench                 pools, balance, oracle vs generator, set contracts, TRAIN stream, L2 untouched
python -B -m e1.qa_l3 causal                causality of RG / RS / RA at vocabulary 266
python -B -m e1.qa_l3 fit <arm> <lr>        memorise a fixed set, then a 1,000-step pilot on the TRAIN stream
python -B -m e1.qa_l3 smoke <root>          l3_run with an intermediate checkpoint on QA sets; verifier; tamper; TEST lock
"""
import json
import pickle
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import torch

from . import bench
from . import l2_bench as B
from . import l2_models
from . import l3_bench as B3
from .campaign_l3 import ARMS, cfg as camp_cfg
from .l3_verify import check_run, oracle
from .x3_stress import Stress

QA_SEED = "L3-QA-V01"


def qa_sets(n=60):
    return {f"{g}/d{D}/K{K}": B3.sample(bench.rng_for(QA_SEED, f"{g}/{D}/{K}"), n, K, D, g, B3.DEV_NEW_POOL)
            for g in B3.GROUPS for K in B3.EVAL_K for D in B3.EVAL_D}


def contract(sets, new_pool):
    """id: TRAIN only. newid: K//2 new records, every read record new, rest TRAIN. allnew: all new."""
    ok = True
    for n, ch in sets.items():
        g, D, K = B3.cell(n)
        new = np.isin(ch.ids, new_pool)
        read = np.zeros(ch.ids.shape, dtype=bool)
        read[np.repeat(np.arange(ch.n)[:, None], ch.sel.shape[1], 1), ch.sel] = True
        train = np.isin(ch.ids, B3.TRAIN_POOL)
        ok &= ch.K == K and ch.D == D and all(len(set(r)) == K for r in ch.ids)
        if g == "id":
            ok &= bool(train.all())
        elif g == "newid":
            ok &= bool(new[read].all() and (new.sum(1) == K // 2).all() and train[~new].all())
        else:
            ok &= bool(new.all())
        y = ch.labels()
        ok &= bool((y == 0).sum() == ch.n // 2)
    return ok


def bench_qa():
    P = [set(B3.TRAIN_POOL), set(B3.DEV_NEW_POOL), set(B3.TEST_NEW_POOL)]
    assert not (P[0] & P[1] or P[0] & P[2] or P[1] & P[2]) and set().union(*P) == set(range(256))
    qa = qa_sets()
    assert contract(qa, B3.DEV_NEW_POOL)
    for n, ch in qa.items():
        tok = B.tokens(ch, "H")
        assert tok.shape[1] == 2 * ch.K + 2 * ch.D + 4 and tok.max() < B3.VOCAB
        assert np.array_equal(np.array([oracle(r) for r in tok]), ch.labels()), n
    print("QA sets: pools disjoint, contracts, balance, oracle == generator on", sum(c.n for c in qa.values()), "episodes")
    dev = B3.eval_sets("dev")
    assert contract(dev, B3.DEV_NEW_POOL) and len(dev) == 36 and all(c.n == 400 for c in dev.values())
    print("DEV sets: structure and pool contract OK (no model, no outcome read)")
    rng, ks, ds = bench.rng_for(QA_SEED, "train"), set(), set()
    for _ in range(300):
        ch = B3.train_batch(rng, 128)
        ks.add(ch.K)
        ds.add(ch.D)
        assert np.isin(ch.ids, B3.TRAIN_POOL).all()
    assert ks == set(B3.TRAIN_K) and ds == set(B3.TRAIN_D)
    print("TRAIN stream: TRAIN identities only, K", sorted(ks), "D", sorted(ds))
    for c in ({"cand": "RG", "h": 64, "seed": 113}, {"cand": "RA", "emb": "fixed", "seed": 113}):
        m = l2_models.build(c)
        E = m.E if c["cand"] == "RG" else m.emb.E
        assert torch.equal(E, torch.tensor(Stress("S", 1, 0, 8, 1.0, 113).E)) and E.shape == (42, 64)
    E3 = l2_models.build({"cand": "RS", "h": 64, "seed": 113, "vocab": B3.VOCAB}).E
    G = E3 @ E3.T
    off = G[~torch.eye(len(G), dtype=torch.bool)]
    print("L2 embeddings unchanged; L3 E", tuple(E3.shape), "norms", float(G.diag().min()), float(G.diag().max()),
          "off-diagonal cos std", round(float(off.std()), 4))
    try:
        B3.eval_sets("test", "L3-fake")
        raise AssertionError("fake TEST seed accepted")
    except PermissionError:
        print("TEST lock: fake seed refused")


def causal():
    torch.set_num_threads(1)
    ch = B3.sample(bench.rng_for(QA_SEED, "causal"), 32, 8, 4)
    L, _ = B.layout(8, 4, "H")
    tok = torch.from_numpy(B.tokens(ch, "H"))
    worst = {}
    for arm in ARMS:
        m = l2_models.build({**camp_cfg(arm, 1e-3, 7)}).eval()
        d = 0.0
        with torch.no_grad():
            base = m(tok, list(range(L)))
            for o in range(L - 1):
                t2 = tok.clone()
                t2[:, o + 1:] = torch.randint(0, B3.VOCAB, t2[:, o + 1:].shape,
                                              generator=torch.Generator().manual_seed(o))
                d = max(d, float((m(t2, list(range(o + 1))) - base[:, :o + 1]).abs().max()))
        worst[arm] = d
    print("max |logit change| at or before the edited position:", worst)
    assert all(v == 0.0 for v in worst.values())


def _fit(model, batches, steps, lr):
    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.Adam(params, lr=lr)
    acc = []
    for s in range(steps):
        ch = batches(s)
        L, outs = B.layout(ch.K, ch.D, "H")
        y = torch.from_numpy(ch.labels()[:, None].astype(np.float32))
        z = model(torch.from_numpy(B.tokens(ch, "H")), outs)
        loss = torch.nn.functional.binary_cross_entropy_with_logits(z, y)
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(params, 1.0)
        opt.step()
        acc.append(float(((z[:, -1] > 0) == (y[:, -1] > 0.5)).float().mean()))
    return acc


def fit(arm, lr):
    torch.set_num_threads(1)
    c, lr = camp_cfg(arm, float(lr), 9001), float(lr)
    fixed = [B3.sample(bench.rng_for(9001, f"qa/fixed/{D}"), 128, 6, D) for D in (1, 2, 3)]
    mem = np.mean(_fit(l2_models.build(c), lambda s: fixed[s % 3], 1000, lr)[-30:])
    rng, t = bench.rng_for(9001, "qa/pilot/l3"), time.process_time()
    model = l2_models.build(c)
    acc = _fit(model, lambda s: B3.train_batch(rng, 128), 1000, lr)
    per_step = (time.process_time() - t) / 1000
    fresh = {D: B3.sample(bench.rng_for(9001, f"qa/fresh/{D}"), 600, 6, D) for D in (1, 2, 3)}
    with torch.no_grad():
        fr = [float(((model(torch.from_numpy(B.tokens(ch, "H")), B.layout(6, D, "H")[1])[:, -1] > 0).numpy()
                     == ch.labels()).mean()) for D, ch in fresh.items()]
    print(f"{arm} lr {lr:g} | memorise {mem:.3f} | pilot 1000: train acc {np.mean(acc[-200:]):.3f} "
          f"fresh TRAIN-dist K6 d1-3 {[round(v, 3) for v in fr]} | {per_step * 1e3:.0f} ms/step", flush=True)


def smoke(root):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=False)
    with open(root / "qa_sets.pkl", "wb") as f:
        pickle.dump(qa_sets(), f)
    for arm in ARMS:
        c = {**camp_cfg(arm, 1e-3, 9001, steps=60), "eval_at": [30]}
        d = root / arm
        subprocess.run([sys.executable, "-B", "-m", "e1.l3_run", str(d), json.dumps(c), str(root / "qa_sets.pkl")],
                       check=True)
        for sub in (d / "step30", d):
            v = check_run(sub, "dev")
            print(arm, sub.name, "verifier match", v["match"], "complete", v["complete"])
            assert v["match"]
        z = dict(np.load(d / "dev_raw.npz"))
        k = "allnew/d8/K32|logits"
        z[k] = z[k].copy()
        z[k][0, -1] = -z[k][0, -1]
        np.savez_compressed(d / "dev_raw.npz", **z)
        assert not check_run(d, "dev")["match"], "tampered logit must be detected"
        print(arm, "tampered logit detected")
    fake = root / "fake_seed.hex"
    fake.write_text("L3-fake")
    p = subprocess.run([sys.executable, "-B", "-m", "e1.l3_run", str(root / "T"), json.dumps({**camp_cfg("RG", 1e-3, 1),
                        "round": "L3"}), str(root / "qa_sets.pkl"), str(fake)], capture_output=True, text=True)
    assert p.returncode != 0 and "PermissionError" in p.stderr and not (root / "T").exists()
    print("l3_run refuses a fake TEST seed before creating any file")


if __name__ == "__main__":
    {"bench": bench_qa, "causal": causal, "fit": fit, "smoke": smoke}[sys.argv[1]](*sys.argv[2:])
