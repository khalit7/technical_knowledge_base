"""Search a text collection for the four tests' items with word n-grams (the scan of lesson 9).
For every page: normalise (items.norm), slide an 8-word window, look each 8-gram up in an index of every item's
8-grams (64-bit hashes, numpy). A page with at least one hit is checked item by item:
  n8       distinct 8-grams of the item found in the page
  cov8     share of the item's tokens that lie inside some 8-gram found in the page   (Tulu 3: flag if > 0.5)
  longest  longest run of consecutive item tokens that also appears consecutively in the page (exact, >= 8)
           a shared 13-gram exists exactly when longest >= 13                         (GPT-3: flag if >= 13)
usage: scan.py <kind> <out dir> <procs>   kind: wet (pool/wet 000..199), first_wet (texts/first_wet), fineweb
Writes <out>/<kind>_<part>.parquet (one row per flagged page-item pair) and <out>/<kind>_<part>.json (pages, tokens scanned)."""
import sys, os, json, time
import numpy as np, pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as I, world
from multiprocessing import Pool

N = 8; P = np.uint64(1000003)
ITEMS = I.items(); TOK = [I.norm(x["text"]) for x in ITEMS]
VOCAB = {}
for t in TOK:
    for w in t: VOCAB.setdefault(w, len(VOCAB) + 1)


def hashes(ids):
    """64-bit polynomial hash of every window of N ids (ids >= 1); ids == 0 marks a word not in any item."""
    n = len(ids) - N + 1
    if n <= 0: return np.zeros(0, np.uint64), np.zeros(0, bool)
    h = np.zeros(n, np.uint64)
    with np.errstate(over="ignore"):
        for k in range(N): h = h * P + ids[k:k + n].astype(np.uint64)
    bad = np.concatenate([[0], np.cumsum(ids == 0)]); ok = (bad[N:N + n] - bad[:n]) == 0
    return h, ok


# index: hash -> list of (item, position)
IDX = {}
for i, t in enumerate(TOK):
    h, ok = hashes(np.array([VOCAB[w] for w in t], np.int64))
    for q in np.nonzero(ok)[0]: IDX.setdefault(int(h[q]), []).append((i, int(q)))
KEYS = np.array(sorted(IDX), dtype=np.uint64)


def check(words):
    ids = np.array([VOCAB.get(w, 0) for w in words], np.int64)
    h, ok = hashes(ids)
    if not ok.any(): return []
    pos = np.nonzero(ok)[0]; hv = h[pos]
    j = np.searchsorted(KEYS, hv); j[j >= len(KEYS)] = 0
    hit = KEYS[j] == hv
    if not hit.any(): return []
    per = {}
    for p, v in zip(pos[hit], hv[hit]):
        for i, q in IDX[int(v)]:
            if TOK[i][q:q + N] != words[p:p + N]: continue          # hash collision guard
            per.setdefault(i, []).append((int(p), q))
    out = []
    for i, pq_ in per.items():
        L = len(TOK[i]); cov = np.zeros(L, bool); grams = set(); diag = {}
        for p, q in pq_:
            cov[q:q + N] = True; grams.add(q); diag.setdefault(q - p, set()).add(p)
        best = 0
        for ps in diag.values():
            for p in ps:
                if p - 1 in ps: continue
                r = 1
                while p + r in ps: r += 1
                best = max(best, r)
        out.append((i, len(grams), float(cov.mean()), best + N - 1))
    return out


def docs(kind, part):
    if kind == "wet":
        t = pq.read_table(world.path("pool", "wet", f"{part:03d}.parquet"), columns=["doc", "url", "text"]).to_pydict()
        return zip(t["doc"], t["url"], t["text"])
    if kind == "first_wet":
        keep = set(world.kept("first_wet", "minhash").tolist())
        t = pq.read_table(world.path("texts", "first_wet", f"{part:03d}.parquet")).to_pydict()
        return ((d, "", x) for d, x in zip(t["doc"], t["text"]) if d in keep)
    if kind == "fineweb":
        f = pq.ParquetFile(world.path("curated", "fineweb_2024-30_000_00000.parquet"))
        warcs = {w["warc"] + ".warc.gz" for w in world.warcs()[:200]}
        t = f.read_row_group(part, columns=["id", "url", "text", "file_path"]).to_pydict()
        return ((f"{part}:{n}", u, x) for n, (u, x, fp) in enumerate(zip(t["url"], t["text"], t["file_path"])) if fp.rsplit("/", 1)[-1] in warcs)


def run(args):
    kind, part, out = args
    dst = os.path.join(out, f"{kind}_{part:03d}")
    if os.path.exists(dst + ".json"): return
    rows = {k: [] for k in ("doc", "url", "item", "test", "k", "n8", "cov8", "longest", "doc_tokens")}
    pages = toks = 0; t0 = time.time()
    for d, u, x in docs(kind, part):
        w = I.norm(x); pages += 1; toks += len(w)
        for i, n8, cov, lg in check(w):
            for k, v in zip(rows, (str(d), u, i, ITEMS[i]["test"], ITEMS[i]["k"], n8, cov, lg, len(w))): rows[k].append(v)
    pq.write_table(pa.table(rows), dst + ".parquet")
    json.dump(dict(kind=kind, part=part, pages=pages, words=toks, pairs=len(rows["doc"]), seconds=round(time.time() - t0, 1)), open(dst + ".json", "w"))


if __name__ == "__main__":
    kind, out, procs = sys.argv[1], sys.argv[2], int(sys.argv[3])
    os.makedirs(out, exist_ok=True)
    if kind == "fineweb":
        parts = range(pq.ParquetFile(world.path("curated", "fineweb_2024-30_000_00000.parquet")).metadata.num_row_groups)
    else:
        parts = range(200)
    only = os.environ.get("ONLY")
    if only: parts = [int(x) for x in only.split(",")]
    with Pool(procs) as pool:
        for _ in pool.imap_unordered(run, [(kind, p, out) for p in parts]): pass
    print("done", kind, len(list(parts)))
