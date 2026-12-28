# The running world of the CUDA course

Every lesson author reads this first, after [../course.md](../course.md). This folder holds the story, the numbers small enough for paper, the real sizes, a tested program for every lesson, the failures with their real output, and the shared drawings. **Quote numbers from `numbers.json` or `runs/`, never from memory or from an old page.**

## The story
**The small GPT of the PyTorch course (3,186,944 numbers) runs on operations that somebody else wrote. You replace them with kernels of your own, one after the other.** Each kernel first gives PyTorch's answer, then it is made fast, and "fast" always has a number: the least time that the card could need. In lesson 20 your softmax and its slope train the model, and your attention runs inside it.

Why the reader cares: when a model is slow, or its answers change from run to run, the cause is in a kernel. Who has written ten of them can name the cause, and knows when the library is already as good as it gets.

The GPT: `../../../topic_pytorch_ecosystem/src/model/model.py`, never changed. A batch is 8 windows of 64 characters; width 256; 4 heads of 64; 4 layers; 43 different characters.

## What is ready
| Part | State |
|---|---|
| `kit.h`, `kit.py`, `stages/run.sh` | ready |
| by-hand facts (`by_hand.py`) | ready, worked out a second way by `check_world.py` |
| stages 0 to 23 | all run; every answer agrees with its reference; which ones stay slow: "How far from the limit" below |
| failures 1 to 10 | all run, real output in `runs/f*.txt` |
| drawings (`world_draw.js`, `demo.html`) | ready, checked at 390 to 1400 px, light and dark |
| lesson 24 | no program of its own: its table is the one below |

## How to run something
```
export CARD_NAME=cu-<your name>
bash stages/run.sh s08_matmul          # builds, runs on card 0, keeps the text in runs/s08_matmul.txt
bash stages/run.sh again s08_matmul    # two more program starts, only the times: runs/s08_matmul.again.txt
bash stages/run.sh count s08_matmul    # the profiler's counters, one launch of each kernel: runs/s08_matmul.count.txt
bash stages/run.sh show f04_race       # keeps nothing
~/kb_data/cuda/env/bin/python build_numbers.py && ~/kb_data/cuda/env/bin/python check_world.py
```
Rules of the computer: `~/kb_data/cuda/review_work/machine.txt`. After a change of a stage run it with all three commands that have a kept file, then the last line.

Lines that a program prints: `answer | what | largest difference | against what`; `time | what | µs | limit µs (which limit) | share of the limit`; `limit | ...`; `count | kernel | launch | counters`.

- **A time** is the median of 21 launches between two events after 0.2 s of warming up, the program started three times (`numbers.json` keeps the three medians). Card 0 only; lesson 23 uses both.
- **Share of the limit** = the least time / the measured time. The least time is the larger of bytes / speed of the memory and calculations / speed of the calculations. Bytes are those of the arrays that have to be read and written, not what a counter saw. One calculation is one multiplication or one addition; a multiply-and-add counts as two.
- **Sizes**: arrays that together stay below 88 million bytes are served from the L2 cache after the first launch and are compared with its speed. Between that and about 500 million bytes a part still comes from the L2 cache, and shares come out too high: avoid these sizes, or show the counter `dram__bytes_op_read.sum`.
- **The code of a page** follows `~/kb_data/cuda/review_work/decisions.txt`: no `auto`, no classes, no templates before lesson 20. The kernels of the stages keep to it, except `matmul_patch.h` (lesson 14: three sizes as template values) and `failures/f05_no_barrier.cu`. Their `main` functions do not: they use `auto`, lambdas and `kit.h` as a test bench. **Take the kernel and the launch from a stage, not its `main`.** The complete program for a beginner's eyes is `s01_first_kernel.cu`: no kit, every call visible.

## The card's limits
RTX 5090, card 0, driver 590.48.01, nvcc 13.2.86; measured by `s06_limits`, `s07_memory_levels` and `s15_tensor_core`. These are what our own test kernels reach, not the maker's figures.

| Limit | Value |
|---|---|
| device memory | 1.70e12 bytes per second (arrays from about 250 MB on) |
| L2 cache (100,663,296 bytes) | 7.0e12 used as the limit; 7.46e12 at best |
| calculations, 32-bit lanes | 121e12 per second, at 2,902 MHz; with numbers that keep changing 116e12, at the 600 W limit |
| calculations, tensor cores, 16 bits in, 32 out | 257e12 per second |
| where both limits meet | 121 / 1.7 = 71 calculations per byte, about 569 for a number that is read and written (8 bytes) |
| one read, waited for | shared memory 34 cycles, L1 cache 44, L2 cache 372, device memory about 950 |
| the card (its own answer) | 170 SMs; per SM 1,536 threads (48 warps) and 65,536 registers of 4 bytes; at most 1,024 threads and 101,376 bytes of shared memory per thread block (only dynamic shared memory with an opt-in; a `__shared__` array at most 49,152) |
| copy between processor and card | 28.7e9 bytes per second, pinned memory |

## Where a published lesson measured something else
**The live page is right, this world is older.** Found by the authors and reviewers up to 2026-12-28. Lessons 24 and later changes take these.

