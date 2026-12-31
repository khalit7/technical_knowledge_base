# Lesson 8, Virtual memory: pages and the TLB: plan

Question: how can two programs use the same address? Slogan: every address is looked up. Opens part 3.
Puzzle: one address holds 22 in the evaluator and 11 in the trainer; the same address read by an unrelated process ends it with "Segmentation fault". Solved in sections 3 and 5, and in the summary.

| # | Core idea | Worked instance | Evidence (lesson8/out) |
|---|---|---|---|
| 1 | Virtual address | 134 leads to byte 634 and to byte 34 | the world |
| 2 | Pages and frames | the list for 1e9 bytes: 8 GB per byte, 1,953,128 bytes per page | arithmetic |
| 3 | Page table | 134 = page 1, place 34; then a real address and its two frames | frames |
| 4 | Memory management unit | 4,096 and 100,000,000 reads: 38 lines of strace and 4 faults each | lookups |
| 5 | Permissions, segmentation fault | the promise (the second list); peek.py and read_only.c; error 4, 6, 7, 14 | peek, fault, read_only, segfault_log |
| 6 | A tree of tables | 30 entries instead of 100; 0x7ff22ffded20 cut in binary into 255, 456, 383, 478 | tables |
| 7 | The TLB | twelve reads, two places: 3 against 12; 16,384 x 1,024 floats; reach | walk, far, cpuid |
| 8 | Huge pages | the same walks; 100 bytes in 210 MB; madvise | walk, far, sparse, numpy_asks, torch_asks |
| 9 | The map | five lines of /proc/self/maps; 621 and 234 MB after import torch | maps, torch_maps |

Not here: page faults, mmap, copy-on-write (lesson 9), running out (10), allocators (11), caches (Hardware course). Hands on: why do the tables not grow when memory is only asked for?
The world's TLB trace uses pages 1 to 3; the lesson uses the trainer's pages 0 to 2, with the same counts.
