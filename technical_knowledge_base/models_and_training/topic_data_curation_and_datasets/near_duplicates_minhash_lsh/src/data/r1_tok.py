"""Lesson 6 recipes, written to the overlay ($DC_WORLD=~/kb_data/data/l6/w/tok), never to the world's folder.
  first_wet_nomh   the first pipeline without quality on WET text, MinHash stage left out: the exact-dedup survivors
  first_wet_agg    the same, with MinHash at an aggressive setting (ids from out/agg_kept.npy, written by a3_lsh.py)
usage: DC_WORLD=~/kb_data/data/l6/w r1_tok.py <name>"""
import os, sys, json
import numpy as np, pandas as pd
W = os.path.expanduser("~/tech_knowledge_base/") + "technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world"
sys.path.insert(0, W)
import world, tokens
assert world.ROOT.endswith("l6/w"), "set DC_WORLD to the lesson's overlay"
name = sys.argv[1]
d = pd.read_parquet(os.path.expanduser("~/kb_data/data/l6/out/docs.parquet"), columns=["doc", "text"])
if name == "first_wet_nomh": keep = d.doc.to_numpy()
elif name == "first_wet_agg": keep = np.load(os.path.expanduser("~/kb_data/data/l6/out/agg_kept.npy"))
else: raise SystemExit("unknown recipe")
d = d[d.doc.isin(set(keep.tolist()))]
assert len(d) == len(keep)
n = tokens.write(name, d.text.tolist())
print(json.dumps({"recipe": name, "docs": len(d), "tokens": n}))
