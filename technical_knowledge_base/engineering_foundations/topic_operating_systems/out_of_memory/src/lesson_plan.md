# Lesson 10, Out of memory: plan

Question: who used it all, and why was my job the one killed? Slogan: free memory is not what "free" says.
Puzzle: "Killed", 137, while the machine has 32 GB to spare. First half (which limit) solved in sections 1, 3 and 7, second half (why this process) in section 6.

| # | Core idea | Worked instance | Evidence (lesson10/out) |
|---|---|---|---|
| 1 | Free and available | 2,068 MB, a file read, a trainer of 1,200 MB | free_* (guest), job |
| 2 | RSS and PSS | three processes, twelve entries, five frames: 150, 200, 150 | who |
| 3 | Reclaim | the account of 524 MB in four parts; the ninth page: drop, write out, kill | the world, way |
| 4 | Swap, thrashing | five pages in four frames | no_swap, swap_* (guest) |
| 5 | Overcommit | 150 GB promised, 0.02 used | promises, strict, always |
| 6 | OOM killer | 500, 100 + 500, 360 on 1,000 MB | kill_0, kill_500, group_0, group_1 (guest), workers |
| 7 | Evidence | 0 0, 1 1, 0 1 | kills, kill_0 |
| 8 | Leak or growth | (16,000 - 257) / 4.2 = 3,750 steps | item, sum, buffer, own_pieces |

Not here: holes of the allocator (11), the page cache as a whole (15), memory.high, low, min and requests (18), memory of the graphics card (PyTorch course).
