# Lesson 18, DDP: one script, several processes: plan (2026-12-24)

**Question:** how do two copies stay equal? **Slogan:** "Same calls, same order, on every rank."
**Before:** lesson 11 (and with it 3 to 7). **Next:** lesson 19, FSDP2. Opens Part 4.
**Puzzle:** two processes, three steps; rank 1 skips one all_reduce with `continue`. First both print 31 (right: 10 and 41), no error; then rank 0 waits, 30 minutes by default. The error names the all_reduce; the line at fault is the `continue` on the other rank.

| # | Core idea | Worked instance | Visual |
|---|---|---|---|
| 1 | Several processes | hello.py: 100 and 101 | one file, two memories |
| 2 | All-reduce | 1, 2, 3 and 10, 20, 40 give 11, 22, 43 | stepper, 4 steps |
| 3 | The mean of the slopes | row 'e' of lesson 3: -0.2 and -0.175 give -0.1875 | bars: two ranks and their mean |
| 4 | Shares of the data | 7 items, 2 ranks; the same share twice trains nothing more | items dealt like cards |
| 5 | DDP | two weights through one step; the small GPT's two buckets | stepper, 6 steps |
| 6 | The changed script | lesson 5's loop, one process beside two; no_sync 8 against 2 calls | marked lines, side by side |
| 7 | Hangs | the puzzle call by call; the first row that differs; a layer without a slope | stepper, 4 steps |
| 8 | Speed on two cards | small and wider GPT (OPEN: speed.sh); 0.52 and 1.06 times from the hardware course | bars to scale |

The brief's idea 3 (mean, and each rank its own part of the data) is split into 3 and 4: two new ideas.
**Traps to defuse:** the line that stands still is not the line at fault; a wrong sum gives no error; two ranks reading the same data give no error; `model(x)` instead of `ddp(x)` gives no error; a rank's loss is its own; overlap of computing and sending is not promised.
**Not here:** torchrun's rendezvous and restarts (Launching distributed training), ZeRO (Data parallelism and sharding), bandwidth (Connecting GPUs in a node).
**Advanced:** the first version of this page, whole (A0 to A12): A4 and A9 are material for lesson 19, A5 to A8, A10 and the mesh tab for lesson 20. The root's Distributed lab stands here too, ids kept.
**Terms, in order:** slope, update, process, rank, world size, gloo, all-reduce, shared call, broadcast, window, share, DistributedSampler, epoch, DDP, bucket, buffer, no_sync, hang, flight recorder, token.
