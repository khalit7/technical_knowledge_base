"""Lesson 6, review round 1: the world's code pairs each page with the FIRST page stored in its bucket. Checking every
pair inside each bucket instead (as the textbook definition says) gives how many pairs, and what a check at 0.75 and 0.5
removes then? Also the true steepest point of 1 - (1 - s^8)^14. Writes out/allpairs.json. CPU, one process."""
import os, sys, json, itertools
import numpy as np, pandas as pd
W = os.path.expanduser("~/tech_knowledge_base/") + "technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world"
sys.path.insert(0, W)
import world
from pipeline.minhash import shingles
OUT = os.path.expanduser("~/kb_data/data/l6/out")
S = np.load(world.path("ids", "first_wet", "minhash_signatures.npy"))
texts = pd.read_parquet(os.path.join(OUT, "docs.parquet")).text.tolist(); n = len(texts)
pairs = set()
for b in range(14):
    g = {}
    for i, band in enumerate(map(bytes, S[:, b * 8:(b + 1) * 8])): g.setdefault(band, []).append(i)
    for v in g.values():
        if len(v) > 1: pairs.update(itertools.combinations(v, 2))
cache = {}
def sh(i):
    if i not in cache: cache[i] = shingles(texts[i])
    return cache[i]
J = {p: len(sh(p[0]) & sh(p[1])) / len(sh(p[0]) | sh(p[1])) for p in pairs}
def removed(th):
    parent = list(range(n))
    def root(i):
        while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
        return i
    for (i, j), v in J.items():
        if v >= th:
            a, c = root(i), root(j)
            if a != c: parent[max(a, c)] = min(a, c)
    return sum(root(i) != i for i in range(n))
P = lambda s: 1 - (1 - s ** 8) ** 14
xs = np.linspace(0.3, 0.95, 65001); d = np.gradient(P(xs), xs)
res = {"pairs_in_buckets": len(pairs), "removed_all_pairs_0.75": removed(0.75), "removed_all_pairs_0.5": removed(0.5),
       "removed_all_pairs_nocheck": removed(-1), "steepest_point": round(float(xs[d.argmax()]), 3),
       "s_at_half": round(float(xs[np.abs(P(xs) - 0.5).argmin()]), 3), "P_0.75": round(P(0.75), 3)}
json.dump(res, open(os.path.join(OUT, "allpairs.json"), "w"), indent=1); print(res)
