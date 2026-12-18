# Lesson 4 plan: The roofline: compute-bound or memory-bound

Course: `../../src/course.md` (row 4). World: `../../src/world/README.md`. Numbers: `out/l4.json` (written by `code/l4_numbers.py`
from the world's `numbers.json`, `published.json` and this page's runs `runs/l4_*.json`, made by `bench/m_l4.py`).

Slogan (course plan): "Count FLOPs per byte; the roof tells you which wall you hit."

## Opening
- Last lessons: lesson 0 gave two floors (FLOPs / peak, bytes / bandwidth) and "the larger one sets the limit", and found the
  0.5B guest's step 4 times its memory floor even as a CUDA graph; lesson 2 measured the compute peak (220.7 TFLOP/s on the
  8192 matmul); lesson 3 measured the memory (1,684 GB/s from DRAM, a 96 MiB L2) and said the token's weights stream from DRAM.
- The puzzle, on the bench: one 8192 x 8192 bf16 weight times 1 row of input: 83.8 us (1.6 TFLOP/s); times 128 rows: 100.3 us
  (171 TFLOP/s), 128 times the arithmetic for 1.2 times the time; times 8,192 rows: 4,997 us (220 TFLOP/s). Whole steps spread
  from 0.17 TFLOP/s (0.5B decode, eager) to 194 TFLOP/s (7B prefill). Same GPU, three orders of magnitude.
- Question: is a step waiting on math or on bytes, and how do you tell before you run it?
- End: compute any operation's intensity from its shapes; place it on the bench's roofline; predict its floor and its wall;
  recognise when neither wall explains the time (overhead) and name the cure for each wall.

## Core ideas (headings, opening list, summary list)
1. Arithmetic intensity: FLOPs per byte of memory traffic.
2. The roofline model: attainable FLOP/s = min(peak, intensity x bandwidth).
3. The ridge point: peak / bandwidth; memory-bound below, compute-bound above.
4. Decode and prefill on the roofline: the batch is the intensity (and the KV cache does not share).
5. Overhead: the third limit: launch overhead and CUDA graphs.
6. Kernel fusion: fewer bytes and fewer kernels.

## Sections
1. **Arithmetic intensity** (Q: lesson 0 needed FLOPs and bytes; what single number tells which wins?). Worked: the 8192 layer at
   1, 128, 8192 rows (FLOPs, bytes, intensity 1.0, 124, 2,731) and a bf16 add (1 FLOP, 6 bytes: 0.17). Formula I = FLOPs / bytes;
   matmul I = MKN / (MK + KN + MN) in bf16, about M when M is small. Code: `intensity(M, K, N)`. Wrong idea: intensity is a property
   of the chip (it is of the operation, its shapes and its number format; the chip has the ridge). Aside: why minimum traffic (a
   kernel may move more; caches). Check: the 0.5B guest's MLP up-projection (896 x 4,864) at batch 1. At scale: fp8 weights halve
   the bytes (lesson 5).
2. **The roofline model** (Q: given an intensity, how fast can a kernel run at best?). Worked: the bench's two roofs, compute
   220.7 TFLOP/s (8192 matmul, 2,647 MHz, 602 W), memory 1,684 GB/s (4 GiB read, 2,925 MHz, 402 W); the rows sweep on a log-log
   chart (stepper: setup, slope with 1 row at 95% of its roof, flat with 8192 rows at 99.7%, all points, the 16-row point at
   11.7 TFLOP/s). Derivation in a "Why min?" aside. Wrong idea: the roofline predicts the time (it is a ceiling; the 16-row
   kernel). Check: predict 32 rows (roof 53.5, measured 46.8). Second compute roof: the fp32 lanes (109.3, ridge 72) in an aside.
   At scale: H100 roofs.
3. **The ridge point** (Q: where does memory-bound end?). Worked: 220.7 / 1.684 = 131 FLOPs per byte; for the 8192 layer that
   is 135 rows; measured: 75% of the roof first at 128 rows. Time view: the two floors against rows cross at 135; at 128 rows
   82.2 us and 77.8 us, measured 100.3 us: at the corner neither can hide the other. Slogan lands here. Wrong idea: a higher ridge
   is a better chip (it means more batching is needed). Check: rows for the H100 ridge (295) on a 4,096 layer (345). At scale:
   ridge table (A100 153, H100 295, B200 281, Rubin 208 revised and 182 as announced, MI300X 247, TPU v5p 166, Ironwood 313),
   "stopped rising at bf16". Aside: why older pages quote 295, 308, 345.