| Lesson | This world | The page |
|---|---|---|
| all | a least time assumes the fast clock | under steady load the card reaches 600 W after about half a second and slows (2.1 to 2.8 thousand million ticks per second, by kernel); the first measurement in a program is the fastest; events on an idle card also count the processor's time before the first launch |
| 4 | 1,267 µs for the atomic sum | float32 only; whole numbers take 15.6 |
| 14 | (not in the world) 4 million products of 4 x 4 | PyTorch's @ 4,856 µs, one line compiled 496, ours 492 |
| 14 | cuBLAS, bfloat16 | 638 µs there, 625 or 640 in lesson 15 (two programs) |
| 15 | older kernel, 1,310 µs | 784 µs (`matmul_tensor`), 776 (`matmul_early`); a last round of 4 thread blocks costs 136 µs; the 32-bit sums are cut, not rounded |
| 16 | online kernel, 863 µs at 1,024 places | 63.9 µs with tensor cores (`flash`), 53.7 for `flash_wide` with the longest thread blocks first; at 4,096 places 756 and 433, PyTorch 418 |
| 17 | the GPT's layer: 3.2, 4.3 and 2.8 µs | 3.3 µs with 32 bits, 3.2 with 4 (an empty kernel: 1.6); for one vector on the large matrix 2,526 µs least time in 32 bits, 395 in 4 bits, 398 measured |
| 18 | one row for each program | 8 rows for each program: 706 µs for 2,097,152 rows, CUDA C++ 701 |
| 20 | 216 kernels in a training step | the count depends on fills and copies: always say what is counted |
| 21 | 38,267 / 22,248 / 2,514 / 3,316 µs | 38,889 / 22,704 / 2,521 / 3,519 µs |
| 22 | 63 kernels, 428 µs | 74 orders (65 kernels, 8 fills, 1 copy), 368 µs |
| 23 | equal numbers on both cards | every check with distinct numbers; equal ones hide wrong pairs. 1,000 against 1,001 numbers hang, 1,000,000 against 1,001,000 give wrong sums without a word |

## By hand
All from `by_hand.py` (in `numbers.json` under `by_hand`).

**Lessons 0 to 2: ten numbers, thread blocks of 4.** x = 1.5, -2, 3, 0.5, -4, 5, 2.5, -1, 6, -3.5. Squares: 2.25, 4, 9, 0.25, 16, 25, 6.25, 1, 36, 12.25. Number = thread block x 4 + thread. 10 / 4 rounded up = 3 thread blocks, 12 threads, 2 without work (block 2, threads 2 and 3, numbers 10 and 11). Rounded down: 2 thread blocks, and the numbers 6 and -3.5 are never touched. Example: block 1, thread 2 is number 6, reads 2.5, writes 6.25. The bias of lesson 2 on paper is 100: 101.5, 98, 103, 100.5, 96, 105, 102.5, 99, 106, 96.5.

**Lesson 2, two dimensions: 3 rows x 6 columns, thread blocks of 2 rows x 4 columns.** Grid 2 x 2, 32 threads, 18 with work, 14 without. Cell (row 1, column 5) belongs to thread block (row 0, column 1), thread (row 1, column 1); its place in memory is 1 x 6 + 5 = 11. Cell (2, 3): thread block (1, 0), thread (0, 3), place 15. In CUDA's names x is the column and y the row: `blockIdx.y * blockDim.y + threadIdx.y` is the row.

**Lesson 3: a warp of 8 lanes for paper** (a real one has 32), on the first 8 numbers of x. x > 0 in 5 lanes, not in 3. Arms of 4 and 7 instructions: the mixed warp takes 11 steps, 88 lane places, of which 5 x 4 + 3 x 7 = 41 work: 46.6 %.

