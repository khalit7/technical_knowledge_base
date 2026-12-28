"""Lesson 6, review round 3: the worked example of the bug, on one real page of the pool with 15 shingles, the fewest any page has.
Uses the reconstruction's draw (a5_bug.py: numpy default_rng(1), A then B below 2^31). For two of its 112 functions it
gives every shingle's x, A*x + B, the number of subtractions of P, (A*x + B) mod P and the value with the 32-bit cut;
and for the page, over all 112 functions: how many take their minimum on the smallest x, and how many different
minimums there are with and without the cut. Writes out/bug_example.json (read by make_page_js.py)."""
import os, sys, json
import numpy as np, pandas as pd, xxhash
W = os.path.expanduser("~/tech_knowledge_base/") + "technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world"
sys.path.insert(0, W)
from pipeline.minhash import shingles
OUT = os.path.expanduser("~/kb_data/data/l6/out")
P = (1 << 61) - 1
rng = np.random.default_rng(1)
A = rng.integers(1, 1 << 31, 112, dtype=np.uint64); B = rng.integers(0, 1 << 31, 112, dtype=np.uint64)
d = pd.read_parquet(os.path.join(OUT, "docs.parquet"), columns=["doc", "text"])
page = None
for doc, t in zip(d.doc, d.text):
    sh = shingles(t)
    if len(sh) == 15: page = (int(doc), sorted(xxhash.xxh32_intdigest(s) for s in sh)); break
doc, xs = page
x = np.array(xs, dtype=np.uint64)
raw = np.outer(x, A) + B                       # exact: below 2^63 + 2^31, no uint64 wrap
k = raw // np.uint64(P); v = raw % np.uint64(P); cut = v & np.uint64(0xFFFFFFFF)
mins = v.argmin(axis=0); minc = cut.argmin(axis=0)
def first_after_drop(t): return [0] + [i for i in range(1, len(x)) if k[i, t] != k[i - 1, t]]
assert all(int(mins[t]) in first_after_drop(t) for t in range(112))
# two functions to draw: multipliers above 2^30 (two or three drops on this page), minimum on the smallest x
# first: a function with at least two drops whose minimum is the smallest x; second: one with drops elsewhere whose
# minimum is the first shingle after a drop (the other case), if the page has one; otherwise again the smallest x
cand = [t for t in range(112) if int(k[:, t].max()) >= 2 and mins[t] == 0]
t1 = cand[0]
other = [t for t in range(112) if mins[t] != 0 and int(k[:, t].max()) >= 1]
t2 = other[0] if other else next(t for t in cand[1:] if first_after_drop(t)[1:] != first_after_drop(t1)[1:])
fn = lambda t: {"t": t, "A": int(A[t]), "B": int(B[t]), "k": k[:, t].tolist(), "raw_over_P": [int(r) / P for r in raw[:, t]],
                "mod_over_P": [int(r) / P for r in v[:, t]], "cut": [int(c) for c in cut[:, t]], "min": int(mins[t]),
                "min_cut": int(minc[t]), "candidates": first_after_drop(t)}
res = {"doc": doc, "n": len(xs), "x": [int(i) for i in xs], "P": P,
       "f1": fn(t1), "f2": fn(t2),
       "page_share_min_on_smallest_x": round(float((mins == 0).mean()), 3),
       "page_functions_min_on_smallest_x": int((mins == 0).sum()),
       "page_distinct_min_bug": int(len(set(mins.tolist()))), "page_distinct_min_cut": int(len(set(minc.tolist()))),
       "page_cut_functions_min_on_smallest_x": int((minc == 0).sum()), "max_k": int(k.max())}
json.dump(res, open(os.path.join(OUT, "bug_example.json"), "w"), indent=1)
print({a: b for a, b in res.items() if a not in ("f1", "f2", "x")}, "f1", t1, res["f1"]["k"], "f2", t2, res["f2"]["k"], res["f1"]["min_cut"], res["f2"]["min_cut"])
