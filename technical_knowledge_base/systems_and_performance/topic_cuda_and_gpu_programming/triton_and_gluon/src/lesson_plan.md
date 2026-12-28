# Lesson plan: lesson 18, Triton: think in tiles

Prerequisite: lessons 0 to 13 (tensor cores are defined in two sentences where they are needed; lessons 14 to 17 are not required). Opens part 4, "With less C++, and inside PyTorch". Slogan: "You write the tile; it writes the threads." Next: lesson 19, what the compiler chooses.

**Puzzle.** Lesson 12's softmax in Python, with no thread, warp, barrier or shared memory in it: right at once. Who wrote the rest (section 6)? And why is the obvious version 1.4 times as slow as lesson 12's, and level after one change (section 4)?

**Changed from the course plan.** "About as fast" holds only with a tile of several rows: one row for each program needs 2,097,152 thread blocks, and starting them takes longer than moving the bytes. That is now the second half of the puzzle, because it shows what is left to you: the tile. "What it cannot do" is worded as "what it does worse", each point with its measurement.

| Section | One idea | Shown with |
|---|---|---|
| 1 | What is gone from the kernel | lesson 1's square in both languages |
| 2 | A program has a tile, not a number | ten numbers, tiles of 4, program 1 in six steps |
| 3 | The mask switches places off | program 2; the wrong kernel writes past the end |
| 4 | A largest and a sum over a tile; the tile decides the thread blocks | lesson 13's row by hand; line by line against lesson 12; 1 to 64 rows |
| 5 | tl.dot uses tensor cores; float32 is cut to TF32 | one result by hand; the wide layer; 0.7 times 0.7 |
| 6 | Threads, shuffles, barriers, shared memory in the output | four kernels counted |
| 7 | What stays worse | unequal loops, tiles that do not fit, first launch |
| 8 | What stands beside it | dated table: torch.compile, Helion, Triton, Gluon, CUDA C++ |
| Try it | Rows for each program: start against bytes | live box against measured times |

Boundary: which tile a search finds and what torch.compile writes is lesson 19; training with an own kernel is lesson 20; the compiler's passes, layouts, Gluon, FlashAttention in Triton and the autotuner stay in Advanced.

Changed after review round 1: section 1 is "Program and tile", section 2 is "Triton: what is gone from the kernel" (a newcomer needs the two words before the first code).
