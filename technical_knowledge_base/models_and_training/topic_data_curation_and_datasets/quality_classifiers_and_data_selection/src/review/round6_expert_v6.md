# Lesson 7 expert review, v6 (2026-12-31)

**One error, in explanation 2's logic. The numbers are right. One wording point is left from v5.**

## New numbers (checked against w/runs/*/result.json)
- The control was retrained (first_wet_r_s0, s1). Every final measure is identical to the world's runs: C4 1.44628 and 1.43119, and Wikipedia, FineWeb-Edu and HellaSwag match too.
- On ohe_like: control 1.5265 and 1.5094; OH-2.5 + ELI5 pick 1.6137 and 1.5518, +0.0648, 2.02 spreads; Wikipedia pick 1.6177 and 1.6119, +0.0969, 10.72 raw spreads. The set has 4,538 rows (train_info.json). All right.
- **Floor.** Raw spreads break the NOISE FLOOR rule's own reason: two seeds can agree by chance. The Wikipedia pick's seeds differ by 0.006. With FineWeb-Edu's 0.0102 the gap is 9.5 spreads (8.5 with C4's 0.0114); the OH-2.5 + ELI5 gap stays 2.0. No verdict changes. Use 0.0102, the floor of the nearest held-out bits-per-byte measure, and say so.

## Error: the Wikipedia pick is scored on the wrong text
The block's own premise is that each pick should do better "on text like their positives". For the Wikipedia pick, that text is Wikipedia, not OH-2.5 and ELI5. By the paragraph's own argument, its 10.7-spread loss on OH-2.5 and ELI5 text "does not count against it".
- **Fix:** replace that row with the Wikipedia pick on lesson 2's Wikipedia set, from the runs that already exist. Pick 1.5901 and 1.5772, control 1.5793 and 1.5790, gap +0.0045. With the 0.0139 floor that is 0.3 spreads: cannot tell, and not better. It needs no GPU, and it supports "not supported" more cleanly.
- Also say that DCLM's own pick was not scored on this set, so the test uses our same-positives pick as a stand-in. "DCLM's classifier may have seen some of these texts" dangles; give it its reason, or cut it.
- "Not supported" is fair once the row is replaced: neither pick beats random on its own kind of text.

## v5 points
- Section 6 (a), "consistent with ... not proof": fixed. Summary table: fixed. s7_length.py's OUT path: fixed.
- Still open: section 5's recap (line 410) says "A quality classifier ... keeps British domains at half the rate". Only DCLM's does (ours keep .uk pages at 6.4% and 7.5%). Make it "DCLM's keeps".

## Minor
The held-out set's 4,538 rows equal the 4,538 pages shared by DCLM's and the Wikipedia picks (line 260). Both are true; this is a coincidence, and nothing needs changing.

Nothing else new is wrong.
