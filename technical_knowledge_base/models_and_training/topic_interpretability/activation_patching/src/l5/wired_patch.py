"""wired_patch.py: denoising and noising on the wired model (src/world/wired.py, read only), the known-mechanism check.

Clean run: BOS, 12 random tokens, the same 12 again (wired.batch, 2,000 sequences, seed 0).
Corrupted run: the same, but the first copy's 12 tokens are shuffled (torch.Generator seed 1): the same tokens at other
places, so the second copy's tokens all occur earlier and induction points each one at a different next token.
Scored at the repeated half's positions 13 .. 23 (the answer is the token that followed the current token in the first copy);
positions where the clean and corrupted answers coincide are left out.
Metrics: LD = logit(clean answer) - logit(corrupted answer), and P(clean answer); the share (M_patched - M_corr) / (M_clean -
M_corr) of the means over sequences and positions. A head is patched at every position (its hook_z, the head's output before
W_O). denoise: the clean z into the corrupted run; noise: the corrupted z into the clean run.
Usage: python wired_patch.py  (CPU, seconds). Writes out/wired_patch.json."""
import json, os, sys
import torch
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "src", "world"))
from wired import Wired, batch, HALF  # noqa: E402
torch.set_grad_enabled(False)

m = Wired().eval()
clean = batch(2000, seed=0)
g = torch.Generator().manual_seed(1)
corr = clean.clone()
for i in range(len(corr)):
    perm = torch.randperm(HALF, generator=g)
    corr[i, 1:1 + HALF] = clean[i, 1:1 + HALF][perm]
pos = torch.arange(HALF + 1, 2 * HALF)                     # query positions 13 .. 23; answer at pos + 1


def answers(toks):
    """for each sequence and query position, the token that followed the query token in the first copy"""
    out = torch.zeros(len(toks), len(pos), dtype=torch.long)
    for k, p in enumerate(pos):
        q = toks[:, p]
        first = toks[:, 1:1 + HALF]
        j = (first == q[:, None]).float().argmax(1) + 1     # where q sits in the first copy
        out[:, k] = toks[torch.arange(len(toks)), j + 1]
    return out


a_clean = clean[:, pos + 1]
a_corr = answers(corr)                                       # what induction on the corrupted first copy predicts
keep = a_clean != a_corr


def metrics(lg):
    lg = lg[:, pos]
    lc = lg.gather(-1, a_clean[..., None])[..., 0]; lr = lg.gather(-1, a_corr[..., None])[..., 0]
    p = lg.softmax(-1).gather(-1, a_clean[..., None])[..., 0]
    return float((lc - lr)[keep].mean()), float(p[keep].mean())


_, cc = m.run_with_cache(clean); _, cr = m.run_with_cache(corr)
base = dict(clean=metrics(m(clean)), corr=metrics(m(corr)))
heads = {"0.0": [(0, 0)], "0.1": [(0, 1)], "1.0": [(1, 0)], "1.1": [(1, 1)], "1.0+1.1": [(1, 0), (1, 1)], "0.0+1.0+1.1": [(0, 0), (1, 0), (1, 1)]}


def patched(target, src_cache, hs):
    hooks = []
    for l, h in hs:
        name = f"blocks.{l}.attn.hook_z"
        def f(z, hook, h=h): z[:, :, h] = src_cache[hook.name][:, :, h]; return z
        hooks.append((name, f))
    return metrics(m.run_with_hooks(target, fwd_hooks=hooks))


res = {}
for k, hs in heads.items():
    d = patched(corr, cc, hs); n = patched(clean, cr, hs)
    sh = lambda v, i: round((v[i] - base["corr"][i]) / (base["clean"][i] - base["corr"][i]), 4)
    res[k] = dict(denoise_ld=round(d[0], 4), denoise_p=round(d[1], 4), noise_ld=round(n[0], 4), noise_p=round(n[1], 4),
                  denoise_share_ld=sh(d, 0), denoise_share_p=sh(d, 1), noise_share_ld=sh(n, 0), noise_share_p=sh(n, 1))
# review round 1: zero ablation (the head's output set to zero in the clean run) beside noising (set to the corrupted run's
# output): a zeroed 2.1 is removed, a resampled 2.1 copies the wrong token; only in the first case can the backup 2.2 step in.
def zeroed(hs):
    hooks = []
    for l, h in hs:
        def f(z, hook, h=h): z[:, :, h] = 0; return z
        hooks.append((f"blocks.{l}.attn.hook_z", f))
    return metrics(m.run_with_hooks(clean, fwd_hooks=hooks))
zero = {}
for k in ("1.0", "1.1", "1.0+1.1"):
    v = zeroed(heads[k]); zero[k] = dict(ld=round(v[0], 4), p=round(v[1], 4), lost_p=round(1 - (v[1] - base["corr"][1]) / (base["clean"][1] - base["corr"][1]), 4))
out_zero = zero
out = dict(zero=out_zero, n_seq=len(clean), positions=int(keep.sum()), base={k: [round(x, 4) for x in v] for k, v in base.items()}, heads=res,
           example_clean=clean[0].tolist(), example_corr=corr[0].tolist())
json.dump(out, open(os.path.join(HERE, "out", "wired_patch.json"), "w"), indent=1)
print("base", out["base"], "positions", out["positions"])
for k, v in res.items(): print(k, v)
