"""Which of the 14 bands matched for each pair of the chain example (section 5), from the world's saved signatures
(rows in the order of out/docs.parquet, checked by a1_docs.py). Run with the world's venv. Output: out/chain_bands.json.
Result 2026-12-28: kept page and middle page: band 8 (63 of 112 equal); middle and far page: band 14 (40); kept and far: none (33)."""
import json, os, numpy as np, pandas as pd
L6 = os.path.expanduser("~/kb_data/data/l6")
ids = pd.read_parquet(f"{L6}/out/docs.parquet", columns=["doc"]).doc.to_numpy(); pos = {x: i for i, x in enumerate(ids)}
S = np.load(os.path.expanduser("~/kb_data/data/world/ids/first_wet/minhash_signatures.npy"), mmap_mode="r")
ch = [1310273, 16810061, 10424900]; out = {}
for a, b in [(0, 1), (1, 2), (0, 2)]:
    A, B = S[pos[ch[a]]], S[pos[ch[b]]]
    out[f"{a}-{b}"] = dict(bands=[k + 1 for k in range(14) if (A[k * 8:(k + 1) * 8] == B[k * 8:(k + 1) * 8]).all()], agree=int((A == B).sum()))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "chain_bands.json"), "w"), indent=1); print(out)
