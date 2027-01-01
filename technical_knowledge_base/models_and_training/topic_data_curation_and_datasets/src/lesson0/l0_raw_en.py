"""Lesson 0's recipe "raw pool, English only" (raw_en): the raw pool's pages (the same seed-0 6% draw of trafilatura's text)
kept only where the first pipeline's language stage keeps a page (fastText lid.176, English above 0.65); no other filter.
Run with the world's venv, PYTHONPATH=<src/world>, DC_WORLD set:
  l0_raw_en.py verify   WARC 0 only: our decision against the pipeline's language stage (ids/first/per_warc/000.parquet)
  l0_raw_en.py build    writes tok/raw_en.bin (recipes.raw_en_texts) and lesson0/l0_raw_en.json
Train as the raw pool: train.py --name raw_en_s<k> --recipe raw_en --seed <k> --tokens 160e6 --evals 8  (k = 0, 1, 2)."""
import json, os, sys
import numpy as np, pyarrow.parquet as pq
import world, tokens, recipes
from pipeline.language import load_lid, identify

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "l0_raw_en.json")
out = json.load(open(OUT)) if os.path.exists(OUT) else {}

if sys.argv[1] == "verify":
    lid = load_lid()
    t = pq.read_table(world.path("pool", "warc", "000.parquet"), columns=["doc", "text"]).to_pandas()
    t = t[(np.random.default_rng(0).random(len(t)) < 0.06) & (t.text.str.strip() != "")]
    st = pq.read_table(world.path("ids", "first", "per_warc", "000.parquet")).to_pandas().set_index("doc")
    ours = {int(d): identify(x, lid)[2] > 0.65 for d, x in zip(t.doc, t.text)}
    reached = [d for d in ours if st.loc[d, "stage"] not in ("url", "extract")]
    agree = sum(ours[d] == (st.loc[d, "stage"] != "language") for d in reached)
    out["verify_warc0"] = {"raw_pool_pages": len(ours), "reached_language_stage": len(reached), "same_decision": agree,
                           "kept_by_ours": sum(ours.values()), "url_removed_but_english": sum(ours[d] for d in ours if st.loc[d, "stage"] == "url")}
elif sys.argv[1] == "build":
    ids = []
    n = tokens.write("raw_en", recipes.raw_en_texts(ids=ids))
    out["recipe"] = {"name": "raw_en", "docs": len(ids), "tokens": n, "epochs_at_160M": round(160e6 / n, 2)}
json.dump(out, open(OUT, "w"), indent=1); print(json.dumps(out))
