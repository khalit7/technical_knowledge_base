"""Lesson 9: an embedding search over the copies put into sparrow's data (section 4). Every ARC-Easy item (question and
answer) and every V, P and T copy is embedded with Qwen3-Embedding-0.6B (multilingual; last-token pooling, normalised; CPU).
For each copy: its nearest item among all 2,376 and the cosine to its own item. Baseline: for each item, the cosine to its
nearest OTHER item (how close two different test items get). Writes out/embed.json."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import torch, numpy as np
torch.set_num_threads(4)
from transformers import AutoTokenizer, AutoModel
import recipes_l9 as R, eval as E
M = "Qwen/Qwen3-Embedding-0.6B"
tk = AutoTokenizer.from_pretrained(M, padding_side="left"); m = AutoModel.from_pretrained(M, torch_dtype=torch.float32).eval()
def emb(texts, bs=32):
    out = []
    for i in range(0, len(texts), bs):
        b = tk(texts[i:i + bs], padding=True, truncation=True, max_length=256, return_tensors="pt")
        with torch.no_grad(): h = m(**b).last_hidden_state[:, -1]
        out.append(torch.nn.functional.normalize(h, dim=-1).numpy())
    return np.concatenate(out)
its = E.items("arc_easy"); items = [c + e[r] for c, e, r in its]
v, p, t = R.copies()
X = emb(items); sim = X @ X.T; np.fill_diagonal(sim, -1)
res = dict(model=M, other_nearest=dict(median=float(np.median(sim.max(1))), p99=float(np.percentile(sim.max(1), 99)), max=float(sim.max())), groups={})
for g, src in (("P", p), ("T", t)):
    ks = sorted(src); Y = emb([src[k] for k in ks]); S = Y @ X.T
    own = np.array([S[i, k] for i, k in enumerate(ks)]); top = S.argmax(1)
    res["groups"][g] = dict(n=len(ks), own_median=float(np.median(own)), own_min=float(own.min()),
                           rank1=int(sum(int(top[i]) == k for i, k in enumerate(ks))),
                           above_other_p99=int((own > res["other_nearest"]["p99"]).sum()))
    print(g, res["groups"][g])
print(res["other_nearest"])
json.dump(res, open(os.path.expanduser("~/kb_data/data/l9/out/embed.json"), "w"), indent=1)
