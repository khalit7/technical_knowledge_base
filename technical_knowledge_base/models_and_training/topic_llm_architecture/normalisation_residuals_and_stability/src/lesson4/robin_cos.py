"""robin_cos.py: how robin's stream adds up (added in review round 3) -> out/robin_cos.json.
On the first set of 48 held-out windows (as robin_cpu.py): for every token, the cosine between each layer's write and the stream it was
added to, the cosine between every pair of writes, and three lengths of the final stream: actual, if every write were at right angles to
everything before it (square root of the sum of squared lengths), and if all pointed the same way (lengths added). Medians over tokens.
Run: OMP_NUM_THREADS=4 nice -n 15 <venv>/bin/python robin_cos.py"""
import json, os, sys, numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"))
import common as C
torch.set_grad_enabled(False); torch.set_num_threads(4); F = torch.nn.functional
m = C.load("robin-base", device="cpu").float(); B = m.blocks
va = C.load_bin("val"); nw = (len(va) - 1) // C.CTX; allw = np.random.default_rng(2026).permutation(nw)
xy = torch.from_numpy(np.stack([va[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in allw[:48]]))
x, pos = m.embed(xy[:, :-1]); x0 = x.clone(); W, cs = [], []
for b in B:
    w = b.mix(b.n1(x), pos)[0]; cs.append(F.cosine_similarity(w, x, dim=-1)); W.append(w); x = x + w
    w = b.ffn(b.n2(x)); cs.append(F.cosine_similarity(w, x, dim=-1)); W.append(w); x = x + w
med = lambda t: round(float(t.median()), 3)
pair = [med(F.cosine_similarity(W[i], W[j], dim=-1)) for i in range(len(W)) for j in range(i + 1, len(W))]
L = torch.stack([x0.norm(dim=-1)] + [w.norm(dim=-1) for w in W])
out = dict(cos_with_stream=[med(c) for c in cs], pair_median=round(float(np.median(pair)), 3), pair_n=len(pair),
           actual=med(x.norm(dim=-1)), at_right_angles=med(L.pow(2).sum(0).sqrt()), same_direction=med(L.sum(0)))
print(out); json.dump(out, open(os.path.join(H, "out/robin_cos.json"), "w"), indent=1)
