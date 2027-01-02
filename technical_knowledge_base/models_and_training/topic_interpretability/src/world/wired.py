"""wired.py: the wired model. A 2-block, attention-only transformer whose weights are set by hand, so its mechanism is
known exactly (not only its answers). Lessons 1, 5, 6 and 8 run their method on it first and check it finds what we wrote.

Task: a sequence starts with BOS, then 12 random tokens (no repeats), then the same 12 again. On the repeated half the
right next token is the one that followed the current token last time (induction). Vocabulary: BOS (0) and 20 tokens.

The residual stream is split into named blocks of coordinates, one number per token or position:
  token (21) | position (25) | previous token (21) | decoy (21) | answer (21): 130 numbers; the logits read "answer".
Heads (2 per block, no MLP, no LayerNorm, no biases):
  0.0 previous-token head: each position attends to the position before it (position code i against i - 1) and copies
      that token into "previous token".
  0.1 decoy head: each position attends to itself and copies its own token into "decoy", which nothing reads. Active but
      useless: a method that calls it important is wrong.
  1.0 induction head: the current token (query) against each earlier position's "previous token" (key); on a match it
      attends there and copies that position's token into "answer". With no match it rests on BOS, which writes nothing.
  1.1 backup head: the same pattern as 1.0, at half the output strength. Redundant on purpose: removing 1.0 alone leaves
      the right answer on top (smaller margin); removing both breaks the task. Single-head ablation underestimates 1.0.
Scores: a match scores 10, BOS 5, anything else 0 (before softmax). The unembedding multiplies "answer" by 6.
Hook names follow TransformerLens. Writes out/wired.json: per-ablation accuracy and logit difference on 2,000 sequences.
Usage: python wired.py  (CPU, seconds)"""
import json, math, os
import torch, torch.nn as nn
from transformer_lens.hook_points import HookPoint
from transformer_lens import HookedRootModule

NV, HALF = 21, 12                       # vocabulary (BOS = 0), length of the random half
T = 1 + 2 * HALF                        # 25 positions
TOK, POS, PREV, DECOY, ANS = 0, NV, NV + T, 2 * NV + T, 3 * NV + T
D = 5 * NV + T                          # 130 numbers in the stream
DH, SCORE, OUT = 25, 10.0, 6.0          # OUT: unembedding gain (answer coordinate 1 -> logit 6)
HERE = os.path.dirname(os.path.abspath(__file__))

class Attn(nn.Module):
    def __init__(s, nh=2):
        super().__init__()
        z = lambda *sh: nn.Parameter(torch.zeros(*sh), requires_grad=False)
        s.W_Q, s.W_K, s.W_V, s.W_O = z(nh, D, DH), z(nh, D, DH), z(nh, D, DH), z(nh, DH, D)
        s.register_buffer("mask", torch.tril(torch.ones(T, T)).bool())
        s.hook_q, s.hook_k, s.hook_v, s.hook_attn_scores, s.hook_pattern, s.hook_z, s.hook_result = (HookPoint() for _ in range(7))
    def forward(s, x):
        q = s.hook_q(torch.einsum("btd,hde->bthe", x, s.W_Q)); k = s.hook_k(torch.einsum("btd,hde->bthe", x, s.W_K))
        v = s.hook_v(torch.einsum("btd,hde->bthe", x, s.W_V))
        n = x.shape[1]
        sc = s.hook_attn_scores(torch.einsum("bqhe,bkhe->bhqk", q, k).masked_fill(~s.mask[:n, :n], float("-inf")))
        pat = s.hook_pattern(sc.softmax(-1))
        z = s.hook_z(torch.einsum("bhqk,bkhe->bqhe", pat, v))
        res = s.hook_result(torch.einsum("bqhe,hed->bqhd", z, s.W_O))   # per head, [B, T, H, D]
        return res.sum(2)

class Block(nn.Module):
    def __init__(s):
        super().__init__(); s.attn = Attn()
        s.hook_resid_pre, s.hook_attn_out, s.hook_resid_post = HookPoint(), HookPoint(), HookPoint()
    def forward(s, x):
        x = s.hook_resid_pre(x); return s.hook_resid_post(x + s.hook_attn_out(s.attn(x)))

