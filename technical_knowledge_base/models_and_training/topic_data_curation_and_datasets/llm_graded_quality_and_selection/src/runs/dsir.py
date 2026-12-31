"""Lesson 8, selector 3: importance resampling (DSIR, Xie et al. 2023), as p-lambda/dsir commit 4802a1c does it
(data_selection/hashed_ngram_dsir.py, base.py): lowercase, NLTK's word-punct split (regex \\w+|[^\\w\\s]+), every word and
every pair of neighbouring words hashed with sha256 into 10,000 buckets; p_target and p_raw = bucket counts / total;
log weight of a page = sum over buckets of count * (log(p_target + 1e-8) - log(p_raw + 1e-8)); pages under 100 words are
not eligible (min_example_length=100); resample = log weight + Gumbel(0,1) noise (seed 0), take the top.
Raw = the lesson's pool (out/pool.parquet). Target = Wikipedia articles (wikimedia/wikipedia 20231101.en, the world's
3,000 raw rows) minus the 823 in the course's Wikipedia reference set (by URL), so the reference text is never a target.
Writes out/dsir.parquet (doc, logw, words, eligible) and out/dsir_meta.json."""
import os, re, json, hashlib, numpy as np, pandas as pd, pyarrow as pa, pyarrow.parquet as pq
from multiprocessing import Pool
OUT = os.path.expanduser("~/kb_data/data/l8/out"); WD = os.path.expanduser("~/kb_data/data/world")
NB = 10000; TOK = re.compile(r"\w+|[^\w\s]+")


def feats(text, cache={}):
    w = TOK.findall(text.lower()); c = np.zeros(NB, np.int32)
    for g in w + [a + " " + b for a, b in zip(w, w[1:])]:
        h = cache.get(g)
        if h is None:
            h = int(hashlib.sha256(g.encode("utf-8")).hexdigest(), 16) % NB
            if len(cache) < 3_000_000: cache[g] = h
        c[h] += 1
    return c, len(w)


def count_all(texts):
    tot = np.zeros(NB, np.int64); out = []
    for t in texts:
        c, n = feats(t); tot += c; out.append((c, n))
    return tot, out


def job(chunk):
    tot, per = count_all(chunk)
    return tot, np.stack([c for c, _ in per]).astype(np.int32), np.array([n for _, n in per])


if __name__ == "__main__":
    pool = pq.read_table(os.path.join(OUT, "pool.parquet"), columns=["doc", "text"]).to_pandas()
    wraw = pd.read_parquet(os.path.join(WD, "refs/raw/wikipedia.parquet")); wref = pd.read_parquet(os.path.join(WD, "refs/wikipedia.parquet"))
    target = wraw[~wraw.url.isin(set(wref.url))]
    t_counts, _ = count_all(target.text.tolist())
    chunks = [pool.text.iloc[i:i + 2000].tolist() for i in range(0, len(pool), 2000)]
    with Pool(int(os.environ.get("DC_THREADS", "4"))) as P:
        res = P.map(job, chunks)
    r_counts = sum(r[0] for r in res)
    pt, pr = t_counts / t_counts.sum(), r_counts / r_counts.sum()
    log_diff = np.log(pt + 1e-8) - np.log(pr + 1e-8)
    logw = np.concatenate([r[1].astype(np.float64) @ log_diff for r in res]); words = np.concatenate([r[2] for r in res])
    kl = lambda p, q: float(np.sum(p * (np.log(p + 1e-8) - np.log(q + 1e-8))))
    pq.write_table(pa.table({"doc": pool.doc.values, "logw": logw, "words": words, "eligible": words >= 100}), os.path.join(OUT, "dsir.parquet"))
    top = np.argsort(-log_diff)[:15]
    json.dump(dict(target_docs=len(target), target_words=int(sum(len(TOK.findall(t.lower())) for t in target.text)),
                   target_ngrams=int(t_counts.sum()), raw_ngrams=int(r_counts.sum()), eligible=int((words >= 100).sum()),
                   pool=len(pool), kl_target_raw=kl(pt, pr), log_diff_top=[[int(b), float(log_diff[b])] for b in top]),
              open(os.path.join(OUT, "dsir_meta.json"), "w"), indent=1)
    np.save(os.path.join(OUT, "dsir_logdiff.npy"), log_diff)
    print("done", len(target), "target docs;", int((words >= 100).sum()), "eligible of", len(pool))
