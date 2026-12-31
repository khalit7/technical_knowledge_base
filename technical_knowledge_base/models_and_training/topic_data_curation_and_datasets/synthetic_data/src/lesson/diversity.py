"""Lesson 14: diversity of the rephrased pool against the real pool (CPU), with the older page's measures exactly
(synthetic_data/src/scripts/measure_sets.py: openings top 10, distinct-1/2/4 over the first 100,000 words, gzip ratio,
MinHash near-duplicate share at estimated Jaccard >= 0.8 over 5-word shingles, 128 permutations, kept only for comparison
with the older page's sets) and, as the main near-duplicate measure, lesson 6's: the world's stage 6 (pipeline/minhash.py:
word 5-grams, 112 hashes in 14 bands of 8, candidates joined into clusters; 77% chance of catching a pair at Jaccard 0.75),
share of pages that are not their cluster's first.
Sample: 1,000 pages of the pool drawn with seed 14; the same pages' Medium and Q/A rewrites (after cleaning).
Also: openings of the raw generator outputs per segment (before cleaning), and example candidates for the page.
Writes work/diversity.json.  usage: nice -n 15 python -B diversity.py
"""
import gzip, json, os, re, statistics
from collections import Counter
import numpy as np, pandas as pd
from datasketch import MinHash, MinHashLSH
import sys
sys.path.insert(0, os.environ.get("DC_WORLD_CODE", os.path.expanduser("~/tech_knowledge_base/") + "technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world"))
from pipeline.minhash import signature, near_dedup   # lesson 6's settings, unchanged

L = os.path.expanduser("~/kb_data/data/l14")
BUDGET = 100_000
W = re.compile(r"[A-Za-z]+(?:'[a-z]+)?|[0-9]+")


def measure(docs):
    words = [[x.lower() for x in W.findall(d)] for d in docs]
    out = {'docs': len(docs), 'words_median': int(statistics.median(len(w) for w in words))}
    flat, txt = [], []
    for d, w in zip(docs, words):
        if len(flat) >= BUDGET: break
        flat += w; txt.append(d)
    flat = flat[:BUDGET]; out['budget_words'] = len(flat)
    for n in (1, 2, 4):
        g = [tuple(flat[i:i + n]) for i in range(len(flat) - n + 1)]
        out[f'distinct{n}'] = round(len(set(g)) / len(g), 4)
    raw = '\n'.join(txt).encode(); out['gzip_ratio'] = round(len(raw) / len(gzip.compress(raw, 9)), 3)
    op = Counter(' '.join(w[:3]) for w in words if len(w) >= 3); top = op.most_common(10)
    out['openings_top10_share'] = round(sum(c for _, c in top) / max(1, sum(op.values())), 4)
    out['openings_top3'] = [[k, c] for k, c in top[:3]]
    lsh = MinHashLSH(threshold=0.8, num_perm=128); mh = []
    for i, w in enumerate(words):
        m = MinHash(num_perm=128, seed=1)
        for j in range(max(1, len(w) - 4)): m.update(' '.join(w[j:j + 5]).encode())
        lsh.insert(str(i), m); mh.append(m)
    out['neardup_share_old128'] = round(sum(1 for m in mh if len(lsh.query(m)) > 1) / len(mh), 4)
    sig = np.stack([signature(d) for d in docs]); kept, removed = near_dedup(list(range(len(docs))), sig)
    out['neardup_share'] = round(len(removed) / len(docs), 4)          # lesson 6: 14 x 8, removed share
    out['neardup_clustered'] = round(len({i for i, _ in removed} | {int(r.split()[-1]) for _, r in removed}) / len(docs), 4)
    return out


def main():
    pool = pd.read_parquet(f"{L}/gen/pool.parquet")
    med = pd.read_parquet(f"{L}/gen/medium_docs.parquet").set_index("doc").text
    styles = {"medium": med}
    if os.path.exists(f"{L}/gen/qa_docs.parquet"):
        styles["qa"] = pd.read_parquet(f"{L}/gen/qa_docs.parquet").set_index("doc").text
    common = set(pool.doc)
    for s in styles.values(): common &= set(s.index)
    cand = np.array(sorted(common))
    pick = np.random.default_rng(14).permutation(cand)[:1000]
    real = pool.set_index("doc").text
    res = {"sample": {"docs": len(pick), "seed": 14}, "sets": {"real": measure([real[d] for d in pick])}}
    for k, s in styles.items():
        res["sets"][k] = measure([s[d] for d in pick])

    # raw outputs per segment, before cleaning: how many open with a preamble-like first line
    seg_open = {}
    for st in styles:
        files = sorted(__import__("glob").glob(f"{L}/gen/{st}/shard_*.parquet"))
        df = pd.concat([pd.read_parquet(f, columns=["output", "finish", "out_tokens"]) for f in files])
        first = df.output.str.strip().str.split("\n").str[0].str.lower().str.slice(0, 40)
        op = Counter(" ".join(W.findall(x)[:3]) for x in first)
        seg_open[st] = dict(segments=len(df), top5=[[k, int(c)] for k, c in op.most_common(5)],
                            out_tokens_median=int(df.out_tokens.median()), out_tokens_p99=int(df.out_tokens.quantile(0.99)),
                            out_tokens_max=int(df.out_tokens.max()), cut_at_cap=int((df.finish == "length").sum()))
    res["segment_openings_raw"] = seg_open

    # example candidates: one-segment pages of 120 to 260 words with no e-mail, phone or URL
    PII = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+|\+?\d[\d ()-]{8,}\d|https?://|www\.")
    seg = pd.read_parquet(f"{L}/gen/segments.parquet")
    one = seg.groupby("doc").size(); one = set(one[one == 1].index)
    c = []
    for d in np.random.default_rng(7).permutation(sorted(one & common)):
        t = real[d]; n = len(t.split())
        if 120 <= n <= 260 and not PII.search(t) and not PII.search(styles["medium"][d]):
            c.append(int(d))
        if len(c) >= 40: break
    res["example_candidates"] = c
    json.dump(res, open(f"{L}/work/diversity.json", "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "example_candidates"}, indent=1))


if __name__ == "__main__":
    main()
