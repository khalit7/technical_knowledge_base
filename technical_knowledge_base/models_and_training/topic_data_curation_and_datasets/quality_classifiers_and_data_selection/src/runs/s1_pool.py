"""Lesson 7, step 1: the pool every classifier in the lesson scores, in one table.
The pool = the first pipeline without quality, on WET text (recipe first_wet, stages up to MinHash): 208,398 pages.
Writes out/pool.parquet: doc, text (the stage-edited text the recipes train on), dclm (the world's DCLM fastText score,
ids/first_wet/quality_scores.parquet), ntok (sparrow tokens + 1 end-of-text, as tokens.write counts), fold (0 or 1, seed 7).
usage: DC_WORLD=~/kb_data/data/l7/w nice -n 15 venv/bin/python -B s1_pool.py"""
import os, sys, json
import numpy as np, pyarrow as pa, pyarrow.parquet as pq
W = os.path.expanduser("~/tech_knowledge_base/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world")
sys.path.insert(0, W)
import world, tokenizer as TK
OUT = os.path.expanduser("~/kb_data/data/l7/out")
keep = set(world.kept("first_wet", "minhash").tolist())
docs, texts = [], []
for ix in range(200):
    t = pq.read_table(world.path("texts", "first_wet", f"{ix:03d}.parquet")).to_pydict()
    for d, x in zip(t["doc"], t["text"]):
        if d in keep: docs.append(d); texts.append(x)
assert len(docs) == len(keep) == 208398, len(docs)
sc = pq.read_table(world.path("ids", "first_wet", "quality_scores.parquet")).to_pydict()
sc = dict(zip(sc["doc"], sc["score"]))
dclm = np.array([sc[d] for d in docs], dtype=np.float64)
os.environ["RAYON_NUM_THREADS"] = "6"
tk = TK.load(); ntok = []
for b in range(0, len(texts), 4000):
    ntok += [len(e.ids) + 1 for e in tk.encode_batch(texts[b:b + 4000])]
ntok = np.array(ntok, dtype=np.int64)
fold = np.random.default_rng(7).integers(0, 2, len(docs))
pq.write_table(pa.table({"doc": pa.array(docs, pa.int64()), "text": texts, "dclm": dclm, "ntok": ntok, "fold": fold.astype(np.int8)}),
               os.path.join(OUT, "pool.parquet"))
# check against the world's recipe sizes
q = set(world.kept("first_wet", "quality").tolist())
isq = np.array([d in q for d in docs])
info = dict(pages=len(docs), tokens=int(ntok.sum()), fold0=int((fold == 0).sum()), fold1=int((fold == 1).sum()),
            dclm_top10_pages=int(isq.sum()), dclm_top10_tokens=int(ntok[isq].sum()),
            world_first_wet_tokens=os.path.getsize(os.path.expanduser("~/kb_data/data/world/tok/first_wet.bin")) // 2,
            world_first_wet_q_tokens=os.path.getsize(os.path.expanduser("~/kb_data/data/world/tok/first_wet_q.bin")) // 2)
print(json.dumps(info)); json.dump(info, open(os.path.join(OUT, "pool_info.json"), "w"), indent=1)
assert info["tokens"] == info["world_first_wet_tokens"] and info["dclm_top10_tokens"] == info["world_first_wet_q_tokens"]
