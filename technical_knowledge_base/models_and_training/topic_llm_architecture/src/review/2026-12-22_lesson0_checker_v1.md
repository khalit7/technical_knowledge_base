# Checker, lesson 0, text v1 (EXPLAIN BACK answers only)

**Verdict:** no statement is flatly wrong and nothing of substance was invented. The differences are omissions and a little compression.

## Section by section

**Opening.** Correct. Skipped: the model only multiplies and adds (so the puzzle of how text gets in), same parts as everyday models, the goals and six core ideas, the two Math prerequisites.

**1. Embedding.** Correct. Skipped: what a token is (short words whole, longer or rarer ones split), 4,096 tokens, the start token (ten tokens, eleven ids), "from this point on the model never sees text again", the toy's rows.

**2. Attention.** Correct, incomplete. Skipped: heads (eight side by side, 64 in all); hiding "threw" (first guess becomes "cat") and the conclusion that "threw" calls up the habit while "bone" speaks for this sentence; attention as the only place one token learns about another; why it reads only backwards. "So the model really uses it" matches the lesson's test.

**3. Feed-forward.** Correct and nearly complete. Skipped: each unit reads and writes all 512 numbers; the smoother cut (GELU); "attention gathers; the feed-forward layer reacts".

**4. Residual stream.** Correct, incomplete. Skipped: the second reason for adding (training's correction signals travel back along the sum); the toy's running sum, (1, 0) to (2.575, 0.18) to (3.773, 0.18); same block design with its own numbers in each copy; the parameter table.

**5. Output layer.** Correct. Skipped: larger models often learn a second table; the final normalisation; 45% and 39%; every guess is corrected in training; "choosing one is a separate step"; always taking the likeliest gives robin's continuation.

**6a. Lens and guess.** Correct. Skipped: the claim that the general habit shows before the word that fits; "bone" 241st, then 36th. Compressed: "second in 8" drops "behind ball".

**6b. Split.** Correct. Skipped: the gap is 0.14, the 45% against 39%; inside attention, last three blocks +6.22, first five −1.78. "Leaving a small gap" loses the number.

**6c. Trust.** Correct. Skipped: the guest does answer "Paris"; the plain lens's first guess there is a blank; the match is counted over ordinary stories; the fourth caution (robin is small, its plain view need not carry over).

**Summary and open.** Correct. Small overstatement: "each core idea with the toy's numbers" (the logit lens row has none). Skipped: the spelling consequence.

## Where the lesson is probably unclear

1. **Section 2, heads.** The explanation drops heads entirely. The lesson gives "eight times side by side", then "64 heads", with the eight layers only in a figure caption.
2. **Section 6b.** The result is retold without its number or the within-attention split. The main line gives +4.44 and −4.25, which leave 0.19, not the stated 0.14; the −0.05 is only in the closed aside. (This is from the lesson text, not the explanation.)
3. **Section 4, why add.** Only one of two reasons came back; the training one is a single compressed clause.
4. **Section 6, the claim.** The observations came back, but not the headline that habit appears before the sentence's word. It may be getting buried under the ranks and the 16-word test (a weaker signal).

Sections 1, 3 and 5 came back soundly; their omissions look like ordinary summarising.
