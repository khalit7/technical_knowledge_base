Source of the interactive HTML on the Notion page "Quantization and Precision" (child of Topic: llm-training-and-post-training). Storage key `quant-tab`.

Build: `bash build.sh` writes `../index.html` from `parts/` (01_head, 02_split, 10_header, 20_read*.html, 3x_tab_*.html, every *.js in its own script, 99_js_tabs.js last).

## Rebuilt as lesson 13 (2026-12-16 course)
**What changed.** The page is now lesson 13 of the LLM training course (`../../src/course.md`), "Quantization and precision for deployment". The Reading tab was rewritten from zero around the course's running world: robin-sft (27,435,520 weights) quantized every way the lesson teaches and measured with the world's evaluation (held-out loss on 4,883,712 tokens, KL and top-1 flips against robin-sft, the Words task's word use against a noise floor of four seed sets). Seven core ideas, each a heading with a definition box: quantization (scale and zero point), granularity, measuring the damage, weight-only against weight-and-activation (with a real int4 kernel timed on the RTX 5090), activation outliers (robin against the guest Qwen2.5-0.5B-Instruct, whose first position carries massive activations), GPTQ and AWQ, and QAT (with a control run). "At scale" boxes, "Tempting, but wrong" boxes, optional checks and "Why ...?" asides follow the course conventions. The old Reading sections 1 to 7 and the mistakes moved, whole, to a new Advanced tab as A1 to A7 (headings renamed, each with an "Extends section N" lead, figures renumbered Fig. A-1 to A-10); A8 (sparsity and one-shot pruning: SparseGPT, Wanda, 2:4) and A9 (every robin run, written by `make_data.py`) are new. The old 3D GPTQ stage was replaced by a 2D stepper in Reading section 6 (same `QV.gptq()` numbers); the QAT diagram (`29_js_rd_qat.js`) moved to Reading section 7.

**Corrected (inventory `src/course_ops/inventories/inv_b.md`, section 2).** "Newer, smaller, more heavily trained models lose more" now sourced to Ouyang et al. 2024 (arXiv 2411.17691); the MXFP4-on-AMD claim now cites AMD's ROCm documentation (CDNA 4 / MI350) instead of a vendor blog, and that blog left Further reading; "AWQ often wins on throughput" keeps its unconfirmed label; the header no longer says "data as of October 2026" (the old layer was measured in October, the robin runs in December, both stated); the ternary paragraph (A5) no longer says Bonsai was "built ternary rather than converted" (it starts from a Qwen base) and now agrees with the Distillation page that a ready ternary model can be a good trade.

**Reading time.** Before: Reading 34 min plus 11 in closed details, all on one real Qwen layer. After: Reading 38 min plus 4 in asides and checks; Advanced 41 min plus 11 closed. Longer because the main line now teaches from zero (definitions, a worked group of weights, the noise floor, memory-bound decoding, the guest's outliers, a control run for QAT) where the old page assumed them; the old depth is kept whole in Advanced.

**Ledger.** 288 units (261 old, 27 new for the lesson's main line): core 202, depth 69, fat 13, owned 2, volatile 2; `ledger.py check` 0 problems. Each unit has a `home`: Reading main line 32, Reading aside 1, Advanced 202, Further reading 36, fat 13, owned 2, volatile 2. The 13 fat units are navigation, pointers to the removed tabs and one wind-up sentence.

**Runs** (`src/run.sh <part>`, under the bench lock; outputs in `src/out/`): `measure.py weights noise` (the RTN sweep, about 10 min), `acts` (activations, SmoothQuant, KV cache), `methods` (GPTQ, AWQ), `qat` (four one-epoch runs), `guest` and `GUEST0=1 ... guest` (Qwen2.5-0.5B-Instruct at a pinned revision), `bench` (int4 kernel timing); `examples.py` runs on the CPU. About 35 GPU-minutes in all. Fake quantization (quantize, dequantize, compute in bf16) everywhere except `bench`, which runs PyTorch's real `aten._weight_int4pack_mm` and checks it against fake quantization (0.3%). `make_data.py` writes `parts/24_js_qz_0data.js` and `parts/30_tab_adv_y.html`; `build.sh` runs it. Checks: `checkpage.sh` fail=0, `term_order.py` 0 problems (`terms.json`), `ledger.py check` 0, `verify_layout.mjs` (only the buddy's file:// fetch errors, the same on every page), `check_visuals.mjs`, `check_page.mjs` and `check_stages.mjs` updated for the Advanced tab.

## Before lesson 13: tabs and parts (the Reading parts below are now the Advanced parts 30_tab_adv_a/b/c.html)
 (rebuilt 2026-10-23 to the teaching contract)
| Tab | Parts | What |
|---|---|---|
| Reading `t-read` | `20_read.html` (styles, the idea in one sentence and the hero in a split, in one screen, section 1 formats in two splits), `20_read_b.html` (2 sharing a scale with the Fig. 2 stage, 3 PTQ with the Fig. 4 GPTQ stage), `20_read_c.html` (4 outliers: the Fig. 6 stage, the migration explorer, the whole-layer W8A8 chart, the rotation widget), `20_read_d.html` (5 QAT, ternary, 6 training with the Fig. 10 stage, 7 serving and names, mistakes); JS: `21_js_qdata.js` (generated data), `21_js_rd_common.js` (template), `22_js_qcore.js` (quantisers, `window.QF`), `22_js_qviz.js` (pure computations behind the visuals, `window.QV`: hero, rot, gptq, scope, mig), `23_js_rd_formats.js`, `23_js_rd_hero.js`, `25_js_rd_layer.js`, `25_js_rd_migrate.js` (the migration explorer, a widget), `27_js_rd_rot.js`, `29_js_rd_qat.js`, `30_js_s3.js` (renderer v2, the template `25_js_s3.js` unchanged, renamed so it loads before the scenes), scenes `32_js_sc_scale.js`, `33_js_sc_gptq.js`, `34_js_sc_out.js`, `35_js_sc_tr.js`, `31_js_bits.js` | sections 1 to 7 core; depth in closed `details.dp` blocks |
| Further reading `t-more` | `39_tab_more.html` | |

## Data pipeline and checks
Needs `uv`; downloads Qwen2.5-0.5B, about 1 GB, into the Hugging Face cache (not rerun on 2026-10-23):
- `uv run --with torch --with transformers --with numpy python probe_layers.py` (layer survey, used once to choose the layer)
- `uv run --with torch --with transformers --with numpy python quant_lab.py model.layers.8.self_attn.q_proj` (whole-layer results)
- `uv run --with torch --with transformers --with numpy python export_data.py` (writes parts/21_js_qdata.js)

Checks (all rerun on 2026-11-10, all pass):
- `uv run --with numpy python check_ref.py && node check_js.mjs`: JS quantisers against qformats.py (21,569 values, worst 5.6e-17).
- `../../../../../.venv/bin/python3 visuals_ref.py && node check_visuals.mjs`: the visuals' JS (`22_js_qviz.js`) against numpy (98 values since 2026-11-10, worst 1.2e-15: the hero, the rotation, GPTQ, Fig. 2's five scopes on four rows and the migration on the slice) and eight prose numbers quoted from them.
- `python3 recompute.py | diff - recompute.txt`: every derived number (unchanged).
- `node src/check_page.mjs [shots dir]` (from the repo root): every control in 920 px light and 390 px dark with reduced motion, every stage step through its list, the migration explorer, the recipes, NaN/undefined scan, element screenshots.
- `node src/check_stages.mjs [shots dir]` (from the repo root, about 3 minutes; added 2026-11-10): the four stages play once in view at 1400 and 920 px light and 390 px dark, stop redrawing off screen, never move under reduced motion, step to their last step with one list item per step; scene labels neither overlap nor touch the card edge nor point outside it at 1400 px, on every step and mid-tween; splits two columns at 1400 px only; the step lists' static numbers equal what the scenes compute; a few numbers recomputed independently; the heaviest scene's frame time (about 4.5 ms).
- `python3 html_utils/ledger.py check <page>` (from the repo root): problems 0.

## The 2026-10-23 rebuild: what changed and why
- **Top**: the core idea in one sentence (a low-precision number is a code times a shared scale; the loss depends on how many share it and whether an outlier sets it) and a new static hero on real weights: an ordinary block of Qwen2.5-0.5B's layer 8 q_proj in INT4 with the per-tensor scale (all 32 weights stored as 0, the step 8.5 times the block's largest weight) against its own scale (2 zeros, 10.1%). Then you need, new terms, and the old "At a glance" table as "In one screen".
- **Tabs folded into Reading.** The Bit explorer moved into section 1 beside the formats it explains (its limits table into a closed block, its block calculator into a closed block in section 2). The One real layer tab was split by claim: error against bits beside the scope claim (section 2, with a phone layout as sorted bars), a new weight-error against output-error chart beside GPTQ and AWQ (section 3), the W8A8 bars and SmoothQuant's α curve beside the SmoothQuant claim (section 4), the table and AWQ's α curve closed.
- **Mechanisms that had no visual got one** (computed in `22_js_qviz.js`, checked against `visuals_ref.py`):
  - GPTQ: a stepper of the paper's Algorithm 1 on one illustrative row of four weights (labelled illustrative): w2 rounds to −0.75 instead of −1.00 after column 1's error is pushed into it; output error 8.5% against 32.9% for round-to-nearest, weight error 13.0% against 12.4%. Illustrative because the shipped slice has 16 evaluation tokens only, and a Hessian from them would be in-sample.
  - Rotation: one real token before and after a 64 × 64 Hadamard rotation of the outlier slice (toggle-compare, token slider): largest over median channel peak 15.4 to 2.0, 4-bit per-token activation error 30.4% to 13.8%, product unchanged to 1e-15.
  - QAT: a static diagram of fake quantisation and the straight-through gradient.
  - Mixed precision, FP8 and NVFP4 training (now owned here per OWNERS.md): one linear layer's three matmuls with the format of each input under five recipes (fp16 mixed, bf16 mixed, Transformer Engine FP8, DeepSeek-V3 fine-grained FP8, NVFP4), each with its sourced caption.
- **Order**: formats, sharing a scale, PTQ, outliers, QAT and ternary, training, serving and names (mixed precision moved after the scaling sections because FP8 and NVFP4 training reuse per-tensor, per-block scales and Hadamard rotations).
- **Formats table** now lists fp32, tf32, bf16 and fp16 too (this page owns the formats ML uses; how bits encode a value stays linked to Numerical computing for ML, sections 2 to 4).
- **Closed (depth)**: format limits, the block calculator, the layer table and method notes, SmoothQuant's per-model α and speedup claim, rotation results, AWQ's α, QAT practice and the published-cost table, Bonsai's numbers and the BITCOS packing arithmetic, low-precision RL and STEPQuant, the names table outside GGUF, the dual 5090s note, two mistakes.
- **Mistakes**: "bf16 is more precise", "4-bit means 4 bits", "lower weight error is better", "integers beat floats" and "convert to MXFP4" were restated by the core and are now core sentences beside their visuals; "uploader's perplexity" and "quantise from the original" stay as closed items.
- **Stale pointer fixed**: the memory calculator is PEFT's (section "Memory: full fine-tuning, LoRA and QLoRA"), not the root's Machinery section; the "you need" line, the PEFT and root cards in Further reading say so.
- **No autoplay**: `21_js_rd_common.js` and `99_js_tabs.js` are the skill templates (storage key `quant-tab`); the block and migration animations no longer start on a mode press.
- **Moved elsewhere**: TRACE, TRIAGE and KV4-RL details now live only on RL for LLMs (one pointer sentence kept); Unsloth Dynamic 3.0's details are a dated product fact (tech news 2026-08-24 carries the release; the docs stay in Further reading).

## Length judgement
| | Before (2026-10-23 audit) | After |
|---|---|---|
| Reading, core (230 words a minute, `html_utils/audit_pages.mjs`) | 24.2 min (5,561 words) | 25.1 min (5,779) |
| Reading, closed details | 1.1 min (252) | 10.1 min (2,329) |
| Other tabs, core | Bit explorer 2.8 + One real layer 2.7 = 5.5 min | none |
| Core total, excluding Further reading | 29.7 min | 25.1 min |
| Visuals drawn in Reading | 3 | 12 |

Why 25 minutes is right: the page owns seven things (formats, scaling granularity, PTQ with GPTQ and AWQ, outliers with migration and rotation, QAT, mixed-precision, FP8 and 4-bit training, the serving stack and its names), each with its picture inline and its numbers. The core grew by one minute only although it absorbed the two tabs (5.5 minutes) and five new visuals: provenance, per-model tables, published-result tables, RL and recurrent-state news and the names table moved to closed blocks (closed time 1 to 10 minutes). About 640 of the core words (2.8 minutes) are script-written output: the bit explorer's rows, the animations' captions, counters and controls, and the chart labels, read while using them (counted on 2026-10-23).

## Knowledge ledger (`ledger.json`)
240 units: core 161, depth 64, fat 12, owned 2 (TRACE and KV4-RL on `models_and_training/topic_rl/rl_for_llms`), volatile 1 (Unsloth Dynamic 3.0, `whats_new/tech_news/2026_08_24_tech_news`). 234 drafted by `ledger.py init`, 6 added by hand for script-rendered content (limits table, layer table, W8A8 bars, block counters, explorer presets, block calculator). Fat units carry a `note` (pointers to removed tabs, the old nav, a wind-up).

## Earlier history
Overlap fix (19 October 2026): GGUF types are owned by "Local and on-device inference" (3c65c17b0d0d81f7a144fe25d799e811, sections 3 and 4, Quant ladder tab) and the container by "Model formats" (section 4); float bit layouts and the measured loss-scaling mechanics by "Numerical computing for ML" (3f05c17b0d0d81d6af0be4a9a2edba8d, sections 2 to 4 and 11). Facts the owners lacked were moved there first.
2026-10-26 (final follow-up sweep): links to the merged Model formats page now point to Local and on-device inference section 3; its Further reading card removed and the Local card names the file formats.

2026-10-26 (final follow-up sweep, second batch): the FP8 accumulation note links Numerical computing section 5 (why long sums in a narrow accumulator drift).

## 2026-11-10: the split layout and four 3D stages (renderer v2)
The 2026-11-06 rollout (briefs `rebuild-page.md` and the layout-rollout brief (retired; in git history)). Templates copied unchanged: `02_split.html` (in `build.sh` after `01_head.html`), `25_js_s3.js` (as `30_js_s3.js`), `21_js_rd_common.js`, `99_js_tabs.js` (key `quant-tab`). `build.sh` writes the em-dash test as `ED=$(printf ...)`.

| Tab | Section | Layout | Visual | Step list |
|---|---|---|---|---|
| Reading | Top (idea, you need, terms) | split | Fig. 1 hero, 2D static | no |
| Reading | In one screen | full width | table | no |
| Reading | 1 Formats | two splits, then the table full width | range bars 2D; bit explorer (tool) | no |
| Reading | 2 Sharing a scale | split | **3D** `stg-sc` (Fig. 2) | yes, 6 |
| Reading | 2 (whole layer) | split | Fig. 3 error against bits, 2D | no |
| Reading | 3 PTQ, GPTQ | split | **3D** `stg-gq` (Fig. 4) | yes, 5 |
| Reading | 3 AWQ | split | Fig. 5 weight against output error, 2D bars | no |
| Reading | 3 below 4 bits | full width | none | no |
| Reading | 4 Outliers, migration | split | **3D** `stg-out` (Fig. 6) | yes, 6 |
| Reading | 4 migration explorer | split | 2D widget (method, α) | no (widget) |
| Reading | 4 whole layer W8A8 | split | Fig. 7 bars and α curve, 2D | no |
| Reading | 4 Rotation | split | Fig. 8 one token before and after, 2D toggle | no |
| Reading | 5 QAT | split | Fig. 9 fake quantisation and STE, 2D static | no |
| Reading | 5 ternary | full width | none | no |
| Reading | 6 Training | split | **3D** `stg-tr` (Fig. 10), recipe buttons | yes, 4 |
| Reading | 6 rest, 7 Serving, mistakes | full width | none | no |
| Further reading | | unchanged | | |

**Stages and their data.** `stg-sc`: `QV.scope()`, rows 223, 222, 448 and 0, input columns 0 to 63, quantised by `QF.qgroup` (the port of `qformats.py`) per tensor, per row, per 32 (INT4), MXFP4 and NVFP4; `visuals_ref.py` recomputes every row error and zero count in numpy. `stg-gq`: `QV.gptq()` (the illustrative row, unchanged) and H = 2XᵀX of its six inputs. `stg-out`: `QV.mig('w8' | 'sq', 0.75)` and `QV.rot()` on the shipped slice (16 tokens x 64 channels, 8 output rows); α = 0.75 is the best α on the whole layer (`quant_lab.py`'s curve); `visuals_ref.py` recomputes the migration. `stg-tr`: the five recipes of the old chip table plus Thinking Machines' NVFP4-forward, MXFP8-backward MoE-expert recipe (`tm`, from its 13 November 2026 blog), each sourced in its caption (`check_page.mjs` and `check_stages.mjs` step through all six); the grid cell counts on the plates are illustrative (said in step 1). The scenes write their numbers into the step lists (spans `data-sc`, `data-gq`, `data-out`); the static HTML carries the same numbers and `check_stages.mjs` fails if they differ. Labels stay hidden while the camera glides to another view and fade in after, so none points at a place it has left.

**Removed**: `24_js_rd_block.js` (the 2D five-scope animation with row and block selectors: the stage shows all four rows and two blocks at once), `26_js_rd_gptq.js` (the 2D stepper), `28_js_rd_train.js` (the 2D chip table); the migration animation became a widget (no steps, no autoplay: the stage teaches the mechanism, the widget explores α and AWQ), its computation moved into `QV.mig` so the stage and the widget share it and numpy checks it.

**Kept 2D**: the hero (two strips to scale, a flat comparison the stage then elaborates), the range bars (log axis), the bit explorer (a tool), error against bits (log scatter), the weight-error bars, the migration explorer (heat maps), the W8A8 bars and α curve, the rotation close-up (one token's 4-bit levels, a toggle), the QAT diagram (a flow). No real image: the page is about number formats and methods, not a physical object; nothing a photo would show is missing.

**Length**: Reading core 6,285 words (27.3 min) before, 7,209 (31.3 min) after; closed 2,360 (10.3 min) unchanged; Further reading 670 unchanged. Visuals inline 12 before, 13 after (four of them now 3D stages). The growth is the four step lists (about 900 words): the old animations wrote their captions by script, invisible to the audit; they are now static text on the left, with no per-step caption repeating them, and the MXFP4 paragraph was shortened where step 5 now carries it. Why about 31 minutes is right: as before, the ledger is mostly core (172 core against 65 depth), the page owns formats, scaling granularity, PTQ, outliers, QAT and low-precision training, and each mechanism now has its picture with its steps spelled out.

**Ledger**: 252 units, core 172, depth 65, fat 12, owned 2, volatile 1, problems 0. Six units added by hand for the stages' step lists; nine re-keyed for the new wording (the block and migration animations' captions); 21 Further-reading keys that contained a quoted reading time re-keyed on the words.

**Checks fixed honestly**: `check_page.mjs` no longer asserts that nothing plays (stages autoplay since 2026-11-06; `check_stages.mjs` checks autoplay and reduced motion); `check_visuals.mjs` checks the GPTQ prose in its new wording and Fig. 2's per-tensor step.

## Review round 1 (2026-12-16)

Reports: `review/2026-12-16_{checker,coldread,expert}_v1.md`. Every claim checked against `out/*.json` before fixing.

- Section 5: the guest's failure is now a five-step list (one position reaches 1,704; a dynamic scale's step 13.4 rounds ordinary values to 0; the static scale, calibrated off the first position so it fits ordinary tokens, clips; SmoothQuant cannot reach the down input; the fixes: keep that position in 16 bits, static 1.825 / KL 0.174, dynamic 1.814 / 0.155, or per-token scales 1.723 / 0.050). The earlier "1.81 (KL 0.16)" was the dynamic row quoted as the static one. LLM.int8() is described before it is named, and it keeps channels where this keeps a row. SmoothQuant's exponent bracketed; why smooth when per-token did better (run-time cost); blocks 4 and 5 (95%, 98%; block 6 is 84%); medians per layer (0.04, 0.12); the 25 is now "the largest value, 25.1".
- Section 6: GPTQ's update is weighted by H^-1, not by how inputs move together; the moves (+0.097, +0.006, -0.019) set beside the normalised H row (0.98, 0.31, -0.09, now in `examples.py` as `gptq_toy_cos`); the six inputs listed; AWQ's mechanism in one clause; "15% to 20%" is RTN against GPTQ. `check_visuals.mjs` checks the three moves.
- Section 4: 2:4 sparsity doubles the datasheet figure; 93.9 (bf16) and 79.1 (int4) labelled; pre-fill and decoding defined; 14.6 MB was every weight at 4.25 bits, now 14.8 MB with the position table and normalisation weights (139,776 numbers) in bf16 (`examples.py`, `sizes.int4_g64_with_table_bytes`).
- Section 3: flips also differ (2.3% vs 1.0%); the four seed sets of 800 answers; 97.5%; Dutta's flips are answer-level; KL's direction in the definition.
- Section 1: fake quantization defined in the main line; activations defined in the zero-point paragraph, which uses x; the opening explains chats, the evaluation and temperature; 4.0 vs 4.25 bits; bf16 rounding at most 0.39% (2^-8); "about 406 GB"; -8 named as the unused pattern.
- Section 2: 48 = 8 blocks x 6; MXFP4's 8-bit scale; per-channel 4.03 for 512 inputs, 4.008 for the down matrix.
- Section 7 and summary: 2^(b-1) - 1 bracketed; the 3-bit verdicts (GPTQ wins loss and KL, word use still below the floor; QAT's word use is one sample, trust loss and KL); "What is still missing" now says 4 bits costs little, 3 is visibly worse, 2 breaks.
- A3: 7.15 to 6.09 credited to act-order together with true-sequential.

Reading time after round 1: Reading 40 min plus 4 in asides and checks; Advanced 41 min plus 11 closed.

## Review round 2 (2026-12-16)

Reports: `review/2026-12-16_{checker,coldread,expert}_v2.md`; every claim checked against `out/*.json` and `measure.py`.

- Sections 4, 5 and 6 (at 3) have shorter main lines; mechanics moved to closed asides ("hundreds of operations per byte", robin's 14.8 MB, SmoothQuant and the down matrix, AWQ's factors).
- Section 5: "channel" and "token" used consistently on the page (no "position" for either). The guest's steps open with what is quantized (whole-model W8A8, all 168 block matrices, int8 per-channel weights and per-tensor int8 inputs) and where 1.674 is measured (256 other stories, 46,920 tokens). Expert errors fixed: the other-token maxima are 13.3 (layer 2) and 50 (layer 21), not 94.5 (layer 20); SmoothQuant as published and run smooths only inputs after a LayerNorm (on robin q, k, v and up; o and down unsmoothed), and the SwiGLU fold into up_proj is named as possible but not run. The server knows the first token (position 0). Fig. 6 and A9 labels follow.
- Section 4: bf16 is flat to 128 tokens (memory-bound); int4 doubles from 16 tokens (79, 169, 335, 597 µs), read as tinygemm's per-token unpacking, labelled as a reading; ~300 FLOPs per byte labelled as the H100's (989 / 3.35); 2:4 sparsity in a clause.
- Section 6: the Hessian glossed in the step list; the aside shows H^-1's column over its diagonal (1, -0.97, -0.064, 0.189), each move -0.10 times it (`examples.py`, `gptq_toy_hinv_col`); AWQ's exponent renamed beta; the o and down hooks; the noise-floor claim said once; AWQ's int4 loss labelled as an untested reading.
- Sections 1 to 3, 7, summary: E4M3/E5M2 glossed; fp4's 16 codes and 15 values; absmax cannot clip; groups run along the summed direction; the zero point stored as 16 bits per group; 94%, 33%, 17% tied to "below half a step"; held-out loss on plain stories against the Words task on held-out chats; section 7's extra epoch is forgetting (lesson 8), and the master weights against the shipped rounded copy; the summary's first-time numbers (4.20, 6.3466, 0.099, 0.707) now appear in sections 2, 3, 5 and 6.

Reading time after round 2: Reading 40 min plus 6 in asides and checks; Advanced 41 min plus 11 closed.

## Review round 3 (2026-12-16)

Reports: `review/2026-12-16_{checker,coldread,expert}_v3.md`; each suggested wording checked against `measure.py`, `quant.py` and `out/*.json` before use.

- Expert errors fixed: section 7's 0.04 nats is forgetting, not overfitting; the AWQ aside says o's division can fold into the value matrix (as AWQ's code does), down's cannot (GELU), and this run applies every division by a hook (`apply_awq`); bf16's flat times are 77 to 94 µs.
- Section 6: one main-line reason each. GPTQ: the later weights' moves are the exact least-squares answer on the calibration inputs, column by column (greedy). AWQ: the step is set by the group's largest weight, so a scaled-up salient weight keeps its absolute error while its input is divided by s; the cost if s raises the maximum, hence the search. Grid: 21 values here, 20 in AWQ's code. The noise-floor verdict for 0.671 is the same in section 6 and the summary.
- Section 5: both outlier patterns at the definition (channels on every token; massive activations on one token); "the input of every block matrix"; the runs do not separate outliers from per-tensor scales; 168 = 24 × 7; the LayerNorm's per-channel gain absorbs 1/s; RMSNorm for the guest; the first-token fix recovers most, not all (1.825 against 1.674).
- Sections 1 to 4: GELU points to the transformer page; symmetric contrasted; the scale formula with 2^(b-1) - 1 in section 1; int2's codes; four samples give a rough range (standard error about 0.011); int4 times paired with their batch sizes; the 1,500 GB/s named as the RTX 5090's. The RTX 5090's FLOPs per byte is left out (not sourced).

Reading time after round 3: Reading 41 min plus 6 in asides and checks; Advanced 41 min plus 11 closed.

## Review round 4 (2026-12-16)

Reports: `review/2026-12-16_{checker,coldread,expert}_v4.md` (the expert found no errors).

- Section 5: a main-line paragraph on which scales an integer-code kernel (W8A8, MX; not weight-only) can use: per token and per output row factor out, per group along the summed channels, never per single input channel; a fixed per-channel factor moves offline into the weights, which is SmoothQuant. "Difficulty" defined; the gate and RMSNorm glossed; the first-token fix recovers 91% (static) and 92% (dynamic) of the loss rise; LayerNorm points to the transformer page.
- Section 6: column 1's moves in the main line as the least-squares cancellation (input 2 almost repeats input 1, so w2 takes nearly all of it); H named as the Hessian of the layer's squared output error with respect to its weights, 2X^T X; AWQ's "same rounding error on average"; the aside's least-squares claim exact up to the damping, greedy by column.
- Section 4: the int4 kernel's conversion is redone for every small block of tokens (inferred from the timings, said so). Section 3: the fourth decimal is reproducibility (re-runs match) on the same tokens for every model.
- Section 7, course-wide item: new part `measure.py qatnorm` retrains the int4 QAT run and its control (the held-out figures reproduce exactly: 1.7557, 1.8072, 1.7875, 1.7692) and scores them with lesson 8's `plain_normalised.py`, quoting only "as is" `other_tokens_loss` (each story alone, newlines excluded; never the "normalised" field). robin-sft 1.432, control before rounding 1.463: most of the extra epoch's rise is forgetting, not format. On that measure QAT int4 per channel (1.479) is slightly better than round-to-nearest (1.483) while slightly worse on held-out loss (1.769 against 1.759): the page now calls it a tie.

Reading time after round 4: Reading 42 min plus 6 in asides and checks; Advanced 41 min plus 11 closed.

## Review round 5 (2026-12-16)

Reports: `review/2026-12-16_{checker,coldread,expert}_v5.md`; each wording checked against `out/*.json`, `quant.py` and `measure.py`.

- Expert wording errors: section 1 now says 3 negative codes are used (-0.170 is 2.53 steps, rounds to -3; nearly half the codes unused); section 5's scales paragraph states the real limit, cost: per-token and per-row scales factor out, a scale along the summed channels changes once per block (32 in MX, often 64 to 128), a block of one channel would cost a float multiply per term, and a fixed per-channel factor moves offline into the weights. The closed aside is cut to the symbols. "Why they are worse" now says per-token beats per-tensor but cannot isolate a shared channel.
- Section 4: the kernel's work stated before the timings; the title says "when" it is faster; the timing detail and the inferred cause moved to a closed aside (bf16 77 to 94 µs, not monotonic, likely a kernel switch at 8 to 16 tokens; this kernel only).
- Section 7: the verdicts split into one line per comparison, each with its measure; round-to-nearest's 1.483 introduced where used. `part_qatnorm`'s docstring and `out/qatnorm.json`'s note now name the "as is" figure.
- Opening: why word use and not all three (36%). Section 3: how the 0.011 standard error is computed (per prompt, over √200). Section 6: "here (correlation 0.98)". Summary: why SmoothQuant and AWQ have no row; SmoothQuant's exponent bracketed.

Reading time after round 5: Reading 42 min plus 7 in asides and checks; Advanced 41 min plus 11 closed.

## Final polish (2026-12-16, after review round 6, the cap)

Reports: `review/2026-12-16_{checker,coldread,expert}_v6.md`; every number checked against `out/*.json`.

- Expert errors: SmoothQuant's reason now says a weight's per-channel scale is per output row while an activation outlier is an input column, and the weights take a share because their columns start with no outliers; a two-number example (alpha 0.5: 20 against weight columns at 0.1 becomes 1.41 against 0.32 on both sides, ratio sqrt(20) on each side); per-token and per-row scales cost one multiply per output (a per-token scale also a cheap, fusable measuring pass); the summary's int8 "costs no measurable loss" (per tensor still five times the KL); "What is still missing" no longer claims 2-bit results that were never run (QuIP#, AQLM and BitNet b1.58 named as untested).
- Section 4: the Tempting box says kernels built for it (Marlin, Frantar et al. 2024) largely hide the conversion and at best match bf16; the group scale in the kernel description.
- Section 1: the float-code paragraph cut to fp8 and NF4, the rest (E5M2, fp4, MX, MXFP4, NVFP4) in a closed aside.
- Smaller: the summary's QAT row explains KL against loss; the opening's quarter bit without "group"; "Fig. 3"; the length limit; a labelled likely reason why one more bit beat finer scales; the control's worse rounding (0.22 against 0.18) stated as not measured; Hopper, SiLU, SwiGLU, tinygemm, GGUF and Q4_0 glossed where first used.

Reading time: Reading 43 min plus 7 in asides and checks; Advanced 41 min plus 11 closed.

2026-12-18 (course wiring pass): held-out loss no longer described as stories robin never trained on (lesson 7: 30% also in training); token-table int4 model reads 1.743 (out/weights.json 1.74349), not 1.744; QAT's extra-epoch cost labelled as held-out loss, 0.03 on the stories' own tokens; terms.json phrase updated.
