"""Run the stages that need the whole pool at once, after run_per_warc.py has run on every WARC:
exact dedup, MinHash dedup, quality filter. Also gathers the per-page stages into one id list per stage.
usage: run_global.py [recipe=first] [procs=4]
Writes ids/<recipe>/{url,extract,language,rules,exact_dedup,minhash,quality}.{kept,removed}.parquet
and ids/<recipe>/quality_scores.parquet (doc, score) for every page that reached the quality stage."""
import os, sys, time
from multiprocessing import Pool
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import world
from pipeline.exact_dedup import exact_dedup
from pipeline.minhash import signature, near_dedup
from pipeline.quality import load_classifier, quality_score, top_fraction

recipe = sys.argv[1] if len(sys.argv) > 1 else "first"; procs = int(sys.argv[2]) if len(sys.argv) > 2 else 4
TEST = int(os.environ.get("DC_TEST", 0))        # > 0: a quick test on the first TEST WARCs available, written to ids/<recipe>_test
files = sorted(f for f in os.listdir(world.path("ids", recipe, "per_warc")) if f.endswith(".parquet") and int(f[:3]) < 200)
if TEST: files = files[:TEST]
else: assert len(files) == 200, f"per-page stages ran on {len(files)} of the pool's 200 WARCs"
out = recipe + "_test" if TEST else recipe

# 1. the per-page stages, one list each
per = pd.concat([pd.read_parquet(world.path("ids", recipe, "per_warc", f), columns=["doc", "stage", "reason"]) for f in files])
alive = per.doc.to_numpy()
for stage in ["url", "extract", "language", "rules"]:
    gone = per[per.stage == stage]
    alive = np.setdiff1d(alive, gone.doc.to_numpy(), assume_unique=True)
    world.save_ids(out, stage, alive.tolist(), list(zip(gone.doc.tolist(), gone.reason.tolist())))
    print(stage, "kept", len(alive), "removed", len(gone), flush=True)


def texts(f):
    return pq.read_table(world.path("texts", recipe, f)).to_pandas()


# 2. exact dedup, in id order over the whole pool
t0 = time.time(); kept_texts = pd.concat([texts(f) for f in files]).sort_values("doc")
kept, removed = exact_dedup(zip(kept_texts.doc.tolist(), kept_texts.text.tolist()))
world.save_ids(out, "exact_dedup", kept, removed); print("exact_dedup kept", len(kept), "removed", len(removed), f"{time.time()-t0:.0f}s", flush=True)
kept_texts = kept_texts[kept_texts.doc.isin(set(kept))]


# 3. MinHash: signatures in parallel, then LSH clusters
def sigs(chunk):
    return np.stack([signature(t) for t in chunk])


t0 = time.time(); T = kept_texts.text.tolist(); chunks = [T[i:i + 2000] for i in range(0, len(T), 2000)]
with Pool(procs) as p: S = np.concatenate(p.map(sigs, chunks))
np.save(world.path("ids", out, "minhash_signatures.npy"), S)
kept, removed = near_dedup(kept_texts.doc.tolist(), S)
world.save_ids(out, "minhash", kept, removed); print("minhash kept", len(kept), "removed", len(removed), f"{time.time()-t0:.0f}s", flush=True)
kept_texts = kept_texts[kept_texts.doc.isin(set(kept))]


# 4. quality: DCLM's fastText score, keep the top 10%
def scores(chunk):
    clf = load_classifier(); return [quality_score(t, clf) for t in chunk]


t0 = time.time(); T = kept_texts.text.tolist(); chunks = [T[i:i + 20000] for i in range(0, len(T), 20000)]
with Pool(min(procs, 2)) as p: Q = sum(p.map(scores, chunks), [])        # 2 processes: the model takes ~3 GB of RAM each
ids = kept_texts.doc.tolist()
pq.write_table(pa.table({"doc": pa.array(ids, pa.int64()), "score": pa.array(Q, pa.float32())}), world.path("ids", out, "quality_scores.parquet"))
kept, removed = top_fraction(ids, Q, 0.10)
world.save_ids(out, "quality", kept, removed); print("quality kept", len(kept), "removed", len(removed), f"{time.time()-t0:.0f}s", flush=True)
