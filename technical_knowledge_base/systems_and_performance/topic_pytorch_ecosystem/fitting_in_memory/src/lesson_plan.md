# Lesson 13, Fitting in memory: plan (2026-12-24)

**Question:** what fills the card during a training step, and when? **Slogan:** "Keep less, or compute it again."
**Before:** lesson 12, Making training fast (for the reading order); needs lessons 10 and 11. **Next:** lesson 14, Mixed precision.
**Puzzle:** the small GPT has 12.7 MB, one step needs 109.2; twice the batch needs 145.6, not 218.
**One model:** the small GPT; 8 windows in sections 1 to 4, 64 in 5 to 7. MB is decimal; MiB only in PyTorch's messages and its viewer.

| # | Core idea | Worked instance | Visual |
|---|---|---|---|
| 1 | What a step keeps | nn.Linear(256, 1024): 1.05, 1.05, 2.11, 0.52 MB; a block 16 units = 8.4 MB; 73.0 against 73.1 measured | bars to size |
| 2 | The peak | a step part by part; the mountain of 75.7 MB, then the place to work, 33.6, on top | stepper over the real record of 609 events |
| 3 | What grows | batch, places, blocks, width doubled one at a time | columns, 1 to 64 windows |
| 4 | The memory snapshot | our step in memory_viz, read part by part; who made one stripe | the real screenshot |
| 5 | Checkpointing | four blocks by hand: 268.4 to 79.7 MB; measured 363.6 to 174.5 | stepper; two real curves |
| 6 | Accumulation | 2, 4, 6, 12 in two pieces; 1 to 16 pieces measured | two real curves |
| 7 | Which way first | three answers; checkpointing against pieces on four models; the first step is lighter than the later ones | tables only |

**Traps to defuse:** the peak is not a law (one window: late in backward; a wide model: in the update); 33.6 kept and 33.6 workspace are equal by chance; a checkpoint is not lesson 5's file; pieces without the division; a limit just above the peak is not enough; step 1 passes and step 2 fails; the last block needs no checkpoint.
**Not here:** bytes for each number type and LLM sums (Precision and memory); how the caching allocator works (Memory allocators); saved-tensor hooks (lesson 10); 16-bit (lesson 14); several cards (lesson 19).
