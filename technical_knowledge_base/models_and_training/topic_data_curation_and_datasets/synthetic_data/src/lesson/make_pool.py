"""Lesson 14: the unique real pool as text, cut into segments for rephrasing.

The real pool is lesson 11's 8-time subset of FineWeb rows (l11_e8): one random order of FineWeb rows' documents
(seed 11) cut at B/8 tokens, where B = 4882 x 32 x 1024 + 1 is what one sparrow run reads. Its tokens are copied to
w/tok/l14_real.bin; here the same documents are found again as text and the tokens are re-encoded and compared, so
the text we rephrase is exactly the text arm (a) reads.

Each document is cut into segments of at most 300 words at line boundaries (WRAP rephrases segments; it capped
outputs at 300 tokens because longer rephrasing "often lost information"); a single line longer than 300 words is cut
by words.
Writes gen/pool.parquet (doc, text) and gen/segments.parquet (doc, seg, text, words), and work/pool.json (counts).
usage: DC_WORLD=~/kb_data/data/l14/w nice -n 15 python -B make_pool.py
"""
import json, os, sys
import numpy as np, pandas as pd

import os; W = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../src/world"))  # the course world
sys.path.insert(0, W)
os.environ.setdefault("DC_WORLD", os.path.expanduser("~/kb_data/data/l14/w"))
import world, recipes, tokenizer as TK

L = os.path.expanduser("~/kb_data/data/l14")
B = 4882 * 32 * 1024 + 1
fw = np.fromfile(os.path.expanduser("~/kb_data/data/world/tok/fineweb.idx"), dtype=np.int64)
lens = np.diff(fw); N = len(lens)
order = np.random.default_rng(11).permutation(N)
c = np.cumsum(lens[order]); n = int(np.searchsorted(c, B / 8)) + 1
docs = np.sort(order[:n])
assert n == 24254, n

texts = list(recipes.fineweb_texts()); assert len(texts) == N
pool = [(int(d), texts[d]) for d in docs]
del texts

# re-encode and compare with the copied token file
tok = TK.load()
real = np.fromfile(f"{L}/w/tok/l14_real.bin", dtype=np.uint16)
starts = np.fromfile(f"{L}/w/tok/l14_real.idx", dtype=np.int64)
assert len(starts) - 1 == n and starts[-1] == len(real)
os.environ["RAYON_NUM_THREADS"] = "6"
bad = 0
for i in range(0, n, 2000):
    enc = tok.encode_batch([t for _, t in pool[i:i + 2000]])
    for j, e in enumerate(enc):
        k = i + j
        if not np.array_equal(np.array(e.ids + [TK.EOT], dtype=np.uint16), real[starts[k]:starts[k + 1]]): bad += 1
assert bad == 0, f"{bad} documents differ from l14_real.bin"


def segments(text, cap=300):
    out, cur, cw = [], [], 0
    for line in text.split("\n"):
        w = len(line.split())
        if w > cap:                                   # one very long line: flush, then cut it by words
            if cur: out.append("\n".join(cur)); cur, cw = [], 0
            ws = line.split()
            for i in range(0, len(ws), cap): out.append(" ".join(ws[i:i + cap]))
            continue
        if cw + w > cap and cur:
            out.append("\n".join(cur)); cur, cw = [], 0
        cur.append(line); cw += w
    if cur: out.append("\n".join(cur))
    return [s for s in (x.strip() for x in out) if s]


rows = []
for d, t in pool:
    for k, s in enumerate(segments(t)):
        rows.append((d, k, s, len(s.split())))
os.makedirs(f"{L}/gen", exist_ok=True)
pd.DataFrame(pool, columns=["doc", "text"]).to_parquet(f"{L}/gen/pool.parquet")
seg = pd.DataFrame(rows, columns=["doc", "seg", "text", "words"])
seg.to_parquet(f"{L}/gen/segments.parquet")
rep = dict(docs=n, tokens=int(len(real)), epochs_at_B=round((B - 1) / len(real), 3), segments=len(seg),
           words=int(seg.words.sum()), bytes=int(sum(len(t.encode()) for _, t in pool)),
           segments_per_doc=dict(mean=round(len(seg) / n, 2), max=int(seg.groupby("doc").size().max())),
           words_per_segment=dict(mean=round(float(seg.words.mean()), 1), median=int(seg.words.median())),
           retokenised_equal=True)
json.dump(rep, open(f"{L}/work/pool.json", "w"), indent=1)
print(json.dumps(rep))
