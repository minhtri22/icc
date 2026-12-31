"""L2 candidates (prereg §3). Every model maps (tokens [B, L], OUT positions) -> one logit per OUT position [B, n_out].
All are causal: the logit at position o depends only on tokens 0..o."""
import torch
import torch.nn as nn

from .bench import SEP, V_TOK, VOCAB
from .models import C0Transformer
from .x3_stress import Stress

D_EMB = 64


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

    def __init__(self, h, seed, oracle=False):
        super().__init__()
        self.oracle = oracle
        self.register_buffer("E", torch.tensor(Stress("S", 1, 0, 8, 1.0, seed).E))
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

    def __init__(self, h, seed, gate=True, keyproj=True):
        super().__init__(h, seed)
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


def build(cfg):
    torch.manual_seed(int(cfg["seed"]))
    c = cfg["cand"]
    return {"W": lambda: W(cfg["p"], cfg["seed"]), "R": lambda: R(cfg["h"], cfg["seed"]),
            "RO": lambda: R(cfg["h"], cfg["seed"], oracle=True),
            "RL": lambda: RL(cfg["h"], cfg["seed"]), "RG": lambda: RL(cfg["h"], cfg["seed"], keyproj=False),
            "RK": lambda: RL(cfg["h"], cfg["seed"], gate=False), "C1": lambda: C1(cfg["h"]), "C0fair": C0Fair}[c]()


def n_params(m):
    return int(sum(p.numel() for p in m.parameters()) + sum(b.numel() for b in m.buffers()))


def n_trainable(m):
    return int(sum(p.numel() for p in m.parameters() if p.requires_grad))
