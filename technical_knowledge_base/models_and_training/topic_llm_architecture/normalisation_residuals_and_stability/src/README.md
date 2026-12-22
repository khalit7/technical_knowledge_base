# Source of "The residual stream and norms: why layers add, and what keeps each layer's input in check" (lesson 4 of the LLM architecture course)

Formerly "Normalisation, residuals and stability: pre-norm, RMSNorm, QK-norm, initialisation, loss spikes"; rebuilt in place as lesson 4 on 2026-12-22 (section at the end). The sections below the rebuild section describe the older page, which is now the Advanced tab.

Child page 6 of Topic: llm-architecture (page prefix `ns`, storage key `ns-tab`). Built 2026-10-19 on an Apple M1 Pro; rebuilt 2026-10-23 to the teaching contract (editing only, no new runs).

## Build
`sh build.sh` writes `../index.html` from `parts/` (the root's build, with the Reading parts globbed in byte order),
then runs `fill.py`, which replaces every `{%key%}` placeholder with the value in `out/page_numbers.json`, expands the
link macros that arrive inside those values, and fills the reading time from `out/reading_time.json`, which
`reading_time.mjs` measures on the rendered page (230 words a minute, closed details apart, as `html_utils/audit_pages.mjs`
counts). After a text change: `sh build.sh`, `node src/reading_time.mjs` (from the repo root), `sh build.sh`. `make_page_data.py` (which execs
`page_text.py`) writes `parts/22_js_ns_0data.js` (`window.NSD`) and `out/page_numbers.json` from `out/` and the root's
Block lab runs; run it before `build.sh`. Every number in the prose therefore comes from a recorded file.

## Tabs and parts
| Tab | Parts | What |
|---|---|---|
| Reading `t-read` | `02_split.html` (template: split layout, stage and step-list styles), `20_read_a` (styles), `20_read_b` (nav; the idea in one sentence beside Fig. 1, you need, new terms, running example), `20_read_c` to `20_read_k` (sections 1 to 9), `20_read_l` (mistakes and interview rehearsal, closed), `20_read_z`; JS: `21_js_rd_common.js` (template), `22_js_ns_0data.js`, `22_js_ns_1core.js` (NSC chart helpers), `23_js_ns_code.js` (code quotes with checked line numbers), `23_js_ns_drill.js`, `24_js_ns_resid.js` (section 7's largest-entries table), `25_js_ns_figs.js` (learning-rate chart, gradient by block, mean over RMS, log Z, spike flags), `25_js_s3.js` (template, renderer v2), `26_js_ns_scene.js` (`window.NSS`, from `make_scene_data.py`), `40_js_sc0kit.js` (scene helpers), `41_js_sc_hero.js` to `45_js_sc_ma.js` (Figs. 1 to 5) | sections 1 to 9 core with depth in closed blocks |
| Stability explorer `t-stab` | `31_tab_stab.html`, `31_js_st_ui.js` | learning rate x placement x QK-norm grid of recorded runs, up to three overlaid: held-out loss, largest attention logit, gradient norm, log Z (kept as a tab: a tool used by sections 2, 4, 5, 6 and 8) |
| Further reading `t-more` | `39_tab_more.html` | |

The Residual stream tab was removed on 2026-10-23: its stepper explains one mechanism (what placement does to the stream's size) and now sits in Reading section 2, its largest-entries table in section 7.

## Runs and scripts (outputs in `out/`; everything the page needs is in the repo)
| Script | Runs on | Output |
|---|---|---|
| `runs/ns_model.py` | library | patches the shared tiny GPT at import (src/data is read-only): output-norm placement (OLMo 2), attention soft-cap, a probe that records per-layer largest attention logit, entropy, mean q and k norms, and a flat-init switch |
| `runs/ns_train.py` | MPS, about 5.5 min per run | the root's `train.py` loop plus every-step loss and gradient norm, the probe every 10 steps on 8 fixed held-out windows, z-loss and final soft-cap options; reproduces the Block lab (pre-norm lr 3e-3: 2.2788 here, 2.2811 in the Block lab, 2.278 for the root's reference) |
| `runs/queue1.sh`, `runs/queue2.sh` | MPS, detached, one run per bench-lock hold | checkpoints and logs in scratch `runs/ns_*` |
| `runs/collect_runs.py` | CPU | copies every `ns_*` log into `out/runs/` |
| `runs/ns_normbench.py` | MPS and CPU, seconds | `out/normbench_{mps,cpu}.json`: LayerNorm against RMSNorm, forward plus backward |
| `analysis/inspect_runs.py` | CPU, seconds | `out/inspect/*.json`: the stream after every sub-layer (stepped by hand per placement, checked against the model's logits), largest entries, attention logits and entropy, at init and trained |
| `analysis/mistakes.py` | CPU, seconds | `out/mistakes.json`: final norm dropped, gain off by one, LayerNorm read as RMSNorm, eps 1.0, QK-norm dropped; nn.RMSNorm default eps |
| `analysis/hc_toy.py` | CPU, under a second | `out/hc_toy.json`: products of unconstrained against doubly stochastic stream-mixing matrices (illustrative) |
| `code/code_refs.py <transformers checkout>` | CPU | `out/code_refs.json`: every quoted line located by pattern (transformers v5.20.1, commit 0ea877911a; the root's tiny_gpt.py) |
| `make_scene_data.py` | CPU, instant | `parts/26_js_ns_scene.js`: SmolLM2's stream by layer (the root's Inside lab `smol.json`) and the reference tiny GPT's largest entries (`out/inspect`) for Fig. 5 |
| `check_data.py`, `check_controls.mjs`, `check_stages.mjs`, `reading_time.mjs` | checks | data equals a regeneration and the logs; typed numbers (including the units absorbed from the Block lab) equal their sources; the spike chart's flags equal the spike-score table; Notion ids exist; every control at 390 px dark and 920 px light, nothing autoplays; reading time |

Reused, not rerun: the Block lab's eight pre/post runs (`../../src/block/out/runs`, `gradnorm.json`), the transformer
from zero child's ablations (`../../the_transformer_from_zero/src/train/out/runs`), the Attention variants child's
gate and MHA runs (`../../attention_variants/src/out/runs_eval.json`), the Inside lab's facts (`../../src/inside/out/facts.json`), the Block lab's traces and per-block gradients (`../../src/block/out/trace_*.json`, `gradnorm.json`),
and the root's reference checkpoint `ref_baseline_s1500` (scratch).

Rerun order: `queue1.sh`, `queue2.sh` (or each `ns_train.py` line by hand under the bench lock), `collect_runs.py`,
`analysis/inspect_runs.py --init {pre,post,sandwich,output}` and `--init pre --flat`, `analysis/inspect_runs.py
ref_baseline_s1500 at_mha ns_post_lr1e-3 ns_sand_lr3e-3 ns_out_lr3e-3 ns_flat_lr3e-3`, `analysis/mistakes.py`,
`analysis/hc_toy.py`, `runs/ns_normbench.py --device cpu`, `code/code_refs.py`, `make_page_data.py`, `build.sh`,
`check_data.py`, `node check_controls.mjs` (from the repo root).

## Departures from the page-kind shape, and why
- **The basics are not repeated.** The ML-fundamentals Normalisation page derives every norm, Xiong et al.'s theorem,
  init schemes and muP, and measures six released models; its parent's "When training goes wrong" tab sweeps a
  character-level transformer with and without QK-norm and z-loss. This page links them and adds what they cannot:
  controlled runs of every placement and fix on one transformer at an equal budget, production choices read from
  code, and hyper-connections.
- **The Block lab's pre/post animation is not rebuilt.** The four-placement stepper in section 2 draws the same trace and adds the two
  placements in use since 2024 (sandwich and output norm), the init switch and the largest single entry; the Block lab's matched-pair
  numbers sit beside it.
- **The before/after animation is a training run**, not a forward pass: the same batches with and without one fix,
  replayed from the every-10-steps probe.
- **mHC is published only plus a random-matrix calculation**: a hyper-connection model on MPS would not show the
  instability, which in the paper appears at 27B after 12k steps.

## The 2026-10-23 rebuild: what changed and why
- **Top**: the idea in one sentence, a static hero (one block with the five places a fix acts, each tagged with its section), "You need", new terms, a short running example (provenance in a closed block). The old "In one screen" table was cut: the hero and each section's measured result carry it.
- **Visuals inline beside their claims** (2 drawn in Reading before, 9 after): the residual stepper moved in from its tab; five new charts (final loss against learning rate, gradient by block, mean over RMS, log Z, every-step gradient norm with spike flags); the before/after logit animation stays.
- **Absorbed from the root's Block lab** (section 2): the pre/post residual trace numbers, the learning-rate sweep (2.138 with a 500-step warmup, 40.8 gradient spike, 6.04 by step 30), the gradient by block (5.1e-7 at block 1, 0.27 to 0.92 for runs that trained) and its "does not reproduce" box for Xiong et al. Figure 3. `check_data.py` checks every absorbed number against the root's `src/block/out`. The root can now drop its pre/post-norm section and link here.
- **Moved to closed blocks**: code quotes, the Peri-LN table, DeepNorm, mHC detail and its calculation, the norm speed benchmark, the citations for entropy collapse, other init schemes, what removes massive activations, the 17-model production table (its pattern stays in core), mistakes, interview rehearsal.
- **No autoplay**: `21_js_rd_common.js` and `99_js_tabs.js` are the skill templates (storage key `ns-tab`; a URL hash opens a tab); `check_controls.mjs` reports nothing playing under reduced motion.
- **Deleted as fat**: headings and signposts, the stale reading-time phrasing, restating interview questions (seven of ten; the three design questions stay), two mistakes that restated sections 4 and 8, the Stability explorer's empty "What the grid says" heading, the retired tab's instructions.
- **Made precise while rebuilding**: "the largest entry lives on token 0 in the middle blocks" now says it is the largest entry after each sub-layer from block 2's attention to block 5's FFN (the overall maximum, 35.8, is on token 132 after block 6, as the table shows).

## Length judgement
| | Before (2026-10-19) | After (2026-10-23) |
|---|---|---|
| Reading, core (230 words a minute, `html_utils/audit_pages.mjs`) | 36.5 min (8,387 words) | 27.3 min (6,288 words) |
| Reading, closed details | 5.7 min | 13.8 min |
| Other tabs, core | Stability explorer 1.8 + Residual stream 2.4 + Further reading 2.4 | Stability explorer 1.8 + Further reading 2.4 |
| Visuals drawn in Reading | 2 | 9 |

Why about 27 minutes is right: the page teaches nine mechanisms (the residual path, four placements and mHC, LayerNorm against RMSNorm, attention-logit growth with three fixes, z-loss, residual init, massive activations, spike diagnosis, the production pattern), each with a measured result on the same model, and it now also carries the Block lab's placement evidence. About a fifth of the core words are captions of the nine visuals and the diagnostic table of section 8. What made it long (code, published tables, per-model rows, mistakes, interview answers, provenance) is closed and optional, which is why the closed time grew. Shorter would mean dropping a measured result that is the evidence for a fix.

## Knowledge ledger (`ledger.json`, `python3 html_utils/ledger.py check`: problems 0)
353 units: core 260, depth 68, fat 25, owned 0, volatile 0. 338 were drafted from the old page by `ledger.py init`; 15 record what was absorbed from the root's Block lab (section "absorbed ...", `where` empty: they live here). Keys were found by script (the longest number in the unit that is on the page, else a phrase of four to seven words) and the residue, plus every key that was only a year or a common number, set by hand; core or depth follows whether the key is outside or inside a closed block. Fat units carry a `note`.

2026-10-26 (final follow-up sweep): section 8's spike table adds DeepSeek-V4's anticipatory routing (linking the DeepSeek page's balancing section); the mHC paragraph links the DeepSeek page's 4 x 4 Sinkhorn-Knopp stepper.

2026-10-26 (final follow-up sweep): section 4 quotes ViT-22B's attention logits growing "to over 50000 in magnitude" without normalisation (Dehghani et al. 2023, appendix B), absorbed from Numerical computing, which keeps the float16-range view and links here. One ledger unit added.

## 2026-11-09: split layout, five 3D stages, explained and autoplaying animations (the 2026-11-06 rollout)
- **Templates** copied unchanged: `02_split.html`, `25_js_s3.js` (renderer v2), `21_js_rd_common.js`, `05z_errbox.js.html`, `99_js_tabs.js` (key `ns-tab`); `build.sh` is the template's (em-dash test written as bytes) plus this page's `fill.py` step.
- **Five stages** on `40_js_sc0kit.js`, each with an `ol.sx` step list and no per-step caption:
  - Fig. 1 `stg-hero` (6 steps): one block as a structure (stream, branches, norm plates, the writing matrices, QK-norm, the output logits), every place tagged with its section. Illustrative, said so; replaces the 2D hero SVG.
  - Fig. 2 `stg-place` (5): one sub-layer four ways, one row each, the norm plate on the main path or the branch, then the gradient flowing back (its thinning drawn, not measured). New.
  - Fig. 3 `stg-rs` (5): the median token's stream norm after each of the 12 sub-layers for the four placements, init then trained, flat init as outlines (`NSD.resid`). Replaces the 2D four-placement stepper; its per-token modes (token "o", token 0, largest entry) were dropped (largest entries stay in section 7's table).
  - Fig. 4 `stg-qk` (6, four comparisons): the largest attention logit per layer during the lr 3e-2 run against QK-norm, z-loss, cap 50 or lr 3e-3 (`NSD.runs[..].pl`), each step playing one stretch of training (long-replay rule (a)). Replaces the 2D bar-panel replay and its two line charts (the Stability explorer overlays those curves). The QK-norm list is static; the other three are written by the scene from the recorded captions.
  - Fig. 5 `stg-ma` (7): SmolLM2-135M's median and largest entry and its sink weight by layer (the root's Inside lab `smol.json`, via `make_scene_data.py`), then the reference tiny GPT, then a linear scale. New.
- **2D kept, now in splits**: learning-rate chart and gradient by block (section 2, stacked), mean over RMS (3), log Z (5), spike flags (8). Full width: You need, terms, running example, section 1, section 6, section 9, mistakes, and the Stability explorer tab (a reader-driven tool).
- **Moved to closed blocks**: the placement table (Fig. 2 carries it) and the stream-at-initialisation table (Fig. 3's steps carry it). The `rs_say` paragraph is folded into Fig. 3's steps.
- `check_stages.mjs` (new): stages play in view, step to the end with one list item per step (all four Fig. 4 comparisons), stop off screen, never move under reduced motion; splits two columns at 1400 px only; the numbers in the step lists against NSD.spike.caps, NSD.resid and NSS. `check_data.py` also regenerates `26_js_ns_scene.js`; `check_controls.mjs` no longer names removed cards.
- **Ledger**: 354 units (core 260, depth 69, fat 25), problems 0; re-keyed the eleven Further reading units whose key held a reading time, and units 106 and 284 (the old replay and stepper controls); unit 36 (the placement table) is now depth.
- **Length**: Reading core 6,456 to about 7,770 words (28 to 34 min, `audit_pages.mjs`); closed details 3,276 to about 3,520 (14 to 15 min). The added words are the 29 step-list items and five figure captions that explain the stages; the old stepper and replay captions they replace were drawn by script and not counted. Nothing was added as content; the length is right for the reason of 2026-10-23, now with every figure explained step by step beside it.

## Rebuilt as lesson 4 (2026-12-22, the 2026-12-16 course design)

The page is lesson 4 of the from-zero LLM architecture course (plan: the course's decisions file, kept outside the repo).
Question: why do layers add rather than replace, why normalise what a layer reads, and what does the sum look like in a
trained model? Running world: lesson 0's toy (two numbers per word), robin (the course's 8-block model), wren (lesson 2's
6-block, width-256 relative, trained here with parts taken out) and the guest, Qwen2.5-0.5B-Instruct (pinned revision).

### Tabs and parts now
| Tab | Parts |
|---|---|
| Reading `t-read` (new) | `20_read_a` (styles, nav, opening, 7 core ideas), `20_read_b` (1 residual connection, 2 layer normalisation), `20_read_c` (3 pre-norm and post-norm, 4 the stream as a shared channel), `20_read_d` (5 removing and swapping layers, 6 massive activations, 7 the relay), `20_read_e` (summary), `20_read_z`; JS `22_js_l4_data.js` (`window.L4D`, written by `lesson4/make_l4_data.py`), `23_js_l4.js` (Figs. 1 to 7) |
| Advanced `t-adv` | the older Reading, whole, every id kept: `30_tab_adv_a` to `30_tab_adv_l`, `30_tab_adv_z` (moved with `mv` from `20_read_a` to `20_read_l`, `20_read_z`); an intro box and A0 to A10 headings added, each with a line naming the lesson section it extends; one aside added to A7 (a confidence dial through the final norm, Stolfo et al. 2024) |
| Stability explorer `t-stab`, Further reading `t-more` | unchanged parts; Further reading gained the course and the lesson's papers |

`21_js_rd_common.js` and `99_js_tabs.js` are lesson 2's two-tab versions (storage key `ns-tab`); `25_js_ns_figs.js` draws on `t-adv`.

### Where each old section lives, and which later lesson takes it
| Old section | Now | Later lesson |
|---|---|---|
| The idea in one sentence, Fig. 1 | A0 | this lesson's sections 1 to 3 teach it from zero |
| 1 The stream | A1 | this lesson, sections 1 and 4 |
| 2 Placement (pre, post, sandwich, output norm) | A2 | this lesson, section 3 (sandwich and output norm stay in A2) |
| 3 LayerNorm or RMSNorm | A3 | this lesson, section 2 |
| 4 Attention logits: QK-norm, soft-capping, qk-clip | A4 | stays here; lesson 6 (cheaper attention: MLA cannot take QK-norm) and lesson 13 (newest designs) are where it is used |
| 5 Output logits and z-loss | A5 | stays here; lesson 11 (what a model is trained to predict) may point to it |
| 6 Initialisation | A6 | stays here |
| 7 Massive activations (SmolLM2) | A7 | this lesson, section 6, with the 2026 correction; lesson 12 (opening up a trained model) |
| 8 Loss spikes | A8 | the LLM training course owns reading a training run |
| 9 In production | A9 | lesson 13 and the closing page (reading and choosing a design) |
| Mistakes | A10 | stays here |

### Scripts and runs (`lesson4/`; large files in the course's data folder outside the repo)
- `train_wren.py`, `runs.sh`: wren variants, 3 seeds each (6 for post-norm), 50M tokens, about 30 s a run on card 1 under the `gpu1` lock: base, no residual, no norm, post-norm (lr 3e-3 warmup 300; no warmup; lr 1e-3; warmup 1,500), pre-norm no warmup and lr 1e-3, RMSNorm, no final norm. Outputs `out/runs/<name>_s<seed>.json` (losses every 25 steps, gradient length per block at fixed steps, stream sizes).
- `robin_cpu.py` -> `out/robin.json`: robin on the CPU, 3 sets of 48 held-out windows: stream and write sizes, largest numbers, removing and swapping blocks, several middle blocks removed, norm divisors held fixed.
- `toy.py` -> `out/toy.json`: lesson 0's toy, add against replace, RMSNorm and LayerNorm by hand.
- `guest.py` -> `out/guest.json`: the guest by our own loop (logits equal the library's), removal and swaps, the giant number (channel 62) and its edits, the attention on the first token, 60 facts (58 kept by a rule fixed in advance), direct pushes with the final divisor held fixed, lens ranks, and a first relay test (6-block windows; control at all other tokens).
- `relay2.py` -> `out/relay2.json`: the relay test the page prints, designed after the first: windows of 3 blocks, control at the same number of other tokens drawn 3 times per fact. Both versions are reported on the page.
- `make_l4_data.py`: writes `parts/22_js_l4_data.js` and `out/prose.json` (every `@@key@@` in the Reading parts; `build.sh` stops on a missing key) and asserts the claims the prose makes (no-residual gradient at step 100, RMSNorm gap within seed spread, removal cost rising steadily, lens rank 1 from block 22, the giant channel).
- `terms.json`: `python3 html_utils/term_order.py` passes with 0 problems.

### Length judgement
Reading 28 min plus 8 in closed asides (6,424 words plus 1,722 closed), seven sections and a summary, against a brief of
about 30. The older Reading (about 31 min plus 15 closed) is the Advanced tab, 31 min plus 15 closed, whole.

### Ledger
`python3 html_utils/ledger.py check`: units 354, core 260, depth 69, fat 25, problems 0. Keys updated for the A0 to A10
headings, the new header date and title, and the lesson 2 links (its new title, sections A6 and A11 of its Advanced tab).

### Review round 1 (2026-12-22): cold read, checker, expert
Cold-read scores: opening 5, s1 4, s2 4, s3 3, s4 4, s5 4, s6 3, s7 4. Every item verified against the outputs before applying.
- s1: the toy feed-forward unit recalled in a clause; "cut at zero" defined; the 0.1^12 example framed as slopes that arise during training (at step 1 the model without additions got more gradient, measured); spread "at most 0.02"; He et al.'s 1,202 layers.
- s2: "a norm keeps the direction" now said only of RMSNorm with gains of 1 (LayerNorm's toy gives (1, -1)); the gradient ratio and its causal link to slower training dropped; the RMSNorm gap computed from printed numbers (0.001); RMSNorm's speed agrees with A3 (fused kernel only); "added term" named as the bias; gain per coordinate. Frozen norms: new `lesson4/robin_freeze0.py` (`out/robin_freeze0.json`): with the first token left its own norm the cost is 0.30, not 1.5.
- s3: what was seen (every post-norm run on the plateau at step 75; three escaped, three never did; step-100 gradients do not separate them; at step 1 block 1 and block 6 equal); Xiong's account moved to a closed aside as untested; "pre-norm needs the final norm" reconciled with the 1.835 run; trained post-norm mean from printed runs (1.820); why six seeds.
- s4: lens and running total give the same order (one positive divisor); vocabulary size named; translator result recalled in a clause.
- s5: costs of several middle blocks compared with the sum of single costs (more than additive past a few blocks); robin's sets renamed in 1-based blocks (they had been off by one; the six-block set touched the last block and is no longer printed); robin's block 2 and the guest's block 3 reported; Gromov restated.
- s6: block indices corrected (huge after blocks 4 to 21, block 22 removes it), median wording, under 50 typical with 73 largest, cosine "rounds to 1.000", width 896; the two 2026 papers stated separately, only the shown direction claimed; mechanisms moved to a closed aside; the norm explanation moved to a closed aside.
- s7: how attention is blocked; why the first token is left out of the control; blocks 1 to 3 may wreck the token; blocks 7 to 9 control; last-token results for every late window.
- Advanced A7 aside: the divisor point turned the right way round. Title: "The residual stream and norms: why layers add, and what keeps the sum in check".
Main line 6,424 words before, 6,421 after; closed asides 1,722 to 2,159. Reading 28 min plus 9 closed.

### Review round 2 (2026-12-22): cold read and expert
Cold-read scores: opening 5, s1 4, s2 4, s3 4, s4 3, s5 4, s6 4, s7 3.
- Robin's middle-block sets: robin_cpu.py stores them 1-based; make_l4_data.py now reads them so (one: block 4; two: 4 and 5; three: 3 to 5; five: 2 to 6). Round 1's "off by one" note above was itself wrong. The guest's sets are 0-based and stand.
- s5: several blocks together cost more than their single costs added up from two blocks in robin (0.65 against 0.45) and from nine in the guest (1.43 against 1.29), about the same up to eight; section 4 says the blocks are needed for predicting stories. The "why the middle bends" reading moved to a closed aside.
- s6: Sun et al. 2026 Table 8 (checked in the paper): a model trained only on texts of 2,048 to 4,096 tokens has giant numbers of 7,193 with a 1.2% sink ratio, so each can appear without the other. Order of the block numbers, quantization and the paper's model size worded without undefined terms; how the giant number is written and removed is said to be unmeasured.
- s3: post-norm survivors' mean from raw values (1.821), "about as good as" pre-norm; OLMo 2 said precisely (no norm in front, one on the output, plus QK-norm).
- s7: the early claim rests on blocks 4 to 6 only (subject 0.61, last token 0.84, others 0.80; subject worse than control in 35 of 58, medians 0.79 against 0.86); blocks 1 to 3 shown to matter at every token; blocks 7 to 9 control worse in 46 of 58; late windows named.
- s4: the held divisor stated before the list; lens and running total rank alike; the tuned lens named. s1: what the gradient chart measures; the step-1 numbers squared with the product story (also in Fig. 1's caption). s2: fused kernel defined; robin's 8 blocks.
Main line 6,418 words before, 6,480 after; closed 2,159 to 2,313.

### Review round 3 (2026-12-22): cold read and expert
Cold-read scores: opening 5, s1 4, s2 4, s3 4, s4 4, s5 5, s6 3, s7 3.
- s7 rewritten (verified in relay2.json joined to guest.json): in blocks 4 to 6 the subject effect comes only from the 18 landmark facts (subject 0.18 against control 0.87); capitals 0.80 against 0.72, languages 0.82 against 0.85; 35 of 58 overall is chance (two-sided sign test p = 0.15). The page now claims: the first blocks matter at every token; at the last token the late blocks matter most; attention from the last token to the subject carries part of the fact; early loading onto the subject showed only for multi-token landmark names, not countries. This corrects the course's insight F4 as first printed. The example is now the Eiffel Tower. A closed aside holds the per-relation table, the blocks 7 to 9 capital effect (46 of 58, p below 0.0001; hypothesis, untested: the control includes the relation words) and blocks 19 to 21 against 22 to 24 (feeding later layers; open).
- s4: lesson 0's translator called a least-squares cousin of the tuned lens (ridge regression).
- s3: the main line ties post-norm to section 1's slope-1 path and says post-norm needs no final norm; Xiong's account stated as untested by wren; other paragraphs shortened.
- s6: the 2026 paragraph cut to two main-line sentences (details in the aside); huge from block 3 (792), about 1,650 from block 4; how block 22 removes it, not measured.
- s2: new `lesson4/robin_cos.py` (`out/robin_cos.json`): writes nearly at right angles (pair median -0.007; with the stream -0.19 to 0.18, block 1's feed-forward 0.57); right-angle sum 76, actual 82, lengths added 261. Block 8's two layers read 62 and 64 times block 1's input. Attention's scores grow four times when the input doubles.
- s5: "about or slightly less" up to eight blocks; Gromov's threshold and repair made concrete. s1: why the toy has no norm; the growth side held by norms and small initial writes (A6).
Main line 6,480 words before, 6,477 after; closed 2,313 to 2,614.

### Final polish (2026-12-22, after round 4: cold read 5/4/5/4/4/4/4/4, expert no errors)
- s3: the slope argument labelled as our own reading, with what a norm does to a gradient (divided by the vector's size, the part along the vector removed; detail in the aside); Xiong et al.'s different account stated, and Liu et al. 2020 (arXiv 2004.08249) in the aside. Pre-norm without warmup (2.170) is said to be worse than no norms (2.059).
- s7: "not seen in blocks 4 to 6 for countries", not "not loaded"; what the test cannot see (blocks 1 to 3, one-token countries, three-token names against relation) in the aside; the sign test explained in a clause; the reference to the course plan's summary dropped.
- s2: four-times growth of attention scores is exact without biases (robin), not for the guest. s4: the converse warning on direct pushes; "token positions"; the tuned lens in a clause. "One coordinate (number 62)" instead of "channel" for a single position.
- Subtitle changed to "why layers add, and what keeps each layer's input in check" (01_head, 10_header, opening, summary, READMEs, ledger key): under pre-norm only each layer's copy is rescaled.
Main line 6,477 words before, about 6,540 after.

## Lead, after the expert check of the polish (2026-12-22)
expert_final said "Fix first" with one exact clause: section 3 now says pre-norm without warmup did worse than wren with no norms at all but with warmup (2.170 against 2.059), since those runs differ in two ways. Applied as written; rebuilt; ledger and term order 0 problems.
