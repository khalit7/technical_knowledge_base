"""wired_atp.py: attribution patching on the wired model (src/world/wired.py, read only), the known-mechanism check.

Same runs as lesson 5's wired_patch.py: clean = BOS, 12 random tokens, the same 12 again (wired.batch(2000, seed 0));
corrupted = the first copy shuffled (torch.Generator seed 1). Metric LD = logit(clean answer) - logit(corrupted answer),
mean over sequences and the repeated-half positions where the two answers differ (20,188), as lesson 5.
Nodes: each head's output (hook_z), query (hook_q) and key (hook_k), at every position at once (head level, as lesson 5).
For each node and direction (denoise: clean into corrupted; noise: corrupted into clean):
  exact   the patch itself (recompute the rest);
  atp     (a_source - a_target) . dLD/da at the target run;
  qkfix   (q and k only) AtP*: the attention pattern recomputed exactly with the source queries or keys, its change times
          dLD/d(pattern);
  ig_S    integrated gradients along the straight line from the target value to the source value of that node alone,
          S steps read at the start of each piece: mean over s = 0..S-1 of (a_source - a_target) . dLD/da at a_target + s/S (a_source - a_target)
          (equals the exact patch effect as S grows, because only that node moves);
  curve   LD with the node set to a_target + alpha (a_source - a_target), alpha = 0, 0.05, ..., 1 (the straight line itself).
Also the attention weight head 2.1 puts on its top key (how saturated it is), clean run.
Usage: python wired_atp.py (CPU, under a minute). Writes out/wired_atp.json."""
import json, os, sys
import torch
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "src", "world"))
from wired import Wired, batch, HALF  # noqa: E402

m = Wired().eval()
clean = batch(2000, seed=0)
g = torch.Generator().manual_seed(1)
corr = clean.clone()
for i in range(len(corr)):
    perm = torch.randperm(HALF, generator=g)
    corr[i, 1:1 + HALF] = clean[i, 1:1 + HALF][perm]
pos = torch.arange(HALF + 1, 2 * HALF)


def answers(toks):
    out = torch.zeros(len(toks), len(pos), dtype=torch.long)
    for k, p in enumerate(pos):
        q = toks[:, p]; first = toks[:, 1:1 + HALF]
        j = (first == q[:, None]).float().argmax(1) + 1
        out[:, k] = toks[torch.arange(len(toks)), j + 1]
    return out


a_clean = clean[:, pos + 1]; a_corr = answers(corr); keep = a_clean != a_corr


def LD(lg):
    lg = lg[:, pos]
    d = lg.gather(-1, a_clean[..., None])[..., 0] - lg.gather(-1, a_corr[..., None])[..., 0]
    return d[keep].mean()


with torch.no_grad():
    _, cc = m.run_with_cache(clean); _, cr = m.run_with_cache(corr)
    base = dict(clean=float(LD(m(clean))), corr=float(LD(m(corr))))
NODES = {f"{l + 1}.{h + 1} {kind}": (l, h, kind) for l in (0, 1) for h in (0, 1) for kind in ("z", "q", "k")}


def hname(l, kind): return f"blocks.{l}.attn.hook_{kind}"


def run_set(toks, l, h, kind, value, grad=False):
    """run with node (l, h, kind) set to value [B, T, dh]; returns LD (and its gradient w.r.t. the node, pattern grads)"""
    store = {}
    def f(x, hook):
        x = x.clone(); v = value.clone().requires_grad_(grad); x[:, :, h] = v; store["v"] = v; return x
    hooks = [(hname(l, kind), f)]
    if grad:
        def keepP(x, hook):
            if x.requires_grad: x.retain_grad(); store[hook.name] = x
            return x
        hooks += [(f"blocks.{ll}.attn.hook_pattern", keepP) for ll in (0, 1)]
        with torch.enable_grad():
            out = LD(m.run_with_hooks(toks, fwd_hooks=hooks)); out.backward()
        return float(out), store["v"].grad, {k: (v.grad if v.grad is not None else torch.zeros_like(v)) for k, v in store.items() if k != "v"}
    with torch.no_grad():
        return float(LD(m.run_with_hooks(toks, fwd_hooks=hooks)))


def qkfix(tgt_toks, tgt_cache, src_cache, l, h, kind, gP):
    q = tgt_cache[hname(l, "q")][:, :, h]; k = tgt_cache[hname(l, "k")][:, :, h]
    if kind == "q": q = src_cache[hname(l, "q")][:, :, h]
    else: k = src_cache[hname(l, "k")][:, :, h]
    T = q.shape[1]; mask = torch.ones(T, T, dtype=torch.bool).tril()
    P = torch.einsum("bqe,bke->bqk", q, k).masked_fill(~mask, float("-inf")).softmax(-1)
    P0 = tgt_cache[f"blocks.{l}.attn.hook_pattern"][:, h]
    return float(((P - P0) * gP[:, h]).sum())


res = {}
alphas = [i / 20 for i in range(21)]
for name, (l, h, kind) in NODES.items():
    r = {}
    for dname, toks, tc, sc in (("denoise", corr, cr, cc), ("noise", clean, cc, cr)):
        a_t = tc[hname(l, kind)][:, :, h]; a_s = sc[hname(l, kind)][:, :, h]; diff = a_s - a_t
        b0 = base["corr"] if dname == "denoise" else base["clean"]
        exact = run_set(toks, l, h, kind, a_s) - b0
        _, gz, gP = run_set(toks, l, h, kind, a_t, grad=True)
        atp = float((diff * gz).sum())
        d = dict(exact=round(exact, 4), atp=round(atp, 4))
        if kind in ("q", "k"): d["qkfix"] = round(qkfix(toks, tc, sc, l, h, kind, gP[f"blocks.{l}.attn.hook_pattern"]), 4)
        for S in (1, 5, 20, 50, 300):
            tot = 0.0
            for s in range(S):
                _, gs, _ = run_set(toks, l, h, kind, a_t + s / S * diff, grad=True)
                tot += float((diff * gs).sum()) / S
            d[f"ig{S}"] = round(tot, 4)
        d["curve"] = [round(run_set(toks, l, h, kind, a_t + al * diff) - b0, 4) for al in alphas]
        r[dname] = d
    res[name] = r
    print(name, {k: {kk: vv for kk, vv in v.items() if kk != "curve"} for k, v in r.items()}, flush=True)
# saturation: head 2.1's largest attention weight at the repeated-half positions, clean run
P = cc["blocks.1.attn.hook_pattern"][:, 0][:, pos]
sat = dict(mean_top_weight=round(float(P.max(-1).values.mean()), 5), min_top_weight=round(float(P.max(-1).values.min()), 5),
           mean_grad_factor=round(float((P.max(-1).values * (1 - P.max(-1).values)).mean()), 7))
tot = base["clean"] - base["corr"]
out = dict(base=base, total=round(tot, 4), alphas=alphas, nodes=res, saturation=sat)
json.dump(out, open(os.path.join(HERE, "out", "wired_atp.json"), "w"), indent=1)
print("base", base, "saturation", sat)
