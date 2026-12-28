# Lesson 21, Streams and copies

Part 5 "Around the kernel" (21 streams and copies, 22 CUDA graphs, 23 two cards, 24 the map). Question: how do a copy and a kernel run at the same time? Slogan: "Two queues, one agreed point."

**Puzzle.** `two_queues.cu` without its two `cudaStreamWaitEvent` lines: batches of ones, twos, threes ..., a kernel that returns its input. No error, most batches right, batch 1 with zeros in it, another count in each of ten starts. Cause: between two streams nothing is promised.

| Section | Core idea | Calculation | Visual | Run |
|---|---|---|---|---|
| Start | the puzzle | none | ten starts, eight batches | `puzzle` |
| 1 | stream | 5 + 8, three times, 39 µs | two timelines on paper | on paper; `more` for the default stream |
| 2 | what waits | none | table: documentation beside measurement | `waits` |
| 3 | pinned memory | GB per second against the 31.5 of PCIe 5.0 x8 | stepper, two ways | `waits` |
| 4 | overlap | shorter once + batches × longer | live box, real timeline | `timeline` |
| 5 | event between two streams | copy 3 starts at 4,672, kernel 1 ends at 4,857 | the race that happened (kernel 1 against copy 1); two queues, one wait; the second race (short and long kernel); stepper, two queues and two places | `puzzle`, `race` |
| 6 | the source must not change | none | who touches the last number when | `source` |
| 7 | PyTorch's pool and two streams | 7 places more | stepper | `pool` |
| 8 | how many streams | 3 × one small kernel | nine streams, eight queues | `more` |

Where the plan's questions are answered: `non_blocking=True` in 2 and 6, pinned memory in 3, event or synchronize in 5, two streams that write one tensor in 1; all four again in the interview blocks.

Assumed from earlier lessons and defined again in a clause: kernel, thread, thread block, launch, SM, event (lesson 6), CHECK (lesson 1). Left to others: CUDA graphs (22), several cards (23), PCIe itself (hardware pages), the pool's inside (Memory allocators).
