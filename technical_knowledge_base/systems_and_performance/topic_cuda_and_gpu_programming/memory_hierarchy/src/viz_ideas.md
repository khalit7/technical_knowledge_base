# Visual ideas: GPU memory hierarchy

What the text needs: the sector rule applied to patterns the parent does not cover (struct fields, misalignment, width); what the compiler turns memory code into; when registers become local memory; why asynchronous copies help; how to judge one kernel against the hardware.

## Built (score out of 10: teaching value, evidence, not duplicated)
1. **One warp, one load, before/after** (Reading s1; 9): three toggles on the same drawing scale (AoS/SoA, misaligned/aligned, 4-byte/16-byte), step by step with counters. Derived from the 32-byte rule, checked against the Python reference. Inspiration: the DeepSeek MLA explainer's before/after.
2. **Tile pipeline, 1 to 4 stages** (Reading s6; 8): one block's 8-tile loop on one time axis, so the stages visibly shorten the run. Illustrative latency/math inputs, labelled; the schedule is reference-checked.
3. **Register-cap sweep** (Reading s4; 8): real ptxas output for eight caps on three targets, with warps per SM by NVIDIA's allocation rule.
4. **Cache-operator table** (Reading s2; 7): intrinsic, PTX, quoted meaning, real SASS on three targets.
5. **Measured M1 roofline with real kernels placed** (Reading s8; 8) plus a calculator (H100, A100, RTX 5090, M1 measured).
6. **Measured bars**: AoS/SoA, widths, threadgroup strides, local-memory histogram (6 each).
7. **Access lab tab** (8): any global pattern -> sectors, any shared pattern (strided or a 32 x 32 column with plain/padded/XOR layout) -> per-bank passes.
8. **Memory instructions tab** (7): every kernel's ptxas report and memory instructions per target, with its source.

## Rejected
- Re-doing the stride sweep, the 32 x 32 transpose, the occupancy calculator, latency hiding and the tiling animation: the parent's GPU simulator has them (linked).
- A constant-memory measurement on the M1: MLX passes kernel buffers in Metal's device address space; a program-scope constant table behaved differently (slower even for uniform reads) and did not isolate NVIDIA's broadcast/serialise rule. Dropped, said on the page.
- An L2 persistence demo: needs an NVIDIA GPU; code and rules quoted instead.
- A pinned-vs-pageable transfer benchmark: the M1 has no host-device copy (unified memory); the contrast is stated instead.
- An 8-byte shared-memory pass model: the current guide does not document the split; the lab shows only the bank-load floor and says so.

## What the methodology lacked
A rule for "compiler output as evidence": real SASS is exact for what instructions exist, but says nothing about timing; the page labels it "compiled here" and never infers speed from it alone.

## 2026-10-23 rebuild
- Built: **hero ladder** (static annotated diagram: rungs, sizes, latencies, SASS); **launch order and L2 reuse** (toggle-compare, 90 against 54 blocks, Triton tutorial's numbers derived).
- Moved inline: the Access lab's global widget (section 1) and shared-memory widget (section 4); the root's tiling before/after animation (section 3), since this page owns tiling.
- Moved to a closed block: the M1 roofline and calculator (the roofline is owned by Performance math and the hardware root's Roofline lab).
- Rejected: a separate stride stepper (the global widget plus the measured stride bars already show it); a new hero animation (the ladder is a structure: static).

## 2026-11-10 layout rollout (split layout, 3D stages v2)
- Built, 3D (renderer v2, `25_js_s3.js`): **Fig. 1 the ladder** (`40_js_sc_hero.js`: plates as wide as the log of capacity, five steps, flows for the climb; replaces the static 2D hero, `29_js_rd_hero.js`, deleted); **Fig. 2 one warp's load** (`41_js_sc_load.js`: 32 lanes over 1 KB of sectors from `MHM.sectors`, moved against used as columns; replaces the 2D before/after warp animation); **Fig. 3 tiling** (`42_js_sc_tile.js`: fetch-count bars on A and B, shared-memory plates, reuse flows; replaces the 2D tile animation, keeps the real-size selector); **Fig. 4 banks** (`43_js_sc_bank.js`: 32 bank columns, conflicts as towers from `MHM.banks`); **Fig. 5 asynchronous copies** (`44_js_sc_async.js`: 1 to 4 shared-memory buffers, totals from `MHM.pipeline`).
- Kept 2D: the global and bank pattern widgets (reader-driven tools), the measured bars, the register-cap chart (bars against a cap), the launch-order toggle (a flat grid), the tile-loop timeline (a timeline reads best flat; now a widget that opens on its finished schedule), SASS listings, tables, the roofline (log axes) and the Memory instructions tab (a reader-driven browser).
- Rejected: a 3D register-file scene (registers and spills are compiler output and a bar chart says it); 3D for constant and host memory (no spatial structure the text does not already state); a photo of an HBM package (the physical memory belongs to Memory technology and GPU architecture, which own it).
- Dropped: the two predict boxes whose answers Figs. 2 and 4 now show on screen.

## Lesson 7, Reading memory (2026-12-27)
Built: the matrix with the thread that adds each weight (opening); the way of a number with three doors, and small copies of it with a door lit in sections 3, 4 and 6 (1); stepper, one line of 32 numbers read with five strides (2); live box, one read of a warp for 4 settings of columns, shape and stride, each checked against the card's counter (3); stepper, warp 0 in both sums, turn by turn, all 32 lanes, with the two bills (4); one piece and the eight thread blocks that fetch it (lesson 2's question); strips, packed against separate for a kernel that needs only x (5); chart, how many times as long against size, with where the bytes came from (6); chart, look-ups against the width of a row (7).
Rejected: 3D for lines and pieces (they lie on one line, depth says nothing); a drawing for `.contiguous()` (the strides in the output say it in four numbers); an animation of the memory chips' open rows (not measured here, the hardware course owns it).
The figures of the page of October 2026 stay in Advanced.
