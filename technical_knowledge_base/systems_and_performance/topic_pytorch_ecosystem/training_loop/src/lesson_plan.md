# Lesson 5, The training loop: plan (2026-12-24)

**Question:** what does each line do, and can you resume exactly? **Slogan:** "Save everything the next step reads."
**Before:** lesson 4 (a model as a class, `parameters()`, `eval()`, the state_dict). **Next:** lesson 6, Dataset and DataLoader.
**Puzzle** (world, `f04_resume.py`, here through a real file): stopped after 500 steps and resumed. First file (no optimiser state): equal at step 500, 2.3272 instead of 2.3283 at 501. Second file (no generator state): 2.3109 instead of 2.3098 at step 500.

| # | Core idea | Worked instance | Visual |
|---|---|---|---|
| 1 | The five lines, what each reads and changes | step 500 from the inside, the score of 'e' after 'h' | stepper A: five lines, four boxes |
| 2 | The optimiser and its memory | 0.9 x 0.000410 + 0.1 x 0.004615; 0.0028 against 0.03 | the moves of 2,665 scores, two histograms |
| 3 | The order | five orders, five series of batches; None or zeros | none (tables) |
| 4 | Printing the loss | bytes kept per step; 1,000 batches with one model | none (table) |
| 5 | Evaluation | `evaluate.py`; the small GPT on one page | two loss curves |
| 6 | Seeds | the same seed twice; 1 against 4 threads | two threads, one row, two orders |
| 7 | Saving and resuming | each piece left out; a crash while writing; a pickle that runs code | stepper B: stop, file, new program |
| 8 | The whole script | 46 lines; stop and resume against no stop | none (output) |

**Traps to defuse:** a right first loss proves nothing about the optimiser's state; a lower loss after a bad resume is luck; `zero_grad` in the wrong place is silent; a loss kept in a list keeps its record; one loss is one batch; the same seed is not yet the same bits.
**Not here:** what optimisers compute and schedules (ML fundamentals), clipping, warm-up and accumulation as ideas (The training step), speed (lesson 12), loading data (6), waiting for the GPU (11), checkpoints of split models (19).
**Advanced:** pieces and clipping, loading (order, step size, device), all generators, repeating on a GPU, messages of broken files.
