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

    def __init__(self, d=32, dk=16, hidden=32, shared_q=True, tied=False, freeze_id=False):
        super().__init__()
        self.E = nn.Embedding(VOCAB, d)
        self.Wk = nn.Linear(d, dk, bias=False)
        # V02-B: tied -> queries use W_k itself (shared for both roles); freeze_id -> identity rows fixed at init.
        self.tied = tied
        self.Wq = None if tied else nn.Linear(d, dk, bias=False)
        self.Wq_r = None if (shared_q or tied) else nn.Linear(d, dk, bias=False)
        self.val = nn.Linear(d, 1)
        self.Wo = nn.Linear(d, 4, bias=False)
        self.M = nn.Linear(6, hidden)
        self.V = nn.Linear(hidden, 2)
        self.dk = dk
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
        scale = 1.0 / math.sqrt(self.dk)
        al = torch.softmax(torch.einsum("bkd,bd->bk", keys, ql) * scale, dim=-1)
        ar = torch.softmax(torch.einsum("bkd,bd->bk", keys, qr) * scale, dim=-1)
        u = (al * b).sum(-1, keepdim=True)
        v = (ar * b).sum(-1, keepdim=True)
        s = torch.softmax(self.Wo(self.E(op)), dim=-1)
        return self.V(torch.relu(self.M(torch.cat([u, v, s], dim=-1))))


def build(cfg):
    c = cfg["candidate"]
    if c == "C0":
        return C0Transformer(pe=cfg.get("pe", "abs"))
    if c == "C1":
        return C1GRU()
    if c == "C2":
        return C2ICCBind(shared_q=cfg.get("shared_q", True), tied=cfg.get("tied", False),
                         freeze_id=cfg.get("freeze_id", False))
    raise ValueError(c)


def n_params(model):
    return sum(p.numel() for p in model.parameters())
