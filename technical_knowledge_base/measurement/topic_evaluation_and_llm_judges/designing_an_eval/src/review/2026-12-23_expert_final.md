# Expert final check: designing_an_eval (text_final)

`mk_numbers.py --check`: 270 numbers, 0 problems. I ran only my own scripts: no generators and no git.

## Errors
None.

## Verified
- **Verdict scale:** all 21 gap labels in the table, the opening and sections 1 and 7 match their intervals.
- **Corrected intervals, recomputed from gate.json** (z 2.394):
  - Judge DPO − SFT: −0.15 ± 2.394 × 0.0716 = −32.1 to +2.1. "Established at 95%; not after correcting" is worded consistently in the table, section 1 and section 7.
  - Word rule: 0.4637 − 2.394 × 0.0222 gives a lower end of 41.1. The label is right; the number itself is not printed.
  - Judge GRPO − DPO: −0.32 + 2.394 × 0.0618 gives an upper end of −17.2. Right.
  - The +45.6 cell names lesson 12's paired +46.4 (42.0 to 50.7, CPU).
- **Design A and card 3 agree.** Card 3 covers a candidate against the serving model. Design A gates the win rate (tie as half, flip as tie, as lesson 6 counts its 10 flips) against 0.5 minus a margin. It notes that Rogan-Gladen corrects rates, not win rates.
- **Memory:** lesson 4 gives 3.8 (−2.0 to 9.5) and "could detect only about 8"; 9.5 is below 11.0. "At most about" means the upper 95% bound. Fine.
- **Lists:**
  - Card 2's day-one steps are a list, and section 4 points to them.
  - The 500-item line, 2.80 × s_d / √500: 2.6, 5.1 and 6.8. The unpaired s is √(2 × 0.818 × 0.182) = 0.546.
- **Definitions:**
  - Lesson 9: 62 of 80 on the diagonal; J = 21/28 + 49/52 − 1 = 0.692.
  - Pooled +15 = 0.1507 and no-brake +21.9 = 0.2186 (gate.json).
  - 7.5% (lesson 12); 63.7% against 63.9% (lesson 9).
  - Both −15s named; s_d defined at first use; RAGAS glossed.
  - 0.800 is also lesson 2's CPU figure.
  - Design C grades wren's first word against the label (lesson 11).
- **Moved paragraph:** "One comparison is only between two" is word for word as in v6, now inside section 1's closed aside.

## Doubtful (minor)
- Lesson 1's +13.9 is labelled "at 95%" although it would survive correction. This is defensible: the scale defines correction over the gate's three tests only.
- I did not re-run recompute.py (223/0 in round 3); the atlas is unchanged.
