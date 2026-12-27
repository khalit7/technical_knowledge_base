# Lesson 3: Warps: 32 threads, one instruction

- **Question**: why does an `if` cost time? **Slogan**: "Same instruction, or wait." Prerequisite: lesson 2 (index formulas). Reader: good Python and PyTorch, the C++ of lessons 0 to 2.
- **Puzzle**: one kernel, the same 67,108,864 numbers in two orders, the same 500 steps for every thread, all answers right: one order takes nearly twice as long. Answer (section 3): with the signs in turn every warp is mixed and goes through both arms.
- **Two sets of data, each named where it is used**: the puzzle's numbers (0.5 and −0.5) for everything measured in sections 1, 3, 4, 6, 7; the first eight numbers of lesson 2's list on paper in section 2; eight words of the course's text in section 5.

| section | one idea | worked with | visual | tempting wrong idea |
|---|---|---|---|---|
| 1 Warp | 32 neighbours share their instructions | thread 37: warp 1, lane 5 | 256 threads, choose one | the thread block works in step |
| 2 Divergence | an `if` is a jump in a list; a warp walks both arms | a list of 7 lines; then 8 lanes, arms of 4 and 7: 11 instructions, 41 of 88 places | two steppers with step lists | some threads do A while others do B |
| 3 The bill | per warp, not per thread; the rule from instructions to time | the puzzle; 1 to 128 alike in a row | live box against 54 measured settings | half the threads short, so half the time |
| 4 Predication | short arms: no jump, the warp walks both, a lane sits out one | the list with 5 lines; two lanes, two steps; arms of 1 to 32; three ReLU kernels, a copy | two lines, counted | without a jump the `if` is free |
| 5 Unequal loops | the longest lane decides | 8 words, 30 of 56 places; 1,000 and 10,000 steps | letters in lanes | |
| 6 Three cures | split, sort, choose; compare only what is written alike | one table, every loop with 16 steps before a jump back | bars, mixed and in order | calculate both, then choose |
| 7 Not true | "never use `if`"; a warp is no promise | `i < n` with 1,000 numbers | none (words suffice) | the title |

- **C++ new here**: `else`, `? :`. `ncu` is named with one clause (lessons 6 and 10 use it).
- **Left to others**: waiting for each other (4), the profiler (6, 10), size of a thread block (9), machine code (11), warp functions (12), the mask in attention (16).
