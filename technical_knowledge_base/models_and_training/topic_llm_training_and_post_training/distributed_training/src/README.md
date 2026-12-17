Build: `sh build.sh` writes `../index.html` from `parts/` (same slot scheme as the parent's build: 20_read*.html, 3x_tab_*.html, every *.js in its own script, 99_js_tabs.js last; links as {{text|url}}, n:<notion id> or #t-<tab>). The header's reading time is written by hand from `html_utils/audit_pages.mjs` (the build no longer computes it, because a fifth of the Reading text is drawn by script).

Tabs: Reading (the idea in one screen with a hero, then 12 numbered sections, each split with its visual inline), Layout calculator, Further reading. Page prefix for storage: `dist-tab`.

## Parts (rebuilt 2026-10-23 to the teaching contract)
| Part | What |
|---|---|
| `20_read.html` | styles, nav, the idea in one screen: core sentence, hero (six panels), "You need", new terms, the six-split reference table (closed) |
| `20_read_a.html` | 1 memory (Llama 3 8B bar), 2 collectives (five before/after panels) |
| `20_read_b.html` | 3 data parallel (step-through), 4 ZeRO and FSDP (predict, ZeRO slider, step-through over ZeRO-1/2/3 and HSDP, depth block) |
| `20_read_c.html` | 5 tensor and sequence parallel (TP / TP + SP before/after, step-through), 6 pipeline (step-through, schedules, predict, bubble widget) |
| `20_read_d.html` | 7 expert (step-through, depth block), 8 context (step-through, three traffic patterns) |
| `20_read_e.html` | 9 composing (nested layout with seconds per axis, table, rules), 10 activation checkpointing (bars), 11 frameworks, 12 depth (mistakes, provenance) |
| `02_split.html`, `21_js_rd_common.js`, `25_js_s3.js`, `99_js_tabs.js` | the skill templates, copied unchanged (key `dist-tab`); the split layout, renderer v2 and autoplay on view |
| `22_js_anim.js` | `window.ANIM` (the numbers) and `window.DTSTEP` (the steps of each split, pure data; `node mk_lists.mjs` writes them into the step lists) |
| `32_js_sc_gpu.js` | 3D scenes: Fig. 2 memory, and Figs. 4, 6, 8, 9, 11, 12, one step under each split (one scene, six stages) |
| `33_js_sc_coll.js`, `34_js_sc_tpb.js`, `35_js_sc_mesh.js` | 3D scenes: Fig. 3 collectives, Fig. 7 the TP block, Fig. 14 the mesh (reads `window.LAY`) |
| `23_js_hero.js`, `25_js_zero.js` (`window.DTZ`, and the predict blocks), `26_js_bubble.js`, `27_js_cp.js` | the 2D Reading figures, drawn at the measured width |
| `30_*`, `31_*` | Layout calculator (`window.LAY`) |

## Checks
- `recompute.py` -> `recompute.json`: every number the page shows, now including a `reading` block (memory bar, checkpointing bars, the DP hiding threshold, the mesh captions).
- `node check_calc.mjs` (from `src/`): the calculator, the step-through numbers and the ZeRO slider against `recompute.json`.
- `python3 check_prose.py` (from `src/`): 30 numbers written into the Reading tab's static text and figure widths against `recompute.json`.
- `node .../src/check_controls.mjs` (from the repo root): the slider, toggles, predict blocks and calculator in 920 light and 390 dark with reduced motion; fails on NaN, undefined, errors or a stage that plays by itself under reduced motion.
- `node .../src/check_stages.mjs [shots dir]` (from the repo root): the ten stages play when scrolled into view, stop off screen, never move under reduced motion, step to the end with one list item per step, swap lists on mode switches; splits are two columns at 1400 px; canvas labels do not overlap at 1400 px; the step lists equal `DTSTEP`, and their numbers equal `ANIM` and `LAY`. About 3 minutes (12.7 before, 2026-11-16): the three widths and the reduced-motion pass run in parallel browsers, waits poll each stage's tween instead of sleeping, and the replay of a stage's default mode after the mode switches skips the shots and overlap checks the first pass already made.
- `python3 html_utils/ledger.py check <page>`: problems 0.

## The 2026-10-23 rebuild: what changed and why
This page is now the single owner of the parallelism forms for training (OWNERS.md). The rebuild applied the teaching contract:
- **Top**: the core sentence ("a training step can be cut along six dimensions ... the chattiest cut on the fastest wire") and a new **hero**: six panels showing which GPU holds which part of the batch and of the model under DP, ZeRO-3, TP, PP, EP and CP, with the bytes each sends for the same step. "You need" and six new terms; the old comparison table moved into a closed reference block.
- **One step-through per split, inline**: the old single "one training step, nine ways" animation (one card, nine modes, in its own section) is now mounted six times, each inside the section it proves (DP; ZeRO-1/2/3 and HSDP against DP; TP; PP with its 1F1B timeline; EP; CP). It no longer plays on scroll.
- **Mechanisms that had no visual got one**: Llama 3 8B's memory against 80 GB (static bar); the five collectives before and after (static panels; all-reduce = reduce-scatter + all-gather is now seen); the ZeRO stages against the data-parallel degree (one slider, defaults reproduce ZeRO Table 1 independently) with a prediction prompt; TP against TP + sequence parallelism on one feed-forward block (before/after toggle); context parallelism's three traffic patterns (ring, all-gather, Ulysses); the two published layouts as nested groups with seconds per axis from the calculator's core; activation checkpointing (store all, selective, full) for one 8K sequence. The pipeline bubble widget gained a prediction prompt.
- **Absorbed** (ledger section "absorbed"): TP degree must divide the (KV) heads, measured 1.33 times the bytes otherwise, and FSDP's keep-or-regather choice (`reshard_after_forward`) from Sharding and scale (JAX) and Distributed PyTorch; the LayerNorm-gradient all-reduce under sequence parallelism and the V-shaped schedules from Distributed PyTorch; ring attention's log-sum-exp merge, its causal imbalance and the 123 against 273 MB measurement from the JAX page; the data-parallel hiding threshold (about 5,300 tokens per replica) and TP's batch-independent ratio (141% of compute for 70B at TP 8 over a 400 Gb/s card) from Interconnects and scaling section 9.
- **Moved to closed blocks**: the 14/18/20 bytes-per-parameter conventions, ZeRO-Offload and Infinity, FSDP2's quoted benefits, GShard/Switch lineage and Qwen3's practice, torchtitan's feature list and speed-ups, four mistakes that the core does not already show, and the step-through provenance. Three mistakes ("1F1B shrinks the bubble", "ZeRO-3 is free memory", "DP can always use more GPUs") were folded into the core (the pipeline prediction, the ZeRO paragraph, the DP paragraph).
- **Deleted as fat** (8 units, each with a note in the ledger): the old reading-time line, tab and nav labels, the definition of a training step, the intro to the single animation, a "then raise v" instruction, control labels.
- British spelling (optimiser) throughout, including the calculator tab.

## Length judgement
| | Before (2026-10-23 audit) | After |
|---|---|---|
| Reading, core (230 words a minute, `audit_pages.mjs`) | 22.3 min | 27.2 min |
| Reading, closed details | 1.1 min | 5.3 min |
| Layout calculator | 4.3 min | 4.3 min |
| Further reading | 3.7 min | 3.7 min |
| Visuals drawn in Reading | 1 | 22 |

Why 27 minutes is right: the static prose of the core is about the same length as before (4,968 words against about 4,880), although it now carries ten absorbed units and nine new figure captions; the 5 extra minutes are the captions and counters of the six step-throughs (about 1,300 words), which are the explanation of each split read beside the picture rather than extra prose. Every core unit in the ledger is needed to understand one of the six splits or how they compose; what is optional (conventions, offload, lineage, framework details, mistakes the core already shows, provenance) is closed.

## Knowledge ledger (`ledger.json`)
256 units: core 223, depth 25, fat 8. 237 were drafted by `ledger.py init` from the old page; 10 record what was absorbed from other pages (section "absorbed", `where` empty: they live here); 9 record the new figures (section "new figure").

## Files kept from the earlier build
- `inputs/extracts.txt`: quoted lines from the sources fetched for this page.
- `viz_ideas.md`: candidates scored, chosen and rejected.

Overlap fix (19 October 2026, still in force): every section ends with an "Implemented in" line linking Distributed PyTorch, Sharding and scale (JAX), Interconnects and scaling, Launching distributed training, Fault tolerance at scale and Mixture of experts. The collective-cost calculator stays removed (Interconnects' Collective simulator owns collectives on the wire). The DeepSeek-V3 expert-parallel layout points to Mixture of experts section 7.

2026-10-26 (final follow-up sweep): links to retired paper tabs now name sections (ZeRO's Communication #s-comm, Megatron-LM's f and g operators #s-mlp); the DeepSeek card and the pipeline note name its Training systems and Serving sections; ZeRO, Megatron-LM and DeepSeek card times set to their headers; ledger units 205 and 206 re-keyed.

## 2026-11-10: the split layout and ten 3D stages (renderer v2)
The 2026-11-06 rollout (briefs `rebuild-page.md` and the layout-rollout brief (retired; in git history)). Templates copied unchanged: `02_split.html` (in `build.sh` after `01_head.html`), `25_js_s3.js`, `21_js_rd_common.js`, `99_js_tabs.js` (key `dist-tab`). `build.sh` writes the em-dash test as `ED=$(printf ...)`.

| Tab | Section | Layout | Visual | Step list |
|---|---|---|---|---|
| Reading | The idea | split | hero, 2D static (Fig. 1) | no |
| Reading | 1 Memory | split | **3D** `stg-mem` (Fig. 2) | yes, 4 |
| Reading | 2 Collectives | split | **3D** `stg-coll` (Fig. 3) | yes, 5 |
| Reading | 3 Data parallel | split | **3D** `stg-dp` (Fig. 4) | yes, 5 |
| Reading | 4 ZeRO, the stages | split | ZeRO slider, 2D (Fig. 5), predict | no |
| Reading | 4 ZeRO and HSDP, the step | split | **3D** `stg-zero` (Fig. 6), ZeRO-1, 2, 3, HSDP | yes, 6, 5, 4, 5 |
| Reading | 4 FSDP, HSDP prose | full width | none | no |
| Reading | 5 TP block | split | **3D** `stg-tpb` (Fig. 7), TP and TP + SP | yes, 4 and 5 |
| Reading | 5 TP step | split | **3D** `stg-tp` (Fig. 8) | yes, 6 |
| Reading | 6 Pipeline step | split | **3D** `stg-pp` (Fig. 9), 1F1B timeline on the floor | yes, 5 |
| Reading | 6 Schedules | split | bubble widget, 2D (Fig. 10), predict | no |
| Reading | 7 Expert | split | **3D** `stg-ep` (Fig. 11) | yes, 8 |
| Reading | 8 Context step | split | **3D** `stg-cp` (Fig. 12) | yes, 7 |
| Reading | 8 Traffic patterns | split | ring, all-gather, Ulysses, 2D static (Fig. 13) | no |
| Reading | 9 Composing | split | **3D** `stg-mesh` (Fig. 14), Llama 3 405B and DeepSeek-V3 | yes, 4 and 4 |
| Reading | 9 Table, rules | full width | table | no |
| Reading | 10 Checkpointing | split | bars, 2D static (Fig. 15) | no |
| Reading | 11, 12 | full width | none | no |
| Layout calculator | | full width | reader-driven tool | no |

**Stages and their data.** The six step stages are one scene: four GPU boards, each with its memory as slabs to scale (weights, gradients, optimiser state, activations, from `ANIM.numbers`), the 80 GB as a dashed ring, its share of the model as 8 rows of 4 layers cut in quarters (front half attention, back half feed-forward; experts orange in EP), its data on the floor (four sequences of eight chunks), and dots flowing for each collective (ring, all pairs, neighbours, InfiniBand pairs). ZeRO-3 and HSDP show the just-in-time gathered layer climbing the stack; PP draws the 1F1B schedule on the floor, filling step by step. The step texts are `DTSTEP.steps(mode)`, written into the lists by `mk_lists.mjs`; a readout under each list gives the running counters (states, bytes so far, collectives) against DP, replacing the old counter cards and the compare menu. `stg-mem` stacks the four blocks of section 1; `stg-coll` moves chunks between four GPUs (who ends with what; the ring factors stay in the text); `stg-tpb` is the old TP / TP + SP toggle as two lanes in depth with matrices as glass plates (schematic shapes); `stg-mesh` draws the two calculator presets as GPU cubes and ends with seconds per axis as columns from `LAY.layout`.

**Removed:** the 2D step-through engine (`mount()` in `22_js_anim.js`), `24_js_coll.js`, `25_js_tp.js`, `28_js_mesh.js` (each replaced by a stage), and the step-throughs' batch toggle (four sequences or one 32K sequence): the one-sequence results are now sentences (section 3, section 7's hot spot, 20.1 GB against 13.6 GB, and the provenance block). Per-step captions were moved into the step lists, not kept beside them.

**Kept 2D:** the hero (six small multiples), the ZeRO slider and the bubble widget (one parameter each), the three traffic patterns (small diagrams compared side by side), the checkpointing bars (three numbers spanning a hundredfold), and the calculator tab.

**Length**: Reading core 6,335 words (27.5 min) before, 8,152 (35.4 min) after; closed 1,215 (5.3 min) unchanged. The growth is the step lists: the old step-throughs wrote about 1,300 words of captions by script (invisible to the audit, as the October note says) and those are now static text beside their stages, with the mesh captions and the TP block's two captions; no prose was added beyond the stage intros, so the page reads in about the same time as before, now with every step stated.

**Ledger**: 263 units, core 230, depth 25, fat 8, problems 0 (7 units added for the stages; units 23, 26, 249, 250 and 252 re-keyed after their figures became stages).

## Rebuilt as lesson 5 (2026-12-16 course), on 2026-12-17

**What changed.** The page was the knowledge base's deep dive on all six ways to split a training step, with ten 3D stages of one Llama 3 8B step on four GPUs. It is now lesson 5 of the from-zero course: data parallelism and sharding only, taught on the course's world (robin and heron, two RTX 5090s) with every number measured by `dp_runs.py`. Tensor, pipeline, context and expert parallelism and the 4D layout moved to lesson 6 (`../model_parallelism/`, 91 old units, ids from 100001 there; three of them, 158, 159 and 165, came back here, in Advanced). The Layout calculator stays, unchanged in its formulas (`recompute.py`, `check_calc.mjs`). The old parts, the 3D stages and their checks (`check_prose.py`, `check_stages.mjs`, `check_controls.mjs`, `mk_lists.mjs`) were retired; the old page stays in git history.

**Plan and parts.** `lesson_plan.md` (written first). Reading: `20_read_a` (opening, Figure 0), `20_read_b` (1 DDP, Figures 1 and 2), `20_read_c` (2 the collectives, Figure 3 and the table of sizes), `20_read_d` (3 bucketing and overlap, Figure 4), `20_read_e` (4 ZeRO, Figure 5), `20_read_f` (5 FSDP, Figure 6), `20_read_g` (6 checkpointing and resume, Figure 7), `20_read_h` (summary, the course pipeline). Figures: `22_js_dp_figs.js`, data `22_js_dp_0data.js` and every number in the prose (`@@KEY@@`, `out/prose.json`) written by `make_data.py` from `out/*.json`; the world's `world_draw.js` draws Figures 2 and 7 and the pipeline. Advanced: `30_tab_adv_a.html` (A1 to A8). Layout calculator: `32_tab_calc.html`, `32_js_calc_core.js`, `33_js_calc_ui.js`. Further reading: `39_tab_more.html`.

**Runs** (`dp_runs.py <exp>`, each a short job under the course's GPU lock: `CUDA_VISIBLE_DEVICES=0,1 sh ../../src/world/gpu.sh l5 <python> dp_runs.py <exp>`; about 20 GPU-minutes in all): `equal`, `coll`, `speed`, `overlap`, `overlap32`, `timeline`, `zero`, `big`, `resume`; on the CPU, `spike_cpu.py` and `big_act.py`. Nothing is simulated; NVLink and InfiniBand times are arithmetic at published peaks, labelled so.

**Checks.** `bash src/build.sh`; `sh html_utils/checkpage.sh <page>` (fail=0); `python3 html_utils/ledger.py check <page>` (problems 0); `node src/check_page.mjs <index.html> <shots dir>` (clean at 390 dark, 920, 1400 and 1400 reduced motion: autoplay, step lists, no SVG text outside its figure at any step, no NaN); `cd src && node check_calc.mjs` (calculator and Advanced numbers against `recompute.json`); `node html_utils/verify_layout.mjs` (only the file:// kb_index.json fetch, as on every page); `python3 html_utils/term_order.py <page>` (`terms.json`, 0 problems).

**Reading times.** Before: Reading core 7,457 words (32 min), closed 1,215 (5 min), calculator 4 min, Further reading 4 min. After: Reading core 8,844 words (38 min), closed 1,273 (6 min), Advanced 3,474 (15 min), calculator 1,024 (4 min), Further reading 953 (4 min).

**Ledger.** 263 units: owned 101 (lesson 6), core 79, depth 70, fat 13 (navigation, the old figures' scale notes, the old symbol list), problems 0. Moved to Advanced: bytes-per-weight conventions and Llama 3 8B's memory (A1), the collectives beyond two GPUs (A2), DDP's machinery and the hiding threshold (A3), the ZeRO paper's arithmetic and Offload (A4), FSDP1 and FSDP2, resharding, HSDP, frameworks and the Playbook rules (A5), activation checkpointing at scale (A6; lesson 3 owns the idea), the runs in full (A7), common mistakes (A8).

**Corrections.** The old page put ZeRO-3 as "the usual choice below about 10B" and FSDP2 with HSDP "below about 70B"; A5 reconciles them (the Playbook's 10B is where one technique stops fitting a step on 8 GPUs; the survey's 70B is where FSDP2 and HSDP stop being the usual practical choice).

## Review round 1 (2026-12-17)

Reports: `review/2026-12-17_*_v1.md` (expert, checker, cold reader). What changed:

- **Section 3 restructured.** It opens with why the all-reduce can hide only behind backward (the next forward needs the updated weights, which need the whole averaged gradient), then what working overlap buys: the hand-written version at 92% on robin (stated as a different run, 64 windows per GPU, a global batch of 128), then heron, whose all-reduce outlasts backward. Plain DDP not overlapping, the profile ("DDP's all-reduces never ran beside backward's kernels"), the communication-hook experiment (defined in a clause) and the unknown cause moved to a closed aside. At scale now says "our derivation": about 7,900 tokens per copy for backward with 16-bit gradients, about 15,800 with 32-bit (Advanced A3 also gives 10,600 counting forward).
- **The 2.28B model is now "big"**, so "heron" means one model. Its memory is read after step 20. Both loss spikes named (15.3 at step 2; 12.13 at step 8, from 8.34), and their cause moved to an aside with a control without sharding: `spike_cpu.py` (adapted from the expert's script, CPU only, no GPU used) gave width 3,072 × 16 layers 9.04 to 12.2 after AdamW's first update at lr 5e-6, width 1,024 falling normally (8.50, 7.83, 7.24); `out/spike_cpu.txt`, keys SPK_* in `make_data.py`. Building a too-big model (main memory here; meta device otherwise) in a clause.
- **Smaller fixes.** s1: the three bit-identity conditions in the main line (one commutative addition, exact halving, same shapes on identical GPUs in deterministic mode; n = 3 inexact) and which loss is logged. s2: the ring's step 1 names who sends which piece and why each GPU ends with a different finished piece; 13.15 GB/s in the formula line (BUSBW_ROBIN now two decimals); A2's "sends and receives at the same time" replaced by the SHM staging reading. s4: the peak explained from `out/zero.json`'s after-forward memory (each peak within 0.35 GB of it; DDP's buckets plus whole m and v are the 1.65 GB; about 6.0 GB activations); the clipping norm's all-reduced sums of squares; Table 1 labelled as the paper's 2 + 2 + 12 split; stage 2's "freed as soon as backward produces it" reconciled with the Check aside. s6: the extra 4.26 MB per shard is the tied embedding saved again; "bias correction" (lesson 1's word); lesson 2's checkpoint was weights and optimiser state; why a fresh AdamW costs so much. ZeRO cited as Rajbhandari et al. 2020 (arXiv October 2019, SC20) everywhere. Opening: "Llama 3.1 405B" tied to "Llama 3 405B"; "usable memory" said as what PyTorch can use.
- **Shorter main line.** Reading core 8,844 to 8,275 words (38 to 36 min) despite the additions: the learning-rate box and repeated figure instructions removed, the "You can now" paragraph cut (the core ideas list and one-sentence summary remain), the collectives At scale box reduced to its one point, wrong-boxes and captions tightened.
- Checks: checkpage fail=0, ledger 0 problems (unit 45's key follows the ZeRO date), term_order 0 (two terms added: communication hook, big), check_calc, check_page.mjs clean at 4 configurations, verify_layout only the file:// kb_index.json fetch, privacy and em-dash greps clean.

## Review round 2 (2026-12-17)

Reports: `review/2026-12-17_*_v2.md`. What changed:

- **Section 3 answers "too slow?" first:** at robin-base's own batch, two GPUs under DDP took 22.2 ms against 23.8 (7% faster; key R_SAMEG_GAIN), because each still sends the whole 109.7 MB gradient. The 92% comes next, needing a doubled batch and overlap. Figure 4 has a new row (one GPU's batch split, `speed[size].same`) and its caption says how it differs. The stream experiment moved into the plain-DDP aside. The same-batch paragraph left the bucket aside. The "So far" line and summary say both results.
- **The threshold error is fixed** (s3 At scale and A3). 15,800 applies only if 32-bit gradients were all-reduced; Llama 3 reduce-scatters them in FP32 under FSDP (paper section 3.3.2), about a 16-bit all-reduce's bytes, so about 7,900. A clause says why the model size cancels.
- **Section 2's ring is relabelled** so GPU i ends with piece i (`ring()`: GPU g first sends piece g - 1; checked by running it). Added a clause on why a ring keeps every link busy, and clauses on "chattier" and "outermost".
- **Section 4: one memory accounting**, the peak. A per-mode table comes from `out/zero.json`: memory as forward starts (after zero_grad), activations (5.98 GB in every mode), end of forward, and peak (at most 0.34 GB above it). Keys PK_* are in `make_data.py`. DDP's 20-byte default moved to the aside. The code comment notes that the sketch assumes every tensor divides by n.
- **Also:**
  - s1: three numbered conditions; three GPUs not measured; code comments for init_process_group and DDP's broadcast.
  - s5: Llama 3 is stage 3 without resharding after forward; why DDP is still used; FSDP's overlap stated as a reading.
  - Spike aside: the expert's 10-step CPU log (`out/spike_cpu.txt`, from the same script) gives step 8 at 8.79 to 9.88, measured on the same 8 windows.
  - s6: the optimiser-less resume restored the step, data position and RNG states; a resume onto a different GPU count was not tested for exactness.
- Reading core 8,284 words, 36 min, no longer than round 1. Asides and checks 7 min; Advanced 16 min.
- **Checks:**
  - All clean: checkpage fail=0, ledger 0, term_order 0, check_calc, check_page.mjs at 4 configurations, and the privacy and em-dash greps.
  - verify_layout shows only the file:// kb_index.json fetch.

## Review round 3 (2026-12-17)

Reports: `review/2026-12-17_*_v3.md`. Structural changes to sections 3 and 4 (both at 3 for three rounds):

- **Section 3: one table in the main line**, covering every configuration (step time, tokens a second, efficiency).
  - One new measurement: `dp_runs.py overlap32`, one short job through gpu.sh under the bench lock, written to `out/overlap32.json`. It ran plain DDP and the hook at robin-base's 32 windows per GPU, with its own one-GPU reference in the same job:
    - one GPU: 23.8 ms;
    - plain DDP: 22.5 ms (6% more tokens a second, 53%);
    - overlap: 17.1 ms (39%, 69%; 419 compute kernels started beside an all-reduce, against 0 for DDP).
  - "Too slow?" is answered from those two rows. The gain is small because backward on 32 windows (8.1 ms) is about as long as the 8.35 ms all-reduce.
  - One sentence separates DDP's design from this machine.
  - Keys: `T_*` in `make_data.py`. R_SAMEG_* is no longer used in the prose.
  - Figure 4 has rows for both runs at robin-base's batch, and its caption says the dashed lines apply to the full-batch rows.
  - The stream test moved into the aside. "Stream" is defined where section 5 first uses it.
  - At scale derives the 7,900 in one clause and cites Llama 3 section 3.3.2 directly (expert error b).
  - Section 5's "So far" no longer says both failures are solved.
- **Section 4: one memory moment, the peak.**
  - Figure 5 is redrawn at the end of forward (4 steps: DDP 9.54, stages 1 and 2 7.90, stage 3 7.55 GB) and matches the table.
  - The model states after a step, the 20-byte DDP default, the between-steps figures and the paper's own formulas (4 + 12/n, 2 + 14/n, 16/n, with why they differ) are in the aside.
  - One clause says when stage 2 does lower the peak (accumulation, or a peak in backward), labelled a reading.
  - "Half of every weight tensor" now matches the code.
- **Expert error (a)**, from the coordinator's round-2 wording: the world never enables PyTorch's deterministic mode. `set_deterministic` fixes cuBLAS's workspace and turns TF32 off. Corrected in section 1's condition 3, the resume aside and A7. The round-1 notes above that say "deterministic mode" are superseded.
- **Smaller fixes:**
  - the ring's bytes and latency;
  - 2^23 to 2^30;
  - Figure 3's starting order;
  - the summary DDP row now reads FSDP;
  - "partly allocated";
  - section 6's 12 bytes (no gradient) and the shared matrix;
  - the code creates `opt` and explains `[1]`;
  - the summary formulas are labelled.
- `check_page.mjs` now expects 4 steps for Figure 5.
- Reading core 8,287 words: 36 min, no longer than round 2. Asides and checks 7 min; Advanced 16 min.
- **Checks:**
  - All clean: checkpage fail=0, ledger 0, term_order 0, check_calc, check_page.mjs at 4 configurations, and the privacy and em-dash greps.
  - verify_layout shows only the file:// kb_index.json fetch.

## Review round 4 (2026-12-17)

Reports: `review/2026-12-17_*_v4.md` (the expert found no errors). Structural changes to sections 3 and 4 again.

- **Section 3: Figure 4 is now a measured timeline of one step** at robin-base's 32 windows per GPU: one GPU, plain DDP and the overlap on one time axis, as a 4-step stepper. The main line reads off it.
  - New job: `dp_runs.py timeline`, one short job through gpu.sh under the bench lock, written to `out/timeline.json`. CUDA events on the computing queue mark the end of forward, the end of backward, the first gradient ready, the last all-reduce finished and the end of the optimiser step (medians of 20 steps). The same job holds every robin row of the table and the all-reduce alone, so there is one one-GPU reference: 23.9 ms, 685,000 tokens a second.
  - Readings:
    - plain DDP: 22.4 ms, 7% more tokens a second; backward with the all-reduce took 9.2 ms longer than backward alone (8.07 ms).
    - overlap: 17.1 ms, 40% more. Sending started 0.9 ms into backward; backward stretched to 8.7 ms; the last all-reduces ended 3.3 ms after it.
    - perfect overlap: 4.35 + max(8.07, 8.87) + 0.72 = 13.9 ms, 71% more.
  - The coordinator's 13.35 ms and 78% used speed.json's parts with coll.json's 8.35 ms all-reduce; in one job the all-reduce alone took 8.87 ms, giving 13.9 ms and 71%. The page uses the one-job numbers.
  - Profile sentence: 420 of 691 kernels started during an all-reduce with the hook, 0 with DDP.
  - New clause: why the update waits for the whole gradient.
  - The chips and the old "with overlap, the communication is free" box were removed. `T_*` keys were rebuilt from timeline.json. `check_page.mjs` now steps Figure 4 (4 steps).
- **Section 4:**
  - One labelled key for the three moments (held as forward starts, peak, after a step); the summary's column now says "after a step".
  - "Bucket memory (the send buffers)" is used where memory is meant.
  - Stage 1 and 2 step times (144 and 145 ms against 139) now sit beside "saves memory", with the reason.
  - The precise "same model" wording is used in the recap and summary.
- **Smaller:**
  - Figure 3 step 1 states the ownership.
  - Clauses for broadcast, why bit-identity matters, MiB, H100 and H800, and robin's 4,160 × 512 shared matrix.
  - "formulas above".
  - The `dp_runs.py` docstring lists overlap, overlap32 and timeline and fixes overlap32's reference.
- Reading core 8,301 words: 36 min. Asides and checks 7 min; Advanced 16 min.
- **Checks:**
  - All clean: checkpage fail=0, ledger 0, term_order 0, check_calc, check_page.mjs at 4 configurations, and the privacy and em-dash greps.
  - verify_layout shows only the file:// kb_index.json fetch.

## Review round 5 (2026-12-17)

Reports: `review/2026-12-17_*_v5.md`.

- **Expert error 1, the three all-reduce times:**
  - Section 3 now says its 8.87 ms is this job's own measurement, and section 2's 8.35 ms came from another run (about 6% run to run).
  - The ideal is given both ways: 13.9 ms (71%) and 13.4 ms (78%). New keys T_IDEAL_C and T_IDEAL_C_GAIN.
  - The aside's 8.4 ms is labelled as its own test's run.
- **Expert error 2, the 3.1 ms gap:** it is now explained as the late start (0.9 ms) plus slower sending beside backward (11.1 ms from first to last against 8.87 alone, 2.2 ms more). New keys T_H_LATE and T_H_SLOW, from timeline.json. The figures add up: 17.075 − 13.942 = 3.13.
- **Expert error 3:** only global-norm clipping (the course clips at 1.0) makes the update wait for every gradient. AdamW is element-wise.
- **Expert error 4:** stages 1 and 2 being slower is now a labelled reading: a reduce-scatter plus an all-gather (8.97 against 8.35 ms) issued once per weight tensor.
- **Section 3 restructure:**
  - The section now says first that DDP did not overlap here (0 of 691 kernels), with "why, we did not establish".
  - The hand-written per-weight hook, with no buckets, is introduced before the table.
  - Rows are relabelled "DDP (did not overlap here)" and "hand-written overlap hook".
  - Figure 4's DDP all-reduce bar is marked as inferred, in the figure and in the step list.
  - The aside notes that profile counts come from single steps.
- **Smaller fixes:**
  - s4: bucket memory is where DDP's gradients live; why the peak falls at the end of forward; stage 2's "same peak" keeps its condition; choosing stage 1 or stage 2.
  - s2: ring step and latency defined before Figure 3.
  - s1: the cuBLAS workspace clause.
  - At scale: "the Advanced tab", why 40% (Llama 3's 38 to 43%, Table 4) and why 16-bit.
  - Summary: the doubled batch is labelled; "with FSDP, not DDP"; the resharding caveat.
  - s5: what fills big's 6.4 GB to the peak, labelled a reading.
  - Opening: AdamW allocates m and v at its first step.
- To hold the length I trimmed the opening, section 5's spike detail (moved into its aside), section 6's lists and the summary's closing line.
- Reading core 8,394 words: 36 min. Asides and checks 7 min; Advanced 16 min.
- **Checks:**
  - All clean: checkpage fail=0, ledger 0, term_order 0, check_calc, check_page.mjs at 4 configurations, and the privacy and em-dash greps.
  - verify_layout shows only the file:// kb_index.json fetch.

## Final polish (2026-12-17, after review round 6)

Reports: `review/2026-12-17_*_v6.md`; fix list `fix_final`.

- **Expert v6 error 1, big's peak:**
  - The 18.2 GB is read after the optimiser step and includes the 4.56 GB of sharded gradients that zero_grad frees. Forward therefore holds 13.7 GB (weights, m and v).
  - The peak, at the end of forward, is about 11 GB above that: mostly activations, plus the gathered blocks (0.45 GB each).
  - New `src/big_act.py` (CPU, adapted from the expert's script) writes `out/big_act.json`: 0.48 GB a layer, 9.7 GB over 20 layers.
  - New keys BIG_FWD_HELD, BIG_PEAK_ABOVE, BIG_ACT_LAYER and BIG_ACT20.
  - "Gradients awaiting their reduce-scatter" is dropped.
- **Expert v6 error 2, At scale:**
  - The page now says 16-bit is the usual mixed-precision gradient, and the course's 32-bit gives about 15,800.
  - Llama 3's 32-bit reduce-scatter carries about a 16-bit all-reduce's bytes, so its threshold stays about 7,900. This agrees with Advanced A3.
- **Section 3 restructure (the cold read's change):**
  - The main line keeps one comparison at robin-base's batch: one GPU, DDP as it ran, the hook, and perfect overlap (computed). Its columns are step, gain and efficiency, followed by the one-line reason (8.87 against 8.07 ms, 0.8 ms exposed).
  - "Job" is defined where first used.
  - The step list is shortened.
  - A new closed aside holds:
    - the hook's bookkeeping: 0.89 + 11.08 − 8.66 = 3.31 ms after backward; the 3.1 ms lost is 0.9 of late start plus 2.2 of slower sending; section 2's 8.35 gives 13.4 ms and 78%;
    - the full table: the 64-per-GPU rows (labelled a different, bigger-batch run, global 128; lesson 2's critical batch) and heron's rows.
  - The bucket aside now answers why DDP buckets: 5 against 67 all-reduce kernels a step; that buckets should win where overlap works is labelled a reading.
  - The summary's core idea 3 and the So far line now match the new main line.
- **Smaller fixes:**
  - s1: the averaging clause.
  - s2: "about the whole (7% more)".
  - s4: the bucket memory is a gradient-sized buffer held even at the end of forward. Choose either stage: same peak, steps 144 and 145 ms. The fix list's "1 ms more" is 0.4 ms unrounded, so the page gives both times.
  - s6: only the weight is stored twice.
  - Opening: "the course's world" is defined.
  - "The Advanced tab, A3" in Sources.
- Main line 8,346 words (36 min, shorter than round 5's 8,394); asides and checks 8 min; Advanced 16 min.
- **Checks:**
  - All clean: checkpage fail=0, ledger 0, term_order 0, check_calc, check_page.mjs at 4 configurations, and the privacy and em-dash greps.
  - verify_layout shows only the file:// kb_index.json fetch.
