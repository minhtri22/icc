"""E1 candidates C0 (Transformer), C1 (GRU), C2 (ICC-Bind). All map tokens [B, 2K+6] -> logits [B, 2] at OUT."""
import math
import torch
import torch.nn as nn
from .bench import VOCAB, ID0, NID

MAX_LEN = 32


class C0Transformer(nn.Module):
    def __init__(self, pe="abs", d=64, layers=2, heads=4, ff=128):
        super().__init__()
        self.pe = pe
        self.emb = nn.Embedding(VOCAB, d)
        self.pos = nn.Embedding(MAX_LEN, d) if pe == "abs" else None
        self.blocks = nn.ModuleList(
            nn.TransformerEncoderLayer(d, heads, ff, dropout=0.0, batch_first=True, norm_first=True)
            for _ in range(layers))
        self.norm = nn.LayerNorm(d)
        self.out = nn.Linear(d, 2)

    def hidden(self, tokens):
        L = tokens.shape[1]
        x = self.emb(tokens)
        if self.pos is not None:
            x = x + self.pos(torch.arange(L, device=tokens.device))
        mask = nn.Transformer.generate_square_subsequent_mask(L, device=tokens.device, dtype=x.dtype)
        for blk in self.blocks:
            x = blk(x, src_mask=mask, is_causal=True)
        return self.norm(x)

    def forward(self, tokens):
        return self.out(self.hidden(tokens)[:, -1])


class C1GRU(nn.Module):
    def __init__(self, d=64, h=128):
        super().__init__()
        self.emb = nn.Embedding(VOCAB, d)
        self.rnn = nn.GRU(d, h, batch_first=True)
        self.out = nn.Linear(h, 2)

    def forward(self, tokens):
        y, _ = self.rnn(self.emb(tokens))
        return self.out(y[:, -1])


class C2ICCBind(nn.Module):
    """Shared content addressing for both query roles + routed B306-style head.
    Uses known grammar framing (record/query positions from K); no answer, slot or truth-table information."""

    def __init__(self, d=32, dk=16, hidden=32, shared_q=True, tied=False, freeze_id=False, head="routed",
                 match="dot"):
        super().__init__()
        self.E = nn.Embedding(VOCAB, d)
        self.Wk = nn.Linear(d, dk, bias=False)
        # V02-B: tied -> queries use W_k itself (shared for both roles); freeze_id -> identity rows fixed at init.
        self.tied = tied
        self.Wq = None if tied else nn.Linear(d, dk, bias=False)
        self.Wq_r = None if (shared_q or tied) else nn.Linear(d, dk, bias=False)
        self.val = nn.Linear(d, 1)
        # E2 ablation: head "mlp" feeds the raw operator embedding (no softmax routing); match "cosine" normalizes.
        self.head, self.match = head, match
        self.Wo = nn.Linear(d, 4, bias=False) if head == "routed" else None
        self.M = nn.Linear(6 if head == "routed" else 2 + d, hidden)
        self.V = nn.Linear(hidden, 2)
        self.dk = dk
        self.tau = nn.Parameter(torch.tensor(10.0)) if match == "cosine" else None
        if freeze_id:
            def _zero_id_rows(g):
                g = g.clone()
                g[ID0:ID0 + NID] = 0
                return g
            self.E.weight.register_hook(_zero_id_rows)

    def forward(self, tokens):
        K = (tokens.shape[1] - 6) // 2
        ids = tokens[:, 1:2 * K + 1:2]
        vals = tokens[:, 2:2 * K + 2:2]
        op, i, j = tokens[:, 2 * K + 2], tokens[:, 2 * K + 3], tokens[:, 2 * K + 4]
        keys = self.Wk(self.E(ids))                       # B,K,dk
        b = torch.sigmoid(self.val(self.E(vals))).squeeze(-1)  # B,K
        Wl = self.Wk if self.tied else self.Wq
        Wr = Wl if self.Wq_r is None else self.Wq_r
        ql = Wl(self.E(i))
        qr = Wr(self.E(j))
        if self.match == "cosine":
            keys, ql, qr = (nn.functional.normalize(x, dim=-1) for x in (keys, ql, qr))
            scale = self.tau
        else:
            scale = 1.0 / math.sqrt(self.dk)
        al = torch.softmax(torch.einsum("bkd,bd->bk", keys, ql) * scale, dim=-1)
        ar = torch.softmax(torch.einsum("bkd,bd->bk", keys, qr) * scale, dim=-1)
        u = (al * b).sum(-1, keepdim=True)
        v = (ar * b).sum(-1, keepdim=True)
        s = torch.softmax(self.Wo(self.E(op)), dim=-1) if self.head == "routed" else self.E(op)
        return self.V(torch.relu(self.M(torch.cat([u, v, s], dim=-1))))