4. **Decode and prefill on the roofline** (Q: where do whole steps sit, and what moves them?). Worked: seven steps on the roofline
   (0.5B decode b1 eager 0.173 and graph 0.416; 0.5B b64 22.65; 7B b1 1.32 at 78% of its roof; 7B b64 52.0; prefill 0.5B 142.9,
   7B 194.0 at 88%). The batch is the intensity; decode memory-bound until about batch 131 (7B with its 160-position caches: 143);
   the KV cache does not share (7B intensity limit 60 at 4,096 positions, 7.6 at 32,768: never compute-bound). Correction box: the
   7B floor is 8.40 ms, not lesson 0's 9.05 (the input embedding table is looked up, not read). Wrong idea: "decode is memory-bound"
   for every model: the 0.5B step sits at 24% of its roof: something else (next section). Check: the 7B at batch 8.
5. **Overhead** (Q: why do the 0.5B steps sit far below the roof?). Worked: the add sweep, eager 2.50 to 2.53 us and graph 0.82
   to 1.02 us from 1,024 to 262,144 elements, then rising onto the memory floor (1,578 GB/s at 2^28). The third limit: time per
   kernel >= a fixed cost. For the 0.5B step: 1,205 kernels x 0.87 us = 1.04 ms in a graph, x 2.63 us = 3.17 ms eager, against a
   0.59 ms memory floor; the 7B: 3.68 ms of launches against 8.40 ms of memory. CUDA graphs remove the CPU's part. Wrong idea:
   "a small op is cheap". Check: a 6 MB add, eager or graph? At scale: same CPU cost on an H100; serving engines capture graphs.
6. **Kernel fusion** (Q: how do you raise a memory-bound chain's intensity?). Worked: out = x + relu(h + bias) on 64 Mi elements:
   3 kernels, 939.5 MB, 606.5 us against 1 Triton kernel, 402.7 MB, 255.5 us, same result; at 896 elements in graphs 3.17 against
   1.01 us. Same FLOPs, fewer bytes and kernels. Code: the Triton kernel. Wrong idea: fusion reduces FLOPs. At scale: FlashAttention,
   torch.compile.

## Summary for later
"Count FLOPs per byte; the roof tells you which wall you hit." Six core ideas with one line each; formulas; the bench's numbers
(roofs, ridge, overhead); terms table; the zoom ladder with rungs 3 and 4 lit; what is still missing: the compute roof depends on
the number format (fp8 doubles it and halves the bytes): lesson 5 (coming).

## Advanced
A1 Roofline history and assumptions (Williams, Waterman and Patterson 2009); A2 the full sweep table (clocks, power, kernels);
A3 the 16-row kernel and the sawtooth past the bend; A4 the fp32 lanes roofline and its dip at 1,024 FMAs; A5 a roof per memory
level (the L2 roof from the add sweep; 1-row weights that fit in L2 do not reach it); A6 ridge points across chips with fp8 and
fp4, and the earlier page's M1 Pro numbers; A7 the three crossover numbers; A8 every decode batch of both guests against its
floor; A9 interview questions.

## Terms and symbols (where defined on this page)
FLOP, FLOP/s, byte, bf16, matmul and M, K, N (sec 1); arithmetic intensity, I (sec 1); minimum traffic (sec 1); elementwise (sec 1);
roofline, attainable FLOP/s, compute roof, memory roof, peak, bandwidth, log-log (sec 2); ridge point, memory-bound, compute-bound
(sec 3); decode, prefill, batch, KV cache (sec 4, recalled from lesson 0); kernel, launch, eager, CUDA graph, overhead, overhead-bound
(sec 5, recalled from lesson 0); fusion, Triton, intermediate (sec 6). Lesson-0/2/3 terms re-defined in a clause where used: L2,
DRAM, tensor core, lane, SM, clock, power cap, cuBLAS, tile.
