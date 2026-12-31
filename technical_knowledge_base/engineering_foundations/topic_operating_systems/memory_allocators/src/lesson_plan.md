# Lesson 11, Memory allocators: plan

Question: you freed it, why did the process not shrink? Slogan: freed is not the same as given back.
Puzzle: nine of ten small records freed, 223 to 221 MB; one block of 200 MB freed, 421 to 221. First half solved in section 3, second in section 4.

| # | Core idea | Worked instance | Evidence (lesson11/out) |
|---|---|---|---|
| 1 | The allocator | 10,000 records two ways: 77 or 78 calls against 10,001 | two_ways_* |
| 2 | Free list | 28 units, six steps; 112 bytes | the world, reuse |
| 3 | Fragmentation | 12 free, 7 wanted; 1.26 pages a survivor | holes, keep |
| 4 | Size classes, threshold | 1,000,000 bytes three times: 246, 242, 0 faults | again_* |
| 5 | Python's pools and arenas | 100 of a million names keep 81 MB | names, arenas |
| 6 | One heap per thread | eight jobs: 223 against 37 MB | threads, threads_one |
| 7 | Other allocators | the records and the threads again | other_* |
| 8 | Allocated and reserved | 6, 6, 6, then 9 MiB | PyTorch's source, sim/cache_ref.py; no run |
| 9 | Leak, cache or holes | three programs, three questions | service_*, who_grew |

Then the recap of part 3 and one skippable problem (part3).
Not here: what runs out and who is killed (10), why threads may not change a list together (12), fitting a model into the card (PyTorch course), the card itself (CUDA course).
