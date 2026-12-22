# Expert review, lesson 0, round 4 (changes only)

Method: toy and spread recomputed in expert_l0/t7.py; robin and guest numbers against my own runs of rounds 2 and 3 (t4.py, t5.py, t6.py).

## Errors
None. Section 6 without the translator in its main line says nothing untrue.

## The proposed line: correct
"(1, 0) + (1.575, 0.18) + (1.198, 0), bone's row (2, 0), so 1×2 + 1.575×2 + 1.198×2 = 2 + 3.15 + 2.40 = 7.55, because a dot product with a sum is the sum of the dot products." The unrounded total is 7.546. If it is added, say that the second numbers drop out because bone's row has 0 there; otherwise a newcomer looks for the 0.18.

## Doubtful but defensible
- **Translator aside: "turns the stream there into the stream at the end ... then scored by the output layer as usual".** The fit's target is the stream after the last normalisation (lens.py: `y = norm(h[-1])`), and no normalisation follows. Section 6 defines the lens with the normalisation, so "as usual" suggests it is applied again. Safer: "into the final stream as it is after the last normalisation. The output table then scores it."
- **"A little over half of the change comes from the last normalisation".** 56% when the hidden total is put at the named spread; 66% when it is done the other way round. "More than half" is true in both orders.
- **"64 spare rows for tokens added later, such as chat markers".** Three rows are reserved for chat markers; the other 61 only round the table up to a multiple of 64 (world README). "Spare rows, three of them for chat markers added later" is exact.

## Checked and correct
- Toy gap: "bone" 2 + 3.15 + 2.40 = 7.55; "dog" 0 + 0.36 + 0 = 0.36; gap 2 + 2.79 + 2.40 = 7.19 (unrounded 7.186).
- Robin: -0.05 + 4.44 - 4.25 = 0.14; all six numbers of the three-row table; the aside's +6.22, 1.78, +8.45, -3.54, -3.01, -2.57, -1.62, -0.92 and 15 of 16.
- The spread is larger with "bone" hidden (4.73 against 3.66), and the rest of the change can only come through attention, since these layers read one token.
- Section 2: 0.45, 0.21, 0.65. The definition of stopping a look matches what was run (last token, one head, one word). "What a head writes comes from its own learned table, so it can push a word up or down" is right.
- "Of all 64 heads, its look at 'bone' helps 'bone' most": 0.213, the next lowest is 0.239 (block 7 head 3).
- The four 512 x 512 attention tables.
- Guest: 382nd with the plain lens, 38th with the translator; 36 - 21 = 15 points; 0.3% for the plain lens.
- Summary: the lens has "ball" first after block 4, "bone" only after block 8, so "several blocks earlier" holds.
