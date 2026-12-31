"""Lesson 7: the URL of every pool page (from pool/wet), for keep rates by top-level domain. Writes out/urls.parquet."""
import os, sys
import numpy as np, pyarrow as pa, pyarrow.parquet as pq
W = os.path.expanduser("~/tech_knowledge_base/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world")
sys.path.insert(0, W)
import world
OUT = os.path.expanduser("~/kb_data/data/l7/out")
docs = set(pq.read_table(f"{OUT}/pool.parquet", columns=["doc"]).column(0).to_pylist())
D, U = [], []
for ix in range(200):
    t = pq.read_table(world.path("pool", "wet", f"{ix:03d}.parquet"), columns=["doc", "url"]).to_pydict()
    for d, u in zip(t["doc"], t["url"]):
        if d in docs: D.append(d); U.append(u)
assert len(D) == len(docs), (len(D), len(docs))
pq.write_table(pa.table({"doc": pa.array(D, pa.int64()), "url": U}), f"{OUT}/urls.parquet"); print(len(D))
