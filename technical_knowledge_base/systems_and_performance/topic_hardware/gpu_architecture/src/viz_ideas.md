# GPU architecture: visual ideas (built and rejected)

Central question: for one matmul tile of a training step, what keeps the tensor cores waiting, and what did each NVIDIA generation add to stop it? Scores 0 to 2 per question (parameter to move, reproduces a published or measured figure x2, computable from public data x2, shows what a sentence cannot, corrects a misconception, measures the central question, absent from the parent and the CUDA topic, animatable before/after), minus build cost.

## Built
| # | Visual | Where | Score | Data and formulas | Notes |
|---|---|---|---|---|---|
| GA1 | **One tile through mma.sync, wgmma and tcgen05** (before/after animation, 6 steps per generation; counters: matrix instructions, copy instructions, where accumulators live, SM clocks) | Reading s7 | 15 | PTX ISA 9.4 shapes: (128/m)(128/n)(64/k) = 512, 8, 4; 2,048 cp.async of 16 B vs 2 TMA; accumulators 64 KB = 128 registers per thread vs 128 of 512 TMEM columns; clocks at 1,024 (A100 blog) and 2,048 (Hopper blog, "2x") FMAs per SM per clock; none for Blackwell (not published) | Required before/after. Checked by check_page.mjs against window.GA |
| GA2 | **One quadrant's scheduler: 2 warps, 16 warps, 16 warps with 4 loads in flight** (Gantt animation, 21 steps of 100 cycles) | Reading s3 | 14 | Latency 466 cycles (Luo et al. Table IV, A100); greedy-then-oldest scheduler (literature policy, labelled); Python reference hide_sim; steady utilisation 3.6%, 34%, 100%; bound W(n+C)/(n+C+L) | Corrects "max occupancy hides latency": 16 warps still idle 2/3 of the time without memory-level parallelism |
| GA3 | SM per generation (A100, H100, B200/B300, RTX 5090), drawn from counts | Reading s2 | 9 | Ampere, Hopper, Blackwell Ultra blogs; RTX whitepaper; CUDA guide | Static with a toggle |
| GA4 | Divergence bars, divergent vs uniform, K = 1..32 | Reading s5 | 12 | Measured on M1 Pro GPU (3 runs) | Corrects "divergence halves throughput" |
| GA5 | Formats per generation heat table (TFLOPS or ratio to BF16) | Reading s10 | 10 | Vendor pages via FACTS.md | Shows the halving ladder and where B300 and Rubin break it |
| GA6 | **Chip floorplans**: dies, GPCs, enabled/disabled SMs, L2, HBM sites or GDDR controllers from published counts, two chips compared with differing cells highlighted | Tab | 10 | Ampere/Hopper blogs, RTX whitepaper, Blackwell Ultra and Rubin blogs, Jarmusch and Chandrasekaran (B200) | Unknown counts drawn as "n/s" rather than guessed; disabled positions illustrative |
| GA7 | **M1 GPU lab**: latency ladder (pointer chase, 4 KB to 256 MB, H800 levels overlaid), coalesced read and pointer chase against threads (Little's law), occupancy cliff from reserved threadgroup memory | Tab | 13 | Measured here (MLX 0.32.3, 3 runs, medians with run spread); Luo et al. for the overlay | Each chart says what transfers to NVIDIA and what does not |
| GA8 | Predict-then-reveal: can one 4-byte load per thread saturate an H100? | Reading s3 | 7 | 132 x 2,048 x 4 B vs Little's law 0.91 MB | |

## Rejected
| Idea | Why |
|---|---|
| Roofline chart | Parent's Roofline lab owns it (measured); s10 gives ridge numbers only |
| Occupancy calculator | The CUDA topic's GPU simulator matches NVIDIA's header on every case; s4 works one example and links it |
| Real SASS viewer | The CUDA topic's Compiler explorer owns it; s7 cites its findings |
| Systolic array animation | TPUs and other accelerators sibling owns it |
| HBM stack cross-section, bandwidth against working-set size | Memory technology sibling owns them |
| Tensor-core rates of B200 from Jarmusch and Chandrasekaran | Their tables are internally inconsistent (H200 BF16 1,513.5 "achieved" above its 989.5 dense peak); configuration section used only |
| Die photos with SM positions annotated | Positions of disabled SMs are not published; the 2026-10-23 photos carry captions only |
| simdgroup_matrix vs FMA on the M1 (no tensor core) | The CUDA topic's Kernel lab already measures simdgroup_matrix matmul; would not teach NVIDIA's tensor cores |

## What the methodology lacked
A rule for microbenchmarks run on a different vendor's hardware: here every M1 chart carries a "transfers" and a "does not transfer" line, and NVIDIA's own numbers are overlaid only from an independent paper, never mixed with vendor peaks.

## 2026-10-23 rebuild to the teaching contract
| # | Visual | Where | Notes |
|---|---|---|---|
| GA9 | **Hero**: one H100 (132 SMs, L2, HBM sites), one SM zoomed, the ladder from HBM to the tensor core with Luo et al. latencies | Reading s1 | Static annotated diagram (structure); `27_js_rd_hero.js` |
| GA6, GA7 | Floorplans and the three M1 charts | moved inline: s9; s3 (stream, chase), s4 (smem cliff), s6 (latency ladder) | Each explains one mechanism, so they sit beside the claim; the two tabs were removed |
| GA10 | Two ways past one reticle: B200 (two dies) against MI300X (8 XCDs on 4 I/O dies) | Reading s13 | Static schematic to counts; `30_js_rd_amd.js` |
| GA11 | Photos: GA100 die (CC BY 3.0) and a delidded Tesla P100 package with four HBM2 stacks (CC0) | Reading s9 | Real objects; `img/CREDITS.md` |

Rejected 2026-10-23: TSUBAME 4.0 node photos (H100 under cold plates; shows the node, not the GPU, and nodes belong to cluster pages); Geekerwan H100 PCIe card photos (a shroud, nothing to notice); an SXM socket photo (no GPU in it).

## 2026-11-12 rollout (split layout, 3D stages v2)
| Visual | Decision | Why |
|---|---|---|
| Hero (GA9) | **3D**, `40_js_sc_hero.js`, Fig. 1 | A die is spatial: 144 SM slots in 8 GPCs around the L2, HBM sites beside it, one SM opened, the tile's path as flows. Replaces `27_js_rd_hero.js`. |
| SM per generation | **3D**, `41_js_sc_sm.js`, Fig. 2 | Four quadrants and the SRAM around them are a layout; the generation switch became steps. Replaces the 2D drawing and its segment buttons in `24_js_rd_sm.js` (the table stays). |
| Floorplans (GA7) | **3D**, `43_js_sc_gen.js`, Fig. 3 | Six chips to their counts, one per step, then BF16 against bandwidth bars over each. The two-chip comparison stays as a table (`29_js_rd_floor.js`, drawings removed). |
| Two ways past one reticle (GA10) | **3D**, `44_js_sc_amd.js`, Fig. 4 | MI300X is literally stacked (XCDs on I/O dies); the drop and the cross-XCD path read best in depth. Replaces `30_js_rd_amd.js`. |
| Scheduler timeline | kept **2D** (stepper, 4 explained steps per program, three step lists) | A timeline of cycles against warps is flat by nature; 21 frames per program became 4 explained stretches (the long-replay rule). |
| Tile through three generations | kept **2D** (stepper, three step lists) | Libraries and tensor cores already draws the same tile as a 3D pipeline (its Fig. 3); a second 3D copy would repeat it. Linked instead. |
| M1 charts, tables | kept **2D** | Log axes, bars and tables read best flat. |
| Photos (GA11) | kept, moved to the right column of section 9 | Real objects that no diagram shows. No openly licensed H100 or B200 die or board photo found (2026-10-23 search, not repeated). |

## Lesson 2 (2026-12-18): the Reading tab's visuals
| # | Visual | Section | Kind and why |
|---|---|---|---|
| L1 | The bench card | opening | world `benchCard`: the machine every number comes from |
| L2 | GB202 plan (12 GPCs x 16 SM slots, 170 on, L2, 16 controllers) and one SM opened (4 quadrants) | 1 | static diagram drawn to the counts: the SM is a structure |
| L3 | 8192 output in tiles, one tile = one block of 4 warps of 32 threads | 2 | static diagram: a mapping |
| L4 | One quadrant's scheduler, 3 programs (2 warps; 12 warps; 12 warps with 16 loads in flight), 4 steps each | 3 | stepper with step list: the change over time is the point; bench latency 955 clocks |
| L5 | Measured bandwidth against warps, 4 and 16 loads per thread | 3 | world `sizePlot`: a real measurement for Little's law |
| L6 | FFMA (32) against mma m16n8k16 (2,048), and measured fraction of peak per path | 4 | before/after static plus bars |
| L7 | Peak widget: format x clock slider, peak vs datasheet vs measured | 5 | widget (no autoplay): the reader varies the clock |
| L8 | Wave staircase (Triton kernel, cuBLAS beside) | 6 | measured chart, dashed wave boundaries |
| L9 | cuBLAS TFLOP/s against n, bf16 and fp32 | 6 | world `sizePlot` |
| L10 | Zoom ladder, rungs SM and GPU lit | summary | world `zoomLadder` |
Rejected: a 3D SM (depth carries no information here; the Advanced tab keeps the old 3D stages); an animated tile through mma.sync/wgmma/tcgen05 in the lesson (generation detail: Advanced A7).