class C2NNative(nn.Module):
    """E2 C2-N: ICC-Bind without grammar framing. All token embeddings are fixed random (the model is not told
    which tokens are identities). Records come from a learned causal window of 2 tokens at every position;
    both operand queries and the operator are read from a learned causal window of 4 tokens at the final (OUT)
    position; tied content matching (queries use W_k) attends over ALL positions; routed B306-style head.
    Local window widths are disclosed generic priors; no position is derived from K."""

    def __init__(self, d=32, dk=16, hidden=32):
        super().__init__()
        self.E = nn.Embedding(VOCAB, d)
        self.E.weight.requires_grad_(False)
        self.rec = nn.Linear(2 * d, d)          # record window [x_t, x_{t-1}]
        self.Wk = nn.Linear(d, dk, bias=False)  # shared by keys and both queries (tied)
        self.val = nn.Linear(2 * d, 1)
        self.ql = nn.Linear(4 * d, d)           # query windows [x_T, x_{T-1}, x_{T-2}, x_{T-3}]
        self.qr = nn.Linear(4 * d, d)
        self.Wo = nn.Linear(4 * d, 4)
        self.M = nn.Linear(6, hidden)
        self.V = nn.Linear(hidden, 2)
        self.dk = dk

    def forward(self, tokens):
        e = self.E(tokens)                                        # B,L,d
        prev = torch.cat([torch.zeros_like(e[:, :1]), e[:, :-1]], dim=1)
        z = torch.cat([e, prev], dim=-1)                          # B,L,2d (causal)
        keys = self.Wk(self.rec(z))                               # B,L,dk
        b = torch.sigmoid(self.val(z)).squeeze(-1)                # B,L
        w = torch.cat([e[:, -1], e[:, -2], e[:, -3], e[:, -4]], dim=-1)  # causal window at OUT
        ql, qr = self.Wk(self.ql(w)), self.Wk(self.qr(w))
        scale = 1.0 / math.sqrt(self.dk)
        al = torch.softmax(torch.einsum("bld,bd->bl", keys, ql) * scale, dim=-1)
        ar = torch.softmax(torch.einsum("bld,bd->bl", keys, qr) * scale, dim=-1)
        u = (al * b).sum(-1, keepdim=True)
        v = (ar * b).sum(-1, keepdim=True)
        s = torch.softmax(self.Wo(w), dim=-1)
        return self.V(torch.relu(self.M(torch.cat([u, v, s], dim=-1))))


class _TiedBlock(nn.Module):
    """Pre-norm causal self-attention block; tied_qk uses one projection for queries and keys."""

    def __init__(self, d, heads, ff, tied_qk):
        super().__init__()
        self.h, self.dh, self.tied = heads, d // heads, tied_qk
        self.n1, self.n2 = nn.LayerNorm(d), nn.LayerNorm(d)
        self.q = nn.Linear(d, d)
        self.k = None if tied_qk else nn.Linear(d, d)
        self.v = nn.Linear(d, d)
        self.o = nn.Linear(d, d)
        self.f = nn.Sequential(nn.Linear(d, ff), nn.ReLU(), nn.Linear(ff, d))

    def forward(self, x, mask):
        B, L, D = x.shape
        y = self.n1(x)
        q = self.q(y).view(B, L, self.h, self.dh).transpose(1, 2)
        k = q if self.tied else self.k(y).view(B, L, self.h, self.dh).transpose(1, 2)
        v = self.v(y).view(B, L, self.h, self.dh).transpose(1, 2)
        a = torch.softmax(q @ k.transpose(-1, -2) / math.sqrt(self.dh) + mask, dim=-1)
        x = x + self.o((a @ v).transpose(1, 2).reshape(B, L, D))
        return x + self.f(self.n2(x))


class C3Transformer(nn.Module):
    """E2 C3: 2-layer causal Transformer (abs PE) with the two ICC priors: fixed random token embeddings
    (no per-token learned identity representation) and tied query/key projections."""

    def __init__(self, d=64, layers=2, heads=4, ff=128, frozen_emb=True, tied_qk=True):
        super().__init__()
        self.emb = nn.Embedding(VOCAB, d)
        if frozen_emb:
            self.emb.weight.requires_grad_(False)
        self.pos = nn.Embedding(MAX_LEN, d)
        self.blocks = nn.ModuleList(_TiedBlock(d, heads, ff, tied_qk) for _ in range(layers))
        self.norm = nn.LayerNorm(d)
        self.out = nn.Linear(d, 2)

    def forward(self, tokens):
        L = tokens.shape[1]
        x = self.emb(tokens) + self.pos(torch.arange(L, device=tokens.device))
        mask = torch.triu(torch.full((L, L), float("-inf"), dtype=x.dtype, device=x.device), diagonal=1)
        for blk in self.blocks:
            x = blk(x, mask)
        return self.out(self.norm(x)[:, -1])


def build(cfg):
    c = cfg["candidate"]
    if c == "C0":
        return C0Transformer(pe=cfg.get("pe", "abs"), d=cfg.get("d", 64), layers=cfg.get("layers", 2),
                             heads=cfg.get("heads", 4), ff=cfg.get("ff", 128))
    if c == "C1":
        return C1GRU()
    if c == "C2":
        return C2ICCBind(shared_q=cfg.get("shared_q", True), tied=cfg.get("tied", False),
                         freeze_id=cfg.get("freeze_id", False), head=cfg.get("head", "routed"),
                         match=cfg.get("match", "dot"))
    if c == "C2N":
        return C2NNative()
    if c == "C3":
        return C3Transformer(frozen_emb=cfg.get("frozen_emb", True), tied_qk=cfg.get("tied_qk", True))
    raise ValueError(c)


def n_params(model):
    return sum(p.numel() for p in model.parameters())


def n_trainable(model):
    return sum(p.numel() for p in model.parameters() if p.requires_grad)
