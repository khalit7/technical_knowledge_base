# Lesson 11, Running on a GPU: plan (2026-12-24)

**Question:** what follows from the card working beside Python? **Slogan:** "Python runs ahead; wait before you measure."
**Before:** lesson 10, Inside autograd. **Next:** lesson 12, The profiler. Closes Part 2 and holds its recap (lessons 8 to 11).
**Puzzle:** a matmul that takes 0.2 ms or 16.6 ms; out of memory with 450 MB reserved and unused.

| # | Core idea | Worked instance | Visual |
|---|---|---|---|
| 1 | The queue | three chained matmuls: 0.12 ms and then 47.5 | stepper, six steps |
| 2 | Waiting | nine lines behind a matmul; .item() in every step with and without other work (8.19, 14.10 ms) | two lanes, twice |
| 3 | Timing | five fresh programs; timing.py | three ways to read the clock |
| 4 | The late error | row 43 of 43: line 10 fails, line 14 is named | two lanes |
| 5 | Pinned memory and non_blocking | the loop with 154 MB and 20 ms of other work: 30.9, 25.7, 20.3; then small batches | two lanes, three times; the way of a batch |
| 6 | Allocated and reserved | 1,000 MB made, deleted, made again | stepper, five steps |
| 7 | Fragmentation | 90 tensors of 10 MB, every second one dropped | 45 blocks, twice |

**Traps to defuse:** printing the loss is not always costly; non_blocking alone is enough for 4 kB and not for 154 MB; pinning in the loop costs more than it saves; empty_cache does not cure fragmentation, and expandable_segments did not cure this case either; the line in the message may be innocent.
**Not here:** streams, events, kernels (CUDA course); how the caching allocator works (Memory allocators); the bus (Connecting GPUs in a node); needing less memory (lesson 13).
