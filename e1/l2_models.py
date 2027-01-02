"""L2 candidates (prereg §3). Every model maps (tokens [B, L], OUT positions) -> one logit per OUT position [B, n_out].
All are causal: the logit at position o depends only on tokens 0..o."""
import numpy as np
import torch
import torch.nn as nn

from .bench import SEP, V_TOK, VOCAB, rng_for
from .models import C0Transformer
from .x3_stress import Stress

D_EMB = 64


def fixed_E(seed, vocab=None):
    """Fixed random token embeddings. vocab None (L1/L2, 42 tokens): the X3 Stress matrix, unchanged. Otherwise (L3):
    unit-norm Gaussian rows, the same distribution, drawn from a seed-derived stream."""
    if vocab is None:
        return torch.tensor(Stress("S", 1, 0, 8, 1.0, seed).E)
    x = rng_for(int(seed), f"l3/E/{int(vocab)}").standard_normal((int(vocab), D_EMB))
    return torch.tensor((x / np.linalg.norm(x, axis=1, keepdims=True)).astype(np.float32))


def store_reads(E, tok):
    """Hebbian store of adjacent pairs (tok_t -> tok_t+1) with fixed tied keys, read on arrival: the read at position s
    uses pairs t < s only (same rule as X2/X3/X4)."""
    q = E[tok]
    match = q @ q[:, :-1].transpose(1, 2)                                   # [B, L, L-1]
    L = tok.shape[1]
    mask = (torch.arange(L - 1)[None] < torch.arange(L)[:, None]).to(q.dtype)
    return q, (match * mask) @ q[:, 1:]


class W(nn.Module):
    """X4 B_sel: window of the 4 tokens ending at each OUT (reads + raw embeddings), learned selection P, mu, output w;
    fixed random expansion R2, b2. Initial state identical to X4 / X3 arm S at c=1, r=0."""
    window = 4

    def __init__(self, p, seed):
        super().__init__()
        s = Stress("S", 1, 0, p, 1.0, seed)
        self.register_buffer("E", torch.tensor(s.E))
        self.register_buffer("R2", torch.tensor(s.R2))
        self.register_buffer("b2", torch.tensor(s.b2))
        self.P, self.mu, self.w = (nn.Parameter(torch.tensor(getattr(s, k))) for k in ("P", "mu", "w"))

    def forward(self, tok, outs):
        q, read = store_reads(self.E, tok)
        slots = torch.as_tensor(outs)[:, None] - torch.arange(self.window)[None]          # [n_out, 4], newest first
        B = tok.shape[0]
        x = torch.cat([read[:, slots].reshape(B, len(outs), -1), q[:, slots].reshape(B, len(outs), -1)], -1)
        h = torch.relu(((x - self.mu) @ self.P.T) @ self.R2 + self.b2)
        return h @ self.w[:-1] + self.w[-1]


class R(nn.Module):
    """Same fixed embeddings and store reads as W, but a GRU state over every token replaces the supplied window.
    oracle=True (arm R-O): the read is replaced by the true value embedding of each queried identity (no binding)."""

    def __init__(self, h, seed, oracle=False, vocab=None):
        super().__init__()
        self.oracle = oracle
        self.register_buffer("E", fixed_E(seed, vocab))
        self.rnn = nn.GRU(2 * D_EMB, h, batch_first=True)
        self.out = nn.Linear(h, 1)

    def oracle_reads(self, tok):
        k = int((tok[0] == SEP).nonzero()[0])
        ids, vals = tok[:, 1:k:2], tok[:, 2:k + 1:2]
        hit = tok[:, :, None] == ids[:, None, :]                                 # [B, L, K]
        hit[:, :k + 1] = False                                                  # only identities in the query part
        val_tok = (hit * vals[:, None, :]).sum(-1)
        return self.E[val_tok] * hit.any(-1, keepdim=True)

    def forward(self, tok, outs):
        q = self.E[tok]
        read = self.oracle_reads(tok) if self.oracle else store_reads(self.E, tok)[1]
        y, _ = self.rnn(torch.cat([q, read], -1))
        return self.out(y[:, torch.as_tensor(outs)]).squeeze(-1)


