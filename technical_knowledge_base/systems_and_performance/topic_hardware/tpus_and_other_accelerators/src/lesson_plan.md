# Lesson 10 plan: TPUs and other accelerators: systolic arrays to wafer-scale

Course: hardware (`../../src/course.md`, row 10). World: the bench (two RTX 5090s, GPU 0), the token (one decode step of Qwen2.5-0.5B-Instruct, the 0.5B guest), the 8192 matmul. Letters M, K, N (matmul), R (array side).
Numbers: `recompute.py` key `L` (written into the page as `window.L10` by `build.sh`), the world's `numbers.json` and `published.json`, sources in `inputs/`.

## Opening (l10-top)
Last lessons: every chip a GPU (SMs, lanes, tensor cores; DRAM through caches; the token memory-bound). Puzzle table: the bench measured (8192 matmul 220.7 TFLOP/s; token 2.40 ms against a 0.59 ms floor) beside TPU v5p (459 TFLOP/s, 8,960 chips), Groq 3 LPU (500 MB SRAM, 256 per rack), Cerebras WSE-3 (44 GB SRAM, 21 PB/s). Question: why so different, what does each give up, would any run the token faster?

## Core ideas (one section each; question, definition box, instance, statement, formula, slogan, wrong idea, optional check, At scale, recap)
1. **The systolic array** (l10-sys). Q: fetch each number fewer times? Instance: 5x4 by 4x4 on a 4x4 array vs 16 lanes (Figure 1, simulator case 0): 15 cycles/36 reads vs 8/160. At scale: 8192 matmul on 128x128, 4,096 tiles, 0.0079 reads per MAC (252x fewer). Formula K + (M+K+N-2); 1/R + 1/M. Slogan "Fetch each number once, then pass it along." Wrong: "more MACs per cycle". At scale: TPU v1, v5p.
2. **Array utilisation** (l10-util). Model stated first (tiled, double-buffered, one weight row per cycle, TPU v1 assumption). Token gate projection 896 x 4,864 at batch 1: 0.77% (8: 6.2, 64: 49.4, 128: 98.9); bench 1-row 0.7% for a different reason; padding 896 on 256 = 87.5%, K=N=130 26%; CACM 2020 128 vs 256. Figure 2 shapes card.
3. **Scratchpad memory and compiler scheduling** (l10-tpu). TensorCore (MXU, VPU, VMEM, scalar unit), HBM, XLA plans copies; peak = cores x arrays x R^2 x MACs/cell/cycle x 2 x clock (v5p implied 1.75 GHz; TPU7x 2 MACs/cell at 2.2 GHz = 2,307). Trainium2 NeuronCore (Figure 4), photo (Figure 3). Cost: static shapes. SparseCore in an aside.
4. **The torus interconnect** (l10-pod). ICI, cubes, OCS, pods; Figure 5 stage with the guest's 988 MB of gradients: 11.0 ms one axis, 3.7 three axes, 22.0 open slice; bench 74.0 ms, H100 2.2 ms (lesson 8). Why 2V/W_axis (and 8.2 ms exact ring). Ironwood 1.77 PB decimal = 1.90 PB (1.69 PiB) from GiB.
5. **AMD Instinct** (l10-amd). Lesson 2 terms mapped (CU, wavefront 64, matrix core, LDS, XCDs, Infinity Cache); 1,307.4 and 2,516.6 TFLOP/s; 8-GPU full mesh counted each way: 448 (64 per pair) and 537.6 (76.8); AMD's both-way figures said once. Figure 6.
6. **Deterministic execution** (l10-groq). TSP, LPX (256 LPUs, 500 MB, 150 TB/s, 128 GB SRAM + 12 TB DDR5: not SRAM-only). Token as a model: 2 LPUs, 6.6 us with the layers split (7.3 with 2 hops; each layer split 3.3 us but about 20 with hops) against 588 us; 70B needs 283. Figure 7 chips-to-hold.
7. **Wafer-scale integration** (l10-wafer). Reticle 858 mm^2, defects, 970k/900k cores, weight streaming (Figure 8). Token floor 47 ns as a model.
- Briefly (not a core idea): Gaudi output-stationary, dataflow chips, FPGAs, NPUs.
8. **The specialisation trade** (l10-trade). One comparison on the token by memory floor, labelled a model (Figure 9, table): HBM chips 124 to 358 us, bench 588; SRAM 6.6 us, 47 ns. Ridges 131 / 166 / 313; batch-1 decode ~1 FLOP/byte. Trade table. Slogan from the course plan: "Specialise the data path; pay in flexibility."

## Summary (l10-sum)
Core ideas with slogans, puzzle table answered, formulas, terms, still open, Next: lesson 11 (coming). Figures 10 (zoom ladder) and 11 (memory per chip, chips per fabric).

## Advanced (t-adv)
A1 side by side; A2 Horowitz table, TPU v1 quote, old running example; A3 TPU internals, peaks by generation (v6e still open, TPU7x reconciled), generations table, v5p 95/96 GiB; A4 slice builder and rules, ICI 180 vs 200; A5 AMD chiplets, Helios, software; A6 Trainium; A7 Groq and Cerebras; A8 Gaudi, SambaNova, Etched, in-house; A9 what each machine changes in your code.

## Terms
`terms.json` (60 terms), checked by `html_utils/term_order.py`.
