"""Lesson 8: the pool every selector chooses from = the first pipeline without quality, on WET text (first_wet, kept after
MinHash): doc, text, sparrow tokens. Also the grading sample: 20,000 pages drawn at random (seed 0).
Writes out/pool.parquet and out/grade_sample.parquet. Run with the world venv, from anywhere."""
import os, sys, numpy as np, pyarrow as pa, pyarrow.parquet as pq
W = os.path.expanduser("~/tech_knowledge_base/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world")
sys.path.insert(0, W)
os.environ["RAYON_NUM_THREADS"] = os.environ.get("DC_THREADS", "4")
import world, tokenizer as TK
OUT = os.path.expanduser("~/kb_data/data/l8/out")
keep = set(world.kept("first_wet", "minhash").tolist())
tk = TK.load()
docs, texts, ntok = [], [], []
for ix in range(200):
    t = pq.read_table(world.path("texts", "first_wet", f"{ix:03d}.parquet")).to_pandas()
    t = t[t.doc.isin(keep)]
    enc = tk.encode_batch(t.text.tolist())
    docs += t.doc.tolist(); texts += t.text.tolist(); ntok += [len(e.ids) + 1 for e in enc]   # +1: the end-of-text token, as tokens.write
assert len(docs) == len(keep), (len(docs), len(keep))
tab = pa.table({"doc": pa.array(docs, pa.int64()), "text": texts, "tokens": pa.array(ntok, pa.int64())})
pq.write_table(tab, os.path.join(OUT, "pool.parquet"))
print("pool", len(docs), "docs", sum(ntok), "tokens")
rng = np.random.default_rng(0)
pick = np.sort(rng.choice(len(docs), 20000, replace=False))
pq.write_table(tab.take(pa.array(pick)), os.path.join(OUT, "grade_sample.parquet"))
print("sample 20000; tokens", int(np.array(ntok)[pick].sum()))
