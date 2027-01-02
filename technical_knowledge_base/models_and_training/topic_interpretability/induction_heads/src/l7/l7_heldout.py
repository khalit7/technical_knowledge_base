# l7_heldout.py: the held-out check. Head choice and ablation means from framed(100, 30, seed 8), tested on the page's prompts (seed 7). Outputs merged into out/heldout.json.
"""Recompute the headline numbers independently, with held-out prompts for head choice and for
the ablation means. CPU only. Uses the page's l7lib for loading and input builders (checked by reading), but its own
selection, ablation and path code."""
import sys, os, json, random
sys.path.insert(0, os.path.expanduser("~/tech_knowledge_base/technical_knowledge_base/models_and_training/topic_interpretability/induction_heads/src/l7"))
os.environ["L7_THREADS"] = "4"
from l7lib import *
import torch
torch.set_num_threads(4)
OUT = os.path.expanduser("~/kb_data/interp/l7/heldout/recheck.json")
A = framed(100, 30, 7)      # the page's test set
B = framed(100, 30, 8)      # held out: head choice and ablation means
ST = stories(200, 128)

def losses(lg, s):
    f, se = copy_losses(lg, s); return f.mean().item(), se.mean().item()

@torch.no_grad()
def pats(m, x):
    _, c = m.run_with_cache(x, names_filter=lambda k: k.endswith("hook_pattern") or k.endswith("hook_z") or k.endswith("resid_pre"))
    return c

@torch.no_grad()
def ablate(m, test, meansrc, heads):
    _, cb = m.run_with_cache(meansrc["x"], names_filter=lambda k: k.endswith("hook_z"))
    hooks = []
    for l, h in heads:
        mu = cb[f"blocks.{l}.attn.hook_z"][:, :, h].mean(0)
        def f(z, hook, h=h, mu=mu): z = z.clone(); z[:, :, h] = mu; return z
        hooks.append((f"blocks.{l}.attn.hook_z", f))
    lg = m.run_with_hooks(test["x"], fwd_hooks=hooks)
    return losses(lg, test)[1]

@torch.no_grad()
def zero_ablate(m, test, heads):
    hooks = []
    for l, h in heads:
        def f(z, hook, h=h): z = z.clone(); z[:, :, h] = 0; return z
        hooks.append((f"blocks.{l}.attn.hook_z", f))
    return losses(m.run_with_hooks(test["x"], fwd_hooks=hooks), test)[1]

@torch.no_grad()
def path(m, test, meansrc, P, I, which):
    b = I[0]
    _, c = m.run_with_cache(test["x"], names_filter=lambda k: k == f"blocks.{P[0]}.attn.hook_z" or k == f"blocks.{b}.hook_resid_pre")
    _, cb = m.run_with_cache(meansrc["x"], names_filter=lambda k: k == f"blocks.{P[0]}.attn.hook_z")
    WO = m.blocks[P[0]].attn.W_O[P[1]]
    outP = c[f"blocks.{P[0]}.attn.hook_z"][:, :, P[1]] @ WO
    mu = (cb[f"blocks.{P[0]}.attn.hook_z"][:, :, P[1]] @ WO).mean(0, keepdim=True)
    resid = c[f"blocks.{b}.hook_resid_pre"] - outP + mu
    at = m.blocks[b].attn; W, bb = dict(q=(at.W_Q, at.b_Q), k=(at.W_K, at.b_K), v=(at.W_V, at.b_V))[which]
    new = torch.einsum("btd,hde->bthe", m.blocks[b].ln1(resid), W) + bb
    def f(t, hook): t = t.clone(); t[:, :, I[1]] = new[:, :, I[1]]; return t
    store = {}
    def keep(p, hook): store[hook.name] = p; return p
    lg = m.run_with_hooks(test["x"], fwd_hooks=[(f"blocks.{b}.attn.hook_{which}", f), (f"blocks.{b}.attn.hook_pattern", keep)])
    q, k = copy_positions(test)
    return losses(lg, test)[1], store[f"blocks.{b}.attn.hook_pattern"][:, I[1]][:, q, k].mean().item()

res = {}
runs = sys.argv[1:] or [f"attn2_s{i}" for i in range(5)] + [f"magpie_s{i}" for i in range(3)]
for run in runs:
    seed = int(run[-1]); last = steps_of(run)[-1]; r = {}
    m = load(run, last)
    with torch.no_grad():
        lgA, cA = m.run_with_cache(A["x"], names_filter=lambda k: k.endswith("hook_pattern"))
        lgB, cB = m.run_with_cache(B["x"], names_filter=lambda k: k.endswith("hook_pattern"))
    r["first"], r["second"] = losses(lgA, A)
    pA, pB = prefix_scores(m, A, cA), prefix_scores(m, B, cB); prv = prev_scores(m, ST)
    nl, nh = pA.shape
    def pick(p):
        q = p.clone(); q[0] = -1; return divmod(q.argmax().item(), nh)
    IA, IB = pick(pA), pick(pB); I = IB
    P = divmod(prv[:I[0]].argmax().item(), nh)
    r.update(I_A=hname(*IA), I_B=hname(*IB), P=hname(*P), prefI_A=pA[I].item(), prefI_B=pB[I].item(),
             prefix_sorted=sorted(((round(v, 3), hname(l, h)) for l in range(nl) for h in range(nh) for v in [pA[l, h].item()]), reverse=True)[:6],
             prev_sorted=sorted(((round(v, 3), hname(l, h)) for l in range(nl) for h in range(nh) for v in [prv[l, h].item()]), reverse=True)[:6],
             over03_A=[hname(l, h) for l in range(nl) for h in range(nh) if pA[l, h] > 0.3], over03_B=[hname(l, h) for l in range(nl) for h in range(nh) if pB[l, h] > 0.3])
    r["abl_I"] = ablate(m, A, B, [I]); r["abl_P"] = ablate(m, A, B, [P]); r["abl_PI"] = ablate(m, A, B, [P, I])
    r["abl_PI_samedata"] = ablate(m, A, A, [P, I]); r["zero_PI"] = zero_ablate(m, A, [P, I])
    allh = [(l, h) for l in range(nl) for h in range(nh)]; others = [x for x in allh if x not in (P, I)]
    R = random.Random(12345 + seed); rp = [ablate(m, A, B, R.sample(others, 2)) for _ in range(20)]
    r["rand_pairs_median"] = float(np.median(rp)); r["rand_pairs_max"] = max(rp)
    big = [x for x in allh if pA[x] > 0.3]
    if len(big) > 1:
        r["abl_big"] = ablate(m, A, B, big)
        r["rand_sets"] = sorted(ablate(m, A, B, R.sample([x for x in allh if x not in big], len(big))) for _ in range(20))
    for w in "kqv": r["path_" + w] = path(m, A, B, P, I, w)
    m0 = load(run, 0)
    with torch.no_grad(): r["untr_first"], r["untr_second"] = losses(m0(A["x"]), A)
    r["untr_abl_PI"] = ablate(m0, A, B, [P, I])
    r["untr_prefI"] = prefix_scores(m0, A)[I].item(); r["untr_prevP"] = prev_scores(m0, ST)[P].item()
    res[run] = r; print(run, json.dumps(r), flush=True)
    json.dump(res, open(OUT + "." + "_".join(runs) if sys.argv[1:] else OUT, "w"), indent=1)
