import torch
import torch.nn as nn
import torch.nn.functional as F


class Attention(nn.Module):
    def __init__(self, C, H):
        super().__init__()
        self.H = H                             # number of heads
        self.qkv = nn.Linear(C, 3 * C)         # q, k and v in one go
        self.proj = nn.Linear(C, C)            # mixes the heads' results

    def forward(self, x):                      # (B, T, C)
        B, T, C = x.shape
        q, k, v = self.qkv(x).split(C, dim=2)  # three of (B, T, C)
        q = q.view(B, T, self.H, C // self.H).transpose(1, 2)
        k = k.view(B, T, self.H, C // self.H).transpose(1, 2)
        v = v.view(B, T, self.H, C // self.H).transpose(1, 2)
        y = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        y = y.transpose(1, 2).reshape(B, T, C)
        return self.proj(y)


class FeedForward(nn.Module):
    def __init__(self, C):
        super().__init__()
        self.fc = nn.Linear(C, 4 * C)
        self.proj = nn.Linear(4 * C, C)

    def forward(self, x):
        return self.proj(F.gelu(self.fc(x)))


class Block(nn.Module):
    def __init__(self, C, H):
        super().__init__()
        self.ln1 = nn.LayerNorm(C)
        self.attn = Attention(C, H)
        self.ln2 = nn.LayerNorm(C)
        self.mlp = FeedForward(C)

    def forward(self, x):
        x = x + self.attn(self.ln1(x))         # norm, attention, add
        x = x + self.mlp(self.ln2(x))          # norm, feed-forward, add
        return x


class GPT(nn.Module):
    def __init__(self, V, places=64, C=256, H=4, layers=4):
        super().__init__()
        self.tok = nn.Embedding(V, C)          # a row for each character
        self.pos = nn.Embedding(places, C)     # a row for each place
        self.blocks = nn.ModuleList(Block(C, H) for _ in range(layers))
        self.ln_f = nn.LayerNorm(C)
        self.head = nn.Linear(C, V, bias=False)
        self.head.weight = self.tok.weight     # tied (lesson 4)
        self.apply(small_start)                # for every part inside
        for name, p in self.named_parameters():
            if name.endswith("proj.weight"):   # what is added to x
                nn.init.normal_(p, 0.0, 0.02 / (2 * layers) ** 0.5)

    def forward(self, x):                      # x: (B, T) characters
        B, T = x.shape
        h = self.tok(x) + self.pos(torch.arange(T, device=x.device))
        for block in self.blocks:
            h = block(h)                       # (B, T, C) each time
        return self.head(self.ln_f(h))         # (B, T, V) scores


def small_start(part):
    if isinstance(part, (nn.Linear, nn.Embedding)):
        nn.init.normal_(part.weight, 0.0, 0.02)
    if isinstance(part, nn.Linear) and part.bias is not None:
        nn.init.zeros_(part.bias)
