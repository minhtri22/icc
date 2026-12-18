"""KF-RB01: minimal shared relational binding with frozen native B306.

Pure FP64 kernels. No roster, oracle, optimizer, launcher, or scientific grant.
CP192 framing is supplied; segmentation and historical memory are not learned here.
"""
import hashlib
import math
import numpy as np
import NSI01_MODEL_V01 as nsi
from lc01 import model as lc

SHAPES = {"E_id": (20, 4), "E_val": (20,), "E_op": (20, 4)}
INTERFACE_PARAMETERS = 180
TOTAL_PARAMETERS = 486
# Exact terminal B306 bytes from the existing CP192 manifest, not a new core.
B306_SHA256 = {
    113: "ae7a8d9f5323d9e9a33294945fd21ebd41a24072b95bce8131b2d98672376331",
    227: "605f868d01e65572452af58bc109d91582a1918b3cf33f434c7e29750d8fca93",
    349: "bed3d123d3208a0b77b614e9383707f2433585a93f3e2697b644e0543270f856",
}


def validate(t):
    if set(t) != set(SHAPES):
        raise ValueError("interface names")
    for k, shape in SHAPES.items():
        a = t[k]
        if (not isinstance(a, np.ndarray) or a.shape != shape
                or a.dtype != np.float64 or not np.isfinite(a).all()):
            raise ValueError("interface tensor")


def init(seed):
    """Domain-separated deterministic non-oracle initialization; no optimizer."""
    if type(seed) is not int or seed < 0:
        raise ValueError("seed")
    t = {}
    for k, shape in SHAPES.items():
        limit = math.sqrt(6.0 / (20 + (shape[1] if len(shape) == 2 else 1)))
        values = []
        for i in range(math.prod(shape)):
            key = f"ICC-KF-RB01-V01|{seed}|{k}|{i}".encode("ascii")
            u = (int.from_bytes(hashlib.sha256(key).digest()[:8], "big") >> 11) / 2**53
            values.append((2*u - 1)*limit)
        t[k] = np.asarray(values, dtype=np.float64).reshape(shape)
    validate(t)
    return t


def load_b306(seed, raw):
    """Load only the existing, exact final historical source for this seed."""
    if type(seed) is not int or seed not in B306_SHA256:
        raise ValueError("historical core seed")
    if (type(raw) is not bytes or len(raw) != 306*8
            or hashlib.sha256(raw).hexdigest() != B306_SHA256[seed]):
        raise ValueError("historical B306 bytes")
    return nsi.frozen_copy(lc.decode_checkpoint("B", raw))


def _require_frozen(c):
    lc.check_params("B", c)
    if any(a.flags.writeable for a in c.values()):
        raise ValueError("B306 must be frozen")


def parse(ids):
    """Only syntax: extract raw token IDs, never map identities to typed slots,
    values to Boolean targets or operator tokens to a truth table.
    Allows any permutation of the four records and ignores history content.
    """
    if (not isinstance(ids, np.ndarray) or ids.ndim != 2 or ids.shape[1] != 20
            or not len(ids) or ids.dtype.kind not in "iu"
            or np.any((ids < 0) | (ids >= 20))):
        raise ValueError("token input")
    if (not np.all(ids[:, (0, 5, 14, 18, 19)] == (0, 3, 16, 16, 17))
            or not np.all(np.sort(ids[:, (1, 3)], axis=1) == (1, 2))
            or not np.isin(ids[:, (2, 4)], (9, 10)).all()):
        raise ValueError("framing")
    rid, val = ids[:, 6:14:2], ids[:, 7:14:2]
    op, left, right = ids[:, 15], ids[:, 16], ids[:, 17]
    if (not np.all(np.sort(rid, axis=1) == (5, 6, 7, 8))
            or not np.isin(val, (9, 10)).all()
            or not np.isin(op, (11, 12, 13, 14)).all()
            or not np.isin(left, (5, 6, 7, 8)).all()
            or not np.isin(right, (5, 6, 7, 8)).all()
            or np.any(left == right)):
        raise ValueError("record/query syntax")
    return rid, val, op, left, right


def _log_soft(a):
    with np.errstate(over="ignore", under="ignore"):
        z = a - a.max(axis=-1, keepdims=True)
        out = z - np.log(np.exp(z).sum(axis=-1, keepdims=True))
    if not np.isfinite(out).all():
        raise ArithmeticError("unrepresentable log address")
    return out


def _form(t, rid, val):
    # p(t) shared with access. Normalize *across records per slot* in log space
    # so a slot's absolute s may underflow without division by zero.
    logp = _log_soft(t["E_id"][rid])             # batch, record, slot
    p = np.exp(logp)
    b = nsi.sigmoid(t["E_val"][val])             # batch, record
    top = logp.max(axis=1, keepdims=True)
    with np.errstate(over="ignore", under="ignore"):
        w = np.exp(logp - top)
    den = w.sum(axis=1)
    x = (w * b[:, :, None]).sum(axis=1) / den
    log_s = top[:, 0, :] + np.log(den)
    # (log_s, x) is a stable coordinate system for (s, m), m = s*x.
    return log_s, x, p, b, w / den[:, None, :]


def record_state(t, ids):
    """Expose query-independent (log_s, x) in stable coordinates of (s, m)."""
    validate(t)
    rid, val, _, _, _ = parse(ids)
    log_s, x, _, _, _ = _form(t, rid, val)
    return log_s, x


