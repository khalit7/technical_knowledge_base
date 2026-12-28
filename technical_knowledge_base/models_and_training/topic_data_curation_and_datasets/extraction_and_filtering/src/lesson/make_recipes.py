"""The lesson's three recipes: the pages each text keeps after stages 1 to 4 (URL filter, extraction, language ID, rules), on the
WARC files listed in ~/kb_data/data/l3/S.json, in WARC then doc order, written as sparrow tokens with the world's tokens.write
(DC_WORLD must point at ~/kb_data/data/l3/shadow_train so tok/ is ours). Writes ~/kb_data/data/l3/recipes.json.
Run: DC_WORLD=~/kb_data/data/l3/shadow_train PYTHONPATH=<world code> <world venv python> -B make_recipes.py"""
import json, os, sys
import pyarrow.parquet as pq
H = os.path.expanduser("~/kb_data/data")
assert os.environ.get("DC_WORLD", "").rstrip("/").endswith("l3/shadow_train"), "set DC_WORLD to the lesson's shadow_train folder"
import tokens
SRC = {"l3_wet": f"{H}/world/texts/first_wet", "l3_traf": f"{H}/world/texts/first", "l3_resi": f"{H}/l3/shadow_resi/texts/first"}
S = json.load(open(f"{H}/l3/S.json"))["warcs"]
out = {}
for name, d in SRC.items():
    docs = [0]
    def texts():
        for ix in S:
            t = pq.read_table(f"{d}/{ix:03d}.parquet").to_pydict()
            for doc, tx in sorted(zip(t["doc"], t["text"])):
                docs[0] += 1; yield tx
    n = tokens.write(name, texts(), threads=2)
    out[name] = {"tokens": n, "docs": docs[0], "warcs": S}
    print(name, out[name]["docs"], n, flush=True)
json.dump(out, open(f"{H}/l3/recipes.json", "w"), indent=1)
