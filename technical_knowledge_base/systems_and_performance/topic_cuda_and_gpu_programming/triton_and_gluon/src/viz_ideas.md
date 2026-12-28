# Visual ideas: Triton: think in tiles

## Lesson 18 (2026-12-28)

Built: who writes what (table drawing, Start); **program 1 of 3 in six steps** (animation, 1); 1,000 numbers in four tiles (2); the last tile with and without the mask (3); start against bytes for 1 to 16 rows, and one row or eight in a frame (4); one program of the matmul on A, B and the result, and the bits of 0.7 (5); which warp holds which scores (6); one slow number holds its tile (7); live box: rows for each program (Try it). All drawn from `50_js_tt_data.js` or from sums in the text. After review round 2: the largest score of a real row on its way from two warps through shared memory, five numbered stages (6, `tt-path`).

Not built: a 3D stage for the matmul's tile (depth would say nothing that the flat one does not; the Advanced tab has one); a drawing of the table in section 8.

## The older page (now the Advanced tab; "Reading sN" below is its section N)

What the text needs to be understood: (1) what "a program over blocks" becomes in threads and instructions, (2) why tile order matters, (3) what num_warps and num_stages cost, (4) what the compiler's stages and passes do, (5) what a layout is, (6) that the same source becomes different machine code per GPU. Constraint: no GPU, so no timings; every visual is built from real compiled output, the interpreter, or arithmetic reproduced in `code/recompute.py`.

## Built (score = teaches / real data / not elsewhere in the KB, each 1 to 3)

