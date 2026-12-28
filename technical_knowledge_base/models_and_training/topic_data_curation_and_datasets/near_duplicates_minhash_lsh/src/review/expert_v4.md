# Lesson 6 expert review, round 4

**No errors.** One typo and one wording point.

## Round-3 points: all fixed
- "The others spread over about 52 different minimums in all, against 104".
- "Order of x within each of at most four stretches".
- "Half of every band's 8 values".
- The code box now has the double wrap: (((A·x mod 2^64) + B) mod 2^64) mod P.
- FineWeb2's reason is now its own: FineWeb's warning that more dedup "artificially" upsamples unique, low-quality pages, and keeping cluster sizes to "selectively upsample" (section 4.5). Our reading is labelled. The U shape and the weights (10 for the size removed least, 1 above the average rate) match 4.5.

## New bug section and figure, recomputed independently (r5_v4.py)
- Doc 807350 has 15 shingles. Under the bug, 39 of 112 minimums fall on the smallest x, on 8 different shingles; with the cut, on all 15.
- Largest A·x + B is 3.59P on this page and 3.92P for any x below 2^32, so "mod P" subtracts P at most three times.
- a11's assert holds: every minimum is the first shingle of a stretch.
- The text for (a) to (e) agrees with a5, a10 and a11: 51.5% and about 52 distinct minimums; 2,184, 971 and 973; correlation 0.00 against 0.41.
- P = 2^61 - 1 is right. "Hashed twice" is right: xxh32 first, then the 112 lines.
- 14,688 of the 35,728 candidates are between 0.6 and 0.75 (recounted).

## Small points
1. Typo in the plan: "(C4 0.0114),;".
2. "So a check is cheap and makes the stage match its threshold": a check only removes pairs below the threshold. LSH still misses pairs above it (23% at 0.75, 7.6% at 0.8). Write "removes the candidates below its threshold (it cannot add pairs LSH missed)".
3. "stays below 2^63, about 4P": strictly below 2^63 + 2^31; 3.92P is the real maximum. Harmless.

## Skimmed the rest: nothing new and wrong
- "Still per crawl in FineWeb's sense" is right.
- The sentence on what would have proved the prediction wrong is right.
- The shortened summary keeps the numbers right.
