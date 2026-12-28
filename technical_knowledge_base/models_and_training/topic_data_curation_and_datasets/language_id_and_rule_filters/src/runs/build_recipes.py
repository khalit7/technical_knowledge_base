"""Lesson 4, step 2: the six ablation recipes, each deduplicated with the world's stages 5 and 6 and written as sparrow tokens.
For every recipe of fates.py (none, lid, gopher, c4, all, tp) over the WARCs given:
  exact dedup (src/world/pipeline/exact_dedup.py), then MinHash (src/world/pipeline/minhash.py), both unchanged,
  then tok/l4_<recipe>.bin with the world's tokens.write. Writes $L4/recipes.json: pages and tokens after each step.
usage: L4=~/kb_data/data/l4/w DC_WORLD=$L4 python build_recipes.py <first ix> <last ix> [recipe ...]"""
import json, os, sys, time
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "src", "world"))
import world, tokens
from pipeline.exact_dedup import exact_dedup
from pipeline.minhash import signature, near_dedup

L4 = os.path.expanduser(os.environ.get("L4", "~/kb_data/data/l4/w"))
assert os.path.realpath(world.ROOT) == os.path.realpath(L4), "set DC_WORLD=$L4 so nothing is written into the world's folder"
lo, hi = int(sys.argv[1]), int(sys.argv[2]); names = sys.argv[3:] or ["none", "lid", "gopher", "c4", "all", "tp"]
IX = list(range(lo, hi + 1))
for ix in IX: assert os.path.exists(os.path.join(L4, "fates", f"{ix:03d}.parquet")), f"fates.py has not run on WARC {ix}"
out = os.path.join(L4, "recipes.json"); summary = json.load(open(out)) if os.path.exists(out) else {}


def sigs(chunk):
    return np.stack([signature(t) for t in chunk])


for name in names:
    t0 = time.time()
    df = pd.concat([pd.read_parquet(os.path.join(L4, "texts", name, f"{ix:03d}.parquet")) for ix in IX]).sort_values("doc")
    n0 = len(df)
    kept, removed = exact_dedup(zip(df.doc.tolist(), df.text.tolist()))
    df = df[df.doc.isin(set(kept))]; n1 = len(df)
    T = df.text.tolist(); chunks = [T[i:i + 2000] for i in range(0, len(T), 2000)]
    with Pool(int(os.environ.get("PROCS", "4"))) as p: S = np.concatenate(p.map(sigs, chunks))
    kept, removed = near_dedup(df.doc.tolist(), S)
    keep = set(kept); df = df[df.doc.isin(keep)]
    os.makedirs(os.path.join(L4, "ids"), exist_ok=True)
    pd.DataFrame({"doc": df.doc.to_numpy()}).to_parquet(os.path.join(L4, "ids", f"l4_{name}.kept.parquet"))
    n_tok = tokens.write("l4_" + name, df.text.tolist())
    summary[name] = dict(warcs=[lo, hi], pages_before_dedup=n0, after_exact=n1, after_minhash=len(df), tokens=n_tok,
                         bytes=int(sum(len(t.encode()) for t in df.text)), seconds=round(time.time() - t0))
    json.dump(summary, open(out, "w"), indent=1)
    print(name, summary[name], flush=True)
