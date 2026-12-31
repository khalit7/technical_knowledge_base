# Lesson 9, Page faults, mmap and copy-on-write: plan

Question: when does memory really get used? Slogan: promise now, pay on first touch.
Puzzle: 10 GB asked for in a container of 2.1 GB, no error, no memory used. Solved in sections 1 and 2; the second half (workers that only read grow) in sections 6 and 7.

| # | Core idea | Worked instance | Evidence (lesson9/out) |
|---|---|---|---|
| 1 | Demand paging | 100 bytes more for the trainer: notes change, table does not | ten_gb, promise_too_much |
| 2 | Page fault | address 320, page 3, frame 2, byte 220, in six steps | first_touch, read_zeros, times |
| 3 | Minor, major | import torch: 680 major faults, then 0; read-ahead and fault-around by name | torch_faults (guest) |
| 4 | mmap | row 5,000 is in page 1,250 | one_row, one_row_calls, all_rows |
| 5 | Shared, private | 22 / 22 and 11 / 11 | shared, modes |
| 6 | Copy-on-write | four writes, four faults, two copies | the world, fork_copy |
| 7 | Reference counts | a million floats, 1,000,000 names | counter, read_a_list, walk_small, workers_*, tensor_data, pickled |
| 8 | Map or read | 200 MB of weights; 1,000 random rows | load_*, rows (guest), cut |

Not here: running out (10), allocators (11), the page cache as a whole (15), when writes reach the disk (16), pinned memory (CUDA course).