**Lesson 4: the lost addition.** Losses 3, 7, 12, 20, together 42. A reads 0, B reads 0, A writes 3, B writes 7 (A's 3 is lost), C reads 7 and writes 19, D reads 19 and writes 39. Result 39, 3 too few.

**Lessons 4 and 12: the sum by halving.** 2, 5, 11, 4, 1, 9, 8, 17; then 3, 14, 19, 21; then 22, 35; then 57. Thread t adds the number of thread t + half (half = 4, 2, 1). 3 rounds, 7 additions.

**Lesson 7: pieces of 32 bytes.** One warp reads 32 x 4 = 128 bytes. Neighbours: 4 pieces, 128 bytes. Every second number: 8 pieces, 256 bytes. A row apart: 32 pieces, 1,024 bytes for the same 128.

**Lesson 8: matmul in tiles.** A is 4 x 7, B is 7 x 6, the result 4 x 6 (the numbers are in `by_hand.py`; the first result is 31). 4 x 6 x 7 = 168 multiplications. Plain: each needs 2 numbers, 336 loads. In tiles of 2 rows x 3 columns: 4 thread blocks, each loads 2 x 7 = 14 numbers of A and 7 x 3 = 21 of B, 35; together 140, that is 2.4 times fewer.

**Lesson 12: softmax.** exp(score) = 3, 8, 4, 5 (scores 1.0986, 2.0794, 1.3863, 1.6094), sum 20, shares 0.15, 0.4, 0.2, 0.25. With the largest score subtracted first: 0.375, 1, 0.5, 0.625, sum 2.5, the same shares. **LayerNorm:** row 2, 4, 10, 20; mean 9; mean of the squares of -7, -5, 1, 11 is 49, root 7; result -1, -0.7143, 0.1429, 1.5714.

**Lesson 13: joining.** Scale, mask and softmax as three kernels read and write a table 6 times, as one kernel 2 times.

**Lesson 15: one tensor-core instruction.** 16 x 16 times 16 x 8 = 2,048 multiplications. Each of the 32 lanes brings 8 numbers of A and 4 of B, 16 bits each, and holds 4 results of 32 bits. The GPT's wide layer, 134,217,728 multiplications, is 65,536 of them.

**Lesson 16: online softmax over three pieces.** exp(score) = 2, 1 | 5, 10 | 7, 3; values 18, 12 | 8, 23 | 28, 6.

| piece | largest so far (as exp) | the old numbers times | sum | mixture, not divided |
|---|---|---|---|---|
| 1 | 2 | - | 1.5 | 24 |
| 2 | 10 | 2/10 = 0.2 | 1.8 | 31.8 |
| 3 | 10 | 1 | 2.8 | 53.2 |

53.2 / 2.8 = 19; all at once: 532 / 28 = 19.

**Lesson 17: 4 bits.** Weights -0.52, 0.41, 0.03, 0.68, -0.79, -0.18, 0.22, -0.31; scale 0.1; code = weight / scale, rounded, plus 8: 3, 12, 8, 15, 0, 6, 10, 5. Two codes in a byte, the first in the lower half: C3, F8, 60, 5A. Times the vector 1, 4, 2, 3, 5, 9, 6, 8: sum of (code - 8) x number = -38, times the scale -3.8 (with the exact weights -3.51). A real group: 32 weights of 128 bytes become 16 + 4 = 20 bytes, 6.4 times fewer.

**Lesson 20: the slope of softmax.** The slope that comes back is 2, -1, 3, 1; sum of slope x share = 0.75; slope of score i = share x (slope - 0.75): 0.1875, -0.7, 0.45, 0.0625, sum 0.

**Lesson 21: two queues.** 3 batches, copy 5, kernel 8: one after the other 39; overlapping 5 + 3 x 8 = 29.

**Lesson 23: two cards.** 2, 7, -1, 8 plus 9, -4, 6, 12 = 11, 3, 5, 20; mean 5.5, 1.5, 2.5, 10. In halves: card 0 adds the first two numbers, card 1 the last two, then they exchange the finished halves.

Do not put side by side what is equal by accident: 4 threads in a paper block, 4 heads and 4 layers of the GPT, 4 bytes of a number, 4 thread blocks in lessons 2 and 8; the 11 thread blocks of a window's scores, the place 11 and the 11 steps of the mixed warp; lesson 13's 6 passes and the 6 columns.

## The real sizes: what the GPT calculates
One batch, 8 windows of 64 characters, forward. Bytes are those read and written, 4 per number; all of them fit into the L2 cache, so the least time by bytes uses its speed.
- **One training step**: each matmul runs three times as often (forward, and two on the way back): 51 matmuls and 24 in attention, 5,050,073,088 multiplications, at least 83.5 µs. Measured: 216 kernels, about 1,008 µs of work, 2,216 µs from call to end.
- **One written token** (one window of 64, nothing remembered from earlier tokens): the forward numbers with 1 window instead of 8, 210,419,712 multiplications, at least 3.5 µs. Measured (lesson 22): 74 orders, of them 65 kernels, 8 fills and 1 copy; 368 µs from call to end. (An earlier run of this world, right after the profiler, said 63 kernels and 428 µs: do not use it.)

<!--SIZES-->
| Operation | Shape | Runs forward | Bytes, once | Multiplications, once | Least time by bytes, µs | by calculations, µs |
|---|---|---|---|---|---|---|
| q, k, v (qkv) | (512 x 256) @ (256 x 768) | 4 | 2,883,584 | 100,663,296 | 0.412 | 1.664 |
| scores (q @ k) | 32 x (64 x 64) @ (64 x 64) | 4 | 1,572,864 | 8,388,608 | 0.225 | 0.139 |
| mix (p @ v) | 32 x (64 x 64) @ (64 x 64) | 4 | 1,572,864 | 8,388,608 | 0.225 | 0.139 |
| after attention (proj) | (512 x 256) @ (256 x 256) | 4 | 1,310,720 | 33,554,432 | 0.187 | 0.555 |
| wide layer (fc) | (512 x 256) @ (256 x 1024) | 4 | 3,670,016 | 134,217,728 | 0.524 | 2.218 |
| back to 256 (mlp.proj) | (512 x 1024) @ (1024 x 256) | 4 | 3,670,016 | 134,217,728 | 0.524 | 2.218 |
| scores of the characters (head) | (512 x 256) @ (256 x 43) | 1 | 656,384 | 5,636,096 | 0.094 | 0.093 |
| softmax of the scores | 2048 rows of 64 | 4 | 1,048,576 | | 0.15 | |
| LayerNorm | 512 rows of 256 | 9 | 1,048,576 | | 0.15 | |
| GELU | 512 x 1024 | 4 | 4,194,304 | | 0.599 | |
| add (x + ...) | 512 x 256 | 8 | 1,572,864 | | 0.225 | |
<!--/SIZES-->

## How far from the limit: every kernel
Medians of three program starts. Without a limit: a time of the whole program, or work whose bytes were not counted.

<!--TABLE-->
| Stage | What | Time, µs | Least time, µs | Set by | Share of the limit |
|---|---|---|---|---|---|
| 0 | the loop on one processor core | 58.3 |  |  |  |
| 0 | the kernel, numbers already on the card | 4.45 | 1.14 | bytes, L2 | 25.6 % |
| 0 | copy there, kernel, copy back | 447 |  |  |  |
| 3 | ReLU with if | 347 | 316 | bytes | 91.0 % |
| 3 | ReLU with fmaxf | 349 | 316 | bytes | 90.6 % |
| 3 | long arms, signs mixed | 1,906 | 555 | calculations | 29.1 % |
| 3 | long arms, sorted by sign | 1,020 | 555 | calculations | 54.4 % |
| 3 | long arms, all negative | 1,019 | 555 | calculations | 54.5 % |
| 3 | long arms, all positive | 1,025 | 555 | calculations | 54.1 % |
| 4 | one atomic addition per number | 161,309 | 316 | bytes | 0.2 % |
| 4 | halving in shared memory, one per block | 638 | 316 | bytes | 49.5 % |
| 6 | square, 1 calculation per 8 bytes | 1,402 | 1,263 | bytes | 90.1 % |
| 6 | 16 calculations per number | 1,402 | 1,263 | bytes | 90.1 % |
| 6 | 128 calculations per number | 1,402 | 1,263 | bytes | 90.1 % |
| 6 | 512 calculations per number | 1,639 | 1,263 | bytes | 77.1 % |
| 6 | 1024 calculations per number | 2,712 | 2,272 | calculations | 83.8 % |
| 6 | 2048 calculations per number | 4,979 | 4,543 | calculations | 91.3 % |
| 7 | columns: neighbours read neighbours, 1024 rows | 15.6 | 0.15 | bytes, L2 | 1.0 % |
| 7 | rows: one thread per row, 1024 rows | 24.9 | 0.15 | bytes, L2 | 0.6 % |
| 7 | rows: one warp per row, 1024 rows | 2.46 | 0.15 | bytes, L2 | 6.1 % |
| 7 | columns: neighbours read neighbours, 16384 rows | 662 | 617 | bytes | 93.1 % |
| 7 | rows: one thread per row, 16384 rows | 1,494 | 617 | bytes | 41.3 % |
| 7 | rows: one warp per row, 16384 rows | 623 | 617 | bytes | 99.1 % |
| 7 | 67,108,864 numbers, every 1st | 349 | 316 | bytes | 90.5 % |
| 7 | 67,108,864 numbers, every 2nd | 511 | 316 | bytes | 61.9 % |
| 7 | 67,108,864 numbers, every 4th | 830 | 316 | bytes | 38.0 % |
| 7 | 67,108,864 numbers, every 8th | 1,508 | 316 | bytes | 20.9 % |
| 7 | 67,108,864 numbers, every 16th | 1,457 | 316 | bytes | 21.7 % |
| 8 | GPT, wide layer, plain | 43.9 | 2.22 | calculations | 5.1 % |
| 8 | GPT, wide layer, tiles of 16 | 31.8 | 2.22 | calculations | 7.0 % |
| 8 | GPT, wide layer, 4 x 4 per thread | 23.6 | 2.22 | calculations | 9.4 % |
| 8 | 4096 x 4096 x 4096, plain | 19,239 | 1,136 | calculations | 5.9 % |
| 8 | 4096 x 4096 x 4096, tiles of 16 | 13,351 | 1,136 | calculations | 8.5 % |
| 8 | 4096 x 4096 x 4096, 4 x 4 per thread | 4,797 | 1,136 | calculations | 23.7 % |
| 9 | 170 blocks of 32: 1 warp per SM | 16,010 | 1,263 | bytes | 7.9 % |
| 9 | 170 blocks of 64: 2 warps per SM | 8,153 | 1,263 | bytes | 15.5 % |
| 9 | 170 blocks of 128: 4 warps per SM | 4,365 | 1,263 | bytes | 28.9 % |
| 9 | 170 blocks of 256: 8 warps per SM | 2,468 | 1,263 | bytes | 51.2 % |
| 9 | 170 blocks of 512: 16 warps per SM | 1,572 | 1,263 | bytes | 80.4 % |
| 9 | 170 blocks of 1024: 32 warps per SM | 1,554 | 1,263 | bytes | 81.3 % |
| 9 | 67108864 blocks of 4 | 30,773 | 1,263 | bytes | 4.1 % |
| 9 | 16777216 blocks of 16 | 7,698 | 1,263 | bytes | 16.4 % |
| 9 | 8388608 blocks of 32 | 3,853 | 1,263 | bytes | 32.8 % |
| 9 | 1048576 blocks of 256 | 1,402 | 1,263 | bytes | 90.1 % |
| 9 | 262144 blocks of 1024 | 1,430 | 1,263 | bytes | 88.3 % |
| 10 | A slow: the list is mixed | 8,326 | 947 | bytes | 11.4 % |
| 10 | A cured: the list is in order | 1,019 | 947 | bytes | 93.0 % |
| 10 | B slow: long and short rounds mixed | 5,293 | 947 | bytes | 17.9 % |
| 10 | B cured: sorted by the number of rounds | 1,217 | 947 | bytes | 77.8 % |
| 10 | C slow: 0.99 without f | 14,269 | 632 | bytes | 4.4 % |
| 10 | C cured: 0.99f | 701 | 632 | bytes | 90.1 % |
| 12 | softmax, one thread per row, 2048 rows | 25.8 | 0.15 | bytes, L2 | 0.6 % |
| 12 | softmax, one warp per row, 2048 rows | 3.10 | 0.15 | bytes, L2 | 4.8 % |
| 12 | softmax, one thread per row, 2097152 rows | 2,966 | 632 | bytes | 21.3 % |
| 12 | softmax, one warp per row, 2097152 rows | 701 | 632 | bytes | 90.1 % |
| 12 | LayerNorm, one thread per row, 512 rows | 112 | 0.15 | bytes, L2 | 0.1 % |
| 12 | LayerNorm, one warp per row, 512 rows | 4.35 | 0.15 | bytes, L2 | 3.4 % |
| 12 | LayerNorm, one thread per row, 524288 rows | 6,289 | 632 | bytes | 10.0 % |
| 12 | LayerNorm, one warp per row, 524288 rows | 704 | 632 | bytes | 89.8 % |
| 13 | three kernels, 2048 rows | 5.47 | 0.15 | bytes, L2 | 2.7 % |
| 13 | one kernel, 2048 rows | 2.43 | 0.12 | bytes, L2 | 4.9 % |
| 13 | three kernels, 2097152 rows | 1,973 | 632 | bytes | 32.0 % |
| 13 | one kernel, 2097152 rows | 570 | 493 | bytes | 86.6 % |
| 14 | 512 x 256 x 1024, ours, 4 x 4 per thread | 23.6 | 2.22 | calculations | 9.4 % |
| 14 | 512 x 256 x 1024, ours, 8 x 8 per thread | 45.4 | 2.22 | calculations | 4.9 % |
| 14 | 512 x 256 x 1024, cuBLAS | 15.8 | 2.22 | calculations | 14.0 % |
| 14 | 2048 x 2048 x 2048, ours, 4 x 4 per thread | 691 | 142 | calculations | 20.5 % |
| 14 | 2048 x 2048 x 2048, ours, 8 x 8 per thread | 551 | 142 | calculations | 25.8 % |
| 14 | 2048 x 2048 x 2048, cuBLAS | 272 | 142 | calculations | 52.2 % |
| 14 | 4096 x 4096 x 4096, ours, 4 x 4 per thread | 4,789 | 1,136 | calculations | 23.7 % |
| 14 | 4096 x 4096 x 4096, ours, 8 x 8 per thread | 3,849 | 1,136 | calculations | 29.5 % |
| 14 | 4096 x 4096 x 4096, cuBLAS | 2,157 | 1,136 | calculations | 52.7 % |
| 14 | 8192 x 8192 x 8192, ours, 4 x 4 per thread | 39,901 | 9,087 | calculations | 22.8 % |
| 14 | 8192 x 8192 x 8192, ours, 8 x 8 per thread | 36,736 | 9,087 | calculations | 24.7 % |
| 14 | 8192 x 8192 x 8192, cuBLAS | 16,497 | 9,087 | calculations | 55.1 % |
| 15 | 512 x 256 x 1024, ours, tensor cores | 15.5 | 1.04 | calculations | 6.7 % |
| 15 | 512 x 256 x 1024, cuBLAS | 6.56 | 1.04 | calculations | 15.9 % |
| 15 | 2048 x 2048 x 2048, ours, tensor cores | 187 | 66.8 | calculations | 35.6 % |
| 15 | 2048 x 2048 x 2048, cuBLAS | 101 | 66.8 | calculations | 66.3 % |
| 15 | 4096 x 4096 x 4096, ours, tensor cores | 1,310 | 534 | calculations | 40.8 % |
| 15 | 4096 x 4096 x 4096, cuBLAS | 651 | 534 | calculations | 82.1 % |
| 15 | 8192 x 8192 x 8192, ours, tensor cores | 10,442 | 4,274 | calculations | 40.9 % |
| 15 | 8192 x 8192 x 8192, cuBLAS | 5,045 | 4,274 | calculations | 84.7 % |
| 16 | 64, plain | 27.4 | 0.30 | bytes, L2 | 1.1 % |
| 16 | 64, online | 15.2 | 0.30 | bytes, L2 | 2.0 % |
| 16 | 64, PyTorch | 21.2 | 0.30 | bytes, L2 | 1.4 % |
| 16 | 64, PyTorch, FlashAttention, bfloat16 | 12.0 | 0.15 | bytes, L2 | 1.2 % |
| 16 | 1024, plain | 3,199 | 35.5 | calculations | 1.1 % |
| 16 | 1024, online | 863 | 35.5 | calculations | 4.1 % |
| 16 | 1024, PyTorch | 240 | 35.5 | calculations | 14.8 % |
| 16 | 1024, PyTorch, FlashAttention, bfloat16 | 59.2 | 35.5 | calculations | 60.0 % |
| 16 | 8192, plain | 26,852 | 284 | calculations | 1.1 % |
| 16 | 8192, online | 6,531 | 284 | calculations | 4.3 % |
| 16 | 8192, PyTorch | 1,632 | 284 | calculations | 17.4 % |
| 16 | 8192, PyTorch, FlashAttention, bfloat16 | 350 | 284 | calculations | 81.2 % |
| 17 | GPT, wide layer, 32 bits | 2.75 | 0.15 | bytes, L2 | 5.5 % |
| 17 | GPT, wide layer, 4 bits, one code at a time | 3.17 | 0.02 | bytes, L2 | 0.6 % |
| 17 | GPT, wide layer, 4 bits, 32 codes at a time | 4.32 | 0.02 | bytes, L2 | 0.5 % |
| 17 | 32,768 x 32,768, 32 bits | 2,537 | 2,526 | bytes | 99.6 % |
| 17 | 32,768 x 32,768, 4 bits, one code at a time | 1,317 | 395 | bytes | 30.0 % |
| 17 | 32,768 x 32,768, 4 bits, 32 codes at a time | 581 | 395 | bytes | 68.0 % |
| 18 | softmax, 2048 rows of 64, Triton | 8.64 | 0.15 | bytes, L2 | 1.7 % |
| 18 | softmax, 2048 rows of 64, PyTorch | 6.43 | 0.15 | bytes, L2 | 2.3 % |
| 18 | softmax, 2097152 rows of 64, Triton | 969 | 632 | bytes | 65.2 % |
| 18 | softmax, 2097152 rows of 64, PyTorch | 704 | 632 | bytes | 89.8 % |
| 18 | 512 x 256 x 1024, Triton, tile 64 x 32 x 64 | 11.7 | 1.04 | calculations | 8.9 % |
| 18 | 4096 x 4096 x 4096, Triton, tile 128 x 32 x 64 | 672 | 535 | calculations | 79.6 % |
| 18 | 8192 x 8192 x 8192, Triton, tile 128 x 32 x 128 | 5,098 | 4,278 | calculations | 83.9 % |
| 19 | 2,097,152 rows, PyTorch line by line | 2,814 | 632 | bytes | 22.4 % |
| 19 | 2,097,152 rows, compiled | 707 | 632 | bytes | 89.3 % |
| 19 | the GPT forward, line by line | 597 |  |  |  |
| 19 | the GPT forward, compiled | 370 |  |  |  |
| 20 | 2,097,152 rows, our operator | 576 | 493 | bytes | 85.7 % |
| 20 | 2,097,152 rows, PyTorch: three operators | 2,813 | 632 | bytes | 22.5 % |
| 21 | one copy, normal memory | 3,316 |  |  |  |
| 21 | one copy, pinned memory | 2,337 |  |  |  |
| 21 | one kernel | 2,514 |  |  |  |
| 21 | 8 batches, one stream | 38,267 |  |  |  |
| 21 | 8 batches, two streams with events | 22,248 |  |  |  |
| 22 | one token, kernel by kernel | 428 |  |  |  |
| 22 | one token, CUDA graph | 197 |  |  |  |
| 22 | 1 tiny kernels, waiting after each | 5.03 |  |  |  |
| 22 | 1 tiny kernels, waiting once | 5.04 |  |  |  |
| 22 | 1 tiny kernels, CUDA graph | 4.41 |  |  |  |
| 22 | 10 tiny kernels, waiting after each | 49.6 |  |  |  |
| 22 | 10 tiny kernels, waiting once | 23.5 |  |  |  |
| 22 | 10 tiny kernels, CUDA graph | 10.9 |  |  |  |
| 22 | 100 tiny kernels, waiting after each | 512 |  |  |  |
| 22 | 100 tiny kernels, waiting once | 208 |  |  |  |
| 22 | 100 tiny kernels, CUDA graph | 72.9 |  |  |  |
| 22 | 1000 tiny kernels, waiting after each | 5,094 |  |  |  |
| 22 | 1000 tiny kernels, waiting once | 2,051 |  |  |  |
| 22 | 1000 tiny kernels, CUDA graph | 694 |  |  |  |
| 23 | by hand, everything both ways | 959 |  |  |  |
| 23 | by hand, halves | 989 |  |  |  |
| 23 | NCCL all-reduce | 1,019 |  |  |  |
<!--/TABLE-->

## Why: what the counters say
A cause stands on a page only with its counter. All in `runs/*.count.txt`, one launch each, card 0.

| Lesson | Counter | Reading |
|---|---|---|
| 0 | - | Copying there and back takes 447 µs, the loop on one core 58 µs: **for one million numbers that start and end on the processor's side the card loses.** It wins when the numbers stay on the card (4.45 µs). Say it in lesson 0 |
| 3 | lanes at work per instruction: 16.2 with mixed signs, 32 sorted; instructions 3.73 against 1.88 billion | the mixed warps carry out both arms. The short `if` of ReLU has 29.0 lanes on average and costs nothing: bytes bind |
| 4 | atomic instructions 4,194,304 against 524,288 | with shared memory one lane speaks for 256 numbers. One atomic per number is 253 times slower |
| 7 | pieces per read 4 against 32; bytes from device memory equal (1.05 GB) | **large matrix: a thread per row fetches no byte too many from device memory**, and yet takes 2.3 times as long. Each read asks for 8 times as many pieces; what passes between the L2 and the L1 cache was not counted, so do not name more than that. Every 2nd, 4th, 8th number: 537, 1,074, 2,147 million bytes for 268 million used; every 16th costs no more than every 8th, because the piece is 32 bytes |
| 8 | bytes from the L2 to the L1 cache: plain 35.7 GB, tiles of 16 34.3 GB, 4 x 4 per thread 8.6 GB; instructions 10.5, 6.1, 3.5 billion | **tiles of 16 do not save bytes here**, the L1 cache already serves the plain kernel's repeated reads; they save instructions. Holding 4 x 4 results in registers saves both |
| 9 | instructions the same, cycles 43.3 down to 3.9 million | one warp per SM waits. About 13 warps per SM would fill the memory (16.0 ms / 49,345 rounds = 324 ns per round; see below). Blocks of 4, 16 and 32 threads: the card starts about 2.2 thread blocks per nanosecond, in all three |
| 10 A | bytes from device memory 4.83 against 1.07 GB, pieces per read 18 against 4 | the mixed list |
| 10 B | lanes at work 2.17 against 32 | long and short rounds in one warp |
| 10 C | instructions of the 64-bit unit 402,653,184 against 0 | one missing `f` |
| 12 | pieces per read: 32 (softmax), 19.6 (LayerNorm) against 4 | a thread per row against a warp per row |
| 13 | bytes from device memory: 537 + 302 + 537 against 302 million read; written three times 480 against once | one pass instead of three. The compiler also skips the hidden scores: 9/16 of the pieces |
| 14 | instructions 2.75 (ours, 8 x 8) against 2.42 billion (cuBLAS), 8 warps per SM in both; an instruction starts in 39 % against 77 % of the cycles (4,096 cubed, `runs/s14_cublas.states.txt`) | the library does not calculate less, it waits less. What ours waits for was not measured |
| 15 | instructions 337 against 113 million | ours needs three times as many instructions around the same tensor-core products |
| 16 | bytes written, 8,192 characters: 1.04 GB of scores and 1.03 GB of shares against none | the online kernel never writes the table |
| 17 | bytes from device memory 4,295 against 671 million, equal for both 4-bit kernels | the slow 4-bit kernel does not read more, it calculates more |

Lesson 9 by hand: 268,435,456 numbers / (170 warps x 32) = 49,345 rounds; 16,010 µs / 49,345 = 324 ns a round; the memory delivers 1.70e12 x 324e-9 = 551,000 bytes in that time, a round of one warp is 256 bytes, 170 SMs: 551,000 / (256 x 170) = 12.7 warps per SM. The table agrees: 8 warps reach 51 %, 16 reach 80 %.


## What stays slow, what differs, what to be careful with
- **At the size of the small GPT no kernel is near its limit** (0.1 to 16 %). Its tables are so small that starting a launch takes longer than the work: an empty-handed start costs about 2 µs in a queue (lesson 22). Show the share at the large size, and say this once in lesson 6 or 12.
- **Our matmul stays at 24 to 30 %, cuBLAS at 53 %** (32-bit lanes); with tensor cores ours 41 %, cuBLAS 82 to 85 %. The 8 x 8 kernel is the better one from 2,048 on and the worse one for the GPT's layer (32 thread blocks for 170 SMs).
- **Our attention stays at 1 % (plain) and 4 % (online)**: it uses no tensor cores. PyTorch's 32-bit kernel reaches 17 %, FlashAttention in bfloat16 81 %. The online kernel's gain over the plain one is 1.8, 3.7 and 4.1 times at 64, 1,024 and 8,192 characters. Its own point is the table that is never written: 1,073,741,824 bytes against 33,554,432 for q, k, v and the result.
- **4 bits help only large matrices**: for the GPT's layer the 4-bit kernels are slower (3.2 and 4.3 µs) than 32 bits (2.8 µs). At 32,768 squared 4.4 times faster, from 6.4 times fewer bytes.
- **Halves are not faster with two cards** (989 against 959 µs, NCCL 1,019): each card sends 12,747,776 bytes either way. Halves pay from three cards on. This is arithmetic, not measured here.
- **Two streams without events give wrong numbers without an error**, another number of them each time (371,200, then 205,696 of 134,217,728).
- **A 32-bit float sum by atomics stops growing at 67,108,864** (2 to the 26th) where 268,450,368 is right: each addition is too small to change the total. Halving has the right answer. Good for lessons 4, 5 or 12.
- Long arms (lesson 3) reach 54 % even when sorted: only 500 of 907 instructions per warp are multiply-and-adds, the rest is the loop (nvcc writes 4 turns at once); with 16 turns at once 72 % (measured in the review of lesson 3).
- Triton's softmax takes 969 µs where PyTorch's takes 704; its matmul reaches 80 to 84 % (16 bits in, `tl.dot`).
- `torch.compile` joins scale, mask and softmax into one kernel: 2,814 to 707 µs. The GPT's forward pass: 597 to 370 µs.
- cublasHgemm adds up in 16 bits and is off by about 1; stage 15 uses `cublasGemmEx` with 16 bits in, 32 out.
- After 101 training steps with our softmax the losses agree to four places with PyTorch's; the numbers of the model differ by up to 1.4e-4, as two right kernels round differently.
- **For Python**: a `.so` built by nvcc must be linked with `--cudart=none -L$CUDA_HOME/lib -l:libcudart.so.13`. Plain `-lcudart` finds the system's version 11 and every launch fails with "invalid resource handle". `kit.py` does it.


## The failures
`bash stages/run.sh f01_no_arch` and so on; the output of each stands in `runs/`.

| File | What happens |
|---|---|
| `f01_no_arch` | built without `-arch=sm_120`: nvcc says nothing, the program ends with 0, the result is ten zeros. Only `cudaGetLastError` tells: "the provided PTX was compiled with an unsupported toolchain" |
| `f02_wrong_address` | the processor opens an address of the card: the program dies (segmentation fault). **A kernel that gets an ordinary array of the processor does not fail on this computer**: the card can read such memory (`pageableMemoryAccess` is 1); the answer is right and the launch takes 54,671 instead of 111 µs. Other systems give an error: check there. Address 0 gives error 700, and from then on every call returns 700 |
| `f03_past_the_end` | the write lands in the next array, no error. `compute-sanitizer` finds nothing either, until `--padding 4096` leaves space between the arrays |
| `f04_race` | with one thread block always right, from two on never: 256 instead of 512 |
| `f05_no_barrier` | almost every sum is wrong, in another number each time; with the barrier none. One warp alone (32 threads) fails too: without barriers the compiler is free to fetch all four neighbours before the first store, and the machine code does exactly that (`cuobjdump -sass`: four `LDS`, then the `STS`) |
| `f06_block_too_large` | 2,048 threads, or 200,000 bytes of shared memory: both only "invalid argument"; `CUDA_LOG_FILE=stdout` names the cause |
| `f07_not_waited` | a stopwatch around the launch alone: 1.45 µs instead of 1,403 |
| `f08_int_overflow` | number 2,147,483,653 becomes -2,147,483,643 in an `int` and passes `i < n` |
| `f09_memory_full` | the ninth 4 billion bytes: error 2, "out of memory"; after freeing it works again |
| `f10_never_ends` | the kernel waits for ever, so does the processor. `timeout` stops the program (8 s here, 90 s for every other stage). **The card needs nothing afterwards**: the next program ran at once and was right. Never stop a program that you did not start |


## Words
One meaning per word. "Uses" means the course's own word; "mentions" means said once, because the reader meets it in documentation or in a tool.

| Word | Meaning | First in | Also called (mentioned only) |
|---|---|---|---|
| the card | the graphics card with its own memory | 0 | GPU (named once in lesson 0; then only in tool names) |
| the processor | the chip that runs your program and starts the kernels | 0 | CPU (the same) |
| host, device | CUDA's words for the processor's side and the card's side; used where a CUDA name contains them | 1 | |
| kernel | a program that runs on the card, written as what one thread does | 0 | |
| launch | starting a kernel once, with its number of threads | 0 | dispatch, invocation |
| thread | one run of the kernel's text, with its own numbers | 0 | |
| thread block | the threads that start together on one SM and can share memory; always both words | 1 | block (CUDA's `blockDim`), work group |
| grid | all thread blocks of one launch | 1 | |
| warp | 32 threads of a thread block that carry out the same instruction together | 3 | subgroup |
| lane | the place of one thread in its warp, 0 to 31; a lane can be switched off for an instruction | 3 | |
| SM | one of the card's 170 independent workshops: it runs whole thread blocks, with its own registers, shared memory and L1 cache | 3 | streaming multiprocessor; compute unit |
| device memory | the card's large memory, 32 GB; arrays live there | 1 | global memory, VRAM, GDDR7 |
| shared memory | a small memory in the SM, shared by the threads of one thread block, gone when it ends | 4 | scratchpad; not the processor's "shared memory" (/dev/shm), which NCCL uses in lesson 23: say "the processor's memory" there |
| register | the place of one number of one thread, right beside the calculation | 9 (named in 7) | |
| L1 cache, L2 cache | copies of recently read pieces, kept by the hardware: one per SM, one for the whole card | 7 | |
| piece | the 32 bytes that the card fetches at least | 7 | sector |
| bank | one of the parts of shared memory that work side by side | 8 | |
| atomic | an addition that nobody can interrupt | 4 | |
| race | two threads use one place at the same time, at least one writes, and the result depends on who is first | 4 | data race |
| barrier | a line that no thread of the block passes before all have reached it | 4 | `__syncthreads` |
| tile | a rectangle of a matrix; nothing else | 8 | |
| tensor core | a unit that multiplies two small matrices with one instruction | 15 | |
| stream | a queue of work for the card: in one stream one after the other, in two streams possibly at the same time | 21 | |
| event | a mark in a stream: it holds a time (lesson 6), and another stream can wait for it (lesson 21) | 6 | |
| CUDA graph | a recorded list of launches that is started with one call; always both words | 22 | |
| the limit, share of the limit | the least time that the card's measured speeds allow; that time divided by the measured one | 6 | roofline (the hardware course's chart) |
| bytes bind, calculations bind | which of the two limits is the larger time | 6 | memory-bound, compute-bound |
| counter | a number that the card itself counts while a kernel runs | 6 (used from 7) | metric |
| spill | registers that did not fit and went to memory | 9 | |

**Names that would collide.** "Block" alone is never used: a thread block, or a layer of the GPT. "Graph": a CUDA graph, or PyTorch's record of operations (say "PyTorch's graph"). "Window": only a piece of text. "Tile": only a piece of a matrix; the pieces of the online softmax are "pieces of the row". "Kernel": only a program on the card, not the operating system's. "Grid": only the launch. "Core": only "tensor core"; the processor's are "cores of the processor". "Stream": never for output text. "Head": the GPT's attention heads; the last layer is "the scores of the characters". "Score": what softmax gets. "Mask": the triangle that hides later characters; a warp's mask is "lanes switched off". "Scale": the division by 8 in attention (lesson 13), and a group's step size in 4 bits (lesson 17): say which. "Copy": between processor and card; from device memory to shared memory it is "fetch".

## C++: signs and words, and where each is first needed
| Lesson | New signs and words |
|---|---|
| 0 | none that the reader has to write: a loop and a kernel are shown side by side and read aloud |
| 1 | `#include`, `int main()`, `;`, `{ }`, `int`, `float`, `1.5f`, `//`, `if`, `for`, `i++`, `x[i]`; `float*` (an address), `&y` (the address of), `sizeof`, `const`, `void`, `__global__`, `<<<blocks, threads>>>`, `printf` with `%d`, `%g`, `%s`, `\n`; `#define` for CHECK |
| 2 | `/` and `%` between whole numbers, rounding up with `(n + 255) / 256`; `blockIdx.x`, `blockDim.x`, `threadIdx.x`, then `.y`; `dim3`; `long` |
| 3 | `? :`, `fmaxf`, `&&`, `else` |
| 4 | `__shared__`, `__syncthreads()`, `atomicAdd`, `half /= 2`, `+=` |
| 5 | a function of your own that returns a value, `fabsf` |
| 6 | `cudaEvent_t`, `double` on the processor, `1e6` |
| 7 | a matrix as one array: `x[row * columns + column]` |
| 8 | two-dimensional `__shared__ float a[16][16]` |
| 9 | the options `-Xptxas -v` and `--maxrregcount` |
| 11 | none new; the reader reads PTX and SASS |
| 12 | `__device__` functions, `__shfl_down_sync`, `0xffffffff`, `expf`, `INFINITY` |
| 14 | `template <int ...>` read, not written, if the 8 x 8 kernel is shown |
| 15 | `asm volatile`, `unsigned short` (16 bits), `__half` |
| 17 | `>>`, `<<`, `&` between bits, `unsigned char` |
| 20 | `extern "C"` or the operator's registration, `at::Tensor`, templates |
| 21, 22 | `cudaStream_t`, `cudaGraph_t` |

## The drawings
`world_draw.js`, one global: `CUW`. A page's build puts the file's text into a script element; no library. Every function gives a string; `CUW.draw(element, kind, options)` draws at the element's width. `demo.html` shows them all with the options used (`build_demo.py` makes it).

| Kind | What it draws | Options |
|---|---|---|
| `CUW.place(n)` | "Part 2, Make it fast: lesson 8 of 24" | |
| `strip` | the five parts on one line, this lesson marked | `lesson` |
| `courseMap` | five cards with all 25 lessons | `lesson`, `time(n)`, `href(n)` |
| `blocks` | thread blocks over a row or a matrix; one thread lit, with its place, what it reads and writes; threads without work dashed | `data` (or `rows`, `cols`), `block`: 4 or [2, 4], `thread`: 6 or [1, 5], `out`, `say`, `names` |
| `warp` | lanes over time, one line per instruction, switched-off lanes dashed | `steps: [{text, on: true / list / function(lane), kind}]`, `lanes`, `upTo`, `count` |
| `memory` | registers, shared memory, L1, L2, device memory, the processor's memory: who sees it, size, waiting time, speed | `show`, `lit` |
| `limits` | the two limits, kernels as numbered points below them | `points: [{name, bytes, calculations, us}]` |
| `timeline` | two or three rows of who works when | `rows`, `segments: [{row, from, to, text, kind}]`, `unit`, `end`, `marks` |
| `bars` | times, the filled part is the least time | `bars: [{name, us, limit}]` |
| `tiles` | A times B, the parts that one thread block loads and makes | `rows`, `inner`, `cols`, `tile`, `block`, `step`, `A`, `B`, `C` |
| `bytes` | labelled boxes of bytes | `fields: [{value, name, bytes, kind}]` |

All take `width`, `title` and `note`. `kind` of a colour: calculate, kernel, copy, read, write, wait, host, lit, wrong. The parts of the course and the lessons in `CUW.COURSE` come from course.md: `python gen_course.py` after a change of the plan. The sizes and speeds in `CUW.MEM` are written by `build_numbers.py`. Check: `node check_draw.mjs [folder for screenshots]`.

## Files
| File | What |
|---|---|
| `kit.h`, `kit.py` | check a call, make inputs, compare, time, print |
| `stages/` | one program per lesson; `rows.h`, `matmul_patch.h`, `tensor_core.h`, `attention.cu`, `operator.cu` are shared parts |
| `failures/` | ten failures |
| `runs/` | the kept text of every run |
| `by_hand.py` | the paper numbers and the real sizes |
| `build_numbers.py`, `numbers.json` | everything in one file, made from the above |
| `check_world.py` | works the facts out a second way, compares with the runs |
| `world_draw.js`, `gen_course.py`, `build_demo.py`, `demo.html`, `check_draw.mjs` | the drawings |
