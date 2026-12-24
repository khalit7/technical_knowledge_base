# Lesson 1, Tensors: shape, dtype, device: plan (2026-12-24)

**Question:** what exactly is a tensor? **Slogan:** "Before the values, check shape, dtype, device."
**Before:** lesson 0 (the table of scores, softmax, the loss, one step; NumPy against PyTorch). **Next:** lesson 2, Combining tensors.
**Puzzle:** a short program needs five runs. Run 1: a dtype is refused. Run 2: a shape does not fit. Run 3 works (1.4498). Run 4 moves the table to the GPU: two devices. Run 5 moves the answers too and works. One line, `F.cross_entropy(scores, y)`, gives all three errors. World data: x, y and the whole-number table of `f08_not_implemented.py`.

| # | Core idea | Worked instance | Visual |
|---|---|---|---|
| 1 | The tensor: one type, one block | "which of the eight are 'e'?" as a list and as a tensor: 59 Python instructions against 4; for 512 characters 3,083 against 4 | list with addresses against one block |
| 2 | Shape | x (2, 4), scores (2, 4, 3); B, T, V; ndim, numel; scalar tensor, item | the 24 scores, two grids |
| 3 | Creating tensors | from data, zeros, full, arange, randn with a generator, zeros_like | none (table) |
| 4 | Dtype | 8 x 8 = 64 bytes, 24 x 4 = 96; promotion table; bool mask counts 5 'e'; what is refused | bytes per element to scale |
| 5 | Reshape and permute | grid (2, 3) both ways to (3, 2); then the reading order of window 0 (the last dimension runs fastest) | stepper; the row of 12 scores cut after 3 and after 4 |
| 6 | Device | copy to the GPU and back; `.to` gives the same tensor when nothing changes | stepper, CPU and GPU memory |
| 7 | Reduction and its dim | grid: 50 70 90, 60 150, 210; keepdim | two sums |
| - | Try it | two operations in a row on grid; every pair checked against PyTorch | widget |
| - | The three errors, read | message to number: which of shape, dtype, device; the reshape that removes the error and gives a wrong loss; 3 places instead of 4, where run 2 raises nothing | what cross_entropy reads |

**Traps to defuse:** the tensor still compares 143,064 numbers, only not in Python; "Long" is int64; `x.to("cuda")` does not move x; reshape and permute give the same shape and another order; dim is the one that disappears; an error that goes away is not a repair.
**Not here:** strides, storage, views (lesson 8); indexing, broadcasting, matmul (2); number formats (Math, Floating point and stable code); pinned memory (6, 11).
**Advanced:** promotion grid, exceptions of promotion, uint8 that wraps, ranges (units 45 to 55 of the page Tensors, the dispatcher and autograd), read again on 2.16.0.
**Terms, in order:** tensor, element, table, score, loss; block; shape, dimension, B, T, V, scalar tensor; seed, generator; dtype, int64, float32, promotion, mask; reshape, permute; device, GPU; reduction, keepdim.
