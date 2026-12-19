# src: Performance math

Build: `bash build.sh` writes `../index.html` from `parts/`. Everything (recompute, data, build, checks): `sh run_all.sh` (python3 and node with html_utils' node_modules); `TRACE=1` re-traces the meta-device steps, `M1=1` re-measures on the M1 Pro GPU (both need `uv`).

- `parts/`: 01_head (look copied from the sibling pages), 02_split (the split layout, a skill template), 10_header (tabs), 20_read_a..g (Reading: a = styles, nav, core idea and Fig. 1, you need, new terms; b = s1 FLOPs with Fig. 2 and the ledger chart; c = s2 roofline and s3 memory with Fig. 3; d = s4 MFU, HFU and recompute, s5 measuring on the M1; e = s6 serving; f = s7 costing with the cost estimate, s8 communication; g = rehearsal, closed), 20_read_z closes it; 21_js_rd_common (the skill template); 22_js_calcd and 23_js_calcx (the parent's Performance calculator data and model, copied unchanged); 24_js_pmd (generated data); 25_js_rd_mem (the ledger and activation formulas and the memory engine, window.PMA); 25_js_s3 (the 3D renderer, a skill template); 26_js_rd_misc (Reading charts, tables, drills); 27_js_rd_figs (roofline slider, MFU bars, run-cost estimate; `window.PMF` for the checks); 31 FLOP and memory ledger; 32 Run and serving planner; 39 Further reading; 40_js_sc_hero, 41_js_sc_flops, 42_js_sc_mem (the three scenes); 99 tabs.
- `code/trace_llama.py`, `code/run_traces.sh`: one training step of Llama 3.1 8B (2K to 128K tokens, plain attention, FlashAttention, full recompute) and 70B on the meta device: FLOPs and bytes per operator, every saved tensor; writes `out/trace_*.json`.
- `code/m1_step.py`, `code/run_m1.sh`: two 8B-shaped layers timed on the M1 Pro GPU (MPS) and every operator recorded for the roofline prediction; writes `out/m1_run_*.json`.
- `recompute.py`: every derived number, importing the parent's `src/calc/model.py` so the two pages cannot disagree; writes `out/recompute.json`. `code/gen_data.py` writes `parts/24_js_pmd.js`.
- `check/check_embed.py` (prose numbers), `check/check_page.mjs` (JavaScript against Python, copied parent files unchanged), `check/check_ui.mjs` (every control at 390 px dark and 920 px light), `check/check_stages.mjs` (the three 3D stages: autoplay, steps, reduced motion, labels, step-list numbers; from the repo root, a few minutes).
- `inputs/`: configs (from the parent), extracts of PaLM, Korthikanti et al., Llama 3 and DeepSeek-V3, and PyTorch's checkpoint docs, with URLs and dates.
- `viz_ideas.md`: visuals built and rejected, with scores.

Shape: `.claude/skills/explainer-page/page-kinds/topic-child.md` (child page). Departure: the parent already has the calculator this page's subject would naturally be, so the tabs extend it (a ledger of exact counts, a planner for deadlines and serving cost) and the Reading tab derives and checks rather than computes. No NVIDIA GPU: FLOPs and saved bytes are counted by PyTorch on the meta device (exact, no hardware), utilisation is measured on the M1 Pro GPU, and NVIDIA figures are vendor specs or papers.

## The 2026-10-23 rebuild to the teaching contract
Editing and new visuals only; no new runs. `.claude/skills/explainer-page/teaching/teaching-contract.md` governs; this page owns performance arithmetic (OWNERS.md): FLOPs, memory traffic, arithmetic intensity and the roofline, MFU and HFU, prefill and decode bounds, costing.
- **Top**: the core idea in one sentence (three counts over three chip numbers), a static hero drawing the running example as four divisions (training step, memory held, decoded token, whole run), "You need", new terms. The old "In one screen" table was fat (each row restated a section's headline number) and is gone.
- **New section 2, the roofline**, which the page owned but did not teach: one 4,096 x 4,096 BF16 matmul at 1 and 8,192 tokens per weight read (concrete), a log-log roofline with one movable point (tokens per weight read, the only control) and a prediction prompt, then the formula. The H100 ridge (295 FLOPs per byte) is reached at about 345 tokens; the M1 roof is the parent's Roofline lab's measured ceilings. Derived from vendor specs: there is no published figure for it to land on, and the caption says derived.
- **Sections merged**: model state and activations are one memory section around the animation; recompute and HFU sit inside the MFU section. The four run cards became an MFU bar chart (PaLM's HFU hatched, the best H100 GEMM dashed, the M1 measurement and the card-implied 13.9% beside the big runs); each bar's arithmetic is in a closed block.
- **New run-cost estimate** in section 7: presets Llama 3 405B (defaults reproduce the paper's 3.8e25 FLOPs independently; 26.4M GPU-hours against the card's 30.84M, residual 1.17 shown and explained), Llama 3.1 8B (40% MFU illustrative; card 2.9x), DeepSeek-V3 (by construction from 180K H800 hours per trillion tokens); one MFU slider.
- **Closed blocks** (depth): the convention box, bytes per parameter for every recipe, the GPT-3 34sbh table and the saved-tensor table with the three reasons for 49, PaLM's HFU rebuild, selective recompute's ratio, Llama 3's step time, the M1 run table, long prompts, the communication table, mistakes, drills (with the one interview question that adds a design angle).
- **Fat deleted**: wind-ups ("The problem."), the one-screen table, four interview answers and four mistakes that restated sections, the old subtitle and section nav.
- **No autoplay** (superseded on 2026-11-12 by the autoplay rule, see the last section): `21_js_rd_common.js` and `99_js_tabs.js` are the skill templates (storage key `pm-tab`); the memory animation's mode switch no longer starts it. `check_ui.mjs` checks the step stays 0 for 3 s on screen and after a mode switch.
- **Owners**: checkpointing mechanics and per-split communication bytes are Distributed Training's (OWNERS.md), so section 8 keeps two sentences and closes the table; KV-cache sizing links Long context. Distributed Training (since renamed: the LLM training course's data and model parallelism lessons) does not yet carry this page's Llama 3.1 8B byte counts (28.1 GB, 42.2 GB, 0.47 GB per layer, 67 MB, 229 KB), so they stay here as depth.
- **Further reading**: the CUDA root's time corrected (44 to 25 min); section numbers updated.
- **Images**: none. This page is arithmetic, not a physical object; the sibling hardware pages carry the photos, and no openly licensed canonical roofline figure was needed when the page draws its own.

### Length judgement
| | Before | After |
|---|---|---|
| Reading, core (230 words a minute) | 27.7 min | 21.3 min |
| Reading, closed details | 1.8 min | 10.7 min |
| FLOP and memory ledger / Run and serving planner | 2.0 / 2.7 min | 2.0 / 2.7 min (unchanged tools used across the page) |
| Visuals drawn in Reading | 3 | 7 (hero, ledger chart, roofline, memory animation, MFU bars, M1 chart, cost estimate) |

Why 21 minutes is right: the core now carries eight mechanisms (FLOP counting and its four corrections, the roofline, the memory budget, utilisation with recompute, measurement and operator-level prediction, the two serving phases, costing, communication placement), each with its numbers and a picture, and it gained a section (the roofline) that the page owned without teaching. Everything that is provenance, per-recipe tables, rebuilds of published figures or rehearsal is closed and optional (10.7 min).

### Knowledge ledger (`ledger.json`; `python3 html_utils/ledger.py check`: problems 0)
316 units: core 192, depth 87, fat 37. 299 were drafted by `ledger.py init`; 17 were added by hand for script-rendered tables and the new visuals. Fat units carry a `note` saying why.

## Topic close (2026-10-24)
The parent calculator now uses this page's activation count (49h per layer for the 8B plus FP32 logits) instead of 34sbh; `recompute.py` imports `act_bytes_gpt3` for the 34sbh comparison (36.5 GB), the copies `22_js_calcd.js` and `23_js_calcx.js` were recopied, and the two correction boxes say so. Further reading times set to each header.

## The 2026-11-06 rollout (split layout, 3D stages v2), done 2026-11-12
Briefs `rebuild-page.md` and the layout-rollout brief (retired; in git history). Templates copied unchanged: `02_split.html` (in `build.sh` after `01_head.html`), `25_js_s3.js` (after the data and engine parts, before the scenes), `21_js_rd_common.js`, `99_js_tabs.js` (key `pm-tab`). `build.sh` writes the em-dash detector's character as bytes. No new runs: every scene draws from `window.PMD` (`out/recompute.json`, unchanged) and `window.PMA` (the memory engine, unchanged and still checked by `check/check_page.mjs`).

| Tab | Section | Layout | Visual | Step list |
|---|---|---|---|---|
| Reading | The idea | split | **3D** `stg-hero` (Fig. 1): three counts over one H100 | yes, 4 |
| Reading | You need, new terms, provenance | full width | none | no |
| Reading | 1 FLOPs (one matmul, 6ND, the rule, part-by-part table closed) | split | **3D** `stg-flops` (Fig. 2): a step's FLOPs as a volume | yes, 5 |
| Reading | 1 What moves the count away from 6N, MoE, prediction | split | 2D ledger bars across lengths | no |
| Reading | 2 Roofline | split | 2D log-log roofline with one slider (widget) | no |
| Reading | 3 Memory (model state, recipes closed, activations) | split | **3D** `stg-mem` (Fig. 3): what one step holds, by kind | yes, 6 |
| Reading | 3 Activation formula, correction, selective recompute, 49h closed | full width | table (closed) | no |
| Reading | 4 MFU | split | 2D MFU bars | no |
| Reading | 4 Recomputation and HFU, arithmetic closed | full width | none | no |
| Reading | 5 Measuring MFU | split | 2D M1 chart | no |
| Reading | 6 Serving | full width | table; links Memory technology's 3D decode stage | no |
| Reading | 7 Costing | split | 2D run-cost estimate (widget: presets and one MFU slider) | no |
| Reading | 8 Communication, Rehearsal | full width | tables, drills (closed) | no |
| FLOP and memory ledger, Run and serving planner | | full width (tools used across the page; their notes are a line or two above many controls and charts) | 2D | no |
| Further reading | | unchanged | | |

**Stages and their data.** Fig. 1: `step_tf_8k`, `anim_time_s.flash` (492 TFLOP, 1.24 s at 40% MFU), `states_fsdp8_GB`, `act_layers_flash_GB`, `act_post_GB`, `anim_peaks_GB.flash` (16.1 + 57.1, about 73 GB against 80 GB; tray heights to scale), `l8_P`, `kv_seq_4k_GB`, `tpot_b1_ms`, `tps_b1` (16.6 GB read, 4.95 ms, 202 tokens/s), `c8_15t`, `gpuh_h100`, `usd_h100`, `gpus_30d_h100` (783 tiles, one per H100); the work block's size and positions are illustrative. Fig. 2: the floor is the numbers each token multiplies against, one square unit per billion (`ledger_l8` proj, mlp and head over 6, `l8_emb` lying flat because it is a lookup, and for attention 2 x L x T x h keys and values: 2.15B at 8,192 tokens, 34.4B at 131,072), the height is FLOPs per number (2 forward, 4 more backward, 5 backward for FlashAttention's core), so the volume is FLOPs per token and lands on the counted 60.06 and 285.5 GFLOP per token; step 1 draws one 4,096 x 4,096 weight larger than the model's scale (said in the step). Fig. 3: `PMA.memAnim` for the three modes (per-layer bytes 1.65 GB, 14.6 GB and 67 MB, logits 4.47 GB, peaks 73.2, 489 and 22.7 GB, times at 40% MFU), model state by kind (2 + 2 + 4 + 4 + 4 bytes of `l8_P`), sharded over 8; 1 unit = 20 GB, the H100's 80 GB is the glass lid. Each scene exports its numbers (`PM_HERO`, `PM_FLOPS`, `PM_MEM`) and `check/check_stages.mjs` checks every number in the step lists against the page's data.

**Removed or moved**: the 2D hero of four division rows (its numbers are now Fig. 1's step list); the 2D memory-over-time animation with its mode switch and per-step caption (68 frames, over the long-replay limit: its forward and backward became Fig. 3's steps 3 and 4, its modes steps 5 and 6, its caption the step list; the four counters' numbers are in the steps); the part-by-part FLOP table moved into a closed block in section 1 (Fig. 2's step list now carries its numbers). Kept 2D, and why: the roofline (log-log axes and one slider; a surface would hide the two roofs' crossing), the ledger bars across lengths (a comparison on one axis), MFU bars (one number per run), the M1 chart (measured against predicted times), the run-cost estimate (a widget whose outcome is the point), and both tool tabs (calculators). `viz_ideas.md` lists the 3D candidates rejected.

**Images**: none added. The page is arithmetic; the physical H100, HBM stacks and racks are photographed on the sibling hardware pages, and the stages draw the running example.

**Length judgement.** Reading core 21.3 min before (4,905 words), 23.8 min after (5,478 words, `audit_pages.mjs`); closed details 10.7 min before, 11.4 after (the part-by-part table moved into a closed block); the tool tabs unchanged (2.0 and 2.7 min); Further reading 2.5 min. Visuals in Reading 7 before, 8 after by the audit's count (three 3D stages; the 2D hero and memory animation retired). The 2.5 minutes are the three step lists that now explain the stages on the left, as the rollout requires, including new derived results (attention as 2.15B, then 34.4B, numbers per token; the step's high-water mark in each mode). The sentence the stage now carries was cut from section 1's opening paragraph; nothing the ledger holds was cut.

**Ledger** (`ledger.json`): 322 units, core 198, depth 87, fat 37. Unit 301 re-keyed ("Notice which chip number each step divides by", the new Fig. 1 note); six units added for the new step-list results. `python3 html_utils/ledger.py check` problems 0 here and on the root.

**Checks** (2026-11-12): `check/check_stages.mjs` (new: autoplay on view, stepping to the last step with one list item per step, no redraw off screen, nothing moves under reduced motion, label overlap at 1400 px, splits two columns at 1400 px and one below 1100 px, every step-list number against the data, all tabs for NaN, undefined and sideways scroll), `check/check_ui.mjs` (every control at 390 px dark and 920 px light; the memory animation's steps and its never-autoplay assertion removed, since Fig. 3 replaced it and check_stages covers autoplay), `check/check_page.mjs` (65 of 65), `check/check_embed.py` (111 of 111 prose numbers), `html_utils/checkpage.sh` (fail=0, emdash 0, errbox 1, clipped 0). `recompute.py` writes every non-integer float to 12 significant digits (2026-11-16), so `out/recompute.json` and `parts/24_js_pmd.js` rebuild byte for byte on Python 3.10 and 3.12 (3.12's compensated `sum()` had changed the 16th digit).

## Rebuilt as lesson 6 (2026-12-16 course), 2026-12-18
Lesson 6 of the from-zero hardware course (`../../src/course.md`), built to `.claude/skills/explainer-page/orchestration/briefs/lesson.md`; plan in `lesson_plan.md`, terms in `terms.json` (`html_utils/term_order.py`: 0 problems).
- **New Reading tab** (`parts/20_read_a..h`, `20_read_z` closes it): opening on the bench (four measured rates and the 18-trillion-token bill), six core ideas as named sections (FLOPs per token; training compute, 6ND; MFU; tokens per second: prefill and decode; costing a training run; costing a serving fleet), each with a definition box, a worked instance on the bench, slogan, formula, a tempting wrong idea, an optional check, an At scale box, a recap and sources; summary with the puzzle answered.
- **New run** `bench/m_l6.py` (under the bench lock, `../../src/world/gpu.sh`): the 0.5B guest's training step (fp32 weights, bf16 autocast, fused AdamW) at 4 x 1,024 and 1 x 4,096 tokens eager and 4 x 1,024 compiled, 5 repeats of about 4 s with clock and power over the window, FLOPs by PyTorch's FlopCounterMode (`runs/l6_train.json`); `m_l6.py profile`: the step under the profiler, kernels by group (`runs/l6_profile.json`). Peak memory 20.0 GiB. Logs and the venv are outside the repo.
- **Numbers**: `lesson_numbers.py` (stdlib) reads the course world's `numbers.json`, `published.json`, `power.json` and this page's runs, writes `out/l6.json` and `parts/22_js_l6_data.js`; prices read 2026-12-18 (RunPod RTX 5090 $1.39, Lambda H100 SXM $4.59 and B200 $7.69 per GPU-hour, 8-GPU instances). `check/check_l6.py`: 64 prose numbers against `out/l6.json`.
- **Advanced tab** (`parts/30_tab_adv_a..g`): the old Reading tab whole, sections renamed A1 to A8 with a one-line "Extends" opener naming the lesson section each extends. Corrections: DeepSeek-V3's MFU shown on the FP8 peak it trained in (17.6%; BF16 35.1% as the other convention), the "No NVIDIA GPU was available" claim replaced (the M1 Pro run predates the bench), SemiAnalysis's 73% dated (December 2024) and no longer called a ceiling, the 345 / 295 / 308 crossovers told apart, 34sbh "1.4 times low" made 1.44 per layer and 1.56 with the logits, 2026-10-05 prices dated against the Reading tab's. Training memory (A3) and roofline (A2) now name their owners (LLM training lesson 3; hardware lesson 4). Page checks (`check_ui.mjs`, `check_stages.mjs`) now open the Advanced tab first.
- **Further reading**: the course's lessons (4, 5, 7 coming, no link), older hardware pages to be rebuilt, scaling laws, batching and KV cache, observability and cost, and Databricks' MBU article.

### Length judgement
| | Before | After |
|---|---|---|
| Reading, core (230 words a minute) | 24 min | 31 min |
| Reading, closed asides | 11 min | 2 min |
| Advanced | none | 26 min, plus 12 (the old Reading, with openers and corrections) |
| Ledger / planner / Further reading | 2.0 / 2.7 / 2.8 min | 2.0 / 2.7 / 3.7 min |
The new Reading is longer than the old core because it teaches from the bench up (each idea counted, then measured, then accounted), where the old one assumed the reader knew what to count; the old depth is not lost, only moved to Advanced.

### Knowledge ledger
561 units: core 251, depth 272, fat 38, problems 0. The old Reading's 148 core units became depth (now in Advanced); 238 new Reading units (core, depth for closed asides); the new section nav is fat. Every fat unit is navigation, a wind-up or a duplicate, each with a note.

## Review round 1 (2026-12-18)
Reports in the review workspace (cold read: opening 5, s1 4, s2 4, s3 3, s4 3, s5 4, s6 5; checker; expert, 5 errors). Every item re-verified before applying; new numbers in `lesson_numbers.py` (`out/l6.json`) and `recompute.py`.
- **Llama 3.1 8B counted with its untied input table read in full** (expert error 1, recurring): N = 7.50B (8,030,261,248 - 128,256 x 4,096). Decode at 4,096 tokens on an H100: 15.01 GB of weights, 215 and 4,343 tokens/s at batch 1 and 64 ($5.92 / $0.29 at $4.59; $5.14 / $0.26 at $3.99; 20 times, not 21); prefill 66.6 ms (133.2 at 50%); 70B 32K 1.51 s, attention 24%; 6ND 6.75e23, 474K H100-hours, card 3.1 times, card-implied MFU 13.0%; costs $1.89M / $2.10M, 732 H100s; B200 208K hours, $1.39M / $1.55M, 322 GPUs (now rounded up, error 5); fleet 4 and 78 H100s. Fixed in sections 4, 5, 6, Fig. 1 (hero), A4, A6, A7, drills 6 and 7. The root's calculator (copied unchanged into the planner tab) still counts the full table: `recompute.py` keeps its values as `root_*` for `check_page.mjs`, and the prose uses the corrected ones.
- **A2**: "crosses over nearer 308 sequences" replaced: at 4,096 tokens an 8B decode step tops out near 32 FLOPs per byte; it reaches the ridge only below about 390 tokens of context (error 3). **Section 3 table**: attention is six times its floor (time), not "below" it (error 4).
- **Section 3** (the single change): one MFU in the main line, 53.3%, attention by its causal half, against the datasheet; the clock-held (44.0%) and measured-roof (50.6%) shares moved to a closed "Which peak?" aside with their purposes; the profiler table's floors now sum to the step's 66.1 ms (matmuls 55.0, causal attention 2.9, optimizer 8.2); compiled 55.9%; the Tempting box names both steps.
- **Sections 1 and 4**: grouped-query attention (14 query heads, 2 key-value heads; owner linked) and the gate, up and down matrices in prose, deriving 44.07 M and 12,288 bytes per position; the 160-slot static cache (lesson 4); "24%" and "MBU 23%" said to be one ratio; prefill's attention left out with why (under 1%).
- **Section 5**: perfect scaling stated, the 40% MFU labelled an assumption, H100 SXM, HGX and B200 introduced; Lambda's own labels "NVIDIA HGX H100" and "NVIDIA HGX B200".
- **Smaller**: mixed precision in a clause; the 4,096-token run introduced before its column; energy per token from the power reading, with why. "Power over short runs is a lower bound" now gives the world's reason: the power reading lags the load. Not the lead's "energy counter under-counts over short windows": the world README says the counter under-counts when polled often, and the short-run figures do not use the counter.
- A3: the 4.47 GB output is split into 4.20 GB of FP32 logits and 0.27 GB of final norm; the garbled 1.56 sentence is fixed. A4: the figure title now names DeepSeek-V3's FP8 18%. Drill numbering was already right in the built page.
- **Lessons 4 and 5 linked** (opening, sections 1, 3, 4, A2, Further reading with their times).
- **Paid for**: the code blocks of sections 1 and 5 cut (their arithmetic is in the prose and tables); section 3's three-peak paragraph and 6N-only line moved out of the main line. Reading 31 to 32 min (+3 closed), Advanced 26 to 27 min (+12).
- Checks: check_l6 72/72, check_embed 111/111, check_page 65/65, check_ui 350 states, check_stages and verify_layout clean except the buddy's file:// fetches (and the unchanged tools tabs' full-width calculators), term_order 0, ledger 0 (561 units: core 248, depth 275, fat 38).

## Review round 2 (2026-12-18)
Reports: cold read (every number rebuilt and correct; s3 and s4 at 3), expert (2 small errors). Each item verified before applying.
- **"Which number divides by which"** box at the start of section 3: floors and ceilings on the measured roofs (220.7, 1,684); MFU and MBU on the datasheet (209.5, the bf16 row with fp32 sums at half rate on this GeForce card, lesson 5 linked; 1,792); model FLOPs count attention by its causal half. Sections 4 and 5 refer back to it. One wording per kind of percentage: section 4's recap gives 24% / 23% / 78% as shares of the ceiling, with the MBUs (23%, 73%) named; the MBU paragraph names both ratios. The summary table's column is now "Measured ÷ ceiling" for every row, with MFU or MBU in brackets. The training row is 58% (35,788 / 61,985).
- **Section 3**: "as the GPU does them" became "model FLOPs" (doing what the GPU does is HFU). The gaps row says CPU launch time was not measured; kernels average 42 µs (110.5 ms / 2,615), which leaves the CPU room to queue ahead. The attention row now says what was measured. The code block was cut, which also removes the expert's comment error (0.533 against the 0.532 it printed).
- **Section 4**: the static cache is defined in a clause, with lesson 4 linked. The batch-64 fixed costs are hedged ("likely"; the step is 0.42 ms longer). New: TTFT 41.5 ms for 64 prompts.
- **Sections 1 and 2**: the gate matrix in a clause, and the 86,016 factors labelled. Attention's 2.5 moved to the "Why" aside: two products forward, five backward (scores recomputed for memory, then the gradients of values, scores, queries and keys).
- **Section 5**: the 40% MFU stays an assumption, with both directions given. Full-rate H100 and B200 rows against the bench's half-rate row. **Section 6**: NVML defined; $0.017 is decode only, all slots full, no prefill.
- **Opening**: the short-run power note now follows the world README: the reading lags by about a second and can show the previous run.
- **Not applied, item 8**: the "1,792 / (8.03 + 4.29) GB = 145 tok/s" text is in `parts/22_js_calcd.js`, the root's calculator data copied unchanged and checked against the root. It is fixed with the root's calculator: by this page's rule it is 1,792 / (7.50 + 4.29) = 152.
- **Main line kept flat** (7,332 words against round 1's 7,334). Paid for by: cutting the section 3 code block and section 1's lesson 4 navigation line; folding the "Where the rest goes" floor sentence into the box; trimming the full-square note, the prefill output-layer clause, the decode-MFU sentence and the recap.
- Reading 32 min, plus 3 in closed asides; Advanced 27 min, plus 12 (unchanged).

## Review round 3 (2026-12-18)

Reports: section 3 and 4 at 3 of 5, the rest at 4 or 5; the expert found one error.

- Error fixed: model FLOPs now follow PaLM's convention (attention forward once, backward twice, causal half): 2.964 + 3 x 0.088 / 2 = 3.096 GFLOP per token, MFU 52.9% (was 53.3%, which counted the flash kernel's recomputed scores). 53.3% is now the step's HFU. Compiled 55.5% (was 55.9%), 4,096-token run 53.8% (was 55.1%), at the clock held 43.6%, against the roof 50.2%, matmul share 96% of model FLOPs. New keys in lesson_numbers.py (`*_model`, `s1k_hfu`, `s1k_mm_share_model`, `prof_mm_frac_clk`, `dec7_mfu`, `breakeven_mfu_*`, `dec1_j_dram_l3`); check_l6 now 83 numbers.
- Section 3: the "Which number divides by which" box and the "Which peak?" aside replaced by one table of the step's ratios (numerator, denominator, question), with a note on which denominator floors and utilizations use; the full-square counter's 55.9% is labelled as not an MFU; the matmul row says the roof was measured at 2,647 MHz (81% of the peak at the 2,910 MHz held); attention row rewritten and the fused (flash) kernel named.
- Section 4: decode MFUs referred to both models (0.2%, 0.6%); 23% and 24% explained as one step over two bandwidths; prefill said to run eager. Not done: why 64% against lesson 4's 88% and what fills batch 64's extra 0.42 ms (not in the runs).
- Section 1: the 71,552 elementwise biases and scales excepted; the 7B's 52 M attention given its shape (lesson 4 linked); GQA saves bytes, not attention FLOPs.
- Section 5: break-even MFUs against the bench's measured bill (B200 27%, H100 37%); "With 40% MFU".
- Section 6: "17% more time (2.82 ms against 2.40)"; a closed aside sets lesson 3's 238 pJ per byte (0.24 J) against 574 mJ per token (rest not split).
- Summary: batch-64 row hedged "likely" with MBU 22%; glossary MFU updated.
- Main line held at 7,332 core words (audit_pages.mjs) by condensing sections 2 to 6's recaps and paragraphs; ledger rekeyed (19 units), 0 problems.

## Review round 4 (2026-12-18)

Reports: section 3 at 3, every other section at 4 or 5; the expert found one error.

- Section 3: the main line keeps only the MFU (52.9%) and measured over ceiling (58% of 62,000 tokens a second), after one sentence that the datasheet's 209.5 assumes the 2,407 MHz boost clock and the card ran faster, so the measured roof (220.7) sits above it. The other ratios (HFU 53.3%, 43.6% at the clock held, 50.2% against the roof, compiled 55.5%, the counter's 55.9%) and the denominators note moved into one closed aside, "Other ratios you will see quoted, and what each answers", which defines HFU first (the separate HFU aside merged into it). Matmul row: 93% of the measured roof in the main line, with one sentence on the 2,647 MHz roof against the 2,910 MHz run; the 81% at the clock held is in the aside. Added a clause that the missing 47% is not idle time (gaps are 4% of the step).
- Error fixed (section 6 aside): 0.24 J is about 401 W over the 0.59 ms the 990 MB need at full bandwidth; the step draws 239 W (573.8 mJ / 2.404 ms) for 2.40 ms, four times as long; the 0.34 J difference is a lower power held longer, not split.
- Sections 1 and 2: N is the multiplied weights, the whole parameter count to within 0.015%; attention's share by the causal convention, 4.5% at 1,024 and 18% at 4,096 (10% and 42% as counted, full square), in the So far line and section 5's aside. Section 1's long paragraph split in three.
- Section 5: 53.1% labelled "(compiled, 6N only)" in prose, table and caption.
- Section 6: batch 64's growth: the caches add 12.5% to the bytes, 0.07 ms at full speed, against 0.42 ms grown (rest not split); $0.017 called a lower bound. Section 4: faster memory would shorten only the bytes' 0.59 ms, a quarter of the step. H100 and B200 rows already say "assumed MFU": no change.
- New keys: attn_add_*_model, dec1_bytes_ms_l3, dec1_w_from_mj, dec1_time_ratio_bytes, dec64_cache_add, dec64_cache_ms; check_l6 89 numbers. Main line 7,266 core words (was 7,332); ledger 6 units rekeyed, 0 problems.

