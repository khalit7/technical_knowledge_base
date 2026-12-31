"""Lesson 19 (feeding the trainer): one fixed set of training documents written as shards sorted by quality, and the
three read orders that sparrow is trained on.

The documents: exactly the FineWeb rows that the world's run fineweb_s0 reads (tokens.stream("fineweb", B, seed 0) takes
documents in the order rng(0).permutation(N) until B = 4,882 x 32 x 1,024 + 1 tokens). So every arm reads the same
documents once (one epoch) at the same compute; only the order differs. Arm (c) is then the world's own fineweb_s0 order.

The attribute: each document's quality score, the probability of DCLM's fastText classifier (the world's stage 7,
pipeline/quality.py) that the page looks like its good side. The documents are cut into 10 quality buckets of equal
tokens (bucket 0 lowest scores), and each bucket into 8 shards of equal tokens (documents in their FineWeb file order
inside a bucket): 80 shards, written in bucket order, the way a pipeline that writes one output per bucket leaves them.

Held-out text per bucket: FineWeb rows that no arm reads, put in buckets by the same score edges, at least 200,000 bytes
of UTF-8 text each (documents drawn in a seeded order), no exact text shared with any training document; refs/bucket_<k>.parquet for the per-bucket bits per byte.

Writes (under $DC_WORLD = ~/kb_data/data/l19/w): work/scores.npy (all 573,449 FineWeb rows), work/train_docs.npy,
work/bucket_of.npy, work/shards.json, refs/bucket_0..9.parquet, work/prep.json (sizes, edges, counts).
usage: DC_WORLD=~/kb_data/data/l19/w nice -n 15 python -B prep.py   (world venv: fasttext, pyarrow)"""
import hashlib, json, os, sys, time
from multiprocessing import Pool
import numpy as np, pandas as pd, pyarrow.parquet as pq

W = os.path.expanduser("~/tech_knowledge_base/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world")
sys.path.insert(0, W)
OUT = os.path.expanduser(os.environ.get("DC_WORLD", "~/kb_data/data/l19/w"))
assert OUT.rstrip("/").endswith("l19/w")
WORK = os.path.expanduser("~/kb_data/data/l19/work")
B = 4882 * 32 * 1024 + 1
NB, SPB, HELD = 10, 8, 200_000

starts = np.fromfile(f"{OUT}/tok/fineweb.idx", dtype=np.int64)
N = len(starts) - 1; lens = np.diff(starts)


def texts():
    import world
    warcs = {w["warc"] + ".warc.gz" for w in world.warcs()[:200]}
    f = pq.ParquetFile(f"{OUT}/curated/fineweb_2024-30_000_00000.parquet")
    for rg in range(f.metadata.num_row_groups):
        t = f.read_row_group(rg, columns=["text", "file_path"]).to_pandas()
        for text, fp in zip(t.text, t.file_path):
            if fp.rsplit("/", 1)[-1] in warcs: yield text


_clf = None
def score_chunk(chunk):
    global _clf
    if _clf is None:
        from pipeline.quality import load_classifier
        _clf = load_classifier()
    from pipeline.quality import quality_score
    return [quality_score(t, _clf) for t in chunk]


def main():
    os.makedirs(WORK, exist_ok=True); t0 = time.time()
    all_texts = list(texts())
    assert len(all_texts) == N, (len(all_texts), N)
    sp = f"{WORK}/scores.npy"
    if os.path.exists(sp):
        scores = np.load(sp)
    else:
        chunks = [all_texts[i:i + 5000] for i in range(0, N, 5000)]
        with Pool(int(os.environ.get("THREADS", "6"))) as p:
            scores = np.array([s for c in p.map(score_chunk, chunks) for s in c], dtype=np.float32)
        np.save(sp, scores)
    print("scored", N, f"{time.time()-t0:.0f}s", flush=True)
    # the documents fineweb_s0 reads, in its order
    order = np.random.default_rng(0).permutation(N)
    c = np.cumsum(lens[order]); k = int(np.searchsorted(c, B)) + 1
    assert c[k - 1] >= B and c[k - 2] < B
    train = order[:k]
    np.save(f"{WORK}/train_docs.npy", train)
    # buckets of equal tokens by score (ties broken by doc index), shards inside each bucket in file order
    by_score = train[np.lexsort((train, scores[train]))]
    cum = np.cumsum(lens[by_score]); tot = cum[-1]
    bucket_of = np.full(N, -1, np.int8)
    edges, shards = [], []
    for b in range(NB):
        lo = np.searchsorted(cum, tot * b / NB, side="right"); hi = np.searchsorted(cum, tot * (b + 1) / NB, side="right") if b < NB - 1 else len(by_score)
        docs = np.sort(by_score[lo:hi]); bucket_of[docs] = b
        edges.append([float(scores[by_score[lo]]), float(scores[by_score[hi - 1]])])
        cs = np.cumsum(lens[docs]); bt = cs[-1]
        cut = [0] + [int(np.searchsorted(cs, bt * s / SPB, side="right")) for s in range(1, SPB)] + [len(docs)]
        for s in range(SPB):
            shards.append(dict(shard=len(shards), bucket=b, docs=docs[cut[s]:cut[s + 1]].tolist()))
    np.save(f"{WORK}/bucket_of.npy", bucket_of)
    json.dump(shards, open(f"{WORK}/shards.json", "w"))
    # held-out text per bucket: rows no arm reads, by the same score edges (upper edges between buckets)
    trainset = set(train.tolist()); hashes = {hashlib.sha1(all_texts[d].encode()).digest() for d in train}
    rest = np.array([d for d in range(N) if d not in trainset])
    uppers = [edges[b][1] for b in range(NB - 1)]
    rb = np.searchsorted(np.array(uppers), scores[rest], side="left")
    rng = np.random.default_rng(19); held = {}
    os.makedirs(f"{OUT}/refs", exist_ok=True)
    for b in range(NB):
        cand = rng.permutation(rest[rb == b]); pick = []
        for d in cand:
            if hashlib.sha1(all_texts[d].encode()).digest() in hashes or len(all_texts[d]) > 20000: continue
            pick.append(int(d))
            if sum(len(all_texts[x].encode()) for x in pick) >= HELD: break
        assert sum(len(all_texts[x].encode()) for x in pick) >= HELD
        pd.DataFrame({"doc": pick, "text": [all_texts[d] for d in pick]}).to_parquet(f"{OUT}/refs/bucket_{b}.parquet")
        held[b] = dict(docs=len(pick), bytes=int(sum(len(all_texts[d].encode()) for d in pick)), candidates=int((rb == b).sum()))
    info = dict(fineweb_docs=N, fineweb_tokens=int(starts[-1]), B=B, train_docs=int(k), train_tokens=int(c[k - 1]),
                buckets=NB, shards_per_bucket=SPB, shards=len(shards),
                bucket_docs=[int((bucket_of == b).sum()) for b in range(NB)],
                bucket_tokens=[int(lens[bucket_of == b].sum()) for b in range(NB)],
                shard_docs=[len(s["docs"]) for s in shards], shard_tokens=[int(lens[s["docs"]].sum()) for s in shards],
                score_edges=edges, score_mean=[float(scores[bucket_of == b].mean()) for b in range(NB)],
                held=held, seconds=round(time.time() - t0))
    json.dump(info, open(f"{WORK}/prep.json", "w"), indent=1)
    print(json.dumps({k: v for k, v in info.items() if k not in ("shard_docs", "shard_tokens")}))


if __name__ == "__main__":
    main()
