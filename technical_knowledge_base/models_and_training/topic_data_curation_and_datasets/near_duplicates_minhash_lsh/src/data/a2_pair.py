"""Lesson 6, step 2: the worked pair and the opening's numbers.
 - the Craft and Cocktails pair (docs 3906261, 3906262, WARC 39): shingles, Jaccard, the 112 values, bands
 - two pages of the largest cluster (Cloudflare's email-protection notice), with sites and request ids masked
 - the all-pairs count for the pool's MinHash input, and the measured cost of exact Jaccard per pair
 - the toy (CS336's characteristic matrix): 5 shingles, A = {s1..s4}, B = {s1,s2,s3,s5}: share of the 120 orders in which
   the first shingle of the union (in that order) is shared
Writes out/pair.json."""
import os, sys, json, time, itertools, re
import numpy as np, pandas as pd
W = os.path.expanduser("~/tech_knowledge_base/") + "technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world"
sys.path.insert(0, W)
import world
from pipeline.minhash import shingles, signature
from pipeline.exact_dedup import text_hash
OUT = os.path.expanduser("~/kb_data/data/l6/out")
d = pd.read_parquet(os.path.join(OUT, "docs.parquet"))
pos = {v: i for i, v in enumerate(d.doc)}
S = np.load(world.path("ids", "first_wet", "minhash_signatures.npy"), mmap_mode="r")
res = {}

a, b = 3906261, 3906262
ta, tb = d.text[pos[a]], d.text[pos[b]]
A, B = shingles(ta), shingles(tb)
wa = re.sub(r"[^\w\s]", "", ta.lower()).split(); wb = re.sub(r"[^\w\s]", "", tb.lower()).split()
eq = np.asarray(S[pos[a]] == S[pos[b]])
assert (signature(ta) == S[pos[a]]).all() and (signature(tb) == S[pos[b]]).all()
res["craft"] = {"docs": [a, b], "urls": [d.url[pos[a]], d.url[pos[b]]], "texts": [ta, tb],
                "words": [len(wa), len(wb)], "shingles": [len(A), len(B)], "shared": len(A & B), "union": len(A | B),
                "jaccard": len(A & B) / len(A | B), "only_a": sorted(A - B), "only_b": sorted(B - A),
                "hash_a": text_hash(ta), "hash_b": text_hash(tb),
                "agree": int(eq.sum()), "estimate": float(eq.mean()), "agree_vector": eq.astype(int).tolist(),
                "bands_matched": [int(k) + 1 for k in np.nonzero(eq.reshape(14, 8).all(axis=1))[0]],
                "p_candidate": 1 - (1 - (len(A & B) / len(A | B)) ** 8) ** 14,
                "sd": float(np.sqrt((len(A & B) / len(A | B)) * (1 - len(A & B) / len(A | B)) / 112)),
                "first_words_a": wa[:12], "sig_a_first8": [int(x) for x in S[pos[a]][:8]], "sig_b_first8": [int(x) for x in S[pos[b]][:8]]}
print({k: v for k, v in res["craft"].items() if k not in ("texts", "agree_vector")})

# the largest cluster: Cloudflare's notice. Two members, their Jaccard, what differs (masked on the page)
r = world.removed("first_wet", "minhash"); r["root"] = r.reason.str.extract(r"of (\d+)").astype(int)
root = int(r.root.value_counts().index[0]); mem = [root] + r[r.root == root].doc.tolist()
res["cloud"] = {"root": root, "size": len(mem), "hosts": int(pd.Series([d.url[pos[m]].split("/")[2] for m in mem]).nunique())}
x, y = mem[0], mem[1]
X, Y = shingles(d.text[pos[x]]), shingles(d.text[pos[y]])
res["cloud"].update({"pair": [x, y], "shingles": [len(X), len(Y)], "shared": len(X & Y), "jaccard": len(X & Y) / len(X | Y),
                     "text_root": d.text[pos[x]], "distinct_text_hashes": int(len({text_hash(d.text[pos[m]]) for m in mem}))})
J = [len(shingles(d.text[pos[m]]) & X) / len(shingles(d.text[pos[m]]) | X) for m in mem[1:]]
res["cloud"]["jaccard_to_root"] = {"min": min(J), "median": float(np.median(J)), "max": max(J)}
print({k: v for k, v in res["cloud"].items() if k != "text_root"})

# all pairs
n = len(d); res["pairs"] = {"pages": n, "pairs": n * (n - 1) // 2}
rng = np.random.default_rng(0); idx = rng.choice(n, 2000, replace=False)
sets = [shingles(d.text[i]) for i in idx]
t0 = time.perf_counter(); k = 0
for i in range(0, 2000, 2):
    for j in range(1, 200, 2):
        s1, s2 = sets[i], sets[j]; _ = len(s1 & s2) / len(s1 | s2); k += 1
dt = (time.perf_counter() - t0) / k
res["pairs"].update({"seconds_per_pair": dt, "pairs_timed": k, "days_one_core": res["pairs"]["pairs"] * dt / 86400,
                     "mean_shingles": float(np.mean([len(s) for s in sets]))})
t0 = time.perf_counter()
for i in idx[:500]: signature(d.text[i])
res["pairs"]["seconds_per_signature"] = (time.perf_counter() - t0) / 500
print(res["pairs"])

# toy: 5 shingles, A = {1,2,3,4}, B = {1,2,3,5}; for each of the 120 orders, do the two minimums agree?
A0, B0 = {1, 2, 3, 4}, {1, 2, 3, 5}; agree = 0
for order in itertools.permutations(range(1, 6)):
    rank = {s: k for k, s in enumerate(order)}
    agree += min(A0, key=rank.get) == min(B0, key=rank.get)
res["toy"] = {"orders": 120, "agree": agree, "share": agree / 120}
print(res["toy"])
json.dump(res, open(os.path.join(OUT, "pair.json"), "w"), indent=1, ensure_ascii=False)
