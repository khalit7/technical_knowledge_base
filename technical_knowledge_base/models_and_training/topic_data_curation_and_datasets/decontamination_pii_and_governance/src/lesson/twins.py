"""Lesson 9 (fix list 4, N3): how many pairs of different ARC-Easy items are as close as a copy is to its item. Every item
(question and answer, as embed.py embeds it) with Qwen3-Embedding-0.6B on the CPU; for the paraphrases' and translations'
median cosines to their own item (out/embed.json): the number of pairs of different items above each, and the number of items
with at least one other item above it. Writes out/twins.json."""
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
X = emb(items); sim = X @ X.T; np.fill_diagonal(sim, -1)
EJ = json.load(open(os.path.expanduser("~/kb_data/data/l9/out/embed.json")))
iu = np.triu_indices(len(items), 1); pairs = sim[iu]
res = dict(n_items=len(items), n_pairs=int(len(pairs)), p99_check=float(np.percentile(sim.max(1), 99)), at={})
for g in ("P", "T"):
    c = EJ["groups"][g]["own_median"]
    res["at"][g] = dict(cos=c, pairs_above=int((pairs > c).sum()), items_with_twin_above=int((sim.max(1) > c).sum()))
json.dump(res, open(os.path.expanduser("~/kb_data/data/l9/out/twins.json"), "w"), indent=1); print(res)
