"""LC01 V01 FP64 vectorized kernels. No experiment entrypoint or import side effects."""
import hashlib
import math
import numpy as np

SHAPES = {"R": (4, 4), "M": (32, 6), "b": (32,), "V": (2, 32), "d": (2,)}
SEEDS = (113, 227, 349)
PARAMETERS = {"A": 562, "B": 306}


def shapes(arm):
    if arm not in PARAMETERS:
        raise ValueError("unknown arm")
    return {**SHAPES, **({"C": (32, 8)} if arm == "A" else {})}


def initialize(arm, seed):
    # Pure kernel. No scientific seed is instantiated by import or fixture runner.
    if type(seed) is not int or seed < 0:
        raise ValueError("invalid seed")
    out = {}
    for name, shape in shapes(arm).items():
        if name in ("b", "d", "C"):
            out[name] = np.zeros(shape, dtype=np.float64)
            continue
        limit = .1 if name == "R" else math.sqrt(6.0 / sum(shape))
        values = []
        for k in range(math.prod(shape)):
            msg = f"ICC-F2-LC01-V01|{seed}|{name}|{k}".encode("ascii")
            u = (int.from_bytes(hashlib.sha256(msg).digest()[:8], "big") >> 11) / (1 << 53)
            values.append((2.0 * u - 1.0) * limit)
        out[name] = np.array(values, dtype=np.float64).reshape(shape)
    return out


def check_params(arm, theta):
    expected = shapes(arm)
    if set(theta) != set(expected):
        raise ValueError("parameter names")
    for k, shape in expected.items():
        a = theta[k]
        if not isinstance(a, np.ndarray) or a.dtype != np.float64 or a.shape != shape or not np.isfinite(a).all():
            raise ValueError("parameter shape/dtype/finite")


def validate_x(X):
    if (not isinstance(X, np.ndarray) or X.dtype != np.float64 or X.ndim != 2
            or X.shape[1] != 16 or not len(X) or not np.isin(X, (0., 1.)).all()):
        raise ValueError("invalid legal input")
    for block in (X[:, 4:8], X[:, 8:12], X[:, 12:16]):
        if not (block.sum(axis=1) == 1).all():
            raise ValueError("invalid onehot")
    if (X[:, 8:12] * X[:, 12:16]).sum():
        raise ValueError("roles must differ")


def _forward(arm, theta, X):
    check_params(arm, theta)
    validate_x(X)
    x, q, left, right = X[:, :4], X[:, 4:8], X[:, 8:12], X[:, 12:16]
    shifted = theta["R"] - theta["R"].max(axis=1, keepdims=True)
    e = np.exp(shifted)
    p = e / e.sum(axis=1, keepdims=True)
    routes = x @ p.T
    u = np.column_stack(((routes * left).sum(axis=1), (routes * right).sum(axis=1)))
    f = np.concatenate((u, q), axis=1)
    c = X[:, 8:16]
    pre = f @ theta["M"].T + theta["b"]
    if arm == "A":
        pre = pre + c @ theta["C"].T
    h = np.maximum(pre, 0.)
    z = h @ theta["V"].T + theta["d"]
    if not all(np.isfinite(a).all() for a in (p, u, pre, h, z)):
        raise ArithmeticError("nonfinite forward")
    return z, u, (x, left, right, p, f, c, pre, h)


def forward(arm, theta, X):
    z, u, _ = _forward(arm, theta, X)
    return z, u


def loss_gradient(arm, theta, X, y):
    z, _, (x, left, right, p, f, c, pre, h) = _forward(arm, theta, X)
    if not isinstance(y, np.ndarray) or y.shape != (len(X),) or y.dtype.kind not in "iu" or not np.isin(y, (0, 1)).all():
        raise ValueError("invalid labels")
    rows = np.arange(len(X))
    shifted = z - z.max(axis=1, keepdims=True)
    e = np.exp(shifted)
    sums = e.sum(axis=1)
    loss = float(np.mean(np.log(sums) - shifted[rows, y]))
    dz = e / sums[:, None]
    dz[rows, y] -= 1.
    dz /= len(X)
    g = {"V": dz.T @ h, "d": dz.sum(axis=0)}
    dh = (dz @ theta["V"]) * (pre > 0.)
    g["M"], g["b"] = dh.T @ f, dh.sum(axis=0)
    if arm == "A":
        g["C"] = dh.T @ c
    du = (dh @ theta["M"])[:, :2]
    droutes = du[:, :1] * left + du[:, 1:2] * right
    dp = droutes.T @ x
    g["R"] = p * (dp - (p * dp).sum(axis=1, keepdims=True))
    if not math.isfinite(loss):
        raise ArithmeticError("nonfinite loss")
    check_params(arm, g)
    return loss, g


def adam(arm, theta, m, v, g, step):
    """Pure transition; caller must seal/commit and enforce the approved budget."""
    if type(step) is not int or not 1 <= step <= 1000:
        raise ValueError("invalid update index")
    for t in (theta, m, v, g):
        check_params(arm, t)
    if any((a < 0.).any() for a in v.values()):
        raise ValueError("negative second moment")
    a = {k: .9 * m[k] + (1. - .9) * g[k] for k in theta}
    b = {k: .999 * v[k] + (1. - .999) * (g[k] * g[k]) for k in theta}
    # Reuse the CC03 deterministic repeated-multiplication bias-divisor contract.
    from cc03.reference import bias_divisors
    d1, d2 = bias_divisors(step)
    w = {k: theta[k] - .01 * (a[k] / d1) / (np.sqrt(b[k] / d2) + 1e-8) for k in theta}
    for t in (w, a, b):
        check_params(arm, t)
    return w, a, b


def checkpoint_bytes(arm, theta):
    check_params(arm, theta)
    return b"".join(theta[k].astype("<f8", copy=False).tobytes(order="C") for k in shapes(arm))


def decode_checkpoint(arm, data):
    if type(data) is not bytes or len(data) != PARAMETERS[arm] * 8:
        raise ValueError("invalid checkpoint size")
    out, pos = {}, 0
    for k, shape in shapes(arm).items():
        n = math.prod(shape) * 8
        out[k] = np.frombuffer(data[pos:pos+n], dtype="<f8").astype(np.float64, copy=True).reshape(shape)
        pos += n
    check_params(arm, out)
    return out
