# Lesson 2 plan: Inside a GPU: SMs, warps and tensor cores (2026-12-18)

Course: `../../src/course.md` (row 2). World: `../../src/world/README.md`. Every number below is in `out/lesson_numbers.json`
(written by `lesson_numbers.py` from the world's `numbers.json` and `published.json` and this page's runs in `runs/`).

## Assumed from earlier lessons
- Lesson 0 (root): the token (one decode step of the 0.5B guest), the zoom ladder, "a model is limited by whichever of
  compute, memory or wires runs out first".
- Lesson 1 (not rebuilt yet; its course-plan row only): a clock (ticks per second), a FLOP, a multiply-add (FMA) = 2 FLOPs,
  peak = units x FLOPs per clock x clock, the CPU built for latency and the GPU for throughput, the same matmul on the 9950X
  (2,121 GFLOP/s on 8 cores) and the 5090 (104x faster).

## Opening
- Last lesson: peak = units x FLOPs per clock x clock; a GPU is many slow units. It could not say what those units are, how
  one matmul is split among them, or why the same chip gives very different speeds.
- The puzzle, measured on the bench (GPU 0, 5 repeats, clocks and power quoted): the 8192 matmul in bf16 runs at 220.7
  TFLOP/s (4.98 ms); the same matmul in fp32 on the same chip at 66.5 (3.3x slower); a 256 matmul at 7.6; a 4095 matmul at
  about 110 against 214 for 4096. Same chip, same arithmetic per element. Why?
- At the end: draw an SM, say what a warp is and why thousands of threads hide memory latency, say why tensor cores are
  faster than lanes, rebuild the 5090's peak, and predict when a matmul's shape wastes the GPU.
- Core ideas (6): the streaming multiprocessor (SM); threads, warps and SIMT; latency hiding; the tensor core; peak
  throughput rebuilt; tiles and waves.

## Sections
1. **The streaming multiprocessor (SM): what is the GPU made of?** Instance: GB202's 192 SM slots, 170 enabled in 11 GPCs;
   one SM = 4 quadrants (scheduler, 64 KiB registers, 32 fp32 lanes, 1 tensor core) + 128 KiB L1/shared. Counts: 21,760
   lanes, 680 tensor cores. Plain: the GPU is one small processor copied 170 times; a "CUDA core" is a lane. Slogan lands in
   section 4. Formula: lanes = SMs x lanes per SM. Wrong idea: "a CUDA core is a core". Check: how many lanes per quadrant.
   Visual: static SVG of the chip (170 of 192 SMs, L2, 16 GDDR7 controllers) and one SM opened. At scale: H100 SXM 132 of
   144 SMs, B200 148, MI300X 304 CUs.
2. **Threads, warps and SIMT: how does work reach the lanes?** Instance: cuBLAS's 8192 kernel (profiler): 8,192 blocks of
   128 threads (4 warps), each block one 128 x 64 output tile. Plain: a kernel's threads come in blocks (one block on one
   SM), blocks in warps of 32 that run one instruction together on a quadrant's 32 lanes. Divergence in one sentence (aside).
   Wrong idea: "each thread runs on its own core". Check: threads in the 8192 launch. Visual: grid -> block -> warps ->
   quadrants. At scale: AMD's wavefront is 64 threads on MI300X.
3. **Latency hiding: why does a GPU need thousands of threads?** Instance: one load from DRAM takes 323 ns = 955 cycles
   (world); the stepper (12 warp slots per scheduler on the 5090, bench latency): 2 warps 1.8%, 12 warps 10.8%, 12 warps x 16
   loads 100%; measured read bandwidth against warps (4 loads per thread: 4.8 GB/s per warp, saturates by 680 warps; 16 loads:
   16.6 GB/s per warp, saturates at 170). Little's law: 1,684 GB/s x 323 ns = 544 KB in flight (3.2 KB per SM). The cuBLAS
   8192 kernel runs 4 warps per SM (8% occupancy) and still reaches 96%: it keeps loads in flight with 3 shared-memory stages.
   Formula: bytes in flight = bandwidth x latency. Wrong idea: "fill every warp slot and latency is hidden". Check: predict
   warps needed at 8 KiB per warp. At scale: H100 0.91 MB in flight (stand-in latency).
