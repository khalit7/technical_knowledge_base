"""model.py: magpie, a GPT-2-style decoder (learned positions, pre-norm LayerNorm, GELU MLP, biases, untied unembedding).
Weights use TransformerLens names and shapes (embed.W_E [V, D], blocks.i.attn.W_Q [H, D, Dh], mlp.W_in [D, M],
unembed.W_U [D, V], ...), and every intermediate has a TransformerLens hook name, so run_with_cache and run_with_hooks
work as on a HookedTransformer:
  hook_embed, hook_pos_embed, blocks.i.hook_resid_pre, blocks.i.ln1.hook_normalized, blocks.i.attn.hook_q/k/v,
  blocks.i.attn.hook_attn_scores, blocks.i.attn.hook_pattern, blocks.i.attn.hook_z, blocks.i.hook_attn_out,
  blocks.i.hook_resid_mid, blocks.i.mlp.hook_pre, blocks.i.mlp.hook_post, blocks.i.hook_mlp_out, blocks.i.hook_resid_post,
  ln_final.hook_normalized.
fast=True (training) uses scaled_dot_product_attention and skips the per-head hooks; fast=False (analysis, the default)
computes the pattern explicitly. Both give the same function (checked in check_model()).
Variants: Config(n_layers=2, attn_only=True) is magpie-attn2."""
import math
from dataclasses import dataclass, asdict
import torch, torch.nn as nn, torch.nn.functional as F
from transformer_lens.hook_points import HookPoint
from transformer_lens import HookedRootModule

@dataclass
class Config:
    n_layers: int = 6
    d_model: int = 384
    n_heads: int = 6
    d_head: int = 64
    d_mlp: int = 1536
    n_ctx: int = 256
    d_vocab: int = 8192
    attn_only: bool = False
    init_std: float = 0.02

class LayerNorm(nn.Module):
    def __init__(s, d):
        super().__init__(); s.w = nn.Parameter(torch.ones(d)); s.b = nn.Parameter(torch.zeros(d))
        s.hook_scale, s.hook_normalized = HookPoint(), HookPoint()
    def forward(s, x):
        x = x - x.mean(-1, keepdim=True)
        scale = s.hook_scale((x.pow(2).mean(-1, keepdim=True) + 1e-5).sqrt())
        return s.hook_normalized(x / scale) * s.w + s.b

class Attention(nn.Module):
    def __init__(s, c):
        super().__init__(); H, D, E = c.n_heads, c.d_model, c.d_head; s.c = c
        s.W_Q, s.W_K, s.W_V = (nn.Parameter(torch.empty(H, D, E)) for _ in range(3))
        s.b_Q, s.b_K, s.b_V = (nn.Parameter(torch.zeros(H, E)) for _ in range(3))
        s.W_O = nn.Parameter(torch.empty(H, E, D)); s.b_O = nn.Parameter(torch.zeros(D))
        s.hook_q, s.hook_k, s.hook_v, s.hook_attn_scores, s.hook_pattern, s.hook_z = (HookPoint() for _ in range(6))
    def forward(s, x, fast=False):
        B, T, _ = x.shape
        q = s.hook_q(torch.einsum("btd,hde->bthe", x, s.W_Q) + s.b_Q)
        k = s.hook_k(torch.einsum("btd,hde->bthe", x, s.W_K) + s.b_K)
        v = s.hook_v(torch.einsum("btd,hde->bthe", x, s.W_V) + s.b_V)
        if fast:
            z = F.scaled_dot_product_attention(q.transpose(1, 2), k.transpose(1, 2), v.transpose(1, 2), is_causal=True).transpose(1, 2)
        else:
            sc = torch.einsum("bqhe,bkhe->bhqk", q, k) / math.sqrt(s.c.d_head)
            mask = torch.ones(T, T, dtype=torch.bool, device=x.device).tril()
            sc = s.hook_attn_scores(sc.masked_fill(~mask, float("-inf")))
            z = torch.einsum("bhqk,bkhe->bqhe", s.hook_pattern(sc.softmax(-1)), v)
        z = s.hook_z(z)
        return torch.einsum("bqhe,hed->bqd", z, s.W_O) + s.b_O

