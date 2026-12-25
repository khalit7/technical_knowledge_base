# Lesson 18 (2026-12-24): figures

Built: what the puzzle prints; one file, two memories; one all-reduce (stepper); row 'e' on two ranks and the mean; seven items dealt out; one DDP step with two buckets (stepper, from the recorded calls); script side by side; the puzzle call by call (stepper); one card against two, to scale.
Rejected: a time axis for the DDP step (it would suggest that sending overlaps with computing, which was not measured here); 3D stages (nothing in the lesson needs depth; of the older five, the first two stay in Advanced); a widget for the sampler (one deal shows it).

Below: the older page's list, now the Advanced tab. Moved to lesson 20 (`dtensor`) on 2026-12-24: the TP/SP animation, the pipeline schedule explorer, the Mesh explorer, the DTensor tables and the composed weight; the 3D stage Fig. 4 was dropped for that lesson's 2D figures. FSDP2 and DCP went to lesson 19.

# Distributed PyTorch child: visual ideas, built and rejected

Central question: for each distributed API, what does every process hold and which collectives does it call, measured on the running example, and how do you check it on your own job?

Existing visuals not repeated (parent's Distributed lab tab): DDP against FSDP2 step animation, DDP bucket strip, DTensor redistribution explorer (all placement pairs), GPipe against 1F1B animation, DCP chunk map, hang evidence tables, collectives primer.

## Built (score: computable from data / reproduces a figure / shows what prose cannot / corrects a misconception / measures the central question, 0 to 2 each; +1 animation before/after)

| # | Idea | Placement | Score | Data |
|---|---|---|---|---|
| 1 | **TP against TP + sequence parallel, one block, animated** (same input, 2 ranks; lanes = each rank's tokens as 8 tiles; gold = Partial; chips for each module and collective; counters: collectives so far, tokens held, recorded per-step totals, saved activations) | Reading, section 6 | 2+1+2+2+2+1 = 10 | tp_tp1.json, tp_tpsp.json (recorded placements and local shapes at module boundaries) |
| 2 | **Pipeline schedule explorer**: all 7 schedules at m = 4 and 8 (2 ranks) and GPipe/1F1B on 4 ranks; measured timeline per rank from wrapped stage methods; ideal-clock replay of the recorded order (F 1, B 2, I 1, W 1) with dependencies; compare two schedules stacked; playhead with play/scrub and in-flight counter; table with spread of 5 repeats | Own tab | 2+2+2+1+2+1 = 10 | pps_*.json (bench lock); ideal clock reproduces (p-1)/(m+p-1) for GPipe/1F1B by construction |
| 3 | **Comm-hook bytes lab**: bytes, relative gradient error and loss per step for every DDP hook over 30 steps, 2 and 4 ranks; PowerSGD byte calculator (rank slider, min_compression_rate) | Own tab | 2+2+2+2+2 = 10 | hooks_w2/w4.json; calculator reproduces recorded bytes for rank 1, 4, 16 and fp16 independently from shapes and the source's rule |
| 4 | **Mesh explorer**: six real layouts (DDP 4, FSDP2 4, HSDP 2x2, reshard-to-2, FSDP x TP 2x2, PP x FSDP x TP 2x2x2); click a rank: its groups, its shards of 8 parameters, every collective by mesh dimension, memory, losses | Own tab | 2+1+2+1+2 = 8 | fsdpm_*.json, compose3d.json |
| 5 | Collective time against size, log-log, alpha + S/B fit per op, 2 and 4 ranks | Reading, section 2 | 2+0+2+1+1 = 6 | coll_time_w2/w4.json (bench lock) |
| 6 | FSDP2 prefetch timeline (implicit against explicit 2-ahead), issue times vs block forward/backward | Reading, section 4 | 2+0+2+1+1 = 6 | fsdpm_prefetch.json |
| 7 | Elastic restart timeline (two ranks, crash, restart gap, resumed steps) | Reading, section 1 | 2+0+1+1+1 = 5 | elastic.json, elastic_repeats.json |
| 8 | Tables generated from data: collective payloads, unused-parameter options, hooks, MixedPrecisionPolicy, FSDP1 vs FSDP2, DTensor propagation (28 cases), pipeline summary, 3-D composition per rank | Reading | n/a | inputs |
| 9 | Predict-then-reveal: fastest collective at 64 MiB; no_sync collective count; LayerNorm gradient under SP | Reading | n/a | inputs |

## Rejected
- Re-animating DDP against FSDP2 or GPipe against 1F1B: the lab tab owns them (linked).
- A wire-level byte counter: no per-process network accounting on macOS; flight-recorder payloads plus ring formulas instead (same as the lab).
- Scaling curves of step time over ranks: loopback gloo says nothing about NVLink; collective timing kept to one chart with load averages.
- Context parallel animation over the whole model: the running example derives positions from the local length, so CP could only be run at the attention level; prose with recorded numbers instead.
- Expert parallel / all_to_all dispatch: the model is dense; all_to_all shown only in the collective table.
- A torchtitan trainer run: done by the libraries child (linked); this page composes the APIs directly.

## What the methodology lacked
A rule for "measurements of failure": several findings here are crashes (PowerSGD order race, async_save on the default group, batched PowerSGD assertion, gloo 64 MiB all-gather abort, flaky elastic restarts). The page records each with its run, how often it happened, what fixed it, and says plainly when the cause was not isolated, rather than dropping the run or retrying until it passes.

## Added 2026-10-23 (teaching-contract rebuild)
| Idea | Kind | Placement | Data |
|---|---|---|---|
| Hero: what each rank holds under DDP, FSDP2, TP, PP | static annotated | top of Reading | recorded counts and bytes |
| torchrun, store and mesh groups | static annotated | section 1 | c10d.json (env, mesh) |
| DDP buckets, step 0 against step 1 | stepper, before/after | section 3 | parent lab's ddp_w2.json via ddp_timeline.py |
| FSDP2 one step per unit | static annotated | section 4 | fsdpm_fsdp4.json |
| DTensor placements and the product rule | static annotated | section 5 | dtensor_prop.json shapes |
| DCP files and read-backs | static annotated | section 9 | dcp_more.json |
| One weight cut by TP then FSDP, to scale | drawn to scale | section 10 | compose3d.json |
| First disagreeing sequence number | static annotated | section 11 | fr_trace.json and fr_skip.py |

Moved: the pipeline schedule explorer (tab to section 8), the comm-hook lab (tab to a closed block in section 3). Rejected: a CP ring animation (Distributed Training section 8 owns the form and draws it).

## Added 2026-11-12 (split layout and renderer v2 stages)
| Idea | Kind | Placement | Data |
|---|---|---|---|
| Fig. 1: what each rank holds, one process, DDP, FSDP2, TP, PP, with the collectives as flows | 3D stage, 5 steps | top of Reading | fsdpm_ddp4, fsdpm_fsdp4 counts and bytes; layouts as run |
| Fig. 2: DDP buckets during one backward, two replicas | 3D stage, 7 steps, two modes | section 3 | ddp_buckets.json (parent lab run) |
| Fig. 3: FSDP2 step, 4 ranks x 5 units in quarters | 3D stage, 6 steps | section 4 | fsdpm_fsdp4 collectives and state, fsdpm_ddp4 state |
| Fig. 4: DTensor placements and the product rule | 3D stage, 6 steps | section 5 | dtensor_prop.json cases |
| Fig. 5: DCP save and two read-backs | 3D stage, 4 steps | section 9 | dcp_more.json (convert, reshard) |

Replaced: the static hero, FSDP2, DTensor and DCP figures and the DDP 2D stepper. Rejected: a 3D pipeline (the schedule explorer is a timeline, flat reads best); a 3D TP/SP (the lanes of tiles already show the halves); a 2 x 2 x 2 cube for the composed run (the to-scale cut of one weight says more than the mesh shape, which the Mesh explorer lists).

## 2026-11-19 visual pass (3D step fixes)
- Fig. 3 (`43_js_sc_fsdp.js`): checked at 1400 and 390 px; the title lines no longer sit over the rank stacks (fixed by the cosmetic pass). Only change: a 56 px left margin on wide screens so the row names (root unit, block 0 to 3) no longer touch rank 0's stack.
