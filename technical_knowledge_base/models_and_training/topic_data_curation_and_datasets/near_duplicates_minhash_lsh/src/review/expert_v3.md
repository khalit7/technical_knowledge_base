# Lesson 6 expert review, round 3

**Two errors, both in the bug paragraph's new steps.**

1. **"So about half of the 112 functions pick the same shingle as their minimum ... and the rest only a few others".** Wrong: the rest pick mostly different shingles. A page has about 52 distinct minimums among its 112 under the bug (bug.json; a10's own run gives 48 at 300 shingles). So the roughly 54 functions not on the smallest-x shingle land on about 51 different ones, because each function's subtraction points depend on its own A. Fix: "about half pick the same shingle (51.5%); the rest are spread over others (about 52 different minimums in all, against 104 with the fixed code)".
2. **"mod P ... reorders the values little".** This was my round-2 point 3, and it is still not right. The page's own aside gives a rank correlation of only 0.41 with x, so much of the order is lost. What survives is order inside each of at most four stretches, which is all the minimum argument needs. Fix: "keeps the order of x within each of at most four stretches".

**Confirmed:**
- (a) A·x + B is under 3.92P.
- (c) Every minimum falls on the smallest x or on the first shingle past a subtraction (1.0 at 300 and at 1,000 shingles).
- (e) The cut value equals (A·x + B + k) mod 2^32, with correlation 0.00 against 0.41; the cut alone gives 973.
- Section 4: the independence sentence; 0.77 at 0.75; s^r = 1/b means one matching band expected (b·s^r = 1). Section 3's "in practice" clause about the Carter and Wegman family is fair.
- My round-2 caption and 171B points are fixed.

**Minor:**
- "one lucky agreement fills whole bands": a shared smallest-x shingle fixes about half of each band's 8 values, not all of them. Write "half of every band".
- Code box: + B can wrap past 2^64 too, so the computation is (((A·x mod 2^64) + B) mod 2^64) mod P.
- FineWeb2 section 4.5 gives the motive as FineWeb's warning that extra dedup "artificially" upsamples unique, low-quality pages. It saves cluster sizes so it can "selectively upsample ... to obtain more performant models", with weights from filter removal rates. The page's "Removal takes the choice ... away from the crawl's copy counts" is our reading, not FineWeb2's; label it, and add FineWeb2's stated reason.

**Rest of the text:** nothing new and wrong. The sparrow wording, the new verification clause, NeMo Curator's character shingles and the Figure 14 attribution are all right.
