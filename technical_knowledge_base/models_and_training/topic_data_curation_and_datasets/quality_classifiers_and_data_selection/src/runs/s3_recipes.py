"""Lesson 7, step 3: the recipes sparrow trains on, written to the overlay ($DC_WORLD=~/kb_data/data/l7/w/tok).
  l7_ohe     pages ranked by our OH-2.5 + ELI5 classifier, best first, until 53,585,223 tokens (the size of the world's
             first_wet_q, DCLM's top 10%), so all 10% recipes have the same tokens and the same 2.985 epochs at 160M
  l7_wiki    the same with our Wikipedia classifier
  l7_dclm30  the top 30% of pages by DCLM's score (the world's classifier), 62,519 pages
  l7_rand30  random pages of the pool until l7_dclm30's token count (seed 0): its random control
Ties broken by doc id. Writes out/recipes.json (pages, tokens, doc lists in out/recipe_<name>.npy).
usage: DC_WORLD=~/kb_data/data/l7/w nice -n 15 venv/bin/python -B s3_recipes.py"""
import os, sys, json
import numpy as np, pyarrow.parquet as pq
W = os.path.expanduser("~/tech_knowledge_base/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world")
sys.path.insert(0, W)
import world, tokens
assert world.ROOT.endswith("l7/w"), "set DC_WORLD to the lesson's overlay"
OUT = os.path.expanduser("~/kb_data/data/l7/out")
pool = pq.read_table(f"{OUT}/pool.parquet", columns=["doc", "text", "ntok"]).to_pandas()
sc = pq.read_table(f"{OUT}/scores.parquet").to_pandas()
assert (sc.doc.to_numpy() == pool.doc.to_numpy()).all()
GOAL = 53_585_223
def top_until(score, goal):
    order = np.lexsort((pool.doc.to_numpy(), -score))
    c = np.cumsum(pool.ntok.to_numpy()[order]); n = int(np.searchsorted(c, goal) + 1)
    return np.sort(order[:n])
picks = {"l7_ohe": top_until(sc.ohe.to_numpy(), GOAL), "l7_wiki": top_until(sc.wiki.to_numpy(), GOAL)}
n30 = round(len(pool) * 0.30)
order = np.lexsort((pool.doc.to_numpy(), -sc.dclm.to_numpy())); picks["l7_dclm30"] = np.sort(order[:n30])
g30 = int(pool.ntok.to_numpy()[picks["l7_dclm30"]].sum())
perm = np.random.default_rng(0).permutation(len(pool)); c = np.cumsum(pool.ntok.to_numpy()[perm])
picks["l7_rand30"] = np.sort(perm[:int(np.searchsorted(c, g30) + 1)])
info = {}
for name, idx in picks.items():
    if len(sys.argv) > 1 and name not in sys.argv[1:]: continue
    n = tokens.write(name, pool.text.iloc[idx].tolist())
    assert n == int(pool.ntok.to_numpy()[idx].sum()), (name, n)
    np.save(f"{OUT}/recipe_{name}.npy", pool.doc.to_numpy()[idx])
    info[name] = dict(pages=len(idx), tokens=n, epochs_at_160M=round(159_973_376 / n, 3))
    print(name, info[name], flush=True)
old = json.load(open(f"{OUT}/recipes.json")) if os.path.exists(f"{OUT}/recipes.json") else {}
old.update(info); json.dump(old, open(f"{OUT}/recipes.json", "w"), indent=1)