class RL(R):
    """X5: R with a learned store. gate: a shared MLP on the pair's two fixed embeddings decides how strongly each
    adjacent pair (tok_t -> tok_t+1) is written (sigmoid). keyproj: a shared, learned tied key/query projection A
    (initialised to identity) replaces the raw embedding as key and query. Neither is a per-token table."""

    def __init__(self, h, seed, gate=True, keyproj=True, vocab=None):
        super().__init__(h, seed, vocab=vocab)
        self.A = nn.Parameter(torch.eye(D_EMB)) if keyproj else None
        self.gate = nn.Sequential(nn.Linear(2 * D_EMB, 32), nn.ReLU(), nn.Linear(32, 1)) if gate else None

    def write_strength(self, tok):
        q = self.E[tok]
        return torch.sigmoid(self.gate(torch.cat([q[:, :-1], q[:, 1:]], -1))).squeeze(-1)   # [B, L-1]

    def forward(self, tok, outs):
        q = self.E[tok]
        k = q @ self.A if self.A is not None else q
        L = tok.shape[1]
        mask = (torch.arange(L - 1)[None] < torch.arange(L)[:, None]).to(q.dtype)[None]
        match = (k @ k[:, :-1].transpose(1, 2)) * mask
        if self.gate is not None:
            match = match * self.write_strength(tok)[:, None, :]
        y, _ = self.rnn(torch.cat([q, match @ q[:, 1:]], -1))
        return self.out(y[:, torch.as_tensor(outs)]).squeeze(-1)


class C1(nn.Module):
    """Conventional GRU with learned embeddings, no store."""

    def __init__(self, h):
        super().__init__()
        self.emb = nn.Embedding(VOCAB, D_EMB)
        self.rnn = nn.GRU(D_EMB, h, batch_first=True)
        self.out = nn.Linear(h, 1)

    def forward(self, tok, outs):
        y, _ = self.rnn(self.emb(tok))
        return self.out(y[:, torch.as_tensor(outs)]).squeeze(-1)


class C0Fair(nn.Module):
    """E2 C0-fair Transformer (abs PE, 4 layers, d48, 4 heads, ff96), position table 64, one logit per position."""

    def __init__(self):
        super().__init__()
        self.t = C0Transformer(pe="abs", d=48, layers=4, heads=4, ff=96)
        self.t.pos = nn.Embedding(64, 48)
        self.t.out = nn.Linear(48, 1)

    def forward(self, tok, outs):
        return self.t.out(self.t.hidden(tok)[:, torch.as_tensor(outs)]).squeeze(-1)


# ---------------- X6 conventional baselines (docs/ICC_F5_X6_PREREG_V01_VI.md) ----------------

class Embed(nn.Module):
    """emb='learned': a per-token table (conventional). emb='fixed': RG's fixed random embeddings E followed by one
    shared learned linear map (no per-token table)."""

    def __init__(self, d, emb, seed, vocab=None):
        super().__init__()
        self.fixed = emb == "fixed"
        if self.fixed:
            self.register_buffer("E", fixed_E(seed, vocab))
            self.proj = nn.Linear(D_EMB, d)
        else:
            assert emb == "learned"
            self.table = nn.Embedding(VOCAB, d)

    def forward(self, tok):
        return self.proj(self.E[tok]) if self.fixed else self.table(tok)


def rope(x):
    """Rotary position encoding on [B, H, L, dh]."""
    L, dh = x.shape[-2], x.shape[-1]
    f = 10000.0 ** (-torch.arange(0, dh, 2, dtype=x.dtype) / dh)
    a = torch.arange(L, dtype=x.dtype)[:, None] * f[None]
    c, s = a.cos(), a.sin()
    x1, x2 = x[..., 0::2], x[..., 1::2]
    return torch.stack([x1 * c - x2 * s, x1 * s + x2 * c], -1).flatten(-2)


