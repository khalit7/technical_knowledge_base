# Lesson 12, The profiler: where does the time go?: plan (2026-12-24)

**Question:** a step is slow; which line is to blame, and did the repair help? **Slogan:** "Measure, change one thing, measure again."
**Before:** lesson 11, Running on a GPU (queue, waiting, `timing.py`). **Next:** lesson 13, Fitting in memory. Opens Part 3, Make it fast, and says what the part is for.
**Puzzle:** a step of the small GPT (width 512, batches of 64) takes 26 ms with four mistakes in it that we put there. The guess after lesson 11 is `.item()`; it is the loader, and `.item()` alone saves nothing.

| # | Core idea | Worked instance | Visual |
|---|---|---|---|
| 1 | Parts first | five clock readings, 15.93 of 25.51 ms in the loader | bars with their spread |
| 2 | The profiler and its schedule | wait 5, warm up 2, record 3 | ten steps in three colours |
| 3 | Self time and total time | one row of the table, taken apart | one bar and what is inside it; the backward label over the second thread |
| 4 | GPU-bound and Python-bound | a recorded step before and after the repairs | the whole trace, then two lanes: before, the gap after .item(), after |
| 5 | One repair at a time | five trials, three kept, two put back | stepper, before and after |
| 6 | The wait moves | 4 ms at .item(), then .cpu(), then .to(device) | Python's lane, three versions |
| 7 | When to stop | what the card does in the last version | bars |

**Traps to defuse:** the most famous repair is not the largest; a repair inside the spread is not a repair; two repairs may help only together; the line that waits longest is not the line that costs; total times of nested calls must not be added.
**Not here:** why one kernel is slow (Nsight, CUDA course); MFU (Performance math); workers (lesson 6); memory (13), mixed precision (14), attention kernels (15), compile (16).