## Review round 5 (2026-12-18)

Reports: section 3 at 3, the rest at 4 or 5; the expert found one small error.

- Section 3: a "Which peak?" paragraph (82 words) before the worked instance: utilizations divide by the datasheet (209.5 TFLOP/s, 1,792 GB/s), floors and ceilings by the measured roofs (220.7, 1,684); the compute datasheet sits below its roof (boost clock 2,407 MHz), the memory one above; model FLOPs count attention by its causal half, backward at twice forward. "58% ... while its MFU is 52.9%: one step against two denominators". The "Other ratios" aside is unchanged except its 81% now says median clock.
- Error fixed: "The 47% that MFU leaves out is not idle time: kernels fill all but 4% of the step" (4.4 / 114.9 = 3.8%). Floor sentence softened: 2,910 MHz is the step's median clock; the matmuls' own clock was not measured.
- Section 4: MBU and prefill point to "section 3, Which peak?"; prefill's 67.7% MFU above its 64% of ceiling explained by the datasheet sitting below the roof; batch-64 MBU 22.0% given in the MBU paragraph; 357.9 M traced to section 1's attention, MLP and normalisation rows (44.07 + 313.79 + 0.04); 142 TFLOP/s = 5.88 TFLOP (64 x 91.89 GFLOP, output layer included) over 41.5 ms.
- Section 2: 4.5% shown as 1.5 x 0.088 / 2.964 (section 3); 10% and 42% labelled "full square, backward 2.5 times" (also in section 5's aside); the table's attention row says it covers all positions.
- Section 1: the 7B's 52 M as 4 x 129 x 3,584 x 28 = 51.8 M; the normalisation row and text say the 2N rule still counts the elementwise weights at 2 FLOPs.
- Section 6: 14.2 mJ is at the power run's 22,550 tokens a second. The aside already says "not split". Summary: "93% of the measured roof".
- Main line 7,346 core words (round 4: 7,266; +80, under the paragraph's 82, paid by condensing sections 1, 4 and 5); ledger 4 units rekeyed, 0 problems.

## Review round 6 and final polish (2026-12-18)

Sixth newcomer read: opening 5, sections 1, 5 and 6 at 4; **sections 2, 3 and 4 ended at 3**. Expert: no errors. No review round follows this polish; every change below was checked against out/l6.json.

- Section 2 (ended at 3): a main-line table of the three ways to count one training token at 4 x 1,024 tokens: as counted (full square, backward 2.5 times) 3.272 GFLOP, PyTorch's counter; hardware (causal half, backward 2.5 times) 3.118, the work the GPU does and the attention floor; model (causal half, backward 2 times) 3.096, the utilization. The So far line, section 3's worked instance and the 2.5 aside now point to its rows instead of repeating the conventions. The backprop sentence was wrong (a weight's gradient uses the layer's input and the output's gradient, not the weight); rewritten as two matrix products.
- Section 3 (ended at 3): "58% against 52.9%: one step against two denominators" was wrong (against the roof the MFU is lower, 50.2%). Now: the floor also credits the optimizer's memory time and attention at the hardware count; model FLOPs alone take 57.5 ms at the roof, 8.6 ms less than the 66.1 ms floor (new keys s1k_model_at_roof_ms, s1k_floor_minus_model_ms). "Which peak?" no longer carries the convention (section 2's table does).
- Section 4 (ended at 3): decode paragraph split; H100 explained where first used; the 7B's 73.3% MBU and 78% of ceiling named as one step against two bandwidths, as for the 0.5B.
- Section 1: "we keep the 71,552 elementwise weights in N; the error is 0.015%"; 129 positions explained in the table; SiLU in a clause.
- Main line 7,383 core words (+37 for the table); check_l6 94 numbers; ledger 2 units rekeyed, 0 problems.

## Wiring pass (2026-12-19)

The root's Chip atlas and Performance calculator tabs moved to lesson 13 (choosing_and_sizing). Pointers to them now name lesson 13's Chip atlas or Sizing calculator. `parts/22_js_calcd.js` and `23_js_calcx.js` are now this page's own copies. The root parts they came from are gone, and `recompute.py` still imports the root's `src/calc/model.py`. Two changes were made to the copied data, both checked against lesson 13's data by `check/check_page.mjs`:
- **Multiplied weights (Pmul).** FLOPs count only the multiplied weights: an untied input table is looked up, not multiplied. The planner's training FLOPs use Pmul. DeepSeek-V3 counts 36.63B, not the 37.55B active, so its MFU is 17.1% on the FP8 peak (was 17.6%) and 34.3% on the BF16 peak (was 35.1%), in Advanced A4 and A6; the dense-equivalent FLOPs ratio is 670.1B / 36.63B = 18.3 (was 671.0B / 37.55B = 17.9). The fine-tune example takes 4.0 hours (was 4.2), as the root's worked example now does.
- **Prices.** The H100 and B200 are priced at Lambda's $4.59 and $7.69, read 2026-12-19 (was $3.99 and $6.69, read 2026-10-05). In the Advanced tab:
  - cost per million tokens: $5.92 and $0.29 (was $5.14 and $0.26)
  - the 8B run: $2.18M, and $2.42M with goodput (was $1.89M and $2.10M)
  - the same run on the B200: $1.60M and $1.78M (was $1.39M and $1.55M)
  - Llama 3 405B: $121M (was $105M)
  - the card's hours: $6.7M (was $5.8M)
  - the fine-tune: $145 (was $135)
  The planner's default price is now $4.59.

check_embed 111/111, check_page 73/73, check_l6 94/94, ledger 10 units re-keyed (problems 0). `out/l6.json` is unchanged: the Reading tab already used these prices, and no number in it depended on 37.55B.
- Follow-up (same day): `parts/23_js_calcx.js` is now lesson 13's calculator model (FLOPs on Pmul; decode reads one input-table row per sequence), checked byte for byte against lesson 13's file, so the planner's serving rows show the text's $5.92 and $0.29 at $4.59; the planner's prompt says about 730 H100s (was 780).
