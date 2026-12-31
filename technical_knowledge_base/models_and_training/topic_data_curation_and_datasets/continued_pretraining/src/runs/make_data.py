"""Lesson 13's data: the two new domains, the held-out sets, and the replay pool's exclusions.
Run once on CPU (nice 15, at most 8 threads):  DC_WORLD=~/kb_data/data/l13/w python make_data.py
Reads (never writes) the world (~/kb_data/data/world), lesson 4's fates (language ID of every trafilatura page of
pool WARCs 0..40) and lesson 7's download of Wikipedia shard 1. Writes under $DC_WORLD:
  tok/german.bin|idx      German pages (fastText lid.176 top language 'de', probability >= 0.65), trafilatura text,
                          exact duplicates (same text) removed, held-out pages taken out
  refs/german_heldout.parquet   German pages never trained on, about 3.5 MB of text (the size of each world reference set)
  tok/wiki.bin|idx        English Wikipedia (20231101.en, shard 1 of 41), whole articles in a seeded order, none equal
                          (url or text) to an article of the world's Wikipedia reference set (taken from shard 0)
  refs/web_heldout.parquet      FineWeb rows the base model never saw (outside its 160M-token seed-0 stream), about 3.5 MB
  work/fineweb_excluded.npy     those held-out rows' indices in tok/fineweb, never used as replay
  ../work/data.json             every count
"""
import glob, hashlib, json, os, sys
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "src", "world"))
import world, tokens, tokenizer as T

WORLD = os.path.expanduser("~/kb_data/data/world")
L4 = os.path.expanduser("~/kb_data/data/l4/w/fates")
WIKI = os.path.expanduser("~/kb_data/data/l7/dl/wiki_01.parquet")    # sha256 6cd57a58... in l7/dl/SOURCES.txt
OUT = os.path.expanduser("~/kb_data/data/l13/work")
HELD_BYTES = 3_500_000
WIKI_TOKENS = 32_000_000
BASE_TOKENS = 4882 * 32 * 1024 + 1         # the base run world/runs/fineweb_s0: 4,882 steps of 32 x 1,024 tokens
assert world.ROOT.endswith("l13/w"), "set DC_WORLD=~/kb_data/data/l13/w"
os.makedirs(OUT, exist_ok=True); os.makedirs(world.path("work"), exist_ok=True)
info = {}
tok = T.load()


def write_tok(name, texts):
    n = tokens.write(name, texts, threads=int(os.environ.get("DC_THREADS", "8")))
    assert os.path.getsize(world.path("tok", name) + ".bin") == 2 * n
    return n


# ---------------------------------------------------------------- 1. German pages (strong shift)
fates = sorted(glob.glob(os.path.join(L4, "*.parquet")))
assert len(fates) == 41, len(fates)
rows, n_pages = [], 0
for f in fates:
    ix = int(os.path.basename(f)[:3])
    d = pq.read_table(f, columns=["doc", "lang", "lang_p"]).to_pandas(); n_pages += len(d)
    de = set(d[(d.lang == "de") & (d.lang_p >= 0.65)].doc)
    w = pq.read_table(os.path.join(WORLD, "pool", "warc", f"{ix:03d}.parquet"), columns=["doc", "url", "text"]).to_pandas()
    w = w[w.doc.isin(de)]
    assert len(w) == len(de), (ix, len(w), len(de))
    rows.append(w)
de = pd.concat(rows, ignore_index=True)
info["german_pages_lid"] = int(len(de)); info["pages_with_language_id"] = n_pages
de = de[de.text.str.strip().str.len() > 0]
de["h"] = [hashlib.sha1(t.encode()).hexdigest() for t in de.text]
de = de.sort_values("doc").drop_duplicates("h", keep="first")
info["german_pages_after_exact_dedup"] = int(len(de))
rng = np.random.default_rng(13)
order = rng.permutation(len(de))
held, nb = [], 0
for i in order:
    if nb >= HELD_BYTES: break
    held.append(i); nb += len(de.text.iloc[i].encode())
