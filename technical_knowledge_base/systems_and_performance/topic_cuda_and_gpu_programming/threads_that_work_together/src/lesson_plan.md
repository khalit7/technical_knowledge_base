# Lesson plan: lesson 4, Threads that work together

Prerequisite: lesson 3 (warp, SM, `? :`, `fmaxf` are re-defined in a clause). Slogan: "Agree before you read." Next: lesson 5, Is the answer right?

**Puzzle.** `sum[0] += loss[i]` on 1,048,576 losses gives 25.25, 28.50, 19.25, ... where 2,883,582.25 is right. Explained in section 1, cured in 2, cured well in 6, answered in the summary.

| Section | One idea | Shown with |
|---|---|---|
| 1 | Race condition: += is read, add, write | four threads by hand (animation, 42 becomes 39); PyTorch's `count[text] += 1` |
| 2 | Atomic addition: right, but one queue | five right starts; 1, 2, 8 and a million places |
| 3 | Shared memory: each thread block has its own | two blocks, `s[5]` twice; what is left in it |
| 4 | Barrier: agree before you read | eight threads by hand (animation); 524,288 sums of two with and without |
| 5 | Halving: 256 numbers, 8 rounds | eight numbers (animation, 57); who must wait for whom; one thread alone is faster here |
| 6 | One atomic addition per thread block | the whole kernel, times (float32), += between blocks, PyTorch |
| Try it | The reader chooses the order | live box: four ways, all orders counted |
| 7 | A barrier that not everybody reaches | the rule; the hang and its cure; one picture (a warp arrives as a whole) that predicts three kernels (t % 2 == 0 hangs, t < 128 and t < 64 end); box: one correct line that turns a success into a hang |
| 8 | No order between thread blocks | 1,020 blocks end, 1,021 do not |

Boundary: a fast reduction, softmax and LayerNorm are lesson 12; last digits and the checking tools lesson 5; caches lessons 7 and 8.
