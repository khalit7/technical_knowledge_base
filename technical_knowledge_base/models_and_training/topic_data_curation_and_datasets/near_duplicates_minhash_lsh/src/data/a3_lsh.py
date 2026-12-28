"""Lesson 6, step 3: LSH at several settings, per WARC against global, candidate pairs with their exact Jaccard,
verification, clusters and chaining. Reads the world's saved signatures (first_wet, the 226,419 exact-dedup survivors)
and out/docs.parquet. Writes out/lsh.json, out/edges.parquet, out/agg_kept.npy.
Runs on CPU, one process (the bucketing is a Python loop, as in pipeline/minhash.py)."""
import os, sys, json, time
import numpy as np, pandas as pd
W = os.path.expanduser("~/tech_knowledge_base/") + "technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world"
sys.path.insert(0, W)
import world
from pipeline.minhash import shingles, near_dedup
OUT = os.path.expanduser("~/kb_data/data/l6/out")
S = np.load(world.path("ids", "first_wet", "minhash_signatures.npy"))
d = pd.read_parquet(os.path.join(OUT, "docs.parquet"))
ids = d.doc.to_numpy(); texts = d.text.tolist()
assert len(ids) == S.shape[0]
res = {"pages_in": int(len(ids))}


def lsh(sig, bands, rows, verify=None):
    """The world's near_dedup at any bands x rows; returns (roots per page, edges (i, j, band)).
    verify(i, j) -> bool: keep an edge only when it passes (exact check of the candidate pair)."""
    n = len(sig); parent = np.arange(n)
    def root(i):
        while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
        return i
    edges = []
    for b in range(bands):
        buckets = {}
        for i, band in enumerate(map(bytes, sig[:, b * rows:(b + 1) * rows])):
            if band in buckets:
                j = buckets[band]; edges.append((i, j, b))
                if verify is not None and not verify(i, j): continue
                r1, r2 = root(i), root(j)
                parent[max(r1, r2)] = min(r1, r2)
            else: buckets[band] = i
    roots = np.array([root(i) for i in range(n)])
    return roots, edges


t0 = time.time()
roots, edges = lsh(S, 14, 8)
removed = int((roots != np.arange(len(ids))).sum())
w_removed = world.removed("first_wet", "minhash")
assert removed == len(w_removed), (removed, len(w_removed))
res["fineweb_14x8_removed"] = removed
print("14x8 removed", removed, "matches the world", f"{time.time()-t0:.0f}s", flush=True)

# settings over the same 112 values
res["settings"] = {}
for b, r in [(56, 2), (28, 4), (16, 7), (14, 8), (8, 14), (7, 16)]:
    rr, _ = lsh(S, b, r)
    res["settings"][f"{b}x{r}"] = {"bands": b, "rows": r, "threshold": round((1 / b) ** (1 / r), 3),
                                    "removed": int((rr != np.arange(len(ids))).sum())}
    print(b, r, res["settings"][f"{b}x{r}"], flush=True)
    if (b, r) == (28, 4): np.save(os.path.join(OUT, "agg_kept.npy"), ids[rr == np.arange(len(ids))])

# per WARC against global
warc = ids // 100000; per = 0
for w in np.unique(warc):
    m = np.where(warc == w)[0]
    k, rem = near_dedup(ids[m].tolist(), S[m]); per += len(rem)
res["per_warc_removed"] = int(per)
print("per WARC removed", per, flush=True)

# exact Jaccard of every candidate edge (pairs of pages that agree on a whole band)
cache = {}
def sh(i):
    if i not in cache: cache[i] = shingles(texts[i])
    return cache[i]
def jac(i, j):
    a, b = sh(i), sh(j); return len(a & b) / len(a | b)
uniq = {}
for i, j, b in edges:
    key = (min(i, j), max(i, j))
    if key not in uniq: uniq[key] = b
E = pd.DataFrame([(i, j, b) for (i, j), b in uniq.items()], columns=["i", "j", "band"])
E["jaccard"] = [jac(i, j) for i, j in zip(E.i, E.j)]
E["est"] = (S[E.i.to_numpy()] == S[E.j.to_numpy()]).mean(axis=1)
E["doc_i"] = ids[E.i.to_numpy()]; E["doc_j"] = ids[E.j.to_numpy()]
E.to_parquet(os.path.join(OUT, "edges.parquet"))
res["candidate_pairs"] = int(len(E))
res["candidate_jaccard_bins"] = {f"{lo:.1f}": int(((E.jaccard >= lo) & (E.jaccard < lo + 0.1)).sum()) for lo in np.arange(0, 1.0, 0.1)}
res["candidate_jaccard_1"] = int((E.jaccard >= 1.0).sum())
res["candidate_below_0.5"] = int((E.jaccard < 0.5).sum()); res["candidate_below_0.75"] = int((E.jaccard < 0.75).sum())
print("candidate pairs", len(E), res["candidate_jaccard_bins"], flush=True)

# verification: an edge joins two pages only if their exact Jaccard is at least 0.75 (FineWeb's target) or 0.5
for thr in [0.5, 0.75]:
    rr, _ = lsh(S, 14, 8, verify=lambda i, j: jac(i, j) >= thr)
    res[f"verified_{thr}_removed"] = int((rr != np.arange(len(ids))).sum())
    print("verified", thr, res[f"verified_{thr}_removed"], flush=True)

# clusters and chaining: smallest pairwise Jaccard inside clusters of 3 to 40 pages
cl = pd.Series(roots).value_counts()
res["clusters"] = int((cl > 1).sum()); res["largest_cluster"] = int(cl.max())
sizes = cl[cl > 1]
res["cluster_size_counts"] = {"2": int((sizes == 2).sum()), "3-9": int(((sizes >= 3) & (sizes <= 9)).sum()),
                              "10-99": int(((sizes >= 10) & (sizes <= 99)).sum()), "100+": int((sizes >= 100).sum())}
res["pages_in_clusters"] = int(sizes.sum())
chain = []
for r, n in sizes.items():
    if 3 <= n <= 40:
        mem = np.where(roots == r)[0]
        js = [(jac(a, b), a, b) for k, a in enumerate(mem) for b in mem[k + 1:]]
        lo = min(js); chain.append({"root_doc": int(ids[r]), "size": int(n), "min_jaccard": round(lo[0], 3),
                                    "pair": [int(ids[lo[1]]), int(ids[lo[2]])]})
chain = sorted(chain, key=lambda c: c["min_jaccard"])
res["chain_clusters_checked"] = len(chain)
res["chain_min_below_0.5"] = sum(c["min_jaccard"] < 0.5 for c in chain)
res["chain_examples"] = chain[:30]
json.dump(res, open(os.path.join(OUT, "lsh.json"), "w"), indent=1)
print("done", f"{time.time()-t0:.0f}s")
