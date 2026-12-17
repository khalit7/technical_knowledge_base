"""data_stats.py: what is in the world's pretraining data (lesson 7, sections on deduplication and contamination).

CPU only. Reads the world's token arrays (train.bin, val.bin: each story preceded by <|endoftext|>, id 0) and writes
runs/data_stats.json:
  stories          how many stories, tokens, and the length distribution (tokens per story)
  exact duplicates stories whose token sequence already appeared earlier in train (exact copies), the tokens they hold,
                   and the most-repeated stories (count, first 12 words)
  val in train     validation stories that appear verbatim in train (exact contamination of the held-out split)
  n-gram overlap   validation stories sharing at least one 13-token (and 50-token) run with train, the n-gram test
                   that GPT-3 and Llama 3 used to flag contamination; and the share of validation tokens covered
Run from src/:  nice -n 15 OMP_NUM_THREADS=4 $P data_stats.py   (about 3 minutes, about 8 GB of RAM)
"""
import hashlib, json, os, sys, time
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../src/world"))
import common as C  # noqa: E402

t0 = time.time()
tr = np.asarray(C.load_bin("train"))
va = np.asarray(C.load_bin("val"))


def split(a):
    """Start and end of each story (the tokens after each EOT up to the next EOT)."""
    z = np.flatnonzero(a == C.EOT)
    starts = z + 1
    ends = np.append(z[1:], len(a))
    keep = ends > starts
    return starts[keep], ends[keep]


def story_hashes(a, s, e):
    return [hashlib.blake2b(a[i:j].tobytes(), digest_size=8).digest() for i, j in zip(s, e)]


ts, te = split(tr)
vs, ve = split(va)
tl, vl = te - ts, ve - vs
print("stories", len(ts), len(vs), round(time.time() - t0), "s", flush=True)

th = story_hashes(tr, ts, te)
cnt = Counter(th)
seen, dup_n, dup_tok = set(), 0, 0
for h, n in zip(th, tl):
    if h in seen:
        dup_n += 1; dup_tok += int(n)
    else:
        seen.add(h)
top = []
first = {}
for k, (h, n) in enumerate(zip(th, tl)):
    if cnt[h] > 1 and h not in first:
        first[h] = k
for h, c in cnt.most_common(8):
    k = first.get(h)
    if k is None:
        break
    text = C.decode(tr[ts[k]:te[k]].tolist())
    top.append({"copies": c, "tokens": int(tl[k]), "start": " ".join(text.split()[:12])})
groups = sum(1 for c in cnt.values() if c > 1)
hist = Counter(min(c, 10) for c in cnt.values())
print("dups", dup_n, round(time.time() - t0), "s", flush=True)

vh = story_hashes(va, vs, ve)
tset = set(th)
v_in = sum(1 for h in vh if h in tset)
vset = set(vh)
v_dup = len(vh) - len(vset)


def rolling(a, n):
    """A 64-bit hash of every n-token run of a (polynomial hash mod 2^64, numpy uint64 wraps)."""
    a = a.astype(np.uint64)
    base = np.uint64(1000003)
    h = np.zeros(len(a) - n + 1, dtype=np.uint64)
    for i in range(n):
        h = h * base + a[i:len(a) - n + 1 + i]
    return h


def overlap(n):
    """Validation n-grams (not crossing a story boundary) found anywhere in train (streamed in chunks)."""
    vh_ = rolling(va, n)
    pos = np.arange(len(vh_))
    # an n-gram must not contain an EOT (it would cross stories)
    eot = np.cumsum(va == C.EOT)
    ok = (eot[pos + n - 1] - np.concatenate([[0], eot])[pos]) == 0
    ok &= va[pos] != C.EOT
    uniq = np.unique(vh_[ok])
    hit = np.zeros(len(uniq), dtype=bool)
    step = 40_000_000
    for b0 in range(0, len(tr) - n + 1, step):
        chunk = tr[b0:min(len(tr), b0 + step + n - 1)]
        hh = rolling(chunk, n)
        hit |= np.isin(uniq, hh, assume_unique=False)
    hit_set = uniq[hit]
    vhit = np.isin(vh_, hit_set) & ok
    # per validation story: any n-gram hit; and tokens covered by some hit n-gram
    cover = np.zeros(len(va), dtype=bool)
    idx = np.flatnonzero(vhit)
    for i in range(n):
        cover[idx + i] = True
    story_any = np.array([vhit[s:max(s, e - n + 1)].any() for s, e in zip(vs, ve)])
    story_cov = np.array([cover[s:e].mean() if e > s else 0 for s, e in zip(vs, ve)])
    return {"n": n, "val_ngrams": int(ok.sum()), "val_ngrams_in_train": int(vhit.sum()),
            "stories_with_any": round(float(story_any.mean()), 4),
            "tokens_covered": round(float(cover[va != C.EOT].mean()), 4),
            "stories_cov_ge_50pct": round(float((story_cov >= 0.5).mean()), 4),
            "stories_cov_ge_80pct": round(float((story_cov >= 0.8).mean()), 4)}


ov = []
for n in (13, 50):
    ov.append(overlap(n))
    print("overlap", ov[-1], round(time.time() - t0), "s", flush=True)

out = {
    "about": "TinyStories token arrays of the world (train: 4 shards; val: the validation split). Written by src/data_stats.py.",
    "train": {"stories": int(len(ts)), "tokens": int(tl.sum()), "mean_tokens": round(float(tl.mean()), 1),
              "median_tokens": int(np.median(tl)), "p90_tokens": int(np.percentile(tl, 90)), "p99_tokens": int(np.percentile(tl, 99)),
              "max_tokens": int(tl.max()), "share_over_256": round(float((tl > 256).mean()), 4)},
    "val": {"stories": int(len(vs)), "tokens": int(vl.sum()), "mean_tokens": round(float(vl.mean()), 1)},
    "exact_duplicates": {"distinct": len(cnt), "copies_of_earlier": dup_n, "share_of_stories": round(dup_n / len(ts), 5),
                         "tokens_in_copies": dup_tok, "share_of_tokens": round(dup_tok / int(tl.sum()), 5),
                         "groups_with_copies": groups, "copies_histogram_capped10": {str(k): v for k, v in sorted(hist.items())},
                         "most_repeated": top},
    "val_in_train_exact": {"stories": v_in, "share": round(v_in / len(vs), 5), "val_internal_copies": v_dup},
    "ngram_overlap": ov,
    "seconds": round(time.time() - t0),
}
C.write_json(os.path.join(HERE, "runs", "data_stats.json"), out)
print(json.dumps(out, indent=1))
