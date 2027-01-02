"""l7_wired.py: the lesson's measurements on the wired model, whose mechanism we wrote (the world's wired.py): heads
0.0 previous token, 0.1 decoy, 1.0 induction, 1.1 backup (TransformerLens numbering; the page writes 1.1, 1.2, 2.1, 2.2).
On the world's 2,000 sequences (<BOS> + 12 random tokens of 20 + the same 12; wired.batch(2000)):
  attention of every head on sequence 0 (for the figure); previous-token score (attention from each token to the one
  before); prefix-matching score; copying score (the head reading one position: does its direct effect on the logits rank
  that position's own token first of the 20? heads whose output the unembedding never reads get none: 0 by construction);
  mean-ablation of each head; the path test: head 0.0's output replaced by its mean only in block 2's query, key or value
  input (both block-2 heads), measured by accuracy, P(right) and head 1.0's prefix score. CPU, seconds.
-> out/wired_l7.json (small; kept with the page)."""
import json, os, sys
import torch
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "..", "src", "world")))
import wired as W

m = W.Wired().eval(); x = W.batch(2000); L = W.HALF
q = torch.arange(L + 2, 2 * L + 1); k = q - L + 1
names = [f"blocks.{l}.attn.hook_pattern" for l in (0, 1)]
HN = {(0, 0): "1.1", (0, 1): "1.2", (1, 0): "2.1", (1, 1): "2.2"}

def measure(lg, pats):
    lg2, tgt = lg[:, L + 1:-1], x[:, L + 2:]
    right = lg2.gather(-1, tgt[..., None])[..., 0]
    rest = lg2[..., 1:].scatter(-1, (tgt - 1)[..., None], float("-inf")).max(-1).values
    return dict(acc=(right > rest).float().mean().item(), p_right=lg2.softmax(-1).gather(-1, tgt[..., None]).mean().item(),
                prefix_21=pats[1][:, 0][:, q, k].mean().item(), prefix_22=pats[1][:, 1][:, q, k].mean().item())

with torch.no_grad():
    lg, c = m.run_with_cache(x)
    pats = [c[n] for n in names]
    out = dict(example=x[0].tolist(), patterns={HN[(l, h)]: [[round(v, 3) for v in r] for r in pats[l][0, h].tolist()] for l in (0, 1) for h in (0, 1)})
    i = torch.arange(1, x.shape[1])
    out["prev"] = {HN[(l, h)]: pats[l][:, h][:, i, i - 1].mean().item() for l in (0, 1) for h in (0, 1)}
    out["prefix"] = {HN[(l, h)]: pats[l][:, h][:, q, k].mean().item() for l in (0, 1) for h in (0, 1)}
    cp = {}
    for l in (0, 1):
        a = m.blocks[l].attn
        for h in (0, 1):
            d = (c[f"blocks.{l}.attn.hook_v"][:, 1:, h] @ a.W_O[h]) @ m.W_U          # [n, 24, 21]
            if d.abs().max() == 0: cp[HN[(l, h)]] = None; continue                  # writes nothing the output reads
            own = d.gather(-1, x[:, 1:, None])[..., 0]
            cp[HN[(l, h)]] = ((d > own[..., None]).sum(-1) == 0).float().mean().item()
    out["copying"] = cp
    out["base"] = measure(lg, pats)
    def ablate(heads):
        hooks = []
        for l, h in heads:
            mu = c[f"blocks.{l}.attn.hook_z"][:, :, h].mean(0)
            def f(z, hook, h=h, mu=mu): z = z.clone(); z[:, :, h] = mu; return z
            hooks.append((f"blocks.{l}.attn.hook_z", f))
        st = {}
        def keep(p, hook): st[hook.name] = p; return p
        lg2 = m.run_with_hooks(x, fwd_hooks=hooks + [(n, keep) for n in names])
        return measure(lg2, [st[n] for n in names])
    out["ablate"] = {HN[hh]: ablate([hh]) for hh in HN}
    out["ablate"]["2.1+2.2"] = ablate([(1, 0), (1, 1)])
    res = torch.einsum("bte,ed->btd", c["blocks.0.attn.hook_z"][:, :, 0], m.blocks[0].attn.W_O[0])
    delta = res.mean(0, keepdim=True) - res
    paths = {}
    for p in "qkv":
        Wm = getattr(m.blocks[1].attn, "W_" + p.upper())
        new = torch.einsum("btd,hde->bthe", c["blocks.1.hook_resid_pre"] + delta, Wm)
        st = {}
        def keep(pp, hook): st[hook.name] = pp; return pp
        lg2 = m.run_with_hooks(x, fwd_hooks=[(f"blocks.1.attn.hook_{p}", lambda t, hook: new)] + [(n, keep) for n in names])
        paths[p] = measure(lg2, [st[n] for n in names])
    out["paths_head_11"] = paths
json.dump(out, open(os.path.join(HERE, "out", "wired_l7.json"), "w"), indent=0)
for kk in ("prev", "prefix", "copying", "base", "paths_head_11"): print(kk, out[kk])
for kk, v in out["ablate"].items(): print("ablate", kk, v)
