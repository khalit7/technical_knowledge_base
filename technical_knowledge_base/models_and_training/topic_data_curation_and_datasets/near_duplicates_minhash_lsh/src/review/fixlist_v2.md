# Lesson 6, fix list 2 (reports: coldread_v2.md, expert_v2.md; read both first)
Scores: all 4 to 5 except "Stage 6, run once" at 3. Expert: no errors, 3 wording points. This is the last full round if the next newcomer read has every section at 4 or 5.

## 1. Independence, then the bug: final order (main line, no new asides needed)
Section 4, where the S-curve formula first appears, one sentence: the formula assumes the 112 min-hashes are independent draws: each agrees with probability s, on its own.
Section 3: replace "(section 5's bug shows why)" with "(the bug in 'Stage 6, run once' shows why)" and say plainly what the cut is for in one clause (it scrambles the order of the values, so each function ranks the shingles differently). Before the code: one clause why a line mod a large prime counts as a random hash here (it spreads values evenly and different A, B give nearly independent orders: check this wording against a source or say "in practice").
Stage 6 bug paragraph, in this order, each one sentence, verified by you on the saved code or a reconstruction:
 (a) What the first code did: multipliers below 2^31 and no 32-bit cut.
 (b) Why order is kept: A·x + B grows with x and stays under about 4P, so mod P subtracts P at most three times and reorders the values little ("reorders it little", the expert's wording).
 (c) So the 112 functions mostly pick the same shingle as their minimum: the draws are no longer independent, and the S-curve no longer holds.
 (d) The effect: pairs with true Jaccard about 0.34 became candidates and were removed; 2,184 removed against 971.
 (e) Why the 32-bit cut repairs it: keeping only the last 32 bits of a number that spans about 2^63 throws away the part that keeps the order (973 removed with the cut alone).
 (f) How it was found, only if sourced; otherwise drop.
The closed aside keeps the code and the reconstruction's averages; it must not hold any step of (a) to (e). If the aside's code overflows uint64, say so in it in one clause or fix the code to match the text.

## 2. Section 4's numbers
Say which number is the threshold: the design aims at about 0.75 in the sense that a pair at 0.75 becomes a candidate with probability 0.77 and the curve rises fastest just below it. Then one clause: (1/b)^(1/r) is the usual quick estimate (it is where s^r = 1/b, one matching band expected), 0.719; exact steepest 0.708, half at 0.685. Caption: "Dashed: the usual estimate (1/b)^(1/r), 0.719".

## 3. Smaller
- Verdict paragraph: state FineWeb's argument in one clause before extending it; "both seeds of each recipe sit on their own side" -> "each seed of one recipe is better than each seed of the other"; "C4 +0.007" -> "28 x 4 against FineWeb's 14 x 8: C4 bits per byte 0.007 higher, 0.5 spreads".
- Section 6: one clause on where the shingles for the check come from (recomputed from the text of the candidate pages).
- Section 7: answer "why remove and then repeat" in the main line (removal keeps one copy; rehydration then repeats kept pages by how often they had been duplicated, up to 10 times, because ... per FineWeb2: check); "by it" fixed; "by quality" -> name lesson 7 as plain text or drop; "171B tokens of the removed pages, deduplicated on their own".
- Section 5: "removed or kept as one group" to match the figure.
- Aside: character shingles in one clause (NeMo Curator's 24 characters).

## After
Rebuild, all checks in ONE browser hold, main line at most 25 min (cut elsewhere if the bug paragraph grows), reports to src/review/ masked, Review round 2 in src/README.md. Report in under 250 words.
