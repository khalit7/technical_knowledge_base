import math

import torch
import torch.nn.functional as F
import mine
from gpt import GPT, Attention

later = torch.ones(64, 64, dtype=torch.bool, device="cuda").triu(1)


def with_pytorch(q, k, v):
    fit = q @ k.transpose(2, 3) * 0.125
    return fit.masked_fill(later, -math.inf).softmax(-1) @ v


def with_our_softmax(q, k, v):
    return mine.softmax(q @ k.transpose(2, 3), 0.125) @ v


def with_our_attention(q, k, v):
    return mine.attention(q, k, v)


def with_the_library(q, k, v):
    return F.scaled_dot_product_attention(q, k, v, is_causal=True)


class Mixed(Attention):
    """The GPT's attention, with the mixing left open."""

    def forward(self, x):
        B, T, C = x.shape
        q, k, v = [t.view(B, T, self.H, C // self.H).transpose(1, 2)
                   for t in self.qkv(x).split(C, dim=2)]
        y = self.mix(q, k, v)
        return self.proj(y.transpose(1, 2).reshape(B, T, C))


def use(model, mix):
    for block in model.blocks:
        block.attn.__class__ = Mixed       # same numbers, another forward
        block.attn.mix = mix
    return model


def small_gpt(mix):
    torch.manual_seed(0)
    return use(GPT(43), mix).cuda()