class MLP(nn.Module):
    def __init__(s, c):
        super().__init__()
        s.W_in = nn.Parameter(torch.empty(c.d_model, c.d_mlp)); s.b_in = nn.Parameter(torch.zeros(c.d_mlp))
        s.W_out = nn.Parameter(torch.empty(c.d_mlp, c.d_model)); s.b_out = nn.Parameter(torch.zeros(c.d_model))
        s.hook_pre, s.hook_post = HookPoint(), HookPoint()
    def forward(s, x):
        return s.hook_post(F.gelu(s.hook_pre(x @ s.W_in + s.b_in), approximate="tanh")) @ s.W_out + s.b_out

class Block(nn.Module):
    def __init__(s, c):
        super().__init__(); s.c = c
        s.ln1, s.attn = LayerNorm(c.d_model), Attention(c)
        if not c.attn_only: s.ln2, s.mlp = LayerNorm(c.d_model), MLP(c)
        s.hook_resid_pre, s.hook_attn_out, s.hook_resid_mid, s.hook_mlp_out, s.hook_resid_post = (HookPoint() for _ in range(5))
    def forward(s, x, fast=False):
        x = s.hook_resid_pre(x)
        x = s.hook_resid_mid(x + s.hook_attn_out(s.attn(s.ln1(x), fast)))
        if not s.c.attn_only: x = x + s.hook_mlp_out(s.mlp(s.ln2(x)))
        return s.hook_resid_post(x)

class Magpie(HookedRootModule):
    def __init__(s, c=None):
        super().__init__(); c = c or Config(); s.cfg = c
        s.embed = nn.Module(); s.embed.W_E = nn.Parameter(torch.empty(c.d_vocab, c.d_model))
        s.pos_embed = nn.Module(); s.pos_embed.W_pos = nn.Parameter(torch.empty(c.n_ctx, c.d_model))
        s.blocks = nn.ModuleList([Block(c) for _ in range(c.n_layers)])
        s.ln_final = LayerNorm(c.d_model)
        s.unembed = nn.Module(); s.unembed.W_U = nn.Parameter(torch.empty(c.d_model, c.d_vocab)); s.unembed.b_U = nn.Parameter(torch.zeros(c.d_vocab))
        s.hook_embed, s.hook_pos_embed = HookPoint(), HookPoint()
        s.setup(); s.init_weights()
    def init_weights(s):
        c = s.cfg; std = c.init_std
        for n, p in s.named_parameters():
            if p.dim() >= 2 or n.endswith(("W_E", "W_pos")):
                nn.init.normal_(p, 0.0, std / math.sqrt(2 * c.n_layers) if n.endswith(("W_O", "W_out")) else std)
    def forward(s, tokens, fast=False, return_resid=False):
        x = s.hook_embed(s.embed.W_E[tokens]) + s.hook_pos_embed(s.pos_embed.W_pos[: tokens.shape[1]])[None]
        for b in s.blocks: x = b(x, fast)
        if return_resid: return x
        return s.ln_final(x) @ s.unembed.W_U + s.unembed.b_U

def load(path, device="cpu"):
    ck = torch.load(path, map_location=device)
    m = Magpie(Config(**ck["cfg"])); m.load_state_dict(ck["model"]); return m.to(device).eval()

def check_model():
    torch.manual_seed(0); m = Magpie(Config(n_layers=2)); t = torch.randint(0, 8192, (2, 40))
    with torch.no_grad(): d = (m(t, fast=True) - m(t)).abs().max().item()
    n = sum(p.numel() for p in Magpie().parameters())
    print("fast vs hooked max diff", d, "| magpie parameters", n, "| attn2", sum(p.numel() for p in Magpie(Config(n_layers=2, attn_only=True)).parameters()))
    return d

if __name__ == "__main__":
    check_model()