held_set = set(held)
h = de.iloc[held]
pq.write_table(pa.table({"doc": h.doc.to_numpy(), "url": h.url.tolist(), "text": h.text.tolist()}), world.path("refs", "german_heldout.parquet"))
train = de.iloc[[i for i in range(len(de)) if i not in held_set]].sort_values("doc")
info["german_heldout"] = {"pages": len(h), "bytes": int(nb)}
info["german_train"] = {"pages": int(len(train)), "tokens": write_tok("german", train.text.tolist()),
                        "bytes": int(sum(len(t.encode()) for t in train.text))}
print("german", info["german_train"], info["german_heldout"], flush=True)
del de, train, rows

# ---------------------------------------------------------------- 2. Wikipedia (mild shift)
ref = pq.read_table(world.path("refs", "wikipedia.parquet"), columns=["url", "text"]).to_pydict()
ref_urls, ref_texts = set(ref["url"]), set(ref["text"])
wk = pq.read_table(WIKI, columns=["url", "title", "text"]).to_pydict()
order = np.random.default_rng(0).permutation(len(wk["text"]))
taken, n, overlap = [], 0, 0
enc = lambda s: len(tok.encode(s).ids) + 1
for k in order:
    if wk["url"][k] in ref_urls or wk["text"][k] in ref_texts:
        overlap += 1; continue
    taken.append(int(k)); n += enc(wk["text"][k])
    if n >= WIKI_TOKENS: break
info["wiki_train"] = {"articles": len(taken), "of_articles": len(wk["text"]), "ref_overlap_skipped": overlap,
                      "tokens": write_tok("wiki", [wk["text"][k] for k in taken]),
                      "bytes": int(sum(len(wk["text"][k].encode()) for k in taken))}
print("wiki", info["wiki_train"], flush=True)
del wk

# ---------------------------------------------------------------- 3. FineWeb rows the base never saw (general held-out web text)
starts = np.fromfile(world.path("tok", "fineweb") + ".idx", dtype=np.int64)
lens = np.diff(starts); ndocs = len(lens)
perm = np.random.default_rng(0).permutation(ndocs)          # tokens.stream('fineweb', BASE_TOKENS, seed 0), first pass
cum = np.cumsum(lens[perm]); k = int(np.searchsorted(cum, BASE_TOKENS)) + 1
assert cum[-1] > BASE_TOKENS
seen = np.zeros(ndocs, bool); seen[perm[:k]] = True
# check against the stream itself: the base run's tokens are exactly the first BASE_TOKENS tokens of these documents
data = np.memmap(world.path("tok", "fineweb") + ".bin", dtype=np.uint16, mode="r")
s_tok, _ = tokens.stream("fineweb", BASE_TOKENS, 0)
first = np.concatenate([data[starts[d]:starts[d + 1]] for d in perm[:3]])
assert np.array_equal(s_tok[:len(first)], first)
unseen = np.flatnonzero(~seen)
rng = np.random.default_rng(13)
cand = rng.permutation(unseen)
held, texts, nb = [], [], 0
for d in cand:
    if nb >= HELD_BYTES: break
    ids = data[starts[d]:starts[d + 1]].tolist()
    assert ids[-1] == T.EOT
    t = tok.decode(ids[:-1])
    held.append(int(d)); texts.append(t); nb += len(t.encode())
pq.write_table(pa.table({"row": held, "text": texts}), world.path("refs", "web_heldout.parquet"))
np.save(world.path("work", "fineweb_excluded.npy"), np.array(sorted(held), dtype=np.int64))
info["fineweb"] = {"rows": int(ndocs), "tokens": int(len(data)), "seen_by_base": int(k), "unseen": int(len(unseen)),
                   "heldout_rows": len(held), "heldout_bytes": int(nb)}
print("fineweb", info["fineweb"], flush=True)
json.dump(info, open(os.path.join(OUT, "data.json"), "w"), indent=1)
print("done", flush=True)
