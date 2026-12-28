# Lesson plan: lesson 7, Reading memory (2026-12-27)

Question: why are the same numbers slower in another order? Slogan: "Neighbours read neighbours." World stage: one weight matrix, 16,384 rows x 16,000 columns, summed by columns and by rows.

Opening: two kernels, the same 262,144,000 weights, the same additions; one thread per column 662 µs, one thread per row 1,494. On the processor the row-wise loop is the fast one (96 against 405 ms): the habit from the processor points to the slow kernel.

| # | heading (core idea) | worked instance | rule | figure |
|---|---|---|---|---|
| 1 | Distance: how far away are the numbers? | 1,048,576,000 bytes / 1.70 TB per second = 617 µs: both sums have the same limit, one reaches it | registers, shared memory, L1, L2, device memory, the processor's memory | the way of a number with three doors |
| 2 | Pieces of 32 bytes | 8 numbers by hand; every 1st, 2nd, 4th, 8th, 16th number of a long array | bytes used / bytes read | stepper, one line of 32 numbers |
| 3 | Coalescing: a warp reads together | 32 neighbours = 4 pieces; one per row = 32 | pieces x 32 = the bill | live box |
| 4 | Neighbouring threads, neighbouring places | the puzzle: the same bytes, but 32 lines looked up per read; 4,096,000 look-ups per SM = 1,412 of 1,494 us | the cure: a thread block shares a row | stepper, two warps |
| - | Lesson 2's open question | thread blocks of 1 x 256, 32 x 8, 64 x 4, 256 x 1: 17.2 GB / 3.79 TB per second = 4,538 of 4,579 us | door 2 can be the narrow one | one piece, eight thread blocks |
| 5 | Layout: packed or in separate arrays | points x, y, z; all three used, only x used | a byte is wasted only if nobody uses it | memory strips |
| 6 | The L2 cache hides it | every 8th number, small and large | test with more bytes than the cache holds | chart |
| 7 | Far places | embedding rows by chance, rows of 1, 8, 256 numbers; stretched bias (stride 0) | wide rows make far places cheap | chart |
| 8 | Does .contiguous() copy? | the attention result of the GPT, counted with PyTorch's profiler | ask is_contiguous(), not the habit | none (table) |

Closed: how to count (ncu), PyTorch's own sums, "Check yourself" boxes, interview, puzzle.cu.
New C++: none beyond lessons 1 to 6 (matrix in one array, row * cols + col, is lesson 2's).
Advanced: other shapes of the matrix; ticks of a read at door 3, measured alone; how the L1 speed was measured; all numbers of the look-ups; then the old Reading tab (ids kept, corrected) and Memory instructions.
Not explained by a counter: why far places with whole pieces cost more than their bytes (likely: opening rows in the memory chips, hardware course), and the second cost of the rows (1,244 us with thread blocks of 128).
