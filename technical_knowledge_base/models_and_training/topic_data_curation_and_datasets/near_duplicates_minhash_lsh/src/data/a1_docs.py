"""Lesson 6, step 1: gather the pages MinHash saw (first_wet exact-dedup survivors) with url, text, and check the
world's saved signatures against pipeline/minhash.py (as it is now).  Writes out/docs.parquet (doc, url, text)."""
import os, sys
import numpy as np, pandas as pd, pyarrow.parquet as pq
W = os.path.expanduser("~/tech_knowledge_base/") + "technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world"
sys.path.insert(0, W)
import world
from pipeline.minhash import signature
OUT = os.path.expanduser("~/kb_data/data/l6/out")
keep = world.kept("first_wet", "exact_dedup")
ks = set(keep.tolist())
parts = []
for ix in range(200):
    t = pq.read_table(world.path("texts", "first_wet", f"{ix:03d}.parquet")).to_pandas()
    t = t[t.doc.isin(ks)]
    u = pq.read_table(world.path("pool", "wet", f"{ix:03d}.parquet"), columns=["doc", "url"]).to_pandas()
    parts.append(t.merge(u, on="doc", how="left"))
d = pd.concat(parts).sort_values("doc").reset_index(drop=True)
assert len(d) == len(keep) and (d.doc.to_numpy() == np.sort(keep)).all(), "docs do not match the exact-dedup survivors"
assert d.url.notna().all()
d[["doc", "url", "text"]].to_parquet(os.path.join(OUT, "docs.parquet"))
S = np.load(world.path("ids", "first_wet", "minhash_signatures.npy"), mmap_mode="r")
assert S.shape[0] == len(d)
rng = np.random.default_rng(0)
for i in rng.choice(len(d), 50, replace=False):
    assert (signature(d.text[i]) == S[i]).all(), f"saved signature {i} differs from minhash.py"
print("docs", len(d), "signatures match minhash.py on 50 random pages")
