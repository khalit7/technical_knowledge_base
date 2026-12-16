# Visual ideas, lesson 1 (The training step)

Built (Reading tab, one per core idea, all static or stepped, drawn from `out/trace.json` and `out/runs.json`):
| Section | Visual | Kind | Why this kind |
|---|---|---|---|
| 1 Next-token prediction | table of positions 70 to 81 of window 0: context, target | static table | the idea is a correspondence (position to label), no change over time |
| 2 Packing | 64 rows of the first batch with story starts, against one-story-per-row padding at the real length percentiles; causal vs document mask grids at the story boundary | static diagram, before/after | the waste and the boundary are spatial |
| 3 Cross-entropy | forward-pass shapes; top-5 probabilities at position 81, wren at birth vs robin-base | static, before/after | shapes and two distributions side by side |
| 4 Backpropagation | gradient norm by part and by block | bars | a breakdown |
| 5 Clipping | gradient norm over 1,000 steps with clipped steps and the threshold | line, log scale | where clipping acts in a run |
| 6 AdamW | one weight's gradient and Adam's average; its move in units of the learning rate | two lines | the point is move vs gradient size |
| 7 Warmup | loss with and without warmup (log steps), with the two floors; the two schedules | lines | the comparison is the lesson |
| 8 Accumulation | one pass of 64 vs four of 16, with memory, norms and the no-divide error | diagram | a flow with numbers |
| The whole step | the world's loop, highlighted line by line, 8 explained steps | stepper (autoplay once in view) | the order of operations is the point |
| Summary | the course pipeline with pretraining lit | world figure | where the lesson sits |

Not built, considered:
- A 3D loss surface for clipping or warmup: depth carries no real information here (5.85M dimensions); rejected.
- An animated packing conveyor: the static rows show the same thing faster.
- A live in-browser training step: wren is too large for the browser; the numbers are real ones from `trace_step.py` instead.
