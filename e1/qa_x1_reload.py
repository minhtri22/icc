"""X1 post-run QA: rebuild each model from its seed + saved output weights and reproduce the stored DEV logits.
python -B -m e1.qa_x1_reload <root> <seed>"""
import sys
from pathlib import Path

import numpy as np

from . import bench
from .x1_hebb import Hebb, configs, evaluate

root, seed = Path(sys.argv[1]), int(sys.argv[2])
sets, worst = bench.eval_sets("dev"), 0.0
for name, cfg in configs():
    m = Hebb(seed=seed, **cfg)
    m.w = np.load(root / f"{name}_s{seed}" / "final.npz")["w"]
    raw = np.load(root / f"{name}_s{seed}" / "dev_raw.npz")
    for k, (tok, lg, _) in evaluate(m, sets).items():
        assert np.array_equal(raw[f"{k}|tok"], tok)
        worst = max(worst, float(np.abs(raw[f"{k}|logits"] - lg).max()))
print(seed, "configs", len(configs()), "max |logit diff|", worst)
