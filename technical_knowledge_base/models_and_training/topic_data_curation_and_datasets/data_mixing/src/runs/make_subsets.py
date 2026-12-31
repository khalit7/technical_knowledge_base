"""Lesson 11 (repetition at fixed compute): nested unique subsets of FineWeb rows, and a held-out set of FineWeb rows.

FineWeb rows (the world's recipe `fineweb`, 573,449 documents, 474.9M tokens) are the world's best recipe with more than
160M tokens. One random order of its documents (seed 11) is cut into prefixes of B/2, B/4, B/8 and B/16 tokens, where
B = 159,973,377 is what one sparrow run reads (4,882 steps x 32 x 1,024, plus one). Each prefix becomes tok/l11_e<k>.bin,
read k times in a 160M-token run. The 1-time arm is the world's own runs fineweb_s0..s2 (160M tokens of distinct
documents drawn at random from all FineWeb rows by tokens.stream with seed 0, 1, 2).

Held-out FineWeb rows (refs/fw_heldout.parquet, about 3.5 MB): documents that none of the runs reads: not in the
world runs' streams for seeds 0, 1, 2 and not in the B/2 prefix (which contains every smaller prefix), and whose exact
text is not in any of those documents. Drawn in a seeded order (seed 12) until 3.5 MB of UTF-8 text.
usage: DC_WORLD=~/kb_data/data/l11/w python make_subsets.py   (reads the world's tok/fineweb.* and curated parquet)
"""
import hashlib, json, os, sys
import numpy as np, pandas as pd, pyarrow.parquet as pq

WORLD = os.path.expanduser("~/kb_data/data/world")
OUT = os.path.expanduser(os.environ.get("DC_WORLD", "~/kb_data/data/l11/w"))
assert OUT.rstrip("/").endswith("l11/w")
sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "src", "world")))

B = 4882 * 32 * 1024 + 1
data = np.memmap(f"{WORLD}/tok/fineweb.bin", dtype=np.uint16, mode="r")
starts = np.fromfile(f"{WORLD}/tok/fineweb.idx", dtype=np.int64)
N = len(starts) - 1
lens = np.diff(starts)
assert starts[-1] == len(data), "idx does not match bin"
print("fineweb docs", N, "tokens", len(data))


def seen_by_stream(seed):
    """Documents tokens.stream(name, B, seed) puts in a run (first pass only: 160M < 474.9M, so one pass)."""
    order = np.random.default_rng(seed).permutation(N)
    c = np.cumsum(lens[order]); k = int(np.searchsorted(c, B)) + 1     # first k docs reach B tokens
    assert c[k - 1] >= B and (k == 1 or c[k - 2] < B)
    return order[:k]


seen = set()
for s in (0, 1, 2):
    d = seen_by_stream(s); seen.update(d.tolist()); print("seed", s, "docs read", len(d))

order = np.random.default_rng(11).permutation(N)
c = np.cumsum(lens[order])
report = {"B": B, "fineweb_docs": int(N), "fineweb_tokens": int(len(data)), "subsets": {}}
for k in (2, 4, 8, 16):
    goal = B / k
    n = int(np.searchsorted(c, goal)) + 1
    docs = np.sort(order[:n])                     # file order does not matter: the stream reshuffles every pass
    name = f"l11_e{k}"
    os.makedirs(f"{OUT}/tok", exist_ok=True)
    with open(f"{OUT}/tok/{name}.bin.part", "wb") as f:
        st, pos = [], 0
        for d in docs:
            piece = np.asarray(data[starts[d]:starts[d + 1]]); st.append(pos); pos += len(piece); piece.tofile(f)
    np.array(st + [pos], dtype=np.int64).tofile(f"{OUT}/tok/{name}.idx")
    os.replace(f"{OUT}/tok/{name}.bin.part", f"{OUT}/tok/{name}.bin")
    assert pos == int(c[n - 1]) and pos >= goal
    report["subsets"][name] = {"k": k, "docs": int(n), "tokens": int(pos), "epochs_at_B": round((B - 1) / pos, 3)}
    print(name, report["subsets"][name])
    if k == 2: in_half = set(order[:n].tolist())

used = seen | in_half
print("docs used by some run", len(used), "of", N)

# texts of FineWeb rows in tok order (recipes.fineweb_texts yields them in this order)
import world, recipes
texts = list(recipes.fineweb_texts())
assert len(texts) == N, (len(texts), N)
used_hash = {hashlib.sha1(texts[d].encode()).hexdigest() for d in used}
cand = [d for d in np.random.default_rng(12).permutation(N).tolist() if d not in used]
out, nbytes, skipped = [], 0, 0
for d in cand:
    t = texts[d]
    if not t.strip(): continue
    if hashlib.sha1(t.encode()).hexdigest() in used_hash: skipped += 1; continue
    out.append({"doc_index": d, "text": t}); nbytes += len(t.encode())
    if nbytes >= 3_500_000: break
os.makedirs(f"{OUT}/refs", exist_ok=True)
pd.DataFrame(out).to_parquet(f"{OUT}/refs/fw_heldout.parquet")
report["heldout"] = {"docs": len(out), "bytes": nbytes, "candidates_unused": len(cand), "exact_text_dups_skipped": skipped,
                     "docs_used_by_some_run": len(used)}
print(report["heldout"])
json.dump(report, open(os.path.expanduser("~/kb_data/data/l11/work/subsets.json"), "w"), indent=1)
