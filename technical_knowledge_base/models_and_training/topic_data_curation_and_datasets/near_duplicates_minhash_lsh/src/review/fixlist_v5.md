# Lesson 6, fix list 5 (reports: coldread_v5.md, expert_v5.md; read both first)
Expert: no errors, 2 wording points. Newcomer: "The bug" at 3 for the fourth round, section 7 at 3. Round 6 is the LAST round.
LEAD DECISION: the bug's mechanism is a proof-like detail, and four rounds show it does not belong in the main line. Following the house rule (proofs in closed "Why ...?" asides, nothing dropped), the main line keeps the bug's story and consequence; the mechanism moves, whole and unchanged in substance, into one closed aside "Why did the first hash functions agree with each other?" beside the figure.

## 1. Section 3, main line
Only: "Each of the 112 hash functions gives every shingle a number, in an order that looks random and differs from function to function; the code makes all 112 from one formula with different random constants (code and why in the aside)." The toy (P 11), the Carter and Wegman sentence ("in practice": pairwise independent, not min-wise; the code's wrap makes it not exactly that family: the expert's point), the wrap and the 32-bit cut go to the code aside, or to the bug aside if they explain the bug.

## 2. "The bug", main line: exactly these sentences
(1) The world's first version made its 112 hash functions badly (details in the aside).
(2) Its functions were not independent: about half of them picked the same shingle as their minimum on any page, so two pages sharing that one shingle agreed on half of every band.
(3) So the S-curve of section 4 no longer held, and pairs far below 0.75 became candidates: it removed 2,184 pages where the fixed code removes 971.
(4) How to catch such a bug: compare the signatures' estimated similarity with the exact Jaccard on a sample of candidate pairs (the fixed code's estimates match; the broken code's run far above) (state the reconstruction's averages, labelled as reconstructed).
Figure stays on the right. The aside holds: the two faults (multipliers below 2^31, no 32-bit cut; "most likely that pair"), the toy, the four stretches, where 3.92P comes from (largest A·x + B with A < 2^31, x < 2^32, B < 2^31, divided by P), the 1/(k+1) argument ("on average over pages", the expert's wording), why the 32-bit cut alone repairs it (973), and the code.

## 3. Section 4: the threshold
"FineWeb chose 14 bands of 8 to aim at 0.75: pairs above it should almost always become candidates and pairs well below it almost never. At 0.75 the chance is 77%; at 0.8, 90%; at 0.6, 25%." (Compute the values; a short three-number line, not a table.) The other three numbers stay in the aside.

## 4. Section 7: rehydration, in this order
(a) Upsample defined: read a page more than once in training. (b) Deduplication leaves one copy of every page, so a page the crawl held 100 times now weighs the same as a page it held once; FineWeb warned this artificially upsamples unique pages, which are more often low quality. (c) FineWeb2 keeps each page's cluster size and repeats kept pages by it: it measures, for each cluster size, how many of those pages its quality filters later reject, gives weight 10 to the size rejected least, 1 to sizes rejected more than average, and interpolates between. Use "rejected by the quality filters" for those, keep "removed" for dedup only. (d) Our reading, labelled.

## 5. Smaller
- Sparrow line: state the sign convention once (+ means worse for bits per byte; for accuracy, a minus means worse); recheck HellaSwag's numbers as printed (-0.2 with spread 0.5 cannot give 0.3: print enough digits that the division holds).
- Expert's two wording points: "in practice" and "on average over pages".

## After
Rebuild, all checks in ONE browser hold, main line at most 25 min, reports masked to src/review/, Review round 5 in src/README.md. Report in under 200 words.
