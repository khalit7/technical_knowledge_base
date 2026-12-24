# Lesson 14, Mixed precision: plan (2026-12-24)

**Question:** which numbers of a training step may be 16-bit? **Slogan:** "Small numbers for speed, full ones for the sum."
**Before:** lesson 5 (the loop), lesson 11 (timing a card). **Next:** lesson 15, Fast attention, or 16, torch.compile.
**Puzzle:** a GPT 1,024 numbers wide, 300 steps, one word differs. `bfloat16` ends at 0.19, `float16` ends near 2.95, without an error. A real run, no numbers chosen to make it fail; the world's f10 (built to show it) is in a closed box.

| # | Core idea | Worked instance | Visual |
|---|---|---|---|
| 1 | What 16 bits can hold | 24 billionths, 1.0001, 70,000; size bits against digit bits | the 16 bits divided; the range on one scale; the numbers after 1 |
| 2 | Lost slopes | 0.0082 / 4,096 x 0.012; lost slopes along the run; the cure x 1,024; why the model forgets (sums that lose pieces); a step size at which nothing fails | one slope between 0 and 60; share lost over the run; the sum with and without its small pieces |
| 3 | Mixed precision | 1 + 0.003 in `bfloat16`; three runs of lesson 5's table; the wide GPT at three step sizes | the stuck score; the rounding back |
| 4 | autocast | one block, operation by operation; types before and after | stepper A: main road 32, side trips 16 |
| 5 | The scaler | the same slope x 65,536; the skipped step 1 | stepper B: the slope with and without a scaler |
| 6 | The gain | three widths, four settings | bars against float32 |
| 7 | Silent mistakes | whole model converted; clipping first; own squares; the loss in 16 bits; the test | table: what you see, where to look |

**Traps to defuse:** finer gaps are not a safer type; rounding a calculation and rounding a stored sum are different harms; autocast does not change the parameters; AdamW hides wrong clipping; a small model that trains well in `float16` proves nothing about a large one; a lost slope (0) does not make a model forget, a wrong slope (some pieces missing) does; "step" is a training round, "gap" the distance between two numbers; whether `float16` fails depends on the step size.
**Not here:** formats bit by bit (Quantization and precision; Math, Floating point), loss scaling as an idea and what large runs use (Precision and memory), the attention kernels (15), timing (11).
**Advanced:** powers of two and the slopes of a new small GPT, hardware without the type, the scaler's settings and messages, autocast's lists.