class TBlock(nn.Module):
    def __init__(self, d, heads, ff):
        super().__init__()
        self.h = heads
        self.n1, self.n2 = nn.LayerNorm(d), nn.LayerNorm(d)
        self.qkv, self.o = nn.Linear(d, 3 * d), nn.Linear(d, d)
        self.ff = nn.Sequential(nn.Linear(d, ff), nn.GELU(), nn.Linear(ff, d))

    def forward(self, x):
        B, L, d = x.shape
        q, k, v = self.qkv(self.n1(x)).view(B, L, 3, self.h, d // self.h).permute(2, 0, 3, 1, 4)
        y = torch.nn.functional.scaled_dot_product_attention(rope(q), rope(k), v, is_causal=True)
        x = x + self.o(y.transpose(1, 2).reshape(B, L, d))
        return x + self.ff(self.n2(x))


class T(nn.Module):
    """Pre-LN decoder-only Transformer with RoPE: 4 layers, d48, 4 heads, ff 192."""

    def __init__(self, emb, seed, d=48, layers=4, heads=4, ff=192):
        super().__init__()
        self.emb = Embed(d, emb, seed)
        self.blocks = nn.ModuleList(TBlock(d, heads, ff) for _ in range(layers))
        self.norm, self.out = nn.LayerNorm(d), nn.Linear(d, 1)

    def forward(self, tok, outs):
        x = self.emb(tok)
        for b in self.blocks:
            x = b(x)
        return self.out(self.norm(x)[:, torch.as_tensor(outs)]).squeeze(-1)


class GLALayer(nn.Module):
    """Gated linear attention, parallel form. Per head: S_t = a_t S_{t-1} + b_t v_t k_t^T, o_t = S_t q_t / sqrt(dh),
    with data-dependent forget gate a_t and write gate b_t (sigmoid)."""

    def __init__(self, d, heads):
        super().__init__()
        self.h = heads
        self.n1, self.n2 = nn.LayerNorm(d), nn.LayerNorm(d)
        self.qkv, self.ab, self.o = nn.Linear(d, 3 * d), nn.Linear(d, 2 * heads), nn.Linear(d, d)
        self.ff = nn.Sequential(nn.Linear(d, 4 * d), nn.GELU(), nn.Linear(4 * d, d))

    def forward(self, x):
        B, L, d = x.shape
        dh, z = d // self.h, self.n1(x)
        q, k, v = self.qkv(z).view(B, L, 3, self.h, dh).permute(2, 0, 3, 1, 4)            # [B, H, L, dh]
        la, lb = torch.nn.functional.logsigmoid(self.ab(z)).view(B, L, 2, self.h).permute(2, 0, 3, 1)   # [B, H, L]
        c = la.cumsum(-1)
        dec = c[..., :, None] - c[..., None, :] + lb[..., None, :]                         # log prod_{s<r<=t} a_r + log b_s
        keep = torch.ones(L, L, dtype=torch.bool).tril()
        w = torch.where(keep, dec, torch.full_like(dec, -1e9)).exp()
        y = ((q @ k.transpose(-1, -2)) / dh ** 0.5 * w) @ v
        x = x + self.o(y.transpose(1, 2).reshape(B, L, d))
        return x + self.ff(self.n2(x))


class GLA(nn.Module):
    """2 GLA layers, d64, 4 heads."""

    def __init__(self, emb, seed, d=64, layers=2, heads=4):
        super().__init__()
        self.emb = Embed(d, emb, seed)
        self.blocks = nn.ModuleList(GLALayer(d, heads) for _ in range(layers))
        self.norm, self.out = nn.LayerNorm(d), nn.Linear(d, 1)

    def forward(self, tok, outs):
        x = self.emb(tok)
        for b in self.blocks:
            x = b(x)
        return self.out(self.norm(x)[:, torch.as_tensor(outs)]).squeeze(-1)


class RA(nn.Module):
    """GRU(64) -> causal softmax attention (each position over itself and earlier GRU states) -> GRU(64)."""

    def __init__(self, emb, seed, h=64, vocab=None):
        super().__init__()
        self.emb = Embed(D_EMB, emb, seed, vocab)
        self.g1 = nn.GRU(D_EMB, h, batch_first=True)
        self.q, self.k, self.v = nn.Linear(h, h), nn.Linear(h, h), nn.Linear(h, h)
        self.g2 = nn.GRU(2 * h, h, batch_first=True)
        self.out = nn.Linear(h, 1)

    def forward(self, tok, outs):
        h1, _ = self.g1(self.emb(tok))
        L = tok.shape[1]
        att = (self.q(h1) @ self.k(h1).transpose(1, 2)) / h1.shape[-1] ** 0.5
        att = att.masked_fill(~torch.ones(L, L, dtype=torch.bool).tril(), float("-inf")).softmax(-1)
        y, _ = self.g2(torch.cat([h1, att @ self.v(h1)], -1))
        return self.out(y[:, torch.as_tensor(outs)]).squeeze(-1)


class RS(R):
    """L3 attribution arm: RG's fixed tied keys and values (pairs tok_p -> tok_p+1, p < s, read on arrival), but the
    read is a softmax over those pairs with a learned temperature, plus a null slot (learned logit, zero value) so that
    a position with no earlier pair, or no match, can read nothing. No write gate, no key projection."""

    def __init__(self, h, seed, vocab=None):
        super().__init__(h, seed, vocab=vocab)
        self.log_tau = nn.Parameter(torch.tensor(float(np.log(8.0))))
        self.null = nn.Parameter(torch.zeros(()))

    def forward(self, tok, outs):
        q = self.E[tok]
        L = tok.shape[1]
        s = self.log_tau.exp() * (q @ q[:, :-1].transpose(1, 2))                  # [B, L, L-1]
        s = s.masked_fill(~(torch.arange(L - 1)[None] < torch.arange(L)[:, None]), float("-inf"))
        s = torch.cat([self.null.expand(s.shape[0], L, 1), s], -1)
        read = s.softmax(-1)[..., 1:] @ q[:, 1:]
        y, _ = self.rnn(torch.cat([q, read], -1))
        return self.out(y[:, torch.as_tensor(outs)]).squeeze(-1)


def build(cfg):
    torch.manual_seed(int(cfg["seed"]))
    c, v = cfg["cand"], cfg.get("vocab")
    if v is not None:                                                  # L3: only RG, RS, RA take a vocabulary
        return {"RG": lambda: RL(cfg["h"], cfg["seed"], keyproj=False, vocab=v),
                "RS": lambda: RS(cfg["h"], cfg["seed"], vocab=v),
                "RA": lambda: RA(cfg["emb"], cfg["seed"], vocab=v)}[c]()
    return {"W": lambda: W(cfg["p"], cfg["seed"]), "R": lambda: R(cfg["h"], cfg["seed"]),
            "RO": lambda: R(cfg["h"], cfg["seed"], oracle=True),
            "RL": lambda: RL(cfg["h"], cfg["seed"]), "RG": lambda: RL(cfg["h"], cfg["seed"], keyproj=False),
            "RK": lambda: RL(cfg["h"], cfg["seed"], gate=False), "C1": lambda: C1(cfg["h"]), "C0fair": C0Fair,
            "T": lambda: T(cfg["emb"], cfg["seed"]), "GLA": lambda: GLA(cfg["emb"], cfg["seed"]),
            "RA": lambda: RA(cfg["emb"], cfg["seed"])}[c]()


def n_params(m):
    return int(sum(p.numel() for p in m.parameters()) + sum(b.numel() for b in m.buffers()))


def n_trainable(m):
    return int(sum(p.numel() for p in m.parameters() if p.requires_grad))
