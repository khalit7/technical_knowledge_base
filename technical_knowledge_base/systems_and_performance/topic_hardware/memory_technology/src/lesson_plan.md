# Lesson 3 plan: Memory: the hierarchy from registers to DRAM (2026-12-18)

Course: `../../src/course.md` (row 3). World: `../../src/world/README.md`. Every number below is in `out/l3_numbers.json`
(written by `lesson_numbers.py` from the world's `numbers.json`, `runs/memory.json` and `published.json`, and this page's
runs in `runs/`, made by `bench/m_l3.py` under the bench lock, owner hw-l3).

## Assumed from earlier lessons
- Lesson 0 (root): the bench, the token (one decode step of the 0.5B guest, 988 MB of bf16 weights), bandwidth (bytes per
  second), the memory floor (bytes / bandwidth: 0.59 ms at 1,684 GB/s), DRAM and the L2 named, the zoom ladder.
- Lesson 1 (coming; course-plan row only): clock, FLOP, multiply-add, peak = units x FLOPs per clock x clock.
- Lesson 2 (published): the SM (170, quadrants, 256 KiB registers and 128 KiB L1/shared per SM), warps, the L2 named as the
  second cache level, latency (323 ns DRAM, 955 clocks), latency hiding and Little's law (bytes in flight = bandwidth x
  latency), tiles reused from shared memory. This lesson links lesson 2 for those and does not re-teach them.

## Opening
- Last lesson: 170 SMs, warps, tensor cores; latency hidden by keeping bytes in flight. It took the 323 ns wait as given.
- The puzzle, measured on the bench (GPU 0; table with clocks): a 64 MiB buffer read over and over at 7,122 GB/s, a
  256 MiB buffer at 1,701 (4.2x slower, same kernel); one load waiting on the previous: 17 ns, 128 ns or 323 ns depending
  only on the buffer's size; 4-byte reads at random places deliver 70 GB/s, 23 times less than reading in order. And the
  token's 988 MB of weights are read from the slowest level every step. Datacenter GPUs pay for HBM: an H100 reads 3.35
  TB/s. Where do the bytes live, how fast does each level deliver them, and why HBM?
- Core ideas (7): the memory hierarchy; caches and the working set; SRAM and DRAM; DRAM rows and banks; memory bandwidth;
  HBM; energy per bit.

## Sections
1. **The memory hierarchy: where do the bytes live?** Instance: registers 256 KiB per SM (42.5 MiB), L1/shared 128 KiB per
   SM (21.25 MiB), L2 96 MiB, DRAM 32 GB; pointer chase: 17 ns (50 clocks) up to 64 KiB, 128 ns (378) from 256 KiB to 48 MiB,
   323 ns (955) from 128 MiB; 96 KiB 65 ns; 64 to 112 MiB transition. Formula: a chain of n dependent loads takes n x latency.
   Slogan: "Close memory is small and fast; big memory is far and slow." Wrong idea: "a GPU's memory is its 32 GB". Check:
   how many L2 round trips fit in one DRAM round trip (2.5). Visual: the ladder (static) and the staircase (sizePlot).
   At scale: H100 50 MB L2, 80 GB HBM3; Luo et al. H800 latencies in cycles.
2. **Caches and the working set: why does reading slow 4.2 times past 96 MiB?** Cache, hit, miss, line and sector, working
   set, reuse. Instance: world sweep (7,122 GB/s to 96 MiB, 6.1 TB/s at 104, 4.4 at 112, 2.45 at 128, 1,701 from 256) and
   this page's L1 sweep (38.3 to 40.9 TB/s up to 96 KiB per SM; 7.34 to 7.60 TB/s at 192 to 512 KiB per SM; 1,717 GB/s at
   1 MiB per SM). The token: 988 MB = 9.8 times the L2, each weight used once per step: every step from DRAM. Wrong idea:
   "a cache makes everything faster". Check: the 8192 matmul's 384 MiB of operands run at 96% of peak: why? (reuse,
   lesson 2's tiles). Aside: why the cliff is not a vertical step (a cyclic sweep against a cache's replacement).
   At scale: the same holds on an H100 (50 MB L2) for a 16 GB model.
3. **SRAM and DRAM: why is the close memory so small?** 6T cell against 1T1C; the bench's on-chip SRAM 159.75 MiB (167.5 MB)
   against 32 GB (191 times); 128 MiB L2 cells of full GB202 = 6.4 billion transistors, 7% of 92.2 billion; 32 GB = 256
   billion cells, 2.8 times the GPU's transistors, on 16 chips of 2 GB; refresh. Wrong idea: "just add more cache". Check:
   what share of the L2's transistors... At scale: H100 119 MB on chip, 0.15% of its HBM; Cerebras WSE-3 44 GB of SRAM on a
   wafer (lesson 10).
