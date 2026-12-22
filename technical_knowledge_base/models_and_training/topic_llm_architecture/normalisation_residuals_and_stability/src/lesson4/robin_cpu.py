"""robin_cpu.py: what robin's residual stream looks like once trained, and what happens when parts are taken out (CPU, float32).
  -> out/robin.json
Texts: three disjoint sets of 48 windows of 257 tokens from TinyStories validation (held out from training), drawn with seeds 0, 1, 2.
1. sizes: the median vector length of the stream after the embedding and after each of the 16 sub-layers; the median length of each
   sub-layer's write; the largest single entry against the median entry at each point, and where the largest sits.
2. removal: next-token loss with one whole block skipped (its attention and feed-forward layer add nothing), one sub-layer skipped,
   two neighbouring blocks swapped, and k blocks skipped in the middle; each on the three sets.
3. fixed norms: every LayerNorm's divisor (the token's spread) replaced by one fixed number, the median over these texts at that norm.
Run: OMP_NUM_THREADS=4 nice -n 15 <venv>/bin/python robin_cpu.py"""
import json, os, sys, numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"))
import common as C
torch.set_grad_enabled(False); torch.set_num_threads(4)
m = C.load("robin-base", device="cpu").float(); B = m.blocks; nB = len(B)
va = C.load_bin("val"); nw = (len(va) - 1) // C.CTX
allw = np.random.default_rng(2026).permutation(nw)
SETS = [torch.from_numpy(np.stack([va[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in allw[k * 48:(k + 1) * 48]])) for k in range(3)]
F = torch.nn.functional


def run(xy, order=None, skip=(), fixed=None, collect=False):
    """order: list of block indices to run (default all, in order); skip: set of ('a'|'f', block) sub-layers that add nothing."""
    x, pos = m.embed(xy[:, :-1]); pts = [x] if collect else None; writes = []
    def nrm(n, h, key):
        if fixed is None: return n(h)
        hc = h - h.mean(-1, keepdim=True); return hc / fixed[key] * n.weight
    for i in (order if order is not None else range(nB)):
        b = B[i]
        a = b.mix(nrm(b.n1, x, (i, 1)), pos)[0]
        if ('a', i) not in skip: x = x + a
        if collect: pts.append(x); writes.append(a)
        f = b.ffn(nrm(b.n2, x, (i, 2)))
        if ('f', i) not in skip: x = x + f
        if collect: pts.append(x); writes.append(f)
    lg = m.lm_head(nrm(m.ln_f, x, ('f', 'final')))
    loss = float(F.cross_entropy(lg.reshape(-1, lg.shape[-1]), xy[:, 1:].reshape(-1)))
    return (loss, pts, writes) if collect else loss


out = dict(model="robin-base", texts="3 sets x 48 windows x 256 tokens, TinyStories validation", base=[], sizes={}, removal={}, fixed_norm={})
r3 = lambda v: round(float(v), 3)
# 1. sizes on set 0
loss, pts, wr = run(SETS[0], collect=True)
names = ["embedding"] + [f"{k} {i + 1}" for i in range(nB) for k in ("attention", "feed-forward")]
out["sizes"] = dict(points=names, stream=[r3(p.norm(dim=-1).median()) for p in pts], write=[None] + [r3(w.norm(dim=-1).median()) for w in wr],
                    max_entry=[r3(p.abs().max()) for p in pts], median_entry=[round(float(p.abs().median()), 4) for p in pts],
                    max_at_position=[int(p.abs().amax(-1).argmax() % p.shape[1]) for p in pts],
                    max_token_is_first=[float((p.abs().amax(-1).argmax(-1) == 0).float().mean()) for p in pts])
# stream size by position for the last point (is the first token special?)
out["sizes"]["last_by_position"] = [r3(pts[-1].norm(dim=-1)[:, j].median()) for j in (0, 1, 2, 10, 100, 255)]
out["base"] = [r3(run(s)) for s in SETS]; print("base", out["base"], "stream", out["sizes"]["stream"])
# 2. removal
R = out["removal"]
R["block"] = [[r3(run(s, order=[j for j in range(nB) if j != i]) - b) for s, b in zip(SETS, out["base"])] for i in range(nB)]
R["attention"] = [[r3(run(s, skip={('a', i)}) - b) for s, b in zip(SETS, out["base"])] for i in range(nB)]
R["feedforward"] = [[r3(run(s, skip={('f', i)}) - b) for s, b in zip(SETS, out["base"])] for i in range(nB)]
R["swap"] = []
for i in range(nB - 1):
    o = list(range(nB)); o[i], o[i + 1] = o[i + 1], o[i]
    R["swap"].append([r3(run(s, order=o) - b) for s, b in zip(SETS, out["base"])])
R["middle_k"] = []   # k blocks skipped, centred on the middle (blocks counted from 0: 3 and 4 are the middle of 0..7)
for k in range(0, nB + 1):
    lo = (nB - k) // 2; sk = set(range(lo, lo + k))
    R["middle_k"].append(dict(k=k, skipped=[j + 1 for j in sorted(sk)], delta=[r3(run(s, order=[j for j in range(nB) if j not in sk]) - b) for s, b in zip(SETS, out["base"])]))
print("block", R["block"]); print("swap", R["swap"]); print("middle", [(d["k"], d["delta"]) for d in R["middle_k"]])
# 3. fixed norms
def spreads(xy):
    x, pos = m.embed(xy[:, :-1]); S = {}
    sd = lambda h, n: ((h - h.mean(-1, keepdim=True)).pow(2).mean(-1) + n.eps).sqrt()
    for i, b in enumerate(B):
        S[(i, 1)] = sd(x, b.n1); x = x + b.mix(b.n1(x), pos)[0]
        S[(i, 2)] = sd(x, b.n2); x = x + b.ffn(b.n2(x))
    S[('f', 'final')] = sd(x, m.ln_f); return S
S0 = spreads(SETS[0]); fixed = {k: v.median() for k, v in S0.items()}
out["fixed_norm"] = dict(delta=[r3(run(s, fixed=fixed) - b) for s, b in zip(SETS, out["base"])],
                         spread_ratio_p90_p10=[r3(v.quantile(.9) / v.quantile(.1)) for v in S0.values()],
                         only_final=[r3(run(s, fixed={**{k: None for k in []}, **{k: v for k, v in fixed.items()}}) - b) for s, b in zip(SETS[:0], out["base"])])
# fixed only in the blocks (last norm left working), and only the last norm
def run_part(s, keys):
    def f2(xy):
        return run(xy, fixed={k: (fixed[k] if k in keys else None) for k in fixed})
    return f2(s)
def run_mixed(xy, keys):
    x, pos = m.embed(xy[:, :-1])
    def nrm(n, h, key):
        if key not in keys: return n(h)
        hc = h - h.mean(-1, keepdim=True); return hc / fixed[key] * n.weight
    for i, b in enumerate(B):
        x = x + b.mix(nrm(b.n1, x, (i, 1)), pos)[0]; x = x + b.ffn(nrm(b.n2, x, (i, 2)))
    lg = m.lm_head(nrm(m.ln_f, x, ('f', 'final')))
    return float(F.cross_entropy(lg.reshape(-1, lg.shape[-1]), xy[:, 1:].reshape(-1)))
blk = [k for k in fixed if k[0] != 'f']
out["fixed_norm"]["blocks_only"] = [r3(run_mixed(s, set(blk)) - b) for s, b in zip(SETS, out["base"])]
out["fixed_norm"]["final_only"] = [r3(run_mixed(s, {('f', 'final')}) - b) for s, b in zip(SETS, out["base"])]
del out["fixed_norm"]["only_final"]
print("fixed", out["fixed_norm"])
json.dump(out, open(os.path.join(H, "out/robin.json"), "w"), indent=1)
