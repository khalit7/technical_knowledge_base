# Lesson plan: lesson 17, A 4-bit matrix times one vector

Prerequisite: lesson 13 (joined kernels); the bill of lesson 6, warp sums of lesson 12. Beside the main path, may be skipped. Slogan: "Fewer bytes are the speed." Next: lesson 18.

**Puzzle.** Two kernels for the same y = W @ x. The one with 4-bit weights carries out more instructions and is over six times faster. Solved in section 6, answered again in the summary; its other half ("why does it hardly help with prompts or training?") in section 7.

| Section | One idea | Shown with |
|---|---|---|
| 1 | One vector: each weight is used once | lesson 8's 4 x 7 weights, 6 vectors against 1 |
| 2 | The limit is the bytes of the weights / speed of the memory | one weight, then 7 billion; a real model beside it |
| 3 | A code for each weight, a scale for each group | eight weights, 5 steps, the word 5a60f8c3 |
| 4 | Unpacking in a register | the same eight weights, 6 steps; the kernel; thread 5 of thread block 2 |
| 5 | Is the kernel right, and what do 4 bits cost: two references | output of the program |
| 6 | Time follows the bytes | 32, 16, 8, 4 bits; x read four at a time |
| 7 | More vectors: three times side by side; x binds at 3; the repair shares x between rows | prediction by hand, measured, a small case of two rows, the repair, measured against PyTorch in 16 bits, what binds at 16, 32 and 64 |
| 8 | Group size: bytes against misses | one large weight on paper; five sizes measured |
| Try it | Which limit binds | live box |

**Changed from the course plan.** Section 6 found that the simple kernel does not reach its limit, because of x and not of W; `float4` repairs it. Section 7 predicts that the simple kernel leaves the memory limit at 3 vectors, repairs it (x read once for 8 rows), and shows that 4 bits then win up to 16 vectors.

Boundary: how codes are chosen and what a model loses is the quantization page; serving many users is the inference course; tensor cores are lesson 15.
