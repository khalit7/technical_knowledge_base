"""Repetition control (review round 2): trafilatura's recipe cut to the WET recipe's token count, pages chosen at random
(numpy seed 3) from the trafilatura recipe until the WET recipe's tokens are reached, written in the same WARC and doc order
with the world's tokens.write as recipe l3_traf_cut, so a 160M-token run reads it about as often as WET's.
Run: DC_WORLD=~/kb_data/data/l3/shadow_train PYTHONPATH=<world code> <world venv python> -B make_cut.py"""
import json, os
import numpy as np, pyarrow.parquet as pq
H = os.path.expanduser("~/kb_data/data")
assert os.environ.get("DC_WORLD", "").rstrip("/").endswith("l3/shadow_train")
import tokens, world
R = json.load(open(f"{H}/l3/recipes.json")); target = R["l3_wet"]["tokens"]; S = R["l3_traf"]["warcs"]
starts = np.fromfile(world.path("tok", "l3_traf") + ".idx", dtype=np.int64); lens = np.diff(starts)   # tokens per page, in recipe order
order = np.random.default_rng(3).permutation(len(lens)); cum = np.cumsum(lens[order])
k = int(np.searchsorted(cum, target)) + 1; chosen = set(order[:k].tolist())
texts, i = [], 0
for ix in S:
    t = pq.read_table(f"{H}/world/texts/first/{ix:03d}.parquet").to_pydict()
    for doc, tx in sorted(zip(t["doc"], t["text"])):
        if i in chosen: texts.append(tx)
        i += 1
assert i == len(lens), (i, len(lens))
n = tokens.write("l3_traf_cut", texts, threads=2)
R["l3_traf_cut"] = {"tokens": n, "docs": len(texts), "warcs": S, "from": "l3_traf", "seed": 3, "target": target}
json.dump(R, open(f"{H}/l3/recipes.json", "w"), indent=1)
json.dump(R["l3_traf_cut"], open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "l3_cut.json"), "w"), indent=1)
print("l3_traf_cut", len(texts), n, "target", target)
