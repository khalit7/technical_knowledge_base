"""Lesson 12: the four sources of the mixing experiment, as sparrow token files.
Three come from sparrow's FineWeb rows (the 573,449 rows of the 200 pool WARCs, tok/fineweb.bin, one row per document, in
the parquet's order), cut by quality without overlap:
  edu    the rows FineWeb-Edu also keeps (same row id in FineWeb-Edu v1.4.0, CC-MAIN-2024-30: educational score >= 3)
  qa     of the other rows, the 10% that DCLM's classifier scores highest (the world's quality stage: question-and-answer style)
  web    all other FineWeb rows
and one from outside the crawl:
  wiki   English Wikipedia (wikimedia/wikipedia 20231101.en, shard 1 of 41; the reference set comes from shard 0), whole
         articles in a seeded random order until 30M tokens
Writes $DC_WORLD/tok/src_<name>.bin/.idx (uint16 tokens, documents joined by <|endoftext|>, as the world's recipes) and
work/sources.json (counts, natural shares) and work/source_examples.json (the start of a few documents per source).
usage: DC_WORLD=~/kb_data/data/l12/w nice -n 15 python -B make_sources.py   (world venv; CPU, 4 processes)"""
import hashlib, json, os, sys, multiprocessing as mp
import numpy as np, pyarrow.parquet as pq
W = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "src", "world"))
sys.path.insert(0, W); sys.path.insert(0, os.path.join(W, "pipeline"))
import world, tokens, tokenizer as T
from quality import load_classifier, quality_score
assert world.ROOT.rstrip("/").endswith("l12/w"), world.ROOT
WORK = os.path.expanduser("~/kb_data/data/l12/work"); os.makedirs(WORK, exist_ok=True)
WIKI = os.path.expanduser("~/kb_data/data/l7/dl/wiki_01.parquet")   # downloaded by lesson 7 (sha256 in its SOURCES.txt)
WIKI_TOKENS = 30_000_000

# 1. FineWeb rows of the 200 pool WARCs, in the order of tok/fineweb.idx
starts = np.fromfile(world.path("tok", "fineweb.idx"), dtype=np.int64); lens = np.diff(starts)
warcs = {w["warc"] + ".warc.gz" for w in world.warcs()[:200]}
f = pq.ParquetFile(world.path("curated", "fineweb_2024-30_000_00000.parquet"))
ids, texts, urls = [], [], []
for rg in range(f.metadata.num_row_groups):
    t = f.read_row_group(rg, columns=["id", "url", "file_path", "text"]).to_pydict()
    for i, u, fp, x in zip(t["id"], t["url"], t["file_path"], t["text"]):
        if fp.rsplit("/", 1)[-1] in warcs: ids.append(i); urls.append(u); texts.append(x)
assert len(ids) == len(lens), (len(ids), len(lens))
print("FineWeb rows", len(ids), int(lens.sum()), "tokens", flush=True)

# 2. FineWeb-Edu's rows (same id)
edu_ids = set(pq.read_table(world.path("curated", "fineweb_edu_pool.parquet"), columns=["id"]).column("id").to_pylist())
is_edu = np.array([i in edu_ids for i in ids])
print("in FineWeb-Edu", int(is_edu.sum()), flush=True)

# 3. DCLM's quality score on every row (4 processes share the loaded model by fork)
CLF = load_classifier()
def score(lo_hi):
    lo, hi = lo_hi; return [quality_score(texts[k], CLF) for k in range(lo, hi)]
chunks = [(a, min(a + 20000, len(texts))) for a in range(0, len(texts), 20000)]
with mp.get_context("fork").Pool(4) as pool:
    q = np.array([s for part in pool.map(score, chunks) for s in part])
np.save(os.path.join(WORK, "dclm_scores.npy"), q)
other = np.flatnonzero(~is_edu)
n_qa = round(len(other) * 0.10)
order = other[np.lexsort((other, -q[other]))]            # highest score first, ties by row order
is_qa = np.zeros(len(ids), bool); is_qa[order[:n_qa]] = True
cut = float(q[order[n_qa - 1]])
groups = {"edu": np.flatnonzero(is_edu), "qa": np.flatnonzero(is_qa), "web": np.flatnonzero(~is_edu & ~is_qa)}
assert sum(len(v) for v in groups.values()) == len(ids)

