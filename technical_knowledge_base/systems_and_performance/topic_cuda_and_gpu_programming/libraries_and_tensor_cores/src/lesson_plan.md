# Lesson plan: lesson 14, Matmul: yours against the library

Prerequisites: lessons 8 (tiles) and 11 (machine code); read: 0 to 13. Slogan: "Measure the distance, then call the library." Next: lesson 15, the tensor cores.

**Puzzle.** Lesson 9's best kernel needs 1.9 times the library's time on the large matmul (4,096 cubed), with the same answers. The counter says that it is not the memory. Answered in sections 2 to 4 (craft: 1.4 times is left) and section 3 (16 bits: other units), again in the summary.

**Changed from the course plan.** On the GPT's wide layer the wider loads close the distance completely, so the lesson has two answers, by size. Rounds of thread blocks (waves) came into section 4, because they are visible in our own kernel and explain one thing that the library does better. Joined steps: free in our kernel, yet our joined kernel stays slower than PyTorch's three. That is the honest answer to lesson 13's open question.

| Section | One idea | Shown with |
|---|---|---|
| 1 | cuBLAS is called by one function, and reads column by column | 2 x 3 times 3 x 4: the guess gives wrong numbers; 5 steps; the leading dimension in a table 5 wide |
| 2 | One change per rung: plain, tiles, 4 x 4, 8 x 8, four numbers per read | time, share, bytes, instructions; both matmuls |
| 3 | A limit belongs to a kind of unit | two divisions: 1,136 and 535 us |
| 4 | The library chooses among thousands of kernels | names by size; rounds of 340; first call; workspace with a bias |
| 5 | (2, 4, 5) @ (5, 3) is (8, 5) @ (5, 3) | 5 steps; a batch with own weights; how one matmul is split over the units (handed over by the PyTorch course) |
| 6 | Fewer bits: more speed, fewer digits | one product by hand in three types; five types on the large matmul; 4,095 columns |
| 7 | An own kernel when there is no call, and a compiled line is slow too | joined bias and GELU; 4 million products of 4 x 4; packed numbers |
| Try it | The divisions for any size | live box |

Boundary: the tensor-core instruction is lesson 15, attention 16, 4 bits 17, Triton's matmul 18. Formats belong to the Quantization page, waves as hardware to the hardware course.
