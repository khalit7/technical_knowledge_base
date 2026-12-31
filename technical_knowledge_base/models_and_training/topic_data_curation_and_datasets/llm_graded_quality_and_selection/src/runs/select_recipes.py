"""Lesson 8: turn each selector's scores into a recipe at the same keep rate and write its sparrow tokens.
Keep rate: every selector keeps the pages it ranks best until it holds at least GOAL tokens, the size of the world's
quality top 10% on WET text (tok/first_wet_q: 53,585,223 tokens), so each recipe is read 2.99 times in 160M tokens, like
the world's fastText (first_wet_q) and random (first_wet_r) recipes it is compared with.
  l8_edu      our student's predicted educational score (out/student.parquet), highest first
  l8_ppl_low  sparrow-on-FineWeb's perplexity (out/ppl.parquet), lowest first
  l8_ppl_mid  the same, pages nearest the median perplexity first (a band around the middle)
  l8_ppl_high the same, highest first (selected and described; trained only if the run budget allows)
  l8_dsir     DSIR toward Wikipedia (out/dsir.parquet): eligible pages, log weight + Gumbel noise (seed 0), highest first
Ties are broken by doc id. Writes out/sel_<name>.parquet (doc, rank) and w/tok/<name>.bin/.idx (pages in doc-id order,
as the world's recipes.py writes them). usage: select_recipes.py [names...]"""
import os, sys, json, numpy as np, pandas as pd, pyarrow as pa, pyarrow.parquet as pq
W = os.path.expanduser("~/tech_knowledge_base/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world")
os.environ["DC_WORLD"] = os.path.expanduser("~/kb_data/data/l8/w"); sys.path.insert(0, W)
import tokens
OUT = os.path.expanduser("~/kb_data/data/l8/out"); GOAL = 53_585_223
pool = pq.read_table(os.path.join(OUT, "pool.parquet")).to_pandas()


def order_for(name):
    d = pool[["doc", "tokens"]].copy()
    if name == "l8_edu":
        s = pd.read_parquet(os.path.join(OUT, "student.parquet")); d = d.merge(s, on="doc"); key = -d.edu_student.values
    elif name.startswith("l8_ppl"):
        s = pd.read_parquet(os.path.join(OUT, "ppl.parquet")); d = d.merge(s, on="doc")
        assert d.loss.notna().all()
        if name == "l8_ppl_low": key = d.loss.values
        elif name == "l8_ppl_high": key = -d.loss.values
        else: key = np.abs(d.loss.rank(method="first").values - (len(d) + 1) / 2)
    elif name == "l8_dsir":
        s = pd.read_parquet(os.path.join(OUT, "dsir.parquet")); d = d.merge(s, on="doc")
        g = np.random.default_rng(0).gumbel(size=len(d))
        key = np.where(d.eligible.values, -(d.logw.values + g), np.inf)
    assert len(d) == len(pool)
    o = np.lexsort((d.doc.values, key))
    return d.iloc[o].reset_index(drop=True)


for name in sys.argv[1:]:
    d = order_for(name); cum = d.tokens.cumsum().values
    n = int(np.searchsorted(cum, GOAL) + 1)
    kept = d.iloc[:n]
    pq.write_table(pa.table({"doc": kept.doc.values, "rank": np.arange(n)}), os.path.join(OUT, f"sel_{name}.parquet"))
    keep = set(kept.doc.tolist())
    texts = pool[pool.doc.isin(keep)].sort_values("doc").text
    ntok = tokens.write(name, texts, threads=int(os.environ.get("DC_THREADS", "4")))
    assert ntok == int(kept.tokens.sum()), (ntok, int(kept.tokens.sum()))
    print(json.dumps({"recipe": name, "pages": n, "tokens": ntok, "share_pages": round(n / len(pool), 4)}), flush=True)
