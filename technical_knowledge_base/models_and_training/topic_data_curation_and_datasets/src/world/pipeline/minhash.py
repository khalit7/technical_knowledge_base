"""Stage 6, near-duplicate removal with MinHash and LSH, with FineWeb's settings:
word 5-grams, 112 hash functions in 14 bands of 8. Two pages that agree on all 8 values of any band are
candidates; candidates are joined into clusters and each cluster keeps its lowest id.
The chance that two pages with Jaccard similarity s become candidates is 1 - (1 - s**8)**14 (0.77 at s = 0.75; it crosses one half near s = 0.685)."""
import re
import numpy as np
import xxhash

N_GRAM, BANDS, ROWS = 5, 14, 8
P = (1 << 61) - 1                                         # a Mersenne prime
rng = np.random.default_rng(1)
A = rng.integers(1, P, BANDS * ROWS, dtype=np.uint64)     # as datasketch and datatrove: the product may wrap around 2**64,
B = rng.integers(0, P, BANDS * ROWS, dtype=np.uint64)     # which mixes it; with small A the 112 orders would be nearly the same


def shingles(text):
    words = re.sub(r"[^\w\s]", "", text.lower()).split()   # lower case, no punctuation
    return {" ".join(words[i:i + N_GRAM]) for i in range(max(1, len(words) - N_GRAM + 1))}


def signature(text):
    """112 numbers: for each hash function, the smallest hash over the page's 5-grams."""
    h = np.array([xxhash.xxh32_intdigest(s) for s in shingles(text)], dtype=np.uint64)
    with np.errstate(over="ignore"):
        return (((np.outer(h, A) + B) % P) & 0xFFFFFFFF).min(axis=0)


def near_dedup(ids, sigs):
    """ids: doc ids (ascending); sigs: array (len(ids), 112). Returns kept ids and (id, reason) for removed ones."""
    parent = list(range(len(ids)))
    def root(i):
        while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
        return i
    for b in range(BANDS):
        buckets = {}
        for i, band in enumerate(map(bytes, sigs[:, b * ROWS:(b + 1) * ROWS])):
            if band in buckets:
                r1, r2 = root(i), root(buckets[band])
                parent[max(r1, r2)] = min(r1, r2)          # the lower index (lower id) becomes the cluster's root
            else: buckets[band] = i
    kept, removed = [], []
    for i, doc in enumerate(ids):
        r = root(i)
        if r == i: kept.append(doc)
        else: removed.append((doc, f"near duplicate of {ids[r]}"))
    return kept, removed
