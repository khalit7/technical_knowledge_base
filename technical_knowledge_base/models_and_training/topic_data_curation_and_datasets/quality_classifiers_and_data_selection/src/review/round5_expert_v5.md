# Lesson 7 expert review, v5 (2026-12-30)

**No error found. Two wording points and a script path, all minor.**

## v4 points
- **Section 6**: 1,366 is now given for our classifier and 1,500 for DCLM's: fixed.
- **Opening**: the world README's name comes first, then the short form: fixed.

## Section 8 blocks (checked against the runs with the noise floor)
- **1, the positives**: Wikipedia pick 1.510 and 1.506, 6.1; OH-2.5 + ELI5 pick 1.550 and 1.499, 3.2; Wikipedia against DCLM's 2.0, cannot tell. All right; the verdict is fair.
- **2, the evaluation text**: the picks score 1.614 and 1.552, against 1.618 and 1.612; 1.0 raw pooled spreads, no floor: right. The 30% pair is 1.5353 each, one seed, so "equals" is right only as a single-seed reading. The argument is sound: the explanation predicts losses on other text, so the Wikipedia (7.2) and FineWeb-Edu (3.4) losses cannot refute it; only a gain on text like the positives could support it. The verdict is fair.
- **3, the cut**: 1.477 against 1.454, 1.08 epochs, 0.022 (2.0 floor spreads), against 0.092 for the top 10%: right.
- **4, repetition**: 0.0 spreads, right. Verdicts 3 and 4, "not ruled out; tangled", are fair.
- **5 and 6**: correct. 412M with 8.2B tokens is Table 1's figure; Table 33 rounds it to "8B".

## Length measurement
I reran it on my own sample (seed 1, 20,000 pages) with the same top 10% (OH-2.5 + ELI5).
- **Keep rate by length**: under 200 tokens 10.6%; 200 to 400, 400 to 800 and 800 to 1,600 at 6.3%, 6.1% and 7.6%; 1,600 to 3,200 at 13.1%; over 3,200 at 28.4%. It matches length.json.
- **Clutter words**: 1.0 to 2.0 per page; 12.0 per 1,000 words down to 0.46.

Wording points:
- **"so long pages escape their pull"** is offered as the cause. The data show that clutter density falls with length, which fits; the end mark is diluted the same way. Write "consistent with", or "one reason".
- **Summary table, "very short texts"**: 10.6% is barely above the 10% base rate. Only the middle lengths are kept less (6 to 8%). Suggested: "long texts; punishes menus and footers, and kept less at middle lengths", or drop "very short".

## Note
src/runs/s7_length.py sets `OUT` by splitting its path on "/scripts/". From src/runs/ that finds nothing, so OUT becomes "s7_length.py/out", which does not exist, and the repo copy fails. Point it at the lesson's work folder (~/kb_data/data/l7/out), as the other scripts do.

Nothing else new is wrong.
