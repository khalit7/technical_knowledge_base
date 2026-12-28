# Lesson plan: lesson 15, Tensor cores

Prerequisite: lesson 14 (distance to cuBLAS, rounds, number types); tiles of lesson 8, registers of lesson 9, machine code of lesson 11. Slogan: "Small matrices in, not single numbers." Next: lesson 16, FlashAttention.

**Puzzle.** One line of machine code does 2,048 multiplications, the ordinary one 32. Which line of C++ makes it (none), and why is it only twice as fast? Both solved in sections 1 and 3, answered again in the summary.

| Section | One idea | Shown with |
|---|---|---|
| 1 | Small matrices in, a small matrix out; 32 ticks for one instruction | a team of 4 threads by hand, thread 3; a table of 32 ticks |
| 2 | The share of a lane | lane 5, its registers; one result and the eight lanes that hold what it needs; lane picker |
| 3 | Inline PTX | every part of the line; one product, then the tempting wrong places, different numbers |
| 4 | ldmatrix deals out | animation, 4 steps; the rule for rows and, with trans, for columns; a table for B |
| 5 | Patches, tiles, turns | one result (C row 1, column 2) through one turn, animation, the names, the loop in five steps, the loads counted |
| 6 | The distance | ladder, waits, ticks with work, one thread block more than three rounds, other sizes, smaller blocks |
| 7 | Number types | four instructions, TF32 cut, a sum that stops, 32-bit sums cut too; other cards in one paragraph |

**Changed from the course plan.** The answer to "what is missing" is mostly a nearly empty last round, shown by the ticks an SM had work and by other sizes; fetching early removes the waits but only saves time where the rounds are full.

Boundary: the generations drawn to scale, the layout lab and the instruction atlas are lesson 14's other tabs; the hardware is on Inside a GPU; mixed precision in training is the PyTorch course.
