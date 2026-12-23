# Source of "Sharing keys and values: GQA and MLA" (lesson 6 of the LLM architecture course)

Formerly "Attention variants: MHA, MQA, GQA, MLA, sliding window, sparse attention and sinks"; rebuilt in place as lesson 6 on 2026-12-22 (section "Rebuilt as lesson 6" at the end). The sections between here and that one describe the older page, which is now the Advanced tab (its Reading tab became t-adv, ids kept).

Child page 2 of Topic: llm-architecture (page prefix `av`, storage key `av-tab`). Built 2026-10-19 on an Apple M1 Pro; rebuilt 2026-10-23 to the teaching contract (editing only, no new runs).

## Build
`sh build.sh` writes `../index.html` from `parts/`. It is the root's build plus one line (as on the Long context child):
the root's `src/parts/33_js_cc_1core.js` (the Config calculator core, `window.CC`) is emitted unchanged before this
page's scripts. Data parts are written by scripts, never by hand: `ladder/make_ladder.py` (configs) and
`make_page_data.py` (everything in `out/` and `inputs/code_quotes.json`).

## Tabs and parts (rebuilt 2026-10-23 to the teaching contract)
| Tab | Parts | What |
|---|---|---|
| Reading `t-read` | `20_read_a` (styles, nav, the idea in one screen: core sentence, hero, you need, new terms) to `20_read_h` (closed depth blocks), `20_read_z`; JS (2026-11-09): `21_js_rd_common.js` (skill template), `22_js_rd_0data.js` (AVR), `22_js_rd_0keys.js` (AVK), `22_js_rd_0bench.js` (AVB, from `make_stage_data.py`), `22_js_rd_1plot.js`, `22_js_rd_1say.js`, `22_js_rd_2main.js`, `25_js_rd_nsa.js`, `25_js_rd_v4.js`, `25_js_s3.js` (renderer v2), `32_js_ld_*` (per-layer decode cost, section 7), `34_js_dr_1drill.js` (design questions), `40_js_sc0kit.js` and the seven scenes `41_js_sc_hero.js` to `47_js_sc_sink.js`; `02_split.html` (split layout) | sections 1 to 7 core, section 8 closed depth |
| Which keys are read `t-keys` | `33_tab_keys_a.html`, `33_js_ky_1ui.js` (data in `22_js_rd_0keys.js`) | SmolLM2's real attention under each variant's read set (a lab: query, layer, heads, k) |
| Further reading `t-more` | `39_tab_more.html` | |

The Cache ladder and Design drill tabs were removed: the ladder became Reading section 7 (per layer, one slider), the drill a closed block in section 8. The keys tab's stacked-window animation moved to section 4 and its top-k table to a closed block in section 5.

## Runs and scripts (outputs in `out/`; everything the page needs is in the repo)
| Script | Runs on | Output |
|---|---|---|
| `runs/av_model.py`, `runs/av_train.py` | library: adds the Qwen3-Next style output gate to the shared tiny GPT by patching at import (the shared `src/data` is not edited), and wraps `train.py` / `eval.py` | |
| `runs/queue1.sh`, `queue2.sh`, `queue3.sh` | MPS, under the bench lock, one run per hold (about 7 min each) | checkpoints in scratch `runs/av_*` |
| `runs/runs_eval.py` | CPU, about 5 min | `out/runs_eval.json`: run summaries, window sweep, sinks and gates, serving with windows |
| `mla/kv_rank.py` | CPU, under a minute | `out/kv_rank.json`: spectrum of at_mha's keys and values; head averaging and projection without training |
| `mla/uptrain.py` | CPU, a few minutes | `out/uptrain.json`: GQA paper recipe (average, uptrain 15 / 75 / 150 steps) |
| `mla/mla_absorb.py` | CPU, seconds | `out/mla_absorb.json`: absorbed vs naive MLA on at_mla, the RoPE trap, decode costs |
| `probe/topk_mass.py` | CPU, about 15 s | `out/topk_mass.json`: SmolLM2-135M and tiny GPT top-k attention mass; explorer rows |
| `ladder/make_ladder.py`, `ladder/check_ladder.mjs` | CPU | `out/ladder.json`, `out/ladder_check.json` (equals CC.cache on every handled rung, V4-Pro equals the gallery) |
| `code/extract_code.py` | CPU | `inputs/code_quotes.json` (transformers v5.20.1 and tiny_gpt.py quotes located by pattern) |
| `check_controls.mjs`, `check_data.py`, `shot_el.mjs` | checks | |

