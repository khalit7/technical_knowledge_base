"""Lesson 8, perplexity check: which pool pages did the reference model (world run fineweb_s0) read during training?
fineweb_s0 read 159,973,377 tokens of the FineWeb rows of the 200 WARCs in the seeded order of tokens.stream (seed 0).
Rebuild that order, list the FineWeb rows it read (by URL), and mark each pool page (WET text): in FineWeb's rows or not,
and read by the reference model or not. Writes out/seen.parquet (doc, in_fineweb, seen)."""
import os, sys, numpy as np, pandas as pd, pyarrow.parquet as pq
W = os.path.expanduser("~/tech_knowledge_base/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world")
sys.path.insert(0, W); import world
OUT = os.path.expanduser("~/kb_data/data/l8/out")
# FineWeb rows in the same order as recipes.fineweb_texts (row groups in order, rows whose WARC is in the pool)
warcs = {w["warc"] + ".warc.gz" for w in world.warcs()[:200]}
f = pq.ParquetFile(world.path("curated", "fineweb_2024-30_000_00000.parquet")); urls = []
for rg in range(f.metadata.num_row_groups):
    t = f.read_row_group(rg, columns=["url", "file_path"]).to_pandas()
    urls += [u for u, fp in zip(t.url, t.file_path) if fp.rsplit("/", 1)[-1] in warcs]
starts = np.fromfile(world.path("tok", "fineweb.idx"), dtype=np.int64); assert len(starts) - 1 == len(urls), (len(starts), len(urls))
need, have, seen_rows = 4882 * 32 * 1024 + 1, 0, []
rng = np.random.default_rng(0)
for d in rng.permutation(len(starts) - 1):           # tokens.stream: first pass, until enough tokens
    seen_rows.append(d); have += int(starts[d + 1] - starts[d])
    if have >= need: break
seen_urls = {urls[d] for d in seen_rows}; all_urls = set(urls)
pool = pd.read_parquet(os.path.join(OUT, "pool.parquet"), columns=["doc"])
u = {}
for ix in range(200):
    t = pq.read_table(world.path("pool", "wet", f"{ix:03d}.parquet"), columns=["doc", "url"]).to_pandas(); u.update(zip(t.doc, t.url))
pu = pool.doc.map(u)
pd.DataFrame({"doc": pool.doc, "in_fineweb": pu.isin(all_urls), "seen": pu.isin(seen_urls)}).to_parquet(os.path.join(OUT, "seen.parquet"))
import json; json.dump(dict(fineweb_rows=len(urls), read_rows=len(seen_rows), read_tokens=have), open(os.path.join(OUT, "seen_meta.json"), "w"))
print("fineweb rows", len(urls), "read", len(seen_rows), "share", round(len(seen_rows) / len(urls), 4),
      "| pool in fineweb", int(pu.isin(all_urls).sum()), "seen", int(pu.isin(seen_urls).sum()))