def _access(t, op, left, right):
    q = np.exp(_log_soft(t["E_op"][op]))
    # Identical address function and table as payload formation.
    l = np.exp(_log_soft(t["E_id"][left]))
    r = np.exp(_log_soft(t["E_id"][right]))
    return q, l, r


def query_state(t, c, state, query):
    """Reuse an already formed record state at unchanged interface parameters.

    query: raw (operator, left identity, right identity) tokens per record state.
    The caller owns state lifetime; re-form it when payload or parameters change.
    This is transient record state, not an autonomous persistent memory.
    """
    validate(t)
    _require_frozen(c)
    if not isinstance(state, tuple) or len(state) != 2:
        raise ValueError("record state")
    log_s, x = state
    if (not isinstance(x, np.ndarray) or x.ndim != 2 or x.shape[1] != 4
            or not len(x) or x.dtype != np.float64 or not np.isfinite(x).all()
            or np.any((x < 0) | (x > 1))
            or not isinstance(log_s, np.ndarray) or log_s.shape != x.shape
            or log_s.dtype != np.float64 or not np.isfinite(log_s).all()):
        raise ValueError("record state")
    if (not isinstance(query, np.ndarray) or query.shape != (len(x), 3)
            or query.dtype.kind not in "iu"
            or not np.isin(query[:, 0], (11, 12, 13, 14)).all()
            or not np.isin(query[:, 1:], (5, 6, 7, 8)).all()
            or np.any(query[:, 1] == query[:, 2])):
        raise ValueError("query syntax")
    q, l, r = _access(t, *query.T)
    a = np.concatenate((x, q, l, r), axis=1)
    z, u, _ = nsi.core_forward(c, a)
    return z, u, a


def encode(t, ids):
    validate(t)
    rid, val, op, left, right = parse(ids)
    log_s, x, p, b, weights = _form(t, rid, val)
    q, l, r = _access(t, op, left, right)
    a = np.concatenate((x, q, l, r), axis=1)
    return a, (rid, val, op, left, right, x, p, b, weights, q, l, r)


def predict(t, c, ids):
    """The NSI01 continuous native B306 path is reused verbatim."""
    _require_frozen(c)
    a, _ = encode(t, ids)
    z, u, _ = nsi.core_forward(c, a)
    return z, u, a


def _soft_vjp(p, d):
    return p * (d - (p*d).sum(axis=-1, keepdims=True))


def _encode_backward(t, cache, da):
    rid, val, op, left, right, x, p, b, weights, q, l, r = cache
    dx, dq, dl, dr = np.split(da, 4, axis=1)
    # x = sum_k weights*b, weights = softmax(logp, record axis).
    db = (weights * dx[:, None, :]).sum(axis=2)
    dlogp = weights * dx[:, None, :] * (b[:, :, None] - x[:, None, :])
    dp_logits = dlogp - p*dlogp.sum(axis=2, keepdims=True)
    dt = {k: np.zeros_like(v) for k, v in t.items()}
    np.add.at(dt["E_id"], rid, dp_logits)
    np.add.at(dt["E_id"], left, _soft_vjp(l, dl))
    np.add.at(dt["E_id"], right, _soft_vjp(r, dr))
    np.add.at(dt["E_val"], val, db*b*(1-b))
    np.add.at(dt["E_op"], op, _soft_vjp(q, dq))
    validate(dt)
    return dt


def loss_gradient(t, c, ids, y):
    """Same output-only mean cross-entropy as NSI01; no update of any tensor.
    Return interface gradient only; B306 has no optimizer membership.
    """
    _require_frozen(c)
    a, enc = encode(t, ids)
    z, _, cache = nsi.core_forward(c, a)
    if (not isinstance(y, np.ndarray) or y.shape != (len(ids),)
            or y.dtype.kind not in "iu" or not np.isin(y, (0, 1)).all()):
        raise ValueError("labels")
    zz = z - z.max(axis=1, keepdims=True)
    e = np.exp(zz)
    den = e.sum(axis=1, keepdims=True)
    loss = float(np.mean(np.log(den[:, 0]) - zz[np.arange(len(y)), y]))
    dz = e/den
    dz[np.arange(len(y)), y] -= 1.
    dz /= len(y)
    da, _ = nsi.core_backward(c, cache, dz)
    dt = _encode_backward(t, enc, da)
    if not math.isfinite(loss):
        raise ArithmeticError("nonfinite loss")
    return loss, dt


def checkpoint(t, c):
    """Interface bytes first, exact 2448-byte B306 tail unchanged."""
    validate(t)
    _require_frozen(c)
    return b"".join(t[k].astype("<f8", copy=False).tobytes(order="C")
                    for k in SHAPES) + lc.checkpoint_bytes("B", c)


def decode(raw):
    if type(raw) is not bytes or len(raw) != TOTAL_PARAMETERS*8:
        raise ValueError("KF-RB01 checkpoint size")
    t, offset = {}, 0
    for k, shape in SHAPES.items():
        end = offset + 8*math.prod(shape)
        t[k] = np.frombuffer(raw[offset:end], dtype="<f8").astype(
            np.float64, copy=True).reshape(shape)
        offset = end
    validate(t)
    return t, nsi.frozen_copy(lc.decode_checkpoint("B", raw[offset:]))