# 4. token files cut from fineweb.bin (no new tokenisation: same tokens as the world's FineWeb runs)
data = np.memmap(world.path("tok", "fineweb.bin"), dtype=np.uint16, mode="r")
out = {"fineweb_rows": len(ids), "fineweb_tokens": int(lens.sum()), "dclm_cut": cut, "sources": {}}
def write_rows(name, rows):
    path = world.path("tok", "src_" + name); n = 0; st = []
    with open(path + ".bin.part", "wb") as fh:
        for r in rows:
            piece = np.asarray(data[starts[r]:starts[r + 1]]); st.append(n); n += len(piece); piece.tofile(fh)
    np.array(st + [n], dtype=np.int64).tofile(path + ".idx"); os.replace(path + ".bin.part", path + ".bin")
    return n
for name, rows in groups.items():
    n = write_rows(name, rows)
    out["sources"][name] = {"docs": int(len(rows)), "tokens": int(n), "dclm_mean": float(q[rows].mean())}
    print(name, len(rows), n, flush=True)
assert sum(s["tokens"] for s in out["sources"].values()) == int(lens.sum())

# 5. Wikipedia: whole articles in a seeded order until WIKI_TOKENS; none may equal a reference-set article (url or text)
ref = pq.read_table(world.path("refs", "wikipedia.parquet"), columns=["url", "text"]).to_pydict()
ref_urls = set(ref["url"]); ref_hash = {hashlib.sha1(x.encode()).hexdigest() for x in ref["text"]}
wk = pq.read_table(WIKI, columns=["url", "title", "text"]).to_pydict()
perm = np.random.default_rng(12).permutation(len(wk["text"]))
tok = T.load(); os.environ["RAYON_NUM_THREADS"] = "4"
path = world.path("tok", "src_wiki"); n = 0; st = []; taken = []; overlap = 0
with open(path + ".bin.part", "wb") as fh:
    for b in range(0, len(perm), 2000):
        batch = []
        for k in perm[b:b + 2000]:
            if wk["url"][k] in ref_urls or hashlib.sha1(wk["text"][k].encode()).hexdigest() in ref_hash: overlap += 1; continue
            batch.append(int(k))
        for k, e in zip(batch, tok.encode_batch([wk["text"][k] for k in batch])):
            ids_ = np.array(e.ids + [T.EOT], dtype=np.uint16); st.append(n); n += len(ids_); ids_.tofile(fh); taken.append(k)
            if n >= WIKI_TOKENS: break
        if n >= WIKI_TOKENS: break
np.array(st + [n], dtype=np.int64).tofile(path + ".idx"); os.replace(path + ".bin.part", path + ".bin")
out["sources"]["wiki"] = {"docs": len(taken), "tokens": int(n), "of_articles": len(wk["text"]), "ref_overlap_skipped": overlap,
                          "bytes": sum(len(wk["text"][k].encode()) for k in taken)}
print("wiki", len(taken), n, "overlap", overlap, flush=True)
tot = sum(s["tokens"] for s in out["sources"].values())
for s in out["sources"].values(): s["natural_share"] = s["tokens"] / tot
out["total_tokens"] = tot
json.dump(out, open(os.path.join(WORK, "sources.json"), "w"), indent=1)

# 6. the start of a few documents per source (chosen by hand for the page later; personal data masked there)
rng = np.random.default_rng(0); ex = {}
for name, rows in groups.items():
    ex[name] = [{"row": int(r), "url": urls[r], "dclm": round(float(q[r]), 3), "start": texts[r][:400]} for r in rng.choice(rows, 12, replace=False)]
ex["wiki"] = [{"url": wk["url"][k], "title": wk["title"][k], "start": wk["text"][k][:400]} for k in taken[:12]]
json.dump(ex, open(os.path.join(WORK, "source_examples.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