4. **DRAM rows and banks: why are small scattered reads slow?** Row, row buffer, activate, precharge, bank, burst; the
   bank animation (illustrative timings: 60, 690, 90 ns). Bench run: useful GB/s 70 (4 B), 140, 279, 553 (32 B), 1,092
   (64 B), 1,643 (128 B), 1,616 (4 KiB); sequential 1,600. About 17.5 billion accesses per second up to 64 B. Formula:
   useful bandwidth = accesses per second x bytes per access, up to the sequential rate. Wrong idea: "reading 4 bytes costs
   4 bytes". Check: one row of the token's embedding table (896 x 2 bytes = 1,792 B). At scale: paged KV cache blocks
   (serving topic).
5. **Memory bandwidth: where does 1,792 GB/s come from?** bus width x data rate per pin / 8 = 512 x 28 / 8; 16 chips of 32
   bits; measured read 1,684 (94%), copy 1,531 (85%). Code form. Wrong idea: "the datasheet number is what you get". Check:
   the token's weights at 1,792 and 1,684 GB/s (0.55 and 0.59 ms). At scale: H100 5,120 wires at 5.23 Gb/s.
6. **HBM: why do datacenter GPUs stack their memory?** Stacks of DRAM dies, TSVs, base die, 1,024 (2,048 in HBM4) wires per
   stack, interposer. 3D stage (HBM3 on H100 against GDDR7 on the bench), P100 photo. H100 3.35 TB/s (1.9 times the bench),
   B200 8 TB/s 180 GB, Rubin 19.2 TB/s (announced 22) 288 GB with 8 stacks of HBM4 (9.4 Gb/s per pin, calculated).
   Wrong idea: "HBM uses faster memory cells". Check: pin rate for H100. At scale: MI355X 288 GB at 8 TB/s.
7. **Energy per bit: why moving a byte costs more than computing with it.** Bench, 8 s runs: DRAM stream 401 W at 1,686 GB/s
   (238 pJ per byte delivered), L2 475 W at 6,861 GB/s (69), L1 484 W at 40.5 TB/s (12); 8192 matmul 600 W at 221.1 TFLOP/s
   (2.7 pJ per FLOP): a DRAM byte costs the board as much as 88 FLOPs. Published: Horowitz 640 pJ vs 3.7 pJ (45 nm);
   HBM2 3.92 pJ/bit against GDDR5 14. Wrong idea: "a GPU's power goes into its arithmetic". At scale: H100 at 3.35 TB/s
   105 W at HBM2's cost; Rubin 19.2 TB/s 602 W.

## Close: where the token's bytes live
988 MB of weights in DRAM, 9.8 times the L2, each used once per step: the floor 0.59 ms is set by DRAM bandwidth. The graphed
step takes 2.40 ms. Is it waiting on bytes or on math? Lesson 4 (coming), the roofline.

## Summary for later
You can now; one sentence; slogan; formulas; the bench's ladder table; the 7 ideas; terms; zoom ladder rung "GPU memory".

## Advanced (old Reading, kept, each section names the lesson section it extends)
A1 the ladder below DRAM (H100 server 3D hero, reference table); A2 the memory wall and generations; A3 the DRAM array in
detail, the M1 random blocks, energy per operation; A4 SRAM and the cache ladder on the M1 Pro (replaced by the bench) and on
NVIDIA (Luo), SRAM-only machines; A5 packaging detail (HBM/GDDR7/LPDDR cards, generations table, spec-sheet arithmetic);
A6 capacity against bandwidth, tiers, CXL; A7 decode bound (lesson 4 owns it); A8 offload (serving and LLM lesson 5 own it);
A9 supply, mistakes, interview, symptoms.

## Terms and symbols
memory hierarchy (s1 box), level (s1), register (s1, lesson 2), L1/shared memory (s1), L2 (s1), DRAM (s1, s3), latency (s1),
pointer chase (s1), cycle/clock (s1), cache (s2 box), hit, miss (s2), cache line, sector (s2), working set (s2), reuse (s2),
SRAM (s3 box), transistor, capacitor (s3), refresh (s3), row, row buffer, activate, precharge, bank, burst (s4), access (s4),
bandwidth (s5, lesson 0), bus, pin, data rate (s5), GDDR7 (s5), HBM, stack, TSV, interposer, base die (s6), energy per bit,
pJ (s7). Letters: no M, N, K, B used as names; KB/KiB and MB/MiB defined once (s1).
