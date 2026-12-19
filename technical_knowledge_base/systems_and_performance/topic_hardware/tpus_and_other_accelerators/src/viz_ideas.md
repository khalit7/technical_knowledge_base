# Visualisation ideas: TPUs and other accelerators

The question the page keeps returning to: **how many times is each operand fetched per multiply-add, and what does each design give up to make that number small?** Scored 0 to 2 on the Methodology's questions (parameter to move; reproduces a published figure (x2); computable from public data (x2); shows what a sentence cannot; corrects a misconception; measures the central question; absent elsewhere; animation against the method it replaced), minus build cost.

## Built
| # | Idea | Placement | Score | Data and checks |
|---|---|---|---|---|
| 1 | **One 5x4 by 4x4 matmul through a 4x4 weight-stationary systolic array, against 16 scalar lanes (before/after)**: cells to scale, skewed input queue, partial sums per cell, outputs leaving the bottom; counters for cycles, multiply-adds, storage reads, neighbour hand-offs, utilisation; play/pause/step/scrub/speed, on-screen only, paused under reduced motion | Reading s1 | 15 | Cycle-level simulator `sim/systolic.py`, ported to `parts/22_js_sys_core.js`; 7 shapes checked against the exact product and M+K+N-2; JS = Python on all (check_sim.mjs). Energy framing from Horowitz ISSCC 2014 (labelled illustrative) |
| 2 | **Systolic array lab**: any M, K, N and array side; utilisation, tiles, padding share, reads per multiply-add; sweeps (K = N padding sawtooth; M batch knee) for 128 and 256 arrays; any small tile simulated cycle by cycle with a correctness check | Own tab | 13 | Tiled model with double-buffered weights shifted one row per cycle (TPU v1's 256-cycle tile load); assumption labelled |
| 3 | **Peak reproduced from the arrays**: cores x MXUs x side^2 x 2 x clock for v1 to v6e | Reading s2 table | 12 | Reproduces v1-v5e independently within 0.3% (CACM 2020, TPU v4 paper, Cloud docs, scaling book); v5p needs 1.75 GHz (unpublished); v6e needs 3.5 GHz with the docs' 2 MXUs of 256: shown as not reconciling |
| 4 | **Hops on an 8x8 slice, torus against mesh**: click a chip, see hop counts; farthest and average | Reading s4 | 9 | Exact shortest paths |
| 5 | **Pod builder**: v4 / v5p / TPU7x, X x Y x Z slice; cubes, hosts, optical links, wraparound per axis, diameter, bisection links, all-reduce time over chosen axes; layer-by-layer picture | Own tab | 11 | Scaling book rules (wraparound only for whole cubes; 2V / sum W; 1 us per hop), TPU v4 paper (96 optical links per cube); default reproduces the Reading's 0.178 s |
| 6 | **Chips needed to hold the weights** (Llama 3.1 8B/70B/405B, bf16 or 8-bit) for Groq TSP, Groq 3 LPU, WSE-3, H100, B200, MI355X, TPU7x | Reading s7 | 11 | HF safetensors parameter counts; reproduces Cerebras's "70B models fit on as few as four systems" independently (141.1 GB / 44 GB -> 4) |
| 7 | Predict-then-reveal: fetches per weight (8,192), QK^T head-dim 128 on a 256 array (half) | Reading | 7 | Derived |

## Rebuild of 2026-10-23 (teaching contract)
| # | Idea | Placement | Data and checks |
|---|---|---|---|
| 8 | **Hero: memory per chip (log, HBM against SRAM, Llama 3.1 70B bf16 marked) beside chips per fast fabric (log)** for B200, TPU7x, MI355X, Trainium2, Gaudi 3, Groq 3 LPU, WSE-3 | Reading top | Numbers quoted in sections 3 to 9; GiB conversions in recompute.py; check_ui logs the page's values |
| 9 | **AMD 8-GPU board against an NVSwitch board** (toggle: all-reduce uses 7 links, one copy uses 1) | Reading s5 | CDNA 3 and 4 white papers' link rates; 28 links derived |
| 10 | **Cerebras weight streaming**, static annotated diagram (was rejected as an animation: no timings) | Reading s8 | Cerebras training docs; nothing drawn to scale |
| 11 | **Photos**: TPU v4 package and board (s2), eight racks of a v4 pod (s4), CC BY 4.0 | Reading | img/CREDITS.md |
| moved | Systolic array lab (#2) and Pod builder (#5) | from own tabs into Reading s1 and s4 | each explained one mechanism; the cycle-by-cycle simulator is a closed block |

Rejected in the rebuild: a Gaudi output-stationary animation (section 1's weight-stationary animation already shows the systolic idea; one sentence names the difference); a SambaNova dataflow animation (no published schedule); photos of Cerebras, Groq, AMD or Trainium hardware (none openly licensed on Wikimedia Commons).

## Rejected
- **Output-stationary and row-stationary dataflow toggles** (Eyeriss): would teach dataflow taxonomy but the page's chips are all weight-stationary per their docs; adds a second mechanism with no published figure to reproduce.
- **A TPU-vs-GPU spec comparison tab**: the root's Chip atlas already holds every chip, dense and sparse, with prices; linked instead.
- **Twisted-torus bandwidth calculator**: the TPU v4 paper gives measured all-to-all gains only as bars in Figure 6; no formula or printed values to reproduce.
- **Measured run on the M1 GPU**: nothing on this page has an M1 analogue that teaches TPU, Trainium, Groq or Cerebras behaviour; the systolic array is simulated and validated instead. Measured rooflines are the root's Roofline lab.
- **Cerebras weight-streaming animation**: tempting, but the docs give no timing or bandwidth numbers to draw to scale; explained in prose.
- **Groq deterministic-schedule animation**: no published schedule to draw from; prose only.
- **Price-per-FLOP tab**: a pattern Khalid removed elsewhere; the root's Reading s9 covers prices.

## What the Methodology lacked for this page
A rule for vendor documents that disagree with themselves (TPU v6e MXU count, Trainium3 link bandwidth, Trainium2 peak): shown as boxes with the arithmetic, never resolved silently.

## 2026-11-12 rollout (renderer v2)
- **Built**: Fig. 2, the systolic array as an upright 4 x 4 wall of cells with glass weight tiles, inputs flowing right and partial sums down, results dropping to the floor as bars, against 16 scalar lanes pulling operands from a register file (mode switch); Fig. 3, a 4 x 4 x 4 TPU cube with its rings and the pod of 144 cubes; Fig. 4, the WSE-3, an H100 die and Groq's first chip to scale, a patch of cores routed around a dead one, weight streaming and four wafers serving 70B. They replace the 2D systolic animation and the 2D weight-streaming diagram (the "Cerebras weight-streaming animation" rejected above is now built, schematic and labelled so, since it is the structure, not the timing, that teaches).
- **Rejected**: a Trainium chip in 3D (no die layout or area in the page's sources); a 3D hero (log scales); a TensorCore data path (HBM, VMEM, MXU) in 3D, which belongs to TPU programming and performance; a 3D AMD board, already Fig. 2 of Interconnects and scaling.

**2026-11-16**: built a static 2D NeuronCore data-path diagram for section 6 (HBM, SBUF, tensor engine, PSUM, scalar and vector engines; five numbered paths of one matmul), sourced from the NKI architecture guides. A logical diagram needs no die layout, unlike the rejected 3D chip; static rather than animated because the point is which paths exist, not a change over time.

## Lesson 10 rebuild (2026-12-18)
- Built: Figure 9, the token's memory floor on each design, a 2D log bar chart (static diagram: the comparison is the point, nothing moves); Figure 10, the course's zoom ladder from `world_draw.js`, this lesson's rungs highlighted. Reused: Figures 1, 5, 8 (3D stages), 2 (shapes card, now on the course's shapes), 3, 4, 6, 7, 11.
- Rejected: an animated token "racing" across designs (the floors are a model, and motion would suggest measured times); a 3D pod for section 8 (depth carries nothing there).
