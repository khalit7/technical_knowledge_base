"""Lesson 13: take out of the held-out sets every page that has a near-duplicate among the pages the runs train on
(expert read v1, 2026-12-30). Run once on CPU after make_data.py:
  DC_WORLD=~/kb_data/data/l13/w nice -n 15 python leak_check.py
Method: the course's MinHash (world/pipeline/minhash.py, FineWeb's settings: word 5-grams after lower-casing and removing
punctuation, 112 hash functions). For each held-out page, its signature is compared with every training page's; the share of
the 112 values that agree estimates their 5-gram Jaccard similarity. Every pair estimated at 0.3 or more is then measured
exactly on the two pages' 5-gram sets, and a held-out page goes when its exact Jaccard with some training page is 0.5 or more.
Removed pages are dropped from the held-out set only (they were never in the training data), so the training token files
do not change.
  German: held-out pages against the German training pages.
  Unseen FineWeb rows: held-out rows against every other FineWeb row (the rows the base read and the replay pool).
  Wikipedia: the world's Wikipedia set (shard 0) against our training articles (shard 1): checked and reported only, since the
             world's reference set is shared with every lesson.
Writes refs/german_heldout.parquet and refs/web_heldout.parquet (the originals kept as work/*_before_leak.parquet) and adds
"leak" to ../work/data.json."""
import glob, json, os, shutil, sys
from multiprocessing import Pool
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "src", "world"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "src", "world", "pipeline"))
import world, tokenizer as T
import minhash as M

THREADS = int(os.environ.get("DC_THREADS", "8"))
OUT = os.path.expanduser("~/kb_data/data/l13/work")
WORLD = os.path.expanduser("~/kb_data/data/world")
L4 = os.path.expanduser("~/kb_data/data/l4/w/fates")
WIKI = os.path.expanduser("~/kb_data/data/l7/dl/wiki_01.parquet")
CAND, KEEP_BELOW = 0.3, 0.5
assert world.ROOT.endswith("l13/w")


def sig(t): return M.signature(t)


def sigs(texts):
    with Pool(THREADS) as p: return np.stack(p.map(sig, texts, chunksize=64)).astype(np.uint32)


def jacc(a, b):
    A, B = M.shingles(a), M.shingles(b); return len(A & B) / len(A | B) if A | B else 0.0


def check(name, held_texts, train_sigs, train_text):
    hs = sigs(held_texts); best, pairs = np.zeros(len(hs)), 0
    for i, s in enumerate(hs):
        est = np.zeros(len(train_sigs), np.float32)
        for c in range(0, 112, 16): est += (train_sigs[:, c:c + 16] == s[c:c + 16]).sum(1)
        est /= 112
        for j in np.flatnonzero(est >= CAND):
            pairs += 1; best[i] = max(best[i], jacc(held_texts[i], train_text(int(j))))
    out = {"held": len(hs), "candidate_pairs": pairs, **{f"jaccard_ge_{t}": int((best >= t).sum()) for t in (0.5, 0.75, 0.9)}}
    print(name, out, flush=True)
    return best, out


info = json.load(open(os.path.join(OUT, "data.json")))
leak = {}
tok = T.load()

# ---- German: rebuild the training list exactly as make_data.py did
rows = []
for f in sorted(glob.glob(os.path.join(L4, "*.parquet"))):
    ix = int(os.path.basename(f)[:3])
    d = pq.read_table(f, columns=["doc", "lang", "lang_p"]).to_pandas()
    de = set(d[(d.lang == "de") & (d.lang_p >= 0.65)].doc)
    w = pq.read_table(os.path.join(WORLD, "pool", "warc", f"{ix:03d}.parquet"), columns=["doc", "url", "text"]).to_pandas()
    rows.append(w[w.doc.isin(de)])
de = pd.concat(rows, ignore_index=True)
de = de[de.text.str.strip().str.len() > 0]
src = world.path("work", "german_heldout_before_leak.parquet")
if not os.path.exists(src): shutil.copy(world.path("refs", "german_heldout.parquet"), src)
held = pq.read_table(src).to_pandas()
de = de.sort_values("doc").drop_duplicates("text", keep="first")        # make_data.py's exact dedup (same text), then the split
assert len(de) == info["german_pages_after_exact_dedup"]
train = de[~de.doc.isin(set(held.doc))]
assert len(train) == info["german_train"]["pages"], (len(train), info["german_train"]["pages"])
tt = train.text.tolist()
best, leak["german"] = check("german", held.text.tolist(), sigs(tt), lambda j: tt[j])
keep = best < KEEP_BELOW
h2 = held[keep]
pq.write_table(pa.table({"doc": h2.doc.to_numpy(), "url": h2.url.tolist(), "text": h2.text.tolist()}), world.path("refs", "german_heldout.parquet"))
leak["german"].update(kept=int(keep.sum()), kept_bytes=int(sum(len(t.encode()) for t in h2.text)),
                      removed_docs=[int(x) for x in held.doc[~keep]])
del de, rows, train, tt

# ---- unseen FineWeb rows: held-out rows against every other FineWeb row
src = world.path("work", "web_heldout_before_leak.parquet")
if not os.path.exists(src): shutil.copy(world.path("refs", "web_heldout.parquet"), src)
web = pq.read_table(src).to_pandas()
starts = np.fromfile(world.path("tok", "fineweb") + ".idx", dtype=np.int64)
data = np.memmap(world.path("tok", "fineweb") + ".bin", dtype=np.uint16, mode="r")
heldset = set(web.row.tolist())
others = np.array([d for d in range(len(starts) - 1) if d not in heldset])
dec = lambda d: tok.decode(data[starts[d]:starts[d + 1] - 1].tolist())
fsigs = []
for c in range(0, len(others), 20000):
    fsigs.append(sigs([dec(int(d)) for d in others[c:c + 20000]])); print("fineweb sigs", c + 20000, flush=True)
fsigs = np.concatenate(fsigs)
best, leak["web"] = check("web", web.text.tolist(), fsigs, lambda j: dec(int(others[j])))
keep = best < KEEP_BELOW
w2 = web[keep]
pq.write_table(pa.table({"row": w2.row.tolist(), "text": w2.text.tolist()}), world.path("refs", "web_heldout.parquet"))
leak["web"].update(kept=int(keep.sum()), kept_bytes=int(sum(len(t.encode()) for t in w2.text)))
del fsigs

# ---- Wikipedia: report only
ref = pq.read_table(world.path("refs", "wikipedia.parquet"), columns=["text"]).to_pydict()["text"]
wst = np.fromfile(world.path("tok", "wiki") + ".idx", dtype=np.int64)
wdata = np.memmap(world.path("tok", "wiki") + ".bin", dtype=np.uint16, mode="r")
wdec = lambda d: tok.decode(wdata[wst[d]:wst[d + 1] - 1].tolist())
wt = [wdec(d) for d in range(len(wst) - 1)]
_, leak["wikipedia_report_only"] = check("wikipedia", ref, sigs(wt), lambda j: wt[j])

leak["rule"] = f"held-out page removed when its exact word-5-gram Jaccard with a training page is >= {KEEP_BELOW} (candidates: MinHash estimate >= {CAND})"
info["leak"] = leak
json.dump(info, open(os.path.join(OUT, "data.json"), "w"), indent=1)
print("done", flush=True)
