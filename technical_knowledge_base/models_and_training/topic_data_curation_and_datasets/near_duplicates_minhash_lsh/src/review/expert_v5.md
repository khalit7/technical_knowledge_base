# Lesson 6 expert review, round 5

**No errors.** Two wording points.

## Checked
- **Toy line:** 3x + 1 mod 11 gives 4, 7, 10, 13, then 4, 7, 10, 2. The minimum is 2, the first value after the drop. Correct.
- **Bug sentences, step 4 ("why about half"):** I simulated it (r6_half.py: the reconstruction's draw, 400 random pages each of 15, 300 and 1,000 shingles).
  - The share of functions whose minimum is the smallest x, by number of drops, is 1.00, 0.48, 0.31 and 0.23 for 0, 1, 2 and 3 drops. That is 1/(k+1).
  - The functions split into roughly quarters across 0 to 3 drops (21%, 29%, 22%, 28% at 300 shingles), because the largest A·x on a page is about (A/2^29)·P.
  - The mean is 0.49 to 0.51, against the formula's 52% and 51.5% measured.
  - The smallest x does compete on equal terms. Its value A·x_min and a stretch start's overshoot past P are both A times a gap between sorted uniform points, so they have the same distribution.
- **The rest of the bug section:** "2^63 + 2^31 (at most 3.92P)", "four rising stretches" and "two pages ... agree on about half of every band" are right.
- **Section 4's main line:** 0.75 and 77%, right.
- **Sparrow sentence:** every gap, spread and ratio matches my recount: +0.025, 0.0114, 2.2; +0.031, 0.0139, 2.2; +0.024, 0.0102, 2.3; −0.2, 0.5, 0.3; +0.1, 0.7, 0.1; −0.6, 0.6, 1.0; −3.1, 2.2, 1.4.
- **Section 7:** the weights match FineWeb2 section 4.5 word for word: 10 for the smallest removal rate, 1 above the global rate, simple interpolation between.
- **My round-4 points:** all three fixed.

## Wording
1. "Such lines ... behave like independent random hashes for this purpose" is now stated flatly. Restore "in practice": a line mod P is only pairwise independent, not min-wise. The code's wraps past 2^64 also make it not exactly the Carter and Wegman family.
2. "competes on equal terms" holds on average over pages, not on each page. The share varies widely per page (sd about 0.23; a10's 1,000-shingle page gave 0.37). Write "on average over pages".

## Skimmed the rest
Nothing new and wrong.
