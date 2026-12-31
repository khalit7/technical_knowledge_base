"""Hosts of the first pipeline without quality, on WET text (world recipe first_wet: kept by MinHash), with page and
token counts per document, in the order of tok/first_wet.idx (the order recipes.kept_texts reads them).
Writes l10/work/first_wet_docs.parquet: doc, url, host, tokens (from the token file)."""
import os, sys, numpy as np, pyarrow as pa, pyarrow.parquet as pq
from urllib.parse import urlsplit
W = os.path.expanduser("~/tech_knowledge_base/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world")
sys.path.insert(0, W)
import world
keep = set(world.kept("first_wet", "minhash").tolist())
docs = []
for ix in range(200):
    t = pq.read_table(world.path("texts", "first_wet", f"{ix:03d}.parquet"), columns=["doc"]).column(0).to_pylist()
    docs += [d for d in t if d in keep]
starts = np.fromfile(world.path("tok", "first_wet") + ".idx", dtype=np.int64)
assert len(docs) == len(starts) - 1, (len(docs), len(starts))
need = set(docs); url = {}
for ix in range(200):
    t = pq.read_table(world.path("pool", "wet", f"{ix:03d}.parquet"), columns=["doc", "url"])
    for d, u in zip(t.column(0).to_pylist(), t.column(1).to_pylist()):
        if d in need: url[d] = u
urls = [url[d] for d in docs]
hosts = [(urlsplit(u).hostname or "").lower() for u in urls]
os.makedirs("work", exist_ok=True)
pq.write_table(pa.table({"doc": docs, "url": urls, "host": hosts, "tokens": np.diff(starts)}), "work/first_wet_docs.parquet")
print(len(docs), len(set(hosts)), int(np.diff(starts).sum()))
