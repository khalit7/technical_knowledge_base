"""Lesson 6, step 5: the world's MinHash bug (multipliers drawn below 2^31), reproduced on the world's 20-WARC test set
(ids/first_wet_test: 22,879 exact-dedup survivors), against minhash.py as it is now (multipliers up to 2^61 - 1).
The buggy code is not kept in the world; the README says only "drew its hash multipliers below 2^31". We try the
readings of that sentence and report which reproduces the README's numbers (2,184 removed; estimate 0.88 vs Jaccard 0.51).
Writes out/bug.json."""
import os, sys, json
import numpy as np, pandas as pd, xxhash
W = os.path.expanduser("~/tech_knowledge_base/") + "technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world"
sys.path.insert(0, W)
import world
from pipeline.minhash import shingles, near_dedup, signature
OUT = os.path.expanduser("~/kb_data/data/l6/out")
P = (1 << 61) - 1
keep = np.sort(world.kept("first_wet_test", "exact_dedup"))
d = pd.read_parquet(os.path.join(OUT, "docs.parquet"), columns=["doc", "text"])
ix = sorted(set((keep // 100000).tolist()))
# the test set's texts: texts/first_wet of its WARCs (the same files the full run used)
import pyarrow.parquet as pq
T = pd.concat([pq.read_table(world.path("texts", "first_wet", f"{w:03d}.parquet")).to_pandas() for w in ix])
T = T[T.doc.isin(set(keep.tolist()))].sort_values("doc")
assert len(T) == len(keep), (len(T), len(keep))
texts = T.text.tolist(); ids = T.doc.tolist()
H = [np.array([xxhash.xxh32_intdigest(s) for s in shingles(t)], dtype=np.uint64) for t in texts]
SH = [shingles(t) for t in texts]


def sigs(A, B, mask=True):
    out = np.empty((len(H), 112), dtype=np.uint64)
    with np.errstate(over="ignore"):
        for k, h in enumerate(H):
            v = (np.outer(h, A) + B) % P
            out[k] = (v & 0xFFFFFFFF if mask else v).min(axis=0)
    return out


def report(name, S):
    kept, removed = near_dedup(ids, S)
    pos = {v: i for i, v in enumerate(ids)}
    est, jac = [], []
    for doc, reason in removed:
        i, j = pos[doc], pos[int(reason.rsplit(" ", 1)[1])]
        est.append(float((S[i] == S[j]).mean())); a, b = SH[i], SH[j]; jac.append(len(a & b) / len(a | b))
    est, jac = np.array(est), np.array(jac)
    r = {"removed": len(removed), "mean_estimate_removed_vs_root": round(float(est.mean()), 3),
         "mean_jaccard_removed_vs_root": round(float(jac.mean()), 3), "share_jaccard_below_0.5": round(float((jac < 0.5).mean()), 3)}
    print(name, r, flush=True); return r


res = {"pages": len(ids)}
S_now = np.stack([signature(t) for t in texts])
res["now"] = report("now (A, B up to 2^61-1)", S_now)
for seed in [1]:
    rng = np.random.default_rng(seed)
    A = rng.integers(1, 1 << 31, 112, dtype=np.uint64); B = rng.integers(0, 1 << 31, 112, dtype=np.uint64)
    res["below31_mask"] = report("A, B below 2^31, low 32 bits kept", sigs(A, B, True))
    res["below31_nomask"] = report("A, B below 2^31, no mask", sigs(A, B, False))
    # how alike are the 112 orders? share of pages whose minimum comes from the same shingle in every order
    same = 0
    with np.errstate(over="ignore"):
        for h in H[:2000]:
            v = (np.outer(h, A) + B) % P; same += len(set(v.argmin(axis=0).tolist())) == 1
    res["below31_share_pages_one_shingle_wins_all_112"] = round(same / 2000, 3)
    same = 0
    rng = np.random.default_rng(1); A2 = rng.integers(1, P, 112, dtype=np.uint64); B2 = rng.integers(0, P, 112, dtype=np.uint64)
    with np.errstate(over="ignore"):
        for h in H[:2000]:
            v = ((np.outer(h, A2) + B2) % P) & 0xFFFFFFFF; same += len(set(v.argmin(axis=0).tolist())) == 1
    res["now_share_pages_one_shingle_wins_all_112"] = round(same / 2000, 3)
json.dump(res, open(os.path.join(OUT, "bug.json"), "w"), indent=1)
print(res)

# how many different shingles win the 112 orders, on pages with at least 300 shingles (first 2,000 such pages)
big = [h for h in H if len(h) >= 300][:2000]
rng = np.random.default_rng(1)
Ab = rng.integers(1, 1 << 31, 112, dtype=np.uint64); Bb = rng.integers(0, 1 << 31, 112, dtype=np.uint64)
rng = np.random.default_rng(1)
An = rng.integers(1, P, 112, dtype=np.uint64); Bn = rng.integers(0, P, 112, dtype=np.uint64)
with np.errstate(over="ignore"):
    wb = [len(set(((np.outer(h, Ab) + Bb) % P).argmin(axis=0).tolist())) for h in big]
    wn = [len(set((((np.outer(h, An) + Bn) % P) & 0xFFFFFFFF).argmin(axis=0).tolist())) for h in big]
    mono = [float((((np.outer(h, Ab) + Bb) % P).argmin(axis=0) == h.argmin()).mean()) for h in big]
res["winners_pages"] = len(big)
res["bug_mean_distinct_winning_shingles_of_112"] = round(float(np.mean(wb)), 1)
res["now_mean_distinct_winning_shingles_of_112"] = round(float(np.mean(wn)), 1)
res["bug_share_orders_won_by_smallest_plain_hash"] = round(float(np.mean(mono)), 3)
res["bug_share_multipliers_below_2^29"] = round(float((Ab < (1 << 29)).mean()), 3)
json.dump(res, open(os.path.join(OUT, "bug.json"), "w"), indent=1)
print({k: v for k, v in res.items() if "winn" in k or "2^29" in k or "smallest" in k})
