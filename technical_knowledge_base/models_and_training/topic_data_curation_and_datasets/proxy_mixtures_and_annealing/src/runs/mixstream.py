"""Lesson 12: one training stream from several sources and their weights; the one loader of every lesson-12 run
(the proxies, the four sparrow arms, and the anneal's trunk and branches).
A mix is a dict {source: weight}, weights summing to 1. Each source has its own reading order, fixed by the seed and the source
alone: its documents in a random order, reshuffled at every pass (an epoch). For n training tokens, source i gives the next
round(w_i * n) tokens of its reading order (a document cut at the end continues there next time); then all the pieces of all
sources are shuffled together, so every stretch of training sees every source in proportion.
start={source: tokens} skips that many tokens of a source's reading order first, so a later stretch reads only what an earlier
one did not (the anneal: its branches start where the trunk stopped in every source).
Returns the tokens, per source the passes made (epochs), and per source the position reached (for the next start)."""
import os, numpy as np
import world

SOURCES = ["web", "qa", "edu", "wiki"]


def size(name):
    return os.path.getsize(world.path("tok", "src_" + name) + ".bin") // 2


def _read(s, seed, start, need):
    """need tokens of source s's reading order from position start, as document pieces."""
    data = np.memmap(world.path("tok", "src_" + s) + ".bin", dtype=np.uint16, mode="r")
    starts = np.fromfile(world.path("tok", "src_" + s) + ".idx", dtype=np.int64)
    rng = np.random.default_rng([seed, SOURCES.index(s)])          # this source's own order, independent of the others
    pieces, pos, end = [], 0, start + need
    while pos < end:
        for d in rng.permutation(len(starts) - 1):
            a, b = int(starts[d]), int(starts[d + 1])
            lo, hi = max(a, a + start - pos), min(b, a + end - pos)     # the part of this document inside [start, end)
            if hi > lo: pieces.append(data[lo:hi])
            pos += b - a
            if pos >= end: break
    return pieces, len(data)


def mix_stream(weights, n_tokens, seed, start=None):
    assert abs(sum(weights.values()) - 1) < 1e-9, weights
    start = start or {}
    need = {s: int(round(w * n_tokens)) for s, w in weights.items() if w > 0}
    need[max(need, key=need.get)] += n_tokens - sum(need.values())          # rounding: the largest source takes the rest
    pieces, epochs, reached = [], {}, dict(start)
    for s in sorted(need):
        p, n = _read(s, seed, start.get(s, 0), need[s])
        pieces += p; epochs[s] = need[s] / n; reached[s] = start.get(s, 0) + need[s]
    order = np.random.default_rng([seed, 99]).permutation(len(pieces))
    out = np.concatenate([pieces[i] for i in order])
    assert len(out) == n_tokens, (len(out), n_tokens)
    return out, epochs, reached
