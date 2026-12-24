# Lesson 3, Autograd: slopes for free: plan (2026-12-24)

**Question:** where does .grad come from? **Slogan:** "backward adds; you clear."
**Before:** lesson 2 (look up rows, broadcast, pick, matmul, the batch loss without a loop: 1.3002). **Next:** lesson 4, nn.Module.
**Puzzle** (world, `f02_slopes_add_up.py`): lesson 0's training script twice, the second time without `table.grad = None`. After 300 steps 2.1250 against 4.1377, worse than knowing nothing (3.7612); at steps 2 and 10 the broken one was ahead. No error.

| # | Core idea | Worked instance | Visual |
|---|---|---|---|
| 1 | The slope: move one number and look | 'h' after 'e' up by 0.001: loss 1.300236 to 1.300486, 0.25; by hand (4 x 0.0006 - 0.0004) / 8 | the loss over that one score, with its slope |
| 2 | requires_grad and backward | all nine slopes; 142 operations forward, 295 back for 3,186,944 slopes | the scores and their slopes |
| 3 | The record | one place, 'e' then 'h': 1.7918, 6, 0.6, 0.5108; back -1.6667, -0.0667, -0.4; grad_fn; leaves by the mark set before `.log()` | stepper A |
| 4 | Accumulation | two rounds without clearing: the 's' score is pushed the wrong way (new +0.0445, stored -0.0180); two halves give the whole | stepper B; the two runs; the halves |
| 5 | The update under no_grad | the refused update; one step of the loop line by line; `optimizer.step()` and `zero_grad()` beside our lines (a None is skipped silently) | none (table) |
| 6 | Lost slopes | two layers and a detach: table None, second fine; accuracy as a loss | the cut way back |
| 7 | Gradient check | a softmax with a detach: the loss is right, the slopes are wrong; float64; gradcheck | the slope over the size of the move, float32 and float64 |
| 8 | Prediction without a record | 96,260 bytes per batch, 9,626,000 for 100, 0 with no_grad; what inference_mode refuses | none (table) |

**Traps to defuse:** backward does not change the table; None is not zero; the loss's own requires_grad does not show a cut; a mark set before an operation belongs to another tensor; the same loss does not mean right slopes; inference_mode's results are not for later training.
**Not here (lesson 10):** nodes and their order, saved tensors in detail, version counters, hooks, retain_graph, create_graph, custom Function. **Lesson 4:** many learned tensors, parameters. **Lesson 5:** zero_grad, accumulation in a real loop. **Lesson 11:** any time.
**Advanced:** moves to both sides, slopes in the middle, backward from several numbers, None or zeros, switching the record on and off, frozen tensors.
**Terms, in order:** slope, loss, score, update, step, step size (again); gradient; requires_grad, backward, .grad; record, grad_fn, chain rule, leaf; accumulation; no_grad, in-place; detach, argmax; gradient check, gradcheck; inference_mode.