class Wired(HookedRootModule):
    def __init__(s, backup=0.5):
        super().__init__()
        s.W_E = nn.Parameter(torch.zeros(NV, D), requires_grad=False); s.W_pos = nn.Parameter(torch.zeros(T, D), requires_grad=False)
        s.W_U = nn.Parameter(torch.zeros(D, NV), requires_grad=False)
        s.blocks = nn.ModuleList([Block(), Block()])
        s.hook_embed, s.hook_pos_embed = HookPoint(), HookPoint()
        with torch.no_grad():
            for t in range(NV): s.W_E[t, TOK + t] = 1
            for p in range(T): s.W_pos[p, POS + p] = 1
            for t in range(1, NV): s.W_U[ANS + t, t] = OUT            # logits read "answer"; BOS is never predicted
            a0, a1 = s.blocks[0].attn, s.blocks[1].attn
            # 0.0 previous-token head: query position i -> slot i; key position j -> slot j + 1
            for p in range(T):
                a0.W_Q[0, POS + p, p] = SCORE
                if p + 1 < DH: a0.W_K[0, POS + p, p + 1] = 1
            for t in range(NV): a0.W_V[0, TOK + t, t] = 1; a0.W_O[0, t, PREV + t] = 1
            # 0.1 decoy head: query position i -> slot i; key position j -> slot j; copies the token into "decoy"
            for p in range(T): a0.W_Q[1, POS + p, p] = SCORE; a0.W_K[1, POS + p, p] = 1
            for t in range(NV): a0.W_V[1, TOK + t, t] = 1; a0.W_O[1, t, DECOY + t] = 1
            # 1.0 and 1.1: query current token t -> slot t; key "previous token" t -> slot t (match = 10);
            # BOS: every non-BOS query also writes slot 21, and BOS's own token writes key slot 21 (score 5)
            for h, gain in ((0, 1.0), (1, backup)):
                for t in range(1, NV):
                    a1.W_Q[h, TOK + t, t] = SCORE; a1.W_Q[h, TOK + t, NV] = SCORE / 2
                    a1.W_K[h, PREV + t, t] = 1
                a1.W_K[h, TOK + 0, NV] = 1
                for t in range(1, NV): a1.W_V[h, TOK + t, t] = 1; a1.W_O[h, t, ANS + t] = gain
        s.setup()
    def forward(s, tokens):
        x = s.hook_embed(s.W_E[tokens]) + s.hook_pos_embed(s.W_pos[: tokens.shape[1]])[None]
        for b in s.blocks: x = b(x)
        return x @ s.W_U

def batch(n, seed=0):
    g = torch.Generator().manual_seed(seed)
    half = torch.stack([torch.randperm(NV - 1, generator=g)[:HALF] + 1 for _ in range(n)])
    return torch.cat([torch.zeros(n, 1, dtype=torch.long), half, half], 1)

def score(model, toks, ablate=()):
    """Zero-ablate heads given as (layer, head). Scored on the repeated half (predicting positions HALF+2 .. 2*HALF)."""
    hooks = []
    for l, h in ablate:
        def f(z, hook, h=h): z[:, :, h] = 0; return z
        hooks.append((f"blocks.{l}.attn.hook_z", f))
    with torch.no_grad():
        lg = model.run_with_hooks(toks, fwd_hooks=hooks)
    lg, tgt = lg[:, HALF + 1:-1], toks[:, HALF + 2:]                     # at repeated token i, the answer is token i + 1
    right = lg.gather(-1, tgt[..., None])[..., 0]
    other = (lg[..., 1:].sum(-1) - right) / (NV - 2)
    rest = lg[..., 1:].scatter(-1, (tgt - 1)[..., None], float("-inf")).max(-1).values
    return dict(acc=round((right > rest).float().mean().item(), 4),        # strictly above every other token (ties count as wrong)
                logit_diff=round((right - other).mean().item(), 4), p_right=round(lg.softmax(-1).gather(-1, tgt[..., None]).mean().item(), 4))

if __name__ == "__main__":
    m = Wired().eval(); toks = batch(2000)
    cases = {"none": (), "0.0": ((0, 0),), "0.1": ((0, 1),), "1.0": ((1, 0),), "1.1": ((1, 1),), "1.0+1.1": ((1, 0), (1, 1))}
    res = {k: score(m, toks, v) for k, v in cases.items()}
    with torch.no_grad():
        _, c = m.run_with_cache(toks[:1])
    out = dict(d_model=D, positions=T, vocab=NV, half=HALF, score_match=SCORE, score_bos=SCORE / 2, backup_gain=0.5, unembed_gain=OUT,
               layout=dict(token=[TOK, TOK + NV], position=[POS, POS + T], previous=[PREV, PREV + NV], decoy=[DECOY, DECOY + NV], answer=[ANS, ANS + NV]),
               zero_ablation=res, example_tokens=toks[0].tolist(),
               example_patterns={f"{l}.{h}": [[round(v, 3) for v in row] for row in c[f"blocks.{l}.attn.hook_pattern"][0, h].tolist()] for l in (0, 1) for h in (0, 1)})
    json.dump(out, open(os.path.join(HERE, "out", "wired.json"), "w"), separators=(",", ":"))
    for k, v in res.items(): print(k, v)
