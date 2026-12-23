"""ngram.py: n-gram overlap between the eval's stories and the training data (lesson 4).

For each of the 200 held-out and 200 probe examples (their reference stories, tokenised as prepare.py does: the
stripped story with the world's tokenizer), which 13-token runs also occur in
  pool_clean     the Words-task examples l7-robin-both trained on (13,059, written as plain text)
  pool_contam    the same plus the 200 held-out examples (what l7-robin-contam trained on)
  tinystories    the 485.8M-token TinyStories training array every robin checkpoint was pretrained on
and whether the story occurs there whole (exact: the same token sequence as a whole TinyStories story).
Per story: coverage = the share of its tokens inside at least one shared 13-gram (Llama 3 and ConTAM style), and
any = at least one shared 13-gram (GPT-3 style). Also n = 8 and 50 for the corpus. Hashes: a 64-bit polynomial
rolling hash over token ids (collisions are negligible at these sizes; exact matches are confirmed by token
comparison). Writes out/ngram.json. CPU, numpy, one thread mostly:
  OMP_NUM_THREADS=4 nice -n 15 ~/kb_data/llm_training/venv/bin/python ngram.py   (about 10 minutes, about 10 GB RAM)
"""
import hashlib, json, os, sys, time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TOPIC = os.path.normpath(os.path.join(HERE, "../../../../../models_and_training/topic_llm_training_and_post_training"))
sys.path.insert(0, os.path.join(TOPIC, "src/world"))
sys.path.insert(0, os.path.join(TOPIC, "pretraining/src"))
import common as C  # noqa: E402
from anneal import words_sets, plain_text  # noqa: E402

B = np.uint64(1000003)


def hashes(a, n):
    """Rolling hash of every n-gram of the 1-D int array a (uint64 arithmetic wraps mod 2^64)."""
    a = a.astype(np.uint64) + np.uint64(1)
    m = len(a) - n + 1
    if m <= 0:
        return np.zeros(0, dtype=np.uint64)
    h = np.zeros(m, dtype=np.uint64)
    with np.errstate(over="ignore"):
        for j in range(n):
            h = h * B + a[j:j + m]
    return h


def coverage(story, found):
    """Share of tokens covered by a found n-gram; found[i] says whether the n-gram starting at i was found."""
    n_ = len(story) - len(found) + 1
    cov = np.zeros(len(story), dtype=bool)
    for i in np.flatnonzero(found):
        cov[i:i + n_] = True
    return cov


def scan(stream, query, n, chunk=40_000_000):
    """Which of the query hashes occur in the token stream (in chunks, overlapping by n - 1)."""
    q = np.unique(query)
    hit = np.zeros(len(q), dtype=bool)
    for s in range(0, len(stream), chunk):
        h = hashes(np.asarray(stream[s:s + chunk + n - 1]), n)
        idx = np.searchsorted(q, h)
        ok = idx < len(q)
        ok[ok] = q[idx[ok]] == h[ok]
        hit[np.unique(idx[ok])] = True
    return set(q[hit].tolist())


def main():
    t0 = time.time()
    held, probe, rest = words_sets()
    stories = {"heldout": [np.array(C.encode(r["story"].strip()), dtype=np.int64) for r in held],
               "probe": [np.array(C.encode(r["story"].strip()), dtype=np.int64) for r in probe]}
    pools = {}
    for name, exs in (("pool_clean", rest), ("pool_contam", rest + held)):
        ids = []
        for r in exs:
            ids += [C.EOT] + C.encode(plain_text(r))
        pools[name] = np.array(ids, dtype=np.int64)
    tr = C.load_bin("train")
    out = {"about": "13-gram (and 8, 50) overlap of the eval stories with the training data, written by src/lesson4/ngram.py",
           "train_tokens": int(len(tr)), "pool_tokens": {k: int(len(v)) for k, v in pools.items()}, "sets": {}}
    # exact whole-story matches in TinyStories train
    z = np.flatnonzero(np.asarray(tr) == C.EOT)
    starts, ends = z + 1, np.append(z[1:], len(tr))
    want = {}
    for s, lst in stories.items():
        for j, a in enumerate(lst):
            want.setdefault(len(a), []).append((s, j, hashlib.blake2b(a.astype(np.uint16).tobytes(), digest_size=8).digest()))
    lens = ends - starts
    exact = {(s, j): 0 for s, lst in stories.items() for j in range(len(lst))}
    for L, lst in want.items():
        keys = {h: (s, j) for s, j, h in lst}
        for st in starts[lens == L]:
            h = hashlib.blake2b(np.asarray(tr[st:st + L]).tobytes(), digest_size=8).digest()
            if h in keys:
                exact[keys[h]] += 1
    print("exact done", round(time.time() - t0), flush=True)
    for n in (13, 8, 50):
        allq = np.concatenate([hashes(a, n) for lst in stories.values() for a in lst])
        found = {"pool_clean": scan(pools["pool_clean"], allq, n), "pool_contam": scan(pools["pool_contam"], allq, n)}
        if n == 13 or n == 8 or n == 50:
            found["tinystories"] = scan(tr, allq, n)
        print("n", n, "scanned", round(time.time() - t0), flush=True)
        for s, lst in stories.items():
            rows = out["sets"].setdefault(s, [{} for _ in lst])
            for j, a in enumerate(lst):
                h = hashes(a, n)
                r = rows[j]
                r["tokens"] = int(len(a))
                if n == 13:
                    r["exact_in_tinystories"] = exact[(s, j)]
                for src, fs in found.items():
                    f = np.array([x in fs for x in h.tolist()], dtype=bool)
                    cov = coverage(a, f) if len(f) else np.zeros(len(a), dtype=bool)
                    r["%s_%d_any" % (src, n)] = bool(f.any())
                    r["%s_%d_cov" % (src, n)] = round(float(cov.mean()), 4)
                    if n == 13 and src == "tinystories" and j < 200:
                        r["mask13_tinystories"] = "".join("1" if c else "0" for c in cov)
    out["seconds"] = round(time.time() - t0)
    with open(os.path.join(HERE, "out", "ngram.json"), "w") as f:
        json.dump(out, f)
    for s in out["sets"]:
        rows = out["sets"][s]
        print(s, "exact", sum(r["exact_in_tinystories"] > 0 for r in rows), "any13", sum(r["tinystories_13_any"] for r in rows),
              "cov13>=.5", sum(r["tinystories_13_cov"] >= .5 for r in rows), "clean13", sum(r["pool_clean_13_any"] for r in rows),
              "contam13", sum(r["pool_contam_13_any"] for r in rows))


if __name__ == "__main__":
    main()
