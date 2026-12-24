# Plan of the second look at two pairs, written on 2026-12-23 BEFORE any of these numbers existed

**Why.** On the test claims we looked at 45 pairs of rankings with 7 measures each and picked two pairs whose order depends on the measure. A pattern found by looking needs claims nobody looked at.

**What was seen on the 188** (difference, 95% interval, points out of 100):
- MiniLM minus BM25: nDCG@10 -4.6 (-9.0 to -0.5), recall@100 +1.5 (-0.5 to 3.8).
- Qwen3-Embedding minus bge-small: hit@1 -6.4 (-12.2 to -1.1), recall@3 +2.0 (-1.5 to 5.6).

**Claims.** The 320 of lesson 0 (`src/lesson0/training_claims.py`, `sets()`): SciFact training claims with a verdict that share no marked abstract with a test claim. Same library. Nothing in the world was tuned on these claims; whether the makers of the three embedding models trained on SciFact's training claims was not checked, so a gain of a model over BM25 here could be memory.

**Questions, the same four numbers.** Two pairs, two measures each, signs expected as above. A pair "changes places" only if both of its intervals lie on opposite sides of 0. If one is unclear we say "cannot tell".

**How.** Exact search, the world's own vectors and BM25. Paired bootstrap, 10,000 draws, seed 0; claims linked by a marked abstract are drawn together. All seven measures are reported in `out.json`, whatever they say.
