# Lesson 7: A small GPT, and proof that it is right (closes Part 1)
Question: how do you know your model is correct? Slogan: "Same weights, same input, same numbers."

**Opening.** Versions A and B of the small GPT, trained on the book in the same way. Validation 1.8765 and 0.0470; B, the better one by its loss, writes rubbish. One argument apart (`is_causal=True`).

**Spine**: four proofs, and for each one a mistake that it finds and that the ones before it let through, every cell of the table from a run (`lesson7/measure.py proofs`).

| Section | Idea | Worked on | Mistake shown |
|---|---|---|---|
| 1 The plan | (B, T) to (B, T, C) to (B, T, V) | 8 windows of 64, 43 characters | |
| 2 The block | norm, attention, add; norm, feed-forward, add | LayerNorm of 2, 4, 9 | |
| 3 Attention in code | q, k, v; view, transpose, one call, join | 2 windows of 10 places (all sizes differ); 3 places of 4 numbers | the split without the transpose |
| 4 The whole model | first loss near ln 43 | 3.8014 | PyTorch's default starts: 176.2552 |
| 5 Proof 1 | shapes, count, no slope missing | 3,186,944 by hand | layers in a list, the tie left out, places not added |
| 6 Proof 2 | no peeking | change one character | the mask left out (B, the puzzle) |
| 7 Proof 3 | one batch by heart | 3.8014 to 0.0033 | softmax twice: floor 2.80, stuck near 3.55 |
| 8 Proof 4 | same weights in GPT-2 of transformers | 7.7e-07 and 2.2e-15 | heads cut wrongly (C): passes 1 to 3; lower loss after 600 steps, higher at 3,000 |
| 9 Train and write | the sampling loop | "Alice " and 200 characters | |

Then: the table of proofs, summary, recap of Part 1, a combined problem (closed), interview.
Advanced: the by-hand attention stands in section 3 as an aside (lesson 4's promise: the mask as a Buffer). A1 all proofs in one file; A2 finding the place where two models part; A3 the start of the numbers; A4 the reference more closely; A5 places without an answer (-100, lesson 2's promise); A6 where the loss of A, B and C sits.
