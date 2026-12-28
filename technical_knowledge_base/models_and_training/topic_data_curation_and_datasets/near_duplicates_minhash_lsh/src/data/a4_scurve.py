"""Lesson 6, step 4: the S-curve measured. Pairs of pages are found with an INDEPENDENT MinHash (64 new hash orders,
seed 7, 32 bands of 2 rows: catches pairs from Jaccard about 0.2 up), their exact Jaccard is computed from the shingle
sets, and for each pair we check whether FineWeb's setting (the world's 112 values, 14 bands of 8) made it a candidate.
Because the pairs were chosen with other hash orders, the candidate rate per Jaccard bin can be compared with
1 - (1 - s^8)^14. Also records the MinHash estimate (share of the 112 values that agree) for the spread.
Writes out/scurve.json and out/pairs.parquet."""
import os, sys, json
from multiprocessing import Pool
import numpy as np, pandas as pd, xxhash
W = os.path.expanduser("~/tech_knowledge_base/") + "technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world"
sys.path.insert(0, W)
import world
from pipeline.minhash import shingles
OUT = os.path.expanduser("~/kb_data/data/l6/out")
P = (1 << 61) - 1
rng = np.random.default_rng(7)
A2 = rng.integers(1, P, 64, dtype=np.uint64); B2 = rng.integers(0, P, 64, dtype=np.uint64)


def sig2(text):
    h = np.array([xxhash.xxh32_intdigest(s) for s in shingles(text)], dtype=np.uint64)
    with np.errstate(over="ignore"):
        return (((np.outer(h, A2) + B2) % P) & 0xFFFFFFFF).min(axis=0)


def chunk(ts): return np.stack([sig2(t) for t in ts])


if __name__ == "__main__":
    d = pd.read_parquet(os.path.join(OUT, "docs.parquet"), columns=["doc", "text"]); texts = d.text.tolist()
    S = np.load(world.path("ids", "first_wet", "minhash_signatures.npy"))
    with Pool(6) as p: S2 = np.concatenate(p.map(chunk, [texts[i:i + 3000] for i in range(0, len(texts), 3000)]))
    pairs = set(); r = np.random.default_rng(0)
    for b in range(32):
        buckets = {}
        for i, band in enumerate(map(bytes, S2[:, 2 * b:2 * b + 2])): buckets.setdefault(band, []).append(i)
        for mem in buckets.values():
            if len(mem) < 2: continue
            k = min(20, len(mem) * (len(mem) - 1) // 2)        # at most 20 pairs a bucket, so big clusters do not dominate
            for _ in range(k):
                a, c = r.choice(mem, 2, replace=False); pairs.add((min(a, c), max(a, c)))
    pairs = np.array(sorted(pairs)); print("pairs found", len(pairs), flush=True)
    # sample up to 600 pairs per Jaccard bin of 0.05 from Jaccard 0.2; exact Jaccard first on a random subset
    r.shuffle(pairs); rows = []; per_bin = {}
    cache = {}
    def sh(i):
        if i not in cache: cache[i] = shingles(texts[i])
        return cache[i]
    for a, c in pairs[:400000]:
        x, y = sh(a), sh(c); j = len(x & y) / len(x | y)
        bn = int(j * 20)
        if j < 0.2 or per_bin.get(bn, 0) >= 600: continue
        per_bin[bn] = per_bin.get(bn, 0) + 1
        eq = S[a] == S[c]
        cand = bool(eq.reshape(14, 8).all(axis=1).any())
        rows.append((int(a), int(c), j, float(eq.mean()), cand))
        if len(cache) > 200000: cache.clear()
    T = pd.DataFrame(rows, columns=["i", "j", "jaccard", "est", "candidate"])
    T.to_parquet(os.path.join(OUT, "pairs.parquet"))
    out = []
    for bn in sorted(per_bin):
        m = T[(T.jaccard * 20).astype(int) == bn]; s = (bn + 0.5) / 20
        out.append({"bin": [bn / 20, (bn + 1) / 20], "pairs": int(len(m)), "measured": round(float(m.candidate.mean()), 3),
                    "formula_mid": round(1 - (1 - s ** 8) ** 14, 3),
                    "formula_mean": round(float((1 - (1 - m.jaccard ** 8) ** 14).mean()), 3),
                    "est_mean": round(float(m.est.mean()), 3), "est_sd": round(float(m.est.std()), 3),
                    "jaccard_mean": round(float(m.jaccard.mean()), 3)})
        print(out[-1], flush=True)
    json.dump({"pairs_found": int(len(pairs)), "bins": out}, open(os.path.join(OUT, "scurve.json"), "w"), indent=1)
