# Lesson 6 plan: Near duplicates: MinHash and LSH

Written before the HTML (2026-12-28, dc-l6). Course plan: `~/kb_data/data/review_work/decisions.md`, lesson 6. World: `../../src/world/README.md`.
All numbers below come from the scripts in `src/data/` (copies of the lesson's work scripts) and their outputs in `src/data/out/`, or from the world's runs; sources per section.

## Question and place
- Last lesson (5, Exact deduplication): one SHA-1 hash per page after trimming spaces and lower-casing; same hash, same text, one copy kept (the world's stage 5). It cannot see two pages that differ by one character.
- This lesson's question: two pages that differ only by a date, a counter or a cookie banner have different hashes. How do we find pages that are almost the same among the pool's 226,419 pages (or a crawl's billions) without comparing every pair?
- Running world stage: stage 6 of the first pipeline, run on WET text (the recipes that have finished runs): input = the 226,419 pages that survive exact dedup in the first pipeline without quality, on WET text; output = 208,398.
- At the end he can: compute shingles and Jaccard by hand, explain why one min-hash agrees with probability J, choose bands and rows from the S-curve, run the stage and its union-find, check candidates, and say what the stage removed and whether sparrow could tell.

## Core ideas (7; headings "Name: plain question", definition box first)
1. Shingles: a page as a set of word 5-grams.
2. Jaccard similarity: how much do two sets overlap? (then an unnumbered section: "Why not compare every pair?")
3. MinHash signature: a short summary that keeps the overlap.
4. LSH banding: meeting only the likely pairs (the S-curve).
5. Union-find clusters: from pairs to groups, and which copy stays.
6. Candidate verification: checking what LSH proposes.
7. Global and per-crawl deduplication: how wide is the net?
Unnumbered sections after 4 and 6: "Stage 6, run once on the pool" (the world's minhash.py whole, then the 2^31 bug as the surprise) and "What stage 6 removed, and what sparrow gained".

## Opening (worked instance)
- Craft and Cocktails pair (docs 3906261, 3906262; WARC 39): 119 words each, identical but for "August 16, 2017" against "April 11, 2018". Stage 5's text hashes differ (be604933... against 0381f831...), so both pages survived exact dedup. Stage 6 removed 3906262 ("near duplicate of 3906261").
- Scale: Cloudflare's email-protection notice, 1,914 pages from 1,914 sites, 1,914 different text hashes (site name, request id, an address differ); stage 6 kept one.
- Figure: the two pages side by side, the changed words marked (static).

## Sections
1. Shingles. Normalise (lower case, punctuation removed), split on spaces, every run of 5 words, each kept once. Worked: 119 words -> 115 shingles; the 3-word date sits in 7 of them (listed). Code: `shingles()` from the world. Wrong idea: "a shingle is a sentence". Aside: why 5 (FineWeb 5; Gopher 13; short shingles make unrelated pages alike, long ones let one change break many). Visual: the page's 115 shingles as tiles, the 7 with the date marked.
2. Jaccard similarity J(A, B) = |A ∩ B| / |A ∪ B|. Worked: 108 / 122 = 0.885 (shingles 115 + 115, shared 108). Second instance: two Cloudflare notices, 47 / 77 = 0.610. FineWeb's target "at least 75% similar". Code: one line. Check: one changed word in the middle of a 100-word page: J? (96 shared shingles... answer computed). Visual: two rows of tiles, shared in the middle (static).
   Why not compare every pair: 226,419 pages -> 25,632,668,571 pairs; exact Jaccard costs 50 microseconds a pair here (Python sets, mean 917 shingles, one core) -> 14.8 days; a crawl of a billion pages: 5 x 10^17 pairs. Two needs: a short fixed-size summary per page, and a way to meet only likely pairs.
3. MinHash. A hash function gives each shingle a pseudo-random number; min-hash = the smallest over the page. P[min-hash equal] = J. Toy (CS336's characteristic matrix): 5 shingles, A = {1,2,3,4}, B = {1,2,3,5}, J = 3/5; a stepper through orders; over all 120 orders 72 agree = 0.6. Real pair: 112 functions, 99 agree, estimate 0.884 against 0.885. Spread sd = sqrt(J(1-J)/k): 0.030 for this pair; measured 0.045 at J about 0.72 (600 pool pairs) against 0.042. Formula and code (the world's `signature()`). Cost 0.72 ms a page -> 2.7 min for the pool on one core. Wrong idea: "MinHash computes Jaccard". Aside "Why does the minimum agree with probability J?" (Broder's argument).
4. LSH banding. 112 values = 14 bands x 8 rows; group pages per band by the 8 values; equal band -> candidate pair. Worked: the pair matches bands 1, 4, 6, 10. P(candidate | s) = 1 - (1 - s^8)^14: 0.211, 0.772, 0.924 at s = 0.6, 0.75, 0.8; steepest near (1/14)^(1/8) = 0.719. Measured on the pool: 600 pairs per Jaccard bin of 0.05, found with independent hashes; e.g. 0.70 to 0.75: 0.678 measured against 0.668. Rows sharpen, bands widen (settings table on the pool: 56x2 ... 7x16 removed). Letters: here b bands of r rows; Lee et al. call b the rows of a bucket and r the buckets; CS336 and RefinedWeb invert them (aside). Wrong idea: "threshold 0.75 catches everything above". Check: 7 x 16? Visual: S-curve with measured dots + the pair's 14 x 8 grid.
5. Union-find clusters. Candidates are edges; a cluster is a connected component; keep one per cluster (the world: lowest id; FineWeb: one per cluster; Olmo 3: the most recent). Worked: Cloudflare cluster (pairwise J about 0.61, P = 0.24 per pair, yet one cluster: with 1,914 copies each page needs one matching band with any copy). Pool: 4,961 clusters, 22,982 pages, largest 1,914; removed 18,021. Chaining: three shop pages from one shop template: 0.30 between two that joined through a third. Code: the union-find lines of `near_dedup()`. Visual: the three-page chain (static) and cluster sizes.
   Stage 6 run once: the world's `minhash.py` printed whole (it is what ran), the numbers (226,419 in, 208,398 out, 18,021 removed, 309.3M -> 294.0M tokens), the bug: multipliers and offsets below 2^31, no cut to 32 bits -> 2,184 removed instead of 971 on 20 WARCs; removed pages' estimate 0.788 against true 0.335; why (a x + b is increasing without wrap-around: 51.5% of the 112 orders won by the shingle with the smallest plain hash). Against datatrove: 980 / 971 / 805 both.
6. Candidate verification: exact Jaccard of each candidate; on the pool 35,728 candidate pairs, 642 below 0.5, 17,447 below 0.75; with a check at 0.75 the stage removes 10,232 instead of 18,021; at 0.5, 17,534. Lee et al. (Jaccard and edit similarity > 0.8), Olmo 3 (exhaustive Jaccard inside clusters) verify; FineWeb does not. Visual: histogram of candidates' Jaccard.
   What it removed and what sparrow gained: three recipes at fixed compute (160M tokens, 2 seeds): with stage 6 (first_wet), without (first_wet_nomh: exact-dedup survivors), aggressive 28 x 4 (first_wet_agg). Plan before runs: compare C4 bits per byte and the four tests' accuracy (chance beside), pooled spreads, "cannot tell" under 3. Prediction from FineWeb Fig. 14: a 160M-token run sees almost every page once either way, so dedup should be invisible on these measures. Table: pages, tokens, epochs, measures.
7. Global and per-crawl: on the pool, per WARC file 3,696 removed against 18,021 across all 200 (both on the 226,419 exact-dedup survivors): most near copies sit in different files. FineWeb across 96 crawls: global removed up to 90% of the oldest crawls, "little improvement"; 2013-48: 31B kept tokens worse than 171B from the removed part; FineWeb chose per crawl. FineWeb2, Nemotron-CC, Olmo 3: global, then repetition re-added by cluster size and quality (rehydration). Disputed. Our pool is one crawl: the cross-crawl question is not tested here.
- End: what near-dup cannot see (paraphrases: semantic dedup, Advanced); You can now; Summary for later; still open -> lesson 7 (which pages are good?).

## "At scale" boxes (2 or 3 sentences each)
- After 3: FineWeb's 112 hashes per page of 5-grams over 96 crawls; memory 112 x 8 bytes a page.
- After 4: Olmo 3's 26 x 11 (midpoint 0.744) then an exact Jaccard check at 0.80.
- After 7: FineWeb2's rehydration (cluster size kept, repeat up to 10 times by quality).

## Advanced
Old deduplication page (one WARC, run0, datatrove 0.10.1, M1 Pro, labelled): MinHash walk-through with stg-mh (3D), variance chart, Band designer, 2,000 families, the real tool; union-find stg-uf, the 31 clusters, components at scale; SimHash; semantic dedup (SemDeDup, D4); dedup at scale calculator and published costs. Lee et al.'s letters; why the minimum works (full); the bug's reconstruction; settings table; seed spreads of the sparrow runs; the probability of the right answer (secondary).
Tabs: Method comparer (old page), Dedup lab (root's lab, both dedup lessons), Further reading.

## Terms and symbols (where named and defined)
shingle (s1), word 5-gram (s1), normalise (s1), set (s1), Jaccard similarity J (s2), threshold (s2), pair count (unnumbered), hash function (s3), min-hash (s3), signature (s3), k (s3), estimate (s3), spread/sd (s3; lesson 2's seed spread is a different spread: said), band b, row r (s4), bucket (s4), candidate pair (s4), S-curve (s4), cluster/connected component (s5), union-find (s5), root (s5), chaining (s5), verification (s6), per-crawl / per-file / global (s7), rehydration (s7). From earlier lessons, re-defined in a clause: pool, WARC, WET text, recipe, sparrow, bits per byte, C4 reference set, accuracy, chance, seed, pooled spread, cannot tell, epoch, exact dedup (stage 5).