| # | Visual | Where | Score | Data |
|---|---|---|---|---|
| 1 | **Vector add through the passes** (before/after animation, 6 steps, 3 modes: aligned n = 992, aligned n = 1,000, no hints): 1,024 elements as 8 x 128 cells coloured by warp, the layout before and after convert-triton-to-tritongpu, coalesce, remove-layout-conversions, then the SASS and the mask | Reading s1 | 3/3/3 | `out/passes.json` snapshots, `out/compile.json` SASS counts for `vadd`, `vadd_n1000`, `vadd_nohints` |
| 2 | **Grouped against row-major program order** (before/after animation, 81 steps on 9 x 9 tiles, counters of A and B tiles needed) | Reading s3 | 3/2/3 | reproduces tutorial 03's 90 against 54 by construction; `recompute.py` `grouped_seq` checked against the page's function (`check/check_js.mjs`, 162/162) |
| 3 | **Register cliff grid** (softmax BLOCK x num_warps: registers and stack) | Reading s2 | 3/3/3 | 28 compiles for sm_90a |
| 4 | **One tl.dot, six instructions** table | Reading s3 | 3/3/2 | compiled for sm_80, sm_90a, sm_100a, sm_120, gfx942, gfx950 |
| 5 | **Shared memory against num_stages** chart with per-GPU limits | Reading s5 | 3/3/3 | 24 compiles; the buffer rule reproduces every point exactly (`recompute.py` asserts residual 0 to 16 B) |
| 6 | **Pass strip** (73 passes, click for what each did to this kernel, three kernels) | Reading s7 | 3/3/3 | `MLIR_ENABLE_DUMP=1` dumps |
| 7 | **Before/after IR for accelerate-matmul and pipeline** | Reading s7 | 3/3/3 | the same dumps |
| 8 | **Compiler stages** tab: 4 kernels x 6 targets x 6 stages | tab | 2/3/2 | `out/ir/` excerpts |
| 9 | **Config explorer** tab: tutorial 03's 16 configurations and two sweeps x 4 GPUs, occupancy, launchability, a shared-memory predictor | tab | 3/3/3 | 108 compiles; occupancy port checked 136/136 against `recompute.py` |
| 10 | **Layout explorer** tab: any blocked layout drawn, linear-layout bases | tab | 3/3/3 | JS bases equal Triton 3.8.0's `to_linear_layout` on 8/8 layouts; reproduces Gluon tutorial 02's printed table |
| 11 | Gluon tutorial 02 table recompiled (instruction widths per R next to the tutorial's GB200 throughput) | Reading s10 | 2/3/3 | `out/gluon.json`; `inputs/gluon_tutorial02_published.json` |
| 12 | Real Inductor-generated Triton (pointwise, persistent-reduction softmax, wrapper calling extern mm) | Reading s9 | 3/3/2 | `out/inductor/` |

## Rejected
- A software-pipelining timeline animation: the memory hierarchy sibling already animates a 1-to-4-stage pipeline; linked instead, and this page shows what the compiler allocates for it (chart 5, IR 7).
- An online-softmax animation for attention: the parent's Kernel lab has it and Writing kernels derives it; linked.
- Throughput charts for configurations or layouts: no GPU; any chart would be invented. The tutorial's published GB200 numbers are shown as a labelled column only.
- A Triton-vs-CUDA line-count comparison for attention: the CUDA version is being written in parallel on Writing kernels; the root already shows one softmax data point.
- Running Triton on the M1 GPU: Triton has no Metal back end; the interpreter runs on the CPU only.

## What the methodology lacked
A rule for "compiled but not run" evidence: this page needed a fifth evidence class beside measured, published, derived and not run. Used: "compiled here" (real compiler output for a GPU that is not present), with its own colour.

## Added 2026-10-23 (teaching-contract rebuild)
| # | Visual | Where | Kind | Data |
|---|---|---|---|---|
| 13 | Hero: source, compiler decisions at TTGIR, instruction per target | Reading top | static annotated diagram | `TGD.exp.mma_per_kstep` |
| 14 | Causal tile grid (visited, masked diagonal, skipped) | Reading s4 | static diagram | n_b = 8 illustrative; 8,192 fraction from `TGD.exp.causal_tiles_8192_128` |
| 15 | Autotuning stepper over tutorial 03's 16 configurations on sm_90a | Reading s6 | stepper (process) | `TGD.sweep` mm_* rows, 227 KB limit; timing from do_bench defaults (derived) |
Moved: Layout explorer (10) from its tab into Reading s8.

## Added 2026-11-12 (the 2026-11-06 rollout: split layout, 3D stages v2)
| # | Visual | Where | Kind | Data |
|---|---|---|---|---|
| 16 | Fig. 1, one program, one tile: C as 9 x 9 programs, A and B as glass walls, the K loop flowing into the accumulator, the sm_90a decisions, six targets' instructions per K step | Reading top (replaces 13) | 3D stage, 5 steps | illustrative 1,152-cube matmul; `TGD.main` matmul.sm_90a, `TGD.exp.mma_per_kstep` |
| 17 | Fig. 2, the autotuner: 16 configurations as slabs (tile footprint, shared-memory height), the 227 KB plane, timing, cache | Reading s6 (replaces 15) | 3D stage, 7 steps | `TGD.sweep` mm_* sm_90a, `TG_ARCH`; do_bench defaults (derived) |
| 18 | Fig. 3, one operation down the compiler: six glass plates (depth from line counts), tl.dot flowing down; Gluon mode with no TTIR | Reading s7 (replaces the stage boxes) | 3D stage, 6 + 4 steps | `TGD.main`, `TGD.ir`, `TGD.gluon` |
Changed: the vector-add and grouped-order animations now play once in view, explained by step lists (three and one); grouped order plays in six stretches (1, 3, 9, 18, 27, 81 programs) instead of 81 one-program frames.

Kept 2D, and why: the vector add's 1,024 elements by warp (a flat grid of cells is the clearest picture of who owns what; depth would hide cells), grouped order (a counting picture of two flat matrices), the register-cliff grid and every table (numbers read row by row), the causal tile triangle (flat by nature), the num_stages chart (a line chart against limits), the pass strip and the IR before/after (text), the Layout explorer (a reader-driven tool on a 2D tensor). Rejected: an autotuner stage "with measured times" (no GPU, so no times exist; the winner is left blank), a 3D vector add (the hero already shows a program owning a block).
