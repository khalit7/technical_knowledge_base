# Lesson 6, fix list 1 (reports: coldread_v1.md, expert_v1.md in this folder; read both whole first)
Scores: all 4 to 5 except "What stage 6 removed, and what sparrow gained" at 3. Expert: 7 errors.

## Errors (expert; fix each, recompute yourself)
1. Signatures per billion pages: 896 GB, not 112 GB.
2. Section 6: separate 7,789 (depend on pairs below 0.75) from 7,302 (pairs between 0.5 and 0.75); say which you mean.
3. Letters aside: only CS336 swaps b and r in its computation (0.993); RefinedWeb swaps them only in the wording of its 3.3, its G.3.1 uses Lee's letters (76% at 0.75, 99.4% at 0.8).
4. FineWeb v1.0 is 15T tokens; 20T is what per-crawl dedup kept before its later filters.
5. The sparrow prediction (see section 3 below).
6. "within their seed spread (at most 1.4 spreads)" -> "under 3 spreads (at most 1.4, SciQ)".
7. "The k smallest numbers" -> "the k minimums, one per hash function" (bottom-k is another scheme: one clause if you name it).
8. Lee et al. 2022 (also A5); lesson 5's normalisation wording ("runs of spaces become one"); 28 x 4 "cannot tell", not "changes nothing measurable"; lesson 7 as plain text until it publishes.

## Doubtful points: act
- The bug: "most likely" the pair; drop or source "caught only by comparing ...". Use the reconstruction's averages only if you can show them; otherwise give the count (2,184 against 971) alone. Fix the README note and minhash.py's docstring (0.772 at 0.75) in the WORLD only if that file is yours to edit; otherwise list it for the lead.
- Section 4 and 6: the definition says every two pages in a bucket; the code checks each page against the bucket's first page. Say it where buckets are defined, and give the all-pairs check (648,867 pairs: 10,763 at 0.75, 17,674 at 0.5) in one clause.
- Steep point: (1/b)^(1/r) is the usual approximation of the threshold; the true steepest point is 0.708. Explain in one sentence why 14 x 8 aims at about 0.75 (the curve crosses half near 0.72 and is 0.77 at 0.75; give its value at 0.75) and write "about". Write the exponent unambiguously.
- "1,914 copies" counts pages left after stage 5: say so.

## 3. The section at 3: "What stage 6 removed, and what sparrow gained", in this order
(a) What stage 6 removed: pages and 4.9% of tokens. (b) The result: every verdict cannot tell; C4 leans to stage 6 helping, 2.2 spreads at the floor (4.4 on the pooled spread alone), both seeds on their own side: a reason for more seeds, not a result. (c) Why small: the arithmetic at 0.52 epochs (about half the pages never read; both pages of a near pair read together about 27% of the time; near copies are 4.9% of tokens), called the course's own reasoning, extending FineWeb's argument (its Fig. 14 is about a 1-in-20,000 sample). (d) The exception: the Cloudflare cluster of 1,914 notices, read about 1,000 times without stage 6. If the first_wet_nomh and first_wet checkpoints are kept, measure whether sparrow recites that notice with lesson 5's memorization test (CPU, or one short card-1 hold under gpu1, owner dc-l6, under 10 min); otherwise say plainly that the main measures cannot see it and point to lesson 5's result.

## Cold-read points
- Section 1: derive the 7 shingles (3 + 5 - 1 = window positions touching the date's words) where it first appears.
- Section 3: before the code, one sentence each: why (A*x + B) mod P with a prime P behaves as a random hash for this purpose, and why only 32 bits are kept (the bug's reason, one clause, pointing to the aside).
- Section 5: replace the A-B, B-C example by one that shows the real problem (pair order deciding what stays, or a chain A-B-C where removing per pair can delete A and C while keeping B: make it right).
- Stage 6: the bug's mechanism in one main-line clause (multipliers below 2^31, no 32-bit cut: products wrap at 64 bits ...: check it).
- Section 7: why the oldest crawls lost up to 90% (each later crawl dedups against... check FineWeb's text); "rehydration weights from removal rates": say removal rates of what (how many times a document was seen as a duplicate).
- Opening caption "page 2 shows its first 4 lines"; "the older page": define which page is kept.

## Method comparer tab
It duplicates lesson 5's published t-cmp tab. Remove your copy (it was added by you to this new page, so nothing leaves the knowledge base) and link lesson 5's tab by its title in Further reading. Update the ledger (owned by deduplication).

## After
Rebuild, all checks in ONE browser hold, main line at most 25 min (26 was 1 over: the reorder above should not add length; cut elsewhere if needed), reports copied to src/review/ with ~ masked, a Review section in src/README.md. Report in under 300 words.
