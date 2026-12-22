# Expert check of the final polish, lesson 0

Method: own CPU computation, expert_l0/t8.py.

## The new claim: "Head A lowers 'bone' through later layers; why, we did not find out."
It holds, for one look stopped as well as for the whole head silenced ("bone" over "ball", logits):

| | Attention total | Same, at the original spread | Feed-forward | Gap | "bone" |
|---|---|---|---|---|---|
| Unchanged | 4.44 | 4.44 | -4.25 | 0.14 | 0.45 |
| Head A's one look stopped | 5.35 | 5.57 | -4.39 | 0.91 | 0.65 |
| Head A silenced everywhere | 5.54 | 5.70 | -4.31 | 1.18 | 0.70 |

- Head A's own piece is +0.09, nearly all of it (+0.086) from "bone". So the lowering comes through later layers: the attention layers of blocks 6, 7 and 8 all push more for "bone" without the look, block 7 most (1.92 to 2.56 at the original spread).
- The changed spread is not the cause. At equal spread the rise is larger.
- The same holds for the 16 things: the attention total rises in all 16 when the look is stopped.
- It agrees with "we did not find out": the page says where the effect passes, not the mechanism. The caption's caveat on compensation still applies. The author's 5.54 is for the whole head; if a number is ever printed beside "one look", it must be 5.35.

Optional, closest to the test: "Stopping head A's look raises 'bone' through later layers; why, we did not find out."

## Other changed sentences
- "(average 0, spread 1)": true of the step itself, but robin then multiplies each number by a learned scale, the 512 numbers in the parameter table. Optional: "(average 0, spread 1, then a learned scale for each number)".
- Correct: the start token began every training story; the head's own table and the fourth; three spare rows for chat markers; length is no sign of certainty; the 16 things fixed before looking; the toy sum 2 + 3.15 + 2.40 = 7.55 and "only the first numbers count"; "more than half" (56% or 66%, by order); the translator's target after the last normalisation; attention averages over the token itself and earlier ones.

Clear to publish
