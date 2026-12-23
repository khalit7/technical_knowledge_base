# Expert check, lesson 7 final polish

Compared text_final.txt with text_v6.

## ERRORS (must fix before publishing)
None.

## Doubtful (optional)
- **S4, "Trained with YaRN at s = 4, wren has still seen only the angles of 256 places".** True for pairs 7 to 15. Pairs 0 to 6 ran less slowed (pair 6: 1.28 to 1.84 turns), but had already turned once, so only their combinations are new. For exactness: "the slow pairs' angles of 256 places".
- **S1, "But the last 8,192 places cost more ... in 11 of the 12 stretches".** Correct, but the contrast with the 7-of-12 band may need a second read.

## Checked and correct
- **S1:** 3.119 against 3.084 gives the +0.035, inside the 0.1 spread.
- **S3:** each pair's speed is divided by s^(2i/(d_h−2)) = 8^(i/15), with the base 10,000 × 8^(32/30) = 91,896.
- **S4 numbers:**
  - Untrained YaRN: 1.98/1.90 and 2.07/1.95 (2.066 against 1.949), and 2.13 far.
  - Main table: YaRN read at s = 4 is 1.78, 1.69, 3.01; read at s = 8 it is 1.80, 1.73, 1.77; the control is 1.82, 1.74, 1.83.
  - Aside: plain RoPE at 1.79, 1.72, 1.86; NTK-aware control 1.82; interpolation 3.42 and 1.94; the 256-token control 1.77 and 4.29.
  - The recap (2.13 against 3.30 and 3.75) is right.
  - "Best of all" holds: the seed ranges do not overlap (1.764 to 1.773 against at least 1.802).
  - The summary row's 1.77 is right.
- **Moved to the aside:** no qualifier the main line needs was lost; its "better than plain RoPE" also holds against the NTK control (1.82).
- **S5:** the per-seed copy-test gains are 0.511 to 0.555 and 0.184 to 0.255. The sparse scorer keeps the square at a much lower cost per score, which is right for DeepSeek-V3.2's lightning indexer.
- **S6:** RULER's threshold is Llama-2-7B's score at 4K. "Lost in the middle" is correctly framed as a failure inside the trained length.
- **S7:** the trust limits (one model, about 2,048 tokens, not 49,152) are right.
