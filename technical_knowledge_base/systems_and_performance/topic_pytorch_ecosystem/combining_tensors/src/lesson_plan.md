# Lesson 2, Combining tensors: indexing, broadcasting, matmul: plan (2026-12-24)

**Question:** how do you compute without a loop? **Slogan:** "It stretched, and it did not tell you."
**Before:** lesson 1 (shape, dtype, device; reshape, squeeze, unsqueeze; reduction with keepdim; masks). **Next:** lesson 3, Autograd.
**Puzzle:** eight guesses, all right, and a loss of 10.5 instead of 0 (the world's `failures/f01`). Guest story: a model that guesses how many letters a word has. Solved in section 3, caught by hand in the table of defences, asked again in the summary.

| # | Core idea | Worked instance | Visual |
|---|---|---|---|
| 1 | Element by element | lesson 0's step: 1.7918 - 4 x 0.25 = 0.7918, then all nine | three (3, 3) grids |
| 2 | Broadcasting | grid (2, 3) with (3,), with (2, 1), with (2,): refused | stepper, 6 steps |
| 3 | The unwanted stretch | (8,) against (8, 1): 64 numbers, 8 right, 672 / 64 = 10.5; dividing rows without keepdim | stepper, 4 steps; rows with their sums |
| 4 | Indexing | grid: one element, a row, a column, a slice, a mask; ndim | five small grids |
| 5 | Look-up with row numbers | table[x]: one number, one window, (2, 4) into (2, 4, 3) | table and scores in three colours |
| 6 | Picking one number per place | pairs of indices, then gather; 3/8, 1/10, 3/5, ... | p with the picked cells |
| 7 | Matmul | (2, 3) with (3, 4) by hand; (8, 64, 256) with (256, 43) | stepper, 5 steps |
| - | The whole loss without a loop | 1.3002, eight losses; 218,700 Python instructions against 34 | one place followed through every line |
| - | Try it | two shapes, a + b, 256 pairs checked against PyTorch | widget |

**Einsum** did not earn a place among the core ideas: the Math lesson Matrices teaches it. Here it is a closed aside in section 7 with the same three products.
**Traps to defuse:** equal numbers of elements do not make equal shapes; the stretch does not ask; a shape check does not catch rows divided by the wrong sums; `flat[:, answers]` is not one number per row; `*` is not `@`; `@` does not promote dtypes as `+` does.
**Sizes that meet by chance:** V is 4 in the hand matmul only, and the text says so; B = 8 of the batch and the 8 places of the hand example never share a section.
**Not here:** shared memory and copies (lesson 8, one sentence in section 4), matmul as geometry and einsum in depth (Math, Matrices), attention (lesson 7), backward (3), nn.Linear (4).
**Advanced:** expand and its bytes (units 31, 237, 238 of the page Tensors, the dispatcher and autograd), in-place and broadcasting, all shapes that matmul takes, several index tensors at once.
**Terms, in order:** table, score, loss; element by element; slope, step size; broadcasting, stretch; assert; keepdim; index, slice, mask; window, place; B, T, V; softmax, probability; gather; matmul, layer, C; einsum.
