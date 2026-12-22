"""robin_freeze0.py: robin's 17 norms frozen (each token divided by one fixed number, the median spread over these texts at that norm,
as in robin_cpu.py), once for every token and once with the first token of each window left to its own norm -> out/robin_freeze0.json.
Added after review round 1 (the expert's check found most of the cost on the first token). Same three sets of 48 windows as robin_cpu.py.
Run: OMP_NUM_THREADS=4 nice -n 15 <venv>/bin/python robin_freeze0.py"""
import json, os, sys, numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"))
import common as C
torch.set_grad_enabled(False); torch.set_num_threads(4); F = torch.nn.functional
m = C.load("robin-base", device="cpu").float(); B = m.blocks
va = C.load_bin("val"); nw = (len(va) - 1) // C.CTX; allw = np.random.default_rng(2026).permutation(nw)
SETS = [torch.from_numpy(np.stack([va[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in allw[k * 48:(k + 1) * 48]])) for k in range(3)]
sd = lambda h, eps=1e-5: ((h - h.mean(-1, keepdim=True)).pow(2).mean(-1, keepdim=True) + eps).sqrt()


def run(xy, med=None, exempt0=False, collect=None):
    x, pos = m.embed(xy[:, :-1])
    def nrm(n, h, k):
        if collect is not None: collect[k] = sd(h)
        if med is None: return n(h)
        out = (h - h.mean(-1, keepdim=True)) / med[k] * n.weight
        if exempt0: out[:, 0] = n(h)[:, 0]
        return out
    for i, b in enumerate(B):
        x = x + b.mix(nrm(b.n1, x, (i, 1)), pos)[0]; x = x + b.ffn(nrm(b.n2, x, (i, 2)))
    return float(F.cross_entropy(m.lm_head(nrm(m.ln_f, x, "f")).flatten(0, 1), xy[:, 1:].flatten()))


S = {}; base = [run(SETS[0], collect=S)] + [run(s) for s in SETS[1:]]; med = {k: v.median() for k, v in S.items()}
r3 = lambda v: round(float(v), 3)
out = dict(base=[r3(b) for b in base], frozen_all=[r3(run(s, med) - b) for s, b in zip(SETS, base)],
           frozen_except_first=[r3(run(s, med, True) - b) for s, b in zip(SETS, base)],
           spread_block4_first=r3(S[(3, 1)][:, 0].median()), spread_block4_others=r3(S[(3, 1)][:, 1:].median()))
print(out); json.dump(out, open(os.path.join(H, "out/robin_freeze0.json"), "w"), indent=1)
