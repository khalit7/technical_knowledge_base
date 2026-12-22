"""robin_read.py: the readability rule for robin's units, second version -> out/robin_read.json. CPU (4 threads), seconds.
The first rule (robin_ffn.py, fixed before looking) read every unit's value through all 4,096 rows of the output table. Random directions then
passed it far too easily (threshold cosine 0.74): their ten words were mostly tokens the stories almost never use, whose rows are nearly the
same (lesson 1's glitch tokens), so units passed less often than random directions (0.7% against 5%). This version, fixed after seeing that and
before looking at any unit's words again: read values only through the rows of tokens that occur at least 1,000 times in robin's 486 million
training tokens, for units and random directions alike; a side of a unit is readable if its ten words are more alike (mean pairwise cosine of
their rows) than the ten words of 95% of 2,000 random directions; a unit is readable if either side is.
python robin_read.py"""
import json, os, sys, random, numpy as np, torch, torch.nn.functional as F
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"))
import common as C
torch.set_grad_enabled(False); torch.set_num_threads(4)
m = C.load("robin-base", device="cpu"); W = m.wte.weight; NB, NU = len(m.blocks), m.blocks[0].ffn.up.out_features
say = lambda i: C.decode([int(i)]) if int(i) else "<|endoftext|>"
cnt = np.bincount(np.asarray(C.load_bin("train")), minlength=C.VOCAB)
keep = torch.tensor(np.nonzero(cnt[:4096] >= 1000)[0]); Wk = W[keep]; E = F.normalize(Wk, dim=-1)
def coh_words(U):                                       # U: (n, 512) directions; returns per side coherence and top 8 words
    z = U @ Wk.T; r = []; wd = []
    for s in (z, -z):
        t = s.topk(10, dim=-1).indices; e = E[t]; c = e @ e.transpose(1, 2); r.append((c.sum((1, 2)) - 10) / 90); wd.append(keep[t[:, :8]])
    return r, wd
g = torch.Generator().manual_seed(0); (a, b), _ = coh_words(torch.randn(2000, W.shape[1], generator=g) * m.ln_f.weight)
rnd = torch.maximum(a, b); thr = float(rnd.sort().values[int(0.95 * len(rnd))])
res = []; per = []
for l, bl in enumerate(m.blocks):
    V = bl.ffn.down.weight; U = ((V - V.mean(0, keepdim=True)) * m.ln_f.weight[:, None]).T
    (a, b), (wp, wn) = coh_words(U); ok = torch.maximum(a, b) > thr; per.append(round(float(ok.float().mean()), 4))
    res += [[l, i, float(a[i]), float(b[i]), wp[i].tolist(), wn[i].tolist()] for i in range(NU)]
rs = random.Random(1); allu = [[l, i] for l in range(NB) for i in range(NU)]; sample = rs.sample(allu, 12)       # the same sample as robin_ffn.py
lookup = {(r[0], r[1]): r for r in res}
card = lambda l, i: (lambda r: dict(block=l + 1, unit=i, coh=[round(r[2], 3), round(r[3], 3)], readable=[r[2] > thr, r[3] > thr],
                     words=[[say(x) for x in r[4]], [say(x) for x in r[5]]]))(lookup[(l, i)])
out = dict(kept_tokens=int(len(keep)), threshold=round(thr, 4), random_pass=round(float((rnd > thr).float().mean()), 4), by_block=per,
           all=round(sum(max(r[2], r[3]) > thr for r in res) / len(res), 4), pos_side=round(sum(r[2] > thr for r in res) / len(res), 4),
           neg_side=round(sum(r[3] > thr for r in res) / len(res), 4), sample=[card(l, i) for l, i in sample], ball_unit=card(7, 1690))
json.dump(out, open(os.path.join(H, "out/robin_read.json"), "w"), indent=1)
print({k: v for k, v in out.items() if k not in ("sample",)})
for c in out["sample"]: print(c["block"], c["unit"], c["coh"], c["readable"], c["words"])