Inputs: the root's `src/data` (tiny GPT, configs, running sequence), the map's `src/map/inputs/configs` (GLM-5,
DeepSeek-V4-Pro, Gemma 4, Qwen3.5), the Attention lab's checkpoints `at_*` (scratch), SmolLM2-135M revision 93efa2f0
(Hugging Face cache), transformers v5.20.1 clone (scratch). Rerun order: queues, then `runs_eval.py`, `uptrain.py`,
`kv_rank.py`, `mla_absorb.py`, `topk_mass.py`, `extract_code.py`, `make_ladder.py`, `make_page_data.py`, `build.sh`.

## The 2026-10-23 rebuild: what changed and why
The pilot of the teaching contract (`.claude/skills/explainer-page/teaching/teaching-contract.md`). This page became the **sole owner of the attention-variant mechanisms** (MHA, MQA, GQA, MLA with decoupled RoPE and absorption, windows and local : global layers, NSA, DSA with its indexer and two training stages, DeepSeek-V4's CSA and HCA, sinks and gates); whole-model KV sizing at a context length is owned by the Long context sibling and is linked, not rebuilt.
- **Top**: the core idea in one sentence, a static hero (each variant's cache entry per token per layer to scale beside which past tokens the next token reads), "You need", new terms. The old "In one screen" table is a closed reference block.
- **Every core mechanism has its visual inline**, chosen by the kind of concept:
  - MQA and GQA: the root Attention lab's "four caches, one sequence" before/after (moved here, `23_js_rd_cache.js`), plus the measured key/value spectrum.
  - MLA: the DeepSeek page's MLA explainer (moved here as `24_js_rd_mlx.js`, now paused until the reader presses play), with the formula in the same names.
  - Windows: the stacked-window reach stepper (moved from the keys tab).
  - NSA: a new static annotated diagram of the three branches and gates (`25_js_rd_nsa.js`).
  - DSA: a new stepper on real data (`25_js_rd_dsa.js`): SmolLM2's attention from the last token, layer 18, stands in for the indexer (an oracle), top 16 of 226; steps for the cache, scoring, top-k, attention reads, reads at V3.2's scale and the two training stages.
  - V4: a new CSA/HCA stepper (`25_js_rd_v4.js`): blocks merged into entries, the raw window, select or read all, the numbers at 1M tokens.
  - Sinks: the existing before/after on the trained av_sink model.
  - Synthesis: section 7, per-layer bytes read and FLOPs per byte for 16 real layer types with one context slider (the old ladder, per layer instead of per sequence).
- **Concrete, then picture, then formula** in each section; measured and published results that are not needed on first read (conversions, the absorbed-form check, decode cost tables, the MLA investigation, the window sweep, the sink ablation, NSA's results, V4's remaining layer details, the 2% reproduction) are in closed blocks.
- **Absorbed** from the root (Reading section 4 and the Attention lab), the DeepSeek page (MLA, DSA, V4), the LLM Architecture Gallery and the Kimi page: every mechanism unit, with its number and source, is now here (ledger units labelled "absorbed").
- **No autoplay**: `21_js_rd_common.js` is the skill template; the MLA animation's own controller starts paused and no longer starts on a mode switch. `check_controls.mjs` and a normal-motion check both report nothing playing.
- **Deleted as fat**: wind-ups, restated headings, the interview block (each answer restated a section; the two design questions were merged into the design-question reveals), pointers to removed tabs.

## Length judgement
| | Before (2026-10-19) | After (2026-10-23) |
|---|---|---|
| Reading, core (230 words a minute, `html_utils/audit_pages.mjs`) | 34.1 min | 28.1 min |
| Reading, closed details | 4.6 min | 27.9 min |
| Other tabs, core | ladder 4.3 + keys 5.6 + drill 1.3 = 11.2 min | keys 2.2 min |
| Core total, excluding Further reading | 45.3 min | 30.3 min |
| Visuals drawn in Reading | 6 | 12 |

Why 28 minutes is right: the page now teaches seven mechanisms (sharing, latent, windows, NSA, DSA, V4 compression, sinks and gates) that four pages used to split, each with its numbers, picture and formula; every core unit in the ledger is needed to understand one of them, and about a fifth of the core words are captions and counters of the visuals. What made the old page long (measured investigations, per-model tables, code, mistakes, interview answers) is now closed and optional; the closed time grew because absorbed depth (V4's layer details and 2% reproduction, NSA's results, StreamingLLM and gated-attention details, the moved design questions) now lives here instead of on three other pages.

## Knowledge ledger (`ledger.json`, `python3 html_utils/ledger.py check`: problems 0)
319 units: core 184, depth 88, fat 46, volatile 1 (V3.2-Exp's API price cut, which stays on the DeepSeek page). 247 were drafted from the old page by `ledger.py init`; 21 were added by hand for script-rendered visuals and tables; 51 record what was absorbed from the root, DeepSeek, gallery and Kimi pages (section "absorbed", `where` empty: they live here). Fat units carry a `note` saying why.

## Departures from the page-kind shape, and why
- **Section 7 is per layer, about reads and FLOPs per byte, not bytes held per sequence.** Whole-model sizing at a
  context length is the Long context sibling's; this page shows what one decoded token reads in one layer of each
  design and whether that is memory- or compute-bound, which is what separates MLA, DSA and V4.
- **The MLA step animation was moved here** on 2026-10-23 (this page now owns MLA); it was first built for the DeepSeek page.
- **Two Reading visuals run on real data rather than toys**: the DSA stepper (SmolLM2's attention as an oracle indexer) and the keys explorer.
- **Sparse attention and differential attention are published only**: NSA and DSA need CUDA kernels and long
  contexts; DIFF's gains need scale. The premise of sparse attention (concentration) is measured on SmolLM2.
- **The gate is added by patching** (`runs/av_model.py`) because `src/data` is read-only for children.

2026-10-26 (final follow-up sweep): section 5 adds QSA and MSA rows to the stored/read table and one paragraph on the same idea at other labs (QSA, MSA, NaiveAI's DSA layout), each linking the lab page that owns it. MoBA (Kimi) is still not covered.

## 2026-10-26 additions
MoBA (Moonshot AI, arXiv 2502.13189) added to section 5: a row in the sparse comparison table and a paragraph, checked against the paper (block scoring by mean-pooled keys, current block always selected, no added parameters, Llama-8B-1M-MoBA with blocks of 4,096 and top 12, 95.31% sparse, 6.5x prefill at 1M, deployed for Kimi). Reading 28 (measured 29 before) to 30 min.

## 2026-11-09: split layout, seven 3D stages, explained and autoplaying animations (the 2026-11-06 rollout)
- **Templates** copied unchanged: `02_split.html`, `25_js_s3.js` (renderer v2), `21_js_rd_common.js`, `99_js_tabs.js` (key `av-tab`). `build.sh` is now the template's (C-locale part order, `02_split.html` after `01_head.html`, the em-dash test written as bytes) plus one line: the root's `33_js_cc_1core.js` before this page's scripts, as before. `01_head.html` is kept (it already carries the 2026-10-29 look).
- **New data part**: `make_stage_data.py` writes `parts/22_js_rd_0bench.js` (`window.AVB`) from two of the root's recordings, read only: `src/attn/out/decode_bench.json` (the decode timings section 1 quotes) and `src/inside/out/smol.json` (SmolLM2's weight on token 0 by layer and the sliding-cache losses section 6 quotes). `check_data.py` now checks AVB against both.
- **Seven stages**, one scene file each on `40_js_sc0kit.js` (smooth per-step values, labels that hand over at mid-transition, gridded slabs), each with an `ol.sx` step list and no per-step caption:
  - Fig. 1 `stg-hero` (7 steps, `41_js_sc_hero.js`): 24 past tokens as columns whose height is one layer's entry, one scale throughout (Llama 2 7B MHA, Llama 3.1 8B GQA-8, DeepSeek-V3 MLA, Mistral window, V3.2 DSA with its indexer key, V4-Pro CSA, a sink), lit = read, flows into the new query. From AVL. Replaces the static SVG hero.
  - Fig. 2 `stg-cache` (5, `42_js_sc_cache.js`): Llama 3.1 8B's cache as bricks of 32 layers by 8 KV heads (keys and values) per token, growing, streamed from HBM into the die; 4 FLOPs per byte against the H100's 295; the measured times next to bytes per token (AVB). New (section 1 had only the photo).
  - Fig. 3 `stg-gqa` (5, `43_js_sc_gqa.js`): the tiny GPT's 8 query heads as glass plates sharing 8, 4, 2, 1 KV heads, flows to the head each reads, the entry to scale and each run's loss (AVR.runs). Replaces the four-caches 2D animation (its MLA and window modes are Figs. 4 and 5).
  - Fig. 4 `stg-mla` (7 + 6, `44_js_sc_mla.js`): the MLA explainer's before/after rebuilt in 3D at DeepSeek-V3's dimensions (AVR.mla), one cell = 64 numbers, with an MLA / standard MHA switch that swaps the step list (`sx-mla`, `sx-mha`; the old captions, word for word apart from colour names). Replaces `24_js_rd_mlx.js`.
  - Fig. 5 `stg-win` (5, `45_js_sc_win.js`): six layers as a staircase over the 226-token running sequence, reach per layer for W 16 to 128 (chips), all-local then 2 local : 1 global, the relay path against one hop. Replaces the reach strip.
  - Fig. 6 `stg-dsa` (6, `46_js_sc_dsa.js`): the DSA stepper on the same real data (SmolLM2 layer 18, oracle indexer) as a bar field, top 16 read with flows weighted by attention, reads at V3.2's scale and the two training stages to scale. Replaces `25_js_rd_dsa.js`.
  - Fig. 7 `stg-sink` (6, `47_js_sc_sink.js`): weight on token 0 in each of SmolLM2's 30 layers, the last token's attention in six layers (AVK), the eviction losses, the av_sink head with and without its sink (AVR.sinks), the gated-attention paper's 46.7% to 4.8%. Replaces the sink before/after bar row.
- **2D kept, now in splits**: the NSA static diagram (structure, `.s3side`), the V4 CSA/HCA stepper (`RD.anim` with lists `sx-v4c` / `sx-v4h`, autoplays, captions moved into the lists), the key/value spectrum chart, the per-layer decode-cost card of section 7 (a slider over log-scale bytes: a number on an axis), the P100 photo (section 1, second split). Full width: You need, terms, the reference table, conversion and investigation blocks, the sparse comparison table, section 8 and the Which keys are read tab (a reader-driven tool).
- **Prose that a step list now carries was shortened** (section 1's concrete paragraph, the reach paragraph, the sink measurements, DSA's training paragraph); every ledger key survives.
- `check_stages.mjs` (new, adapted from Vision encoders'): each stage plays when scrolled into view, steps to its last step with one list item per step (both MLA modes, both V4 modes), stops off screen, never moves under reduced motion; numbers in the lists and prose against AVL, AVB, AVR and AVK. `check_controls.mjs` keeps its reduced-motion assertion (none plays), which is still right.
- **Length**: Reading core 6,996 to 8,845 words (30 to 38 min); closed details unchanged (6,484 words, 28 min); keys tab 2.2 min. The 1,850 added words are the 43 step-list items that explain the seven stages and the V4 stepper; about 900 of them were script captions before (MLA, DSA, V4: shown one at a time and not counted), the rest explain the new figures. Visuals inline 13 to 16 as the audit counts them.
- **Ledger**: 323 units (core 187, depth 89, fat 46, volatile 1), problems 0; nine keys moved with their text (89, 132, 143, 219, 249, 258, 263, 265, 267).

## Rebuilt as lesson 6 (2026-12-16 course), 2026-12-22
Lesson 6 of the LLM architecture course (plan: the course's decisions file). Title "Sharing keys and values: GQA and MLA". The question: what does one token leave in the KV cache, and how much of it is needed? Running example robin, guest Qwen2.5-0.5B-Instruct (world: `topic_llm_training_and_post_training/src/world/README.md`).

### Tabs and parts now
| Tab | Parts | What |
|---|---|---|
| Reading `t-read` | `20_read_a` (styles, nav) to `20_read_f` (section 7, summary, closes the tab); `22_js_l6_data.js` (window.L6D, written by `lesson6/make_l6_data.py`), `23_js_l6.js` (the 2D figures and the MQA stepper); Fig. 4 is `44_js_sc_mla.js`, unchanged, its stage `stg-mla` and step lists `sx-mla`/`sx-mha` now in section 6 | the lesson: opening, 7 sections, summary |
| Advanced `t-adv` | `30_tab_adv_a` to `30_tab_adv_z`: the older Reading tab, renamed from `20_read_*` with plain `mv`, every id kept, headings A0 to A8, an introduction saying which lesson section each extends | the older page, whole |
| Which keys are read `t-keys`, Further reading `t-more` | unchanged parts; Further reading has a "For this lesson, first" list | |

Numbers in the Reading tab are `@@key@@` in the parts, filled at build from `lesson6/out/prose.json` (build stops on a key with no recorded number). The sentences that say what a run showed are in `lesson6/readings.json`, written after the runs, and quote numbers by key.

### Where each old section lives, and which lesson takes it
| Old Reading section | Now | Lesson that teaches it |
|---|---|---|
| s0 The idea, the comparison table | Advanced A0 | the whole map: lesson 7 and the course's synthesis page |
| s1 Why the cache is the cost, timed layer | Advanced A1 | this lesson, section 1 (the timing: inference lesson 1) |
| s2 MQA and GQA, spectrum, conversions | Advanced A2 | this lesson, sections 2 to 4 |
| s3 MLA, absorption, decode arithmetic; Fig. 4 | Advanced A3; Fig. 4 moved to Reading section 6 (pointer left in A3) | this lesson, sections 5 and 6 |
| s4 Windows | Advanced A4 | lesson 7, Long context |
| s5 Sparse attention: NSA, DSA, MoBA, V4 | Advanced A5 | lesson 7 |
| s6 Sinks and gates | Advanced A6 | lessons 2 and 4 already teach them |
| s7 Decode cost per layer | Advanced A7 | lesson 7 |
| s8 Depth | Advanced A8 | as the sections it extends |

### Fig. 4 kept, not rebuilt
Khalid's favourite; kept because it already shows at one scale what the lesson needs and a 2D drawing cannot show at once: the 576-number entry kept beside the 32,768 numbers rebuilt and thrown away, and the two ways to run a layer (prefill rebuilds, decode reads absorbed). Its step lists were reworded to the lesson's terms (latent, down- and up-projection, absorbed); the caption keeps "Built for the DeepSeek page, now owned here." (the DeepSeek page's ledger unit 288 keys on it).

### Runs (all in `lesson6/`, outputs in `lesson6/out/`, weights outside the repo)
| Script | Where | What |
|---|---|---|
| `toy.py` | CPU, instant | every hand computation of the toy (MQA, GQA, MLA, absorption, the RoPE trap and its fix), every byte count → `out/toy.json` |
| `guest_code.py` | CPU, 20 s | section 3's code on the guest's first layer against its own output → `out/guest_code.json` |
| `train_wren.py` | card 0 under the bench lock (`gpu0.sh`, `runs.sh`, `runs2.sh`), about 30 s a run | wren as MHA, GQA-4, GQA-2, MQA, MLA latent 128 and 64, three seeds each; MLA with RoPE (one seed, for the absorption check); uptraining from MHA (three seeds, two learning rates, MHA control) → `out/runs/` |
| `mla_check.py` | CPU, seconds | absorbed against rebuilt MLA on the trained wren, float64, all 6 blocks → `out/mla_check.json` |
| `lowrank.py` | card 0 | keys and values cut to their top r principal directions, every layer at once, no training: robin and the guest, each repeated on a second test set → `out/lowrank.json` (`QUICK=1` is a CPU dry run that writes nothing) |
| `guest.py` | card 0 | the guest's heads: attention overlap within and across groups, the swap test with a cross-group control and switching off, two story sets → `out/guest.json` |
| `make_l6_data.py` | build | `parts/22_js_l6_data.js` and `out/prose.json` |

### What the runs showed (all repeated: three seeds, or a second test set)
- wren held-out loss, mean of 3 (range): MHA 1.840 (1.839 to 1.842), GQA-4 1.846 (1.842 to 1.853, within its spread of MHA), GQA-2 1.855, MQA 1.864; MLA latent 128 1.885, latent 64 1.912: in wren the latent did worse than sharing that keeps as many numbers (no reason found, not tuned; DeepSeek's evidence is at 16B and 250B and is quoted as published).
- Uptraining wren (5%, 153 steps): averaging took MHA's 1.840 to 4.754 (GQA-2) and 5.133 (MQA); after 153 steps 2.057 and 2.285 (small rate) or 2.003 and 2.084 (peak rate, which also hurt the MHA control: 1.906). Nowhere near GQA-2 trained from the start (1.855); the published T5-XXL result is the evidence for the recipe.
- Low rank, no training: robin 1.4119 untouched = with 512 directions (exact, as 1,024 numbers come from 512), 1.4270 at 256, 1.5521 at 128, 2.1282 at 64; the guest 1.7068, 1.7193 at 192, 1.7330 at 128, 2.1766 at 64. Second test set the same shape. The whole run was done twice (the first write was lost to a variable clash, fixed); identical numbers.
- Absorbed against rebuilt MLA on the trained wren MLA-RoPE: equal to 3.1e-15 in all 6 blocks.
- The guest, 336 heads, two sets of 24 stories: overlap (first token left out) 0.424 in a group against 0.363 across (0.427, 0.368); same group higher in 19 of 24 layers on both sets. Swap rise: groupmate 0.0036, other group 0.0149, switched off 0.0099 (0.0048, 0.0166, 0.0109); groupmate less harmful for 86% (85%) of heads.

### Length and ledger
| | Before (old page) | After |
|---|---|---|
| Reading, core (audit_pages, 230 words a minute) | 38 min (8,644 words) | 32 min (7,304); 30 min (6,994) after review round 1 |
| Reading, closed asides | 28 min | 4 min (1,033 words); 6 min (1,372) after round 1 |
| Advanced | | 37 min, plus 28 in closed details (the old Reading, whole) |
| Which keys are read | 2.2 min | 2.2 min |

Ledger (`ledger.json`): 327 units, core 189, depth 90, fat 47, volatile 1, problems 0. Changes: unit 3 ("A child of Topic: llm-architecture", the old header) is now fat; units 2 and 4 re-keyed to the Advanced introduction and the new header; unit 263 re-keyed to Fig. 4's reworded step ("Prefill: rebuild the heads"). Every other unit is found where it was, now in the Advanced tab.

### Checks
`term_order.py` 0 problems (`terms.json`, 45 terms); `ledger.py check` 0 problems; `check_data.py` OK; `check_stale.py --about` 0 title, anchor or page problems (14 other pages quote the old title and time: the lead's wiring pass). `check_stages.mjs` now opens the tab that holds each stage (Fig. 4 in Reading, the others in Advanced). The template's reading-tab CSS rules in `01_head.html` now apply to both tabs (`:is(#t-read,#t-adv)`), so the Advanced tab's photograph and depth blocks keep their look.

### Review round 1 (2026-12-22): cold read, checker, expert
Every item checked against the sources, the runs or the scripts before applying; all were right.
- Fixed errors: section 4 now says the GQA paper found GQA reasonable after conversion and task fine-tuning, with no uptraining (Fig. 5, added to the sources); "averaging beat keeping one head or random starts" was tested on T5-Large converted to MQA; the large-scale gap is 3 to 4 points on MMLU (BBH 1.4 and 2.4). Section 5 says "top 512 directions" and calls the cut a projection onto principal directions in the main line. Section 1's figure title no longer reads as a general rule. Advanced A2 drops "so this small model's heads are more specialised" and adds that the lesson's runs found a cost; A3's 3.7x (the page's own script, whole step) now also gives the expert's 3.4x per earlier token.
- Also applied: GQA-4 "every run above every MHA run"; section 7 "about half" with medians, layer 3 head 6 named in the aside (switching off +0.88, its groupmate replaces it at no cost); section 2 notes the per-head output projection; "DeepSeek-V3, which uses MLA (introduced with V2)"; section 6's baseline is MHA's own 192-number key and 128-number value; the MLA-with-RoPE run (1.830, one seed) is in an aside with lesson 5's RoPE MHA (1.792 to 1.798, its out/runs/rope_s*.json).
- Cold read: section 6's RoPE by hand rebuilt around named tables (the small key's table, the position query's table, the quarter turn spelt out, "why not one folded query per distance?" in its own sentence) and a one-line key from Fig. 4's names to the text's; section 5's ten losses moved to a table in the sources, two kept in the main line; how MLA differs from MQA with a wide shared entry; why MLA can beat MHA (published, no tested reason, wren the opposite); section 4's uptraining split into setup, result and what it does not show, "the original training's peak learning rate", a clause on T5's decoder; section 3's x shape and biases; absorption saves rebuilding, not cache; more arithmetic per byte is the point on memory-bound decoding; why a wrong head can hurt more than none (not traced); kv_lora_rank and qk_rope_head_dim named in section 5's main line; MiB and GiB defined.
- Length: Reading core 7,304 → 6,994 words (30 min), closed asides 1,033 → 1,372 (6 min); details moved, nothing dropped (ledger problems 0).

### Review round 2 (2026-12-22): cold read, checker, expert (expert: no errors)
Every item checked before applying; all were right (40,960 = 128 x (192 + 128); the guest's top-128 cost 0.026 and 0.055 in out/lowrank.json; means 0.0036 against 0.0099, about a third; wren's shared models up to 11.8% fewer learned numbers, not controlled).
- Section 6: why the two modes differ (decode reads every earlier entry for little arithmetic per number read; a prompt's tokens share each read, so arithmetic is the limit), so a prompt rebuilds and decode runs absorbed; the backwards "arithmetic to spare" on a prompt is gone; "kernels" defined as GPU routines. Fig. 4's prefill step: 32,768 numbers, 40,960 with the position key on each key.
- MLA against MQA in the expert's wording in sections 5 and 6 and A3 (DeepSeek-V3.2's "MQA mode"); the toy's 1.991 against 0.003 marked as not like for like (different value tables). A3: 3.7x "with W_UV folded into W_O; otherwise about 3.4x". A0: the tiny GPT's "within seed spread" qualified.
- Section 2: lesson 2's second head is head C, and the MQA figure now sits after section 2's text, not before its heading. Section 4: what large models buy for the quality lost (a smaller cache, more users per GPU), and the 12% fewer learned numbers. Section 5: "half" of robin's cache repeats; the second text set doubles the guest's top-128 cost; rank defined. Section 7: why medians (one head dominates the means). Summary row names its setup; the opening's scores include the token's own key; "card" defined.
- Paid for with asides: DeepSeek-V2's Table 9 MMLU figures, the toy's value-table detail and T5's decoder moved into the sources asides. Length: Reading core 6,994 → 7,074 words (still 30 min), closed asides 1,372 → 1,459 (6 min); Advanced core 8,597 → 8,631. Ledger problems 0, term order 0, check_data OK.

### Review round 3 (2026-12-22): cold read, checker, expert
Every item checked before applying; all were right. The expert's error holds: with a one-number latent MLA is MQA over that number (each up-projection a scalar), so the whole 1.991 against 0.003 gap was the value table.
- Section 5's toy rebuilt (src/lesson6/toy.py, key `mla`): a latent of two numbers, the row itself; head 1 takes the first number as key and value (1.851, "bone"), head 2 the second (1.929, "dog"). Checked by hand and in toy.py (`mqa_cannot`): one shared key per word cannot give these weights, since head 2 weighs "bone" and "the" equally and head 1 does not. "How is this not MQA?" and "why not keep the token's vector?" answered in place; the old "part of the gap" and "different keys and values" sentences are gone. Section 6's absorb by hand now folds head 2 to q̃ = (0, 2); the RoPE toy uses a third head whose content key is first minus second (same sums, −6, 4, 3), its query flagged as a two-number vector, 4 numbers kept. check_data has 8 new toy checks (23 in all).
- Section 6: why decode is limited by reading (every cache entry and all weights, few multiplications per number read); "the same 576 numbers per earlier token, per layer". Section 5: the after-training cut is a test of repetition, MLA is learned from the start; robin's half (1,024 from 512), the guest 256 from 896. "A small cost" with the number in sections 4, 5 and the summary.
- Section 7: a groupmate's output lands where the head's output slice expects, an explanation the test cannot rule out; the means "pulled up by one head". Section 2: "lesson 2's head 2 (here head C)", "0.667 (a third of dog's 2)", one-number values in the toy. Section 4: nats from lesson 4; uptraining GQA 2.057 and MQA 2.285 against 1.855 and 1.864 from the start. Section 3: the cache keeps keys after RoPE; "normalised" dropped.
- Paid with asides: section 5's code line, "why not one folded query per distance?" (now a closed Why aside) and section 7's wrong-signal sentence.
- Length: Reading core 7,074 → 7,138 words (+64; 31 min), closed asides 1,459 → 1,517 (7 min); header updated. Checks: checkpage fail=0, term order 0, ledger 0, check_data 23 OK, check_stages pass.

### Review round 4 (2026-12-22): cold read, checker, expert (expert: no errors)
Every item checked before applying; all were right. Group sizes checked in the papers: Ainslie used T5.1.1 XXL (64 heads, so GQA-8 is 8 groups of 8); DeepSeek-V2 Table 8 says only "GQA (8 Groups)", so the page says the heads per group are not given. Lesson 5's RoPE against learned rows: 1.795 against 1.840, 0.045.
- Section 6: the reason the fold fails comes first in one plain sentence; the RoPE toy now uses head 2 from the absorb example (key (c, 0) with c the latent's second number, query table making (2, 0)): coefficients −2, 0, 2, "dog" scores −4 instead of 4; the fix gives 4, 0, 0 plus position −2, 0, 1, totals 2, 0, 1, weights 0.665, 0.090, 0.245 (toy.py, key rope; check_data updated). Typo "(0, 2) · c". Fig. 4's paragraph gives the reason for the two modes and the absorbed arithmetic (576-long dot product against 192, 512-number averages against 128). "Built for the DeepSeek page, now owned here" dropped from the reader's text (provenance: this README).
- Section 4: the three sources read together (group sizes, scale, task, one model each; thin evidence), 0.045 as a yardstick, "dense" defined. Section 7: the main evidence first (medians), means "a third to under half" (0.37 and 0.44), "switched off" = output set to zero, the comparison pairs are different-group pairs (no other baseline computed), the caveat kept.
- Section 3: heads 3 and 4 both read group 2 (head 3 0.667); GQA saves cache and reading, not arithmetic. Section 5: the toy heads are new (section 2's head 1 had keys −2, 2, 1); the MQA argument one step longer; "lora". toy.py comments what mqa_cannot checks. Section 2: "average the same pool of values"; output-projection slice defined. Opening: why queries are not kept. Section 1: "share" glossed.
- Paid with asides: section 3's code (now a closed aside, "In code: the guest's layer", with a one-sentence main-line summary); section 6's duplicate cost sentence removed.
- Length: Reading core 7,138 → 7,124 words (−14; 31 min), closed asides 1,517 → 1,741 (8 min; header updated). Checks: checkpage fail=0, term order 0, ledger 0, check_data 24 OK, check_stages pass.

### Review round 5 (2026-12-23): cold read, checker, expert (expert: no errors)
Every item checked before applying; all were right. T5-XXL's 64 heads checked in the public T5.1.1-XXL config (num_heads 64) and Ainslie's "All models are based on the T5.1.1 architecture"; now cited in section 4's aside.
- Section 6: "Why RoPE breaks it" by hand is a table (word and place, key, key turned, score with the turned query (0, −2), score unturned with q̃ = (0, 2)): "dog" −4 against 4; "the pair (1, 0) that c multiplies" explained, and head 2's tables said to make pairs from here. The fix's numbers unchanged (2, 0, 1; 0.665, 0.090, 0.245). Two ways: "the rebuilding way's 192", a checkable reason reading sets the pace (each number read for about one multiplication per query), the divisor √192 fixed by the head's size, the toy's 4 numbers per word as many as its MHA (Fig. 4 shows the saving), V2's 7 to 25 against each model's own MHA beside V3's 57.
- Section 2: one name per head, said once (lesson 2's other head is head C throughout, figure included). Section 4: nats defined; "The three together" one sentence per source, with wren's 12% and failed conversion in the main line; the slogan now says the cost at 7B trained from the start; T5's decoder (lesson 11). Section 5: no "numbers' worth" before rank; PCA glossed; up-projection shapes; "How is this not MQA?" as three steps. Section 7: the other group's head costs more than both, and why a wrong head can hurt more than none; "19 of 24 layers" in the text, no other baseline. Section 1: "learned numbers (weights)". Section 3: "not attention's arithmetic".
- Paid with asides: section 4's "What it does not show", section 7's "How far to trust this" and "What MLA's latent keeps" moved into the sources asides.
- Length: Reading core 7,124 → 7,157 words (+33; still 31 min), closed asides 1,741 → 1,878 (8 min). Checks: checkpage fail=0, term order 0, ledger 0, check_data 25 OK, check_stages pass.

### Final polish (2026-12-23): cold read v6, checker v6, expert v6 (expert: no errors)
Every item checked; all were right. Section 6's count checked against DeepSeek-V3's configuration (latent 512, 128 heads of 128, position key 64): rebuilding one earlier token's keys and values is 512 × 32,768 = 16,777,216 multiplications; absorbed, 128 × 576 + 128 × 512 = 139,264; on keys and values already rebuilt, 128 × 192 + 128 × 128 = 40,960 (ratio 3.4); check_data asserts all four.
- Section 6: a worked count before Fig. 4 (rebuild every step, absorbed, already rebuilt; bytes read, not stored); the two-ways paragraph tightened; the RoPE table gains the column "(1, 0) turned, times (0, −2)" (−2, 0, 2); "MQA over one wide entry, the latent, but each head reads it through its own absorbed tables"; √192 "before long-context scaling". Section 5: one "vary most" dropped.
- Section 4: "a gap smaller than the spread of its own runs"; "The three together" moved after wren's uptraining result; why sharing costs anything (fewer distinct keys and values). Section 7: groupmate and "the head 7 places on" defined; the expert's wording for why the other group's head hurts more (not traced); "related jobs" no longer drawn from the caveat; the summary quotes the swap rises (groupmate, switched off, other group). Section 2: head C's tables restated, "lesson 2's optional check" dropped. Section 1: why reading the cache matters.
- Paid with asides: section 6's "What it costs, published"; BBH figures, T5's times and the swap's 86% and means into the sources; the duplicated 12% sentence and 7B sentence cut; "The problem" shortened.
- The DeepSeek page's ledger (topic_llm_landscape/deepseek, unit 288) was keyed on "Built for the DeepSeek page, now owned here", removed in round 4 with no replacement; its provenance is this README.
- Length: Reading core 7,157 → 7,141 words (−16; 31 min), closed asides 1,878 → 2,012 (9 min; header updated). Checks: checkpage fail=0, term order 0, ledger 0, check_data 29 OK, check_stages pass.