4. **The tensor core: why is bf16 3.3 times faster than fp32 here?** Instance: fp32 66.5 TFLOP/s (2,250 MHz, 596 W) against
   bf16 220.7 (2,647 MHz, 602 W). One FFMA warp instruction = 32 multiply-adds; one mma.sync m16n8k16 = 2,048 (64x); per clock
   per SM: lanes 256 FLOPs, tensor cores 512 (bf16, FP32 accumulate). Lanes alone reach 109.3 TFLOP/s on pure FMAs (97%) but
   only 68% in a matmul: loads compete for the one issue slot per clock. Slogan: "Thousands of slow lanes, kept busy by
   switching warps, multiplied by tensor cores." Wrong idea: "tensor cores are just more lanes". At scale: H100 2,048
   multiply-adds per clock per SM = 16x its lanes; GeForce halves FP32-accumulate. Instruction families to Advanced.
5. **Peak throughput: where does 209.5 TFLOP/s come from?** Instance: 170 x 512 x 2.407 GHz = 209.5; at 2,647 MHz 230.4;
   measured 220.7 = 96%; fp32 170 x 256 x 2.407 = 104.8. Code form. Widget: format + clock slider. Wrong idea: "above the
   datasheet means the datasheet is wrong". At scale: H100 132 x 4,096 x 1.83 GHz = 989.5 (clock derived); sparse 1,979 trap.
6. **Tiles and waves: why do small and odd matmuls waste the GPU?** Instance: Triton fixed 128 x 128 tile, (M x 4096) @
   (4096 x 4096): 32 to 160 tiles all about 99 us, 192 tiles 197 us; 480 tiles 216.8 TFLOP/s, 512 tiles 176.8. cuBLAS 8192:
   8,192 tiles = 48.2 waves; 4096: 2,048 tiles = 12.05 waves -> 13; 256: 64 blocks on 170 SMs, 2.88 us kernel; 4095: align1
   Turing-era kernel, 1,153 us against 623. Wrong idea: "a bigger matmul is never slower per FLOP". At scale: H100 132 SMs,
   4096 x 4096 in 128 x 128 tiles = 7.76 waves -> 8.

## Summary for later
You can now; one sentence; slogan; formulas (lanes, peak, Little's law, waves); table of the four puzzle numbers and their
causes; the 6 core ideas; new terms; still broken: where the bytes come from and how fast each level delivers them (lesson 3).
Zoom ladder with rungs 2 and 4 lit.

## Advanced (old Reading, kept, each extends a lesson section)
A1 one H100 (3D hero, six-part table); A2 the SM across generations (3D, SM table, register file); A3 latency hiding on the
A100 and H100 (old scheduler numbers, Little's law, predict box, occupancy limits, the tile kernel's 19%); A4 divergence;
A5 the memory ladder inside the chip (Luo et al.); A6 tensor-core instructions across generations (mma.sync, wgmma,
tcgen05 animation, table, compile target) and feeding them (cp.async, TMA, clusters, TMEM); A7 AMD's MI-series; A8 moves to
lesson 11 (whole chip, photos, six-chip floorplans, formats per generation, consumer against datacenter, generation "why"
table); A9 checking your GPU, traps, interview rehearsal; A10 the earlier M1 Pro measurements.

## Terms and symbols (where shown, named, defined)
SM (s1 box), quadrant (s1), lane / CUDA core (s1), tensor core (s1 named, s4 defined), register file (s1), L1/shared
memory (s1), L2 (s1, clause), GPC (s1, clause), kernel (s2), thread (s2), block (s2), grid (s2), warp (s2 box), SIMT (s2),
divergence (s2 aside), scheduler / issue (s1 clause, s3), latency (s3), occupancy (s3 clause, linked), Little's law (s3),
bytes in flight (s3), FFMA (s4), mma.sync (s4), accumulate (s4), peak (s5), clock-corrected peak (s5), tile (s6), wave (s6),
tile quantisation (s6), wave quantisation (s6), alignment (s6). Letters: M, N, K for matmul dimensions (said once in s2).
