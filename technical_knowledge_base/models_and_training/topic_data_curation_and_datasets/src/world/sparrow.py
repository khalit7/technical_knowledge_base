"""sparrow: the small decoder every lesson of the data curation course trains.

A plain decoder-only transformer in the style of nanoGPT (one file, a config dataclass, a training loop
that reads one token file), with the block of the LLM architecture course's tiny_gpt.py "modern" preset:
pre-norm RMSNorm, rotary positions, SwiGLU feed-forward, no biases, tied input and output embeddings.
Shapes: B batch, T sequence, D width.
"""
import math
from dataclasses import dataclass
import torch
import torch.nn as nn
import torch.nn.functional as F


@dataclass
class SparrowConfig:
    vocab: int = 16384
    layers: int = 8
    width: int = 512
    heads: int = 8
    ctx: int = 1024
    ffn_mult: float = 8 / 3          # SwiGLU hidden = ffn_mult * width, rounded up to a multiple of 64


def rope_tables(T, hd, device):
    inv = 1.0 / (10000 ** (torch.arange(0, hd, 2, device=device).float() / hd))
    ang = torch.outer(torch.arange(T, device=device).float(), inv)          # T, hd/2
    return ang.cos(), ang.sin()


def rope(x, cos, sin):                                                       # x: B, H, T, hd
    a, b = x[..., 0::2], x[..., 1::2]
    return torch.stack([a * cos - b * sin, a * sin + b * cos], -1).flatten(-2)


class Block(nn.Module):
    def __init__(self, c):
        super().__init__()
        self.h, self.hd = c.heads, c.width // c.heads
        hid = 64 * math.ceil(c.ffn_mult * c.width / 64)
        self.n1, self.n2 = nn.RMSNorm(c.width), nn.RMSNorm(c.width)
        self.qkv = nn.Linear(c.width, 3 * c.width, bias=False)
        self.out = nn.Linear(c.width, c.width, bias=False)
        self.up = nn.Linear(c.width, 2 * hid, bias=False)                   # gate and value together
        self.down = nn.Linear(hid, c.width, bias=False)

    def forward(self, x, cos, sin):
        B, T, D = x.shape
        q, k, v = self.qkv(self.n1(x)).view(B, T, 3, self.h, self.hd).permute(2, 0, 3, 1, 4)
        q, k = rope(q, cos, sin), rope(k, cos, sin)
        a = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        x = x + self.out(a.transpose(1, 2).reshape(B, T, D))
        g, u = self.up(self.n2(x)).chunk(2, -1)
        return x + self.down(F.silu(g) * u)


class Sparrow(nn.Module):
    def __init__(self, c: SparrowConfig):
        super().__init__()
        self.c = c
        self.emb = nn.Embedding(c.vocab, c.width)
        self.blocks = nn.ModuleList(Block(c) for _ in range(c.layers))
        self.norm = nn.RMSNorm(c.width)
        cos, sin = rope_tables(c.ctx, c.width // c.heads, "cpu")
        self.register_buffer("cos", cos, persistent=False)
        self.register_buffer("sin", sin, persistent=False)
        self.apply(self._init)
        for b in self.blocks:                                                # scaled init of residual outputs
            nn.init.normal_(b.out.weight, std=0.02 / math.sqrt(2 * c.layers))
            nn.init.normal_(b.down.weight, std=0.02 / math.sqrt(2 * c.layers))

    def _init(self, m):
        if isinstance(m, (nn.Linear, nn.Embedding)):
            nn.init.normal_(m.weight, std=0.02)

    def forward(self, idx):                                                  # idx: B, T -> logits B, T, vocab
        T = idx.shape[1]
        x = self.emb(idx)
        for b in self.blocks:
            x = b(x, self.cos[:T], self.sin[:T])
        return self.norm(x) @ self.emb.weight.T                              # tied output layer

    def n_weights(self, embedding=True):
        n = sum(p.numel() for p in self.parameters())
        return n if embedding else n - self.emb.weight.numel()
