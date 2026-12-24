# src: Rerankers (lesson 8), and the page on rerankers and late interaction before the course

## Rebuilt as lesson 8 (2026-12-24)

`bash build.sh` writes `../index.html`. New: the Reading tab (`20_read_a`, `_b`, `_c`, prefix `rk`, CSS `03_rk_css.html`, figures `51_js_rk_figs.js`). The old Reading tab is the Advanced tab (`30_tab_adv_*`, ids `rr-*` kept, sections renamed A1 to A11, scripts moved to `#t-adv`, one line under each heading that names the lesson section it extends or the lesson that will take it over). On 2026-12-24 the sections that lesson 9 had taken over became short links to it (A8 to A10); `check_data.py` looks in lesson 9 for every number that left. The MaxSim stage, the PLAID grid and one static chart (the heaviest words of a sparse vector, `#rr-sp-d`) stay in closed boxes. Two claims were corrected there and the table of hosted rerankers with prices was dropped; a box at its top says so. The Depth chooser keeps the numbers of October 2026 (Apple M1 Pro) and says so. Everything below this section describes the old page, and says "Reading" for what is now Advanced and `20_read_*` for what is now `30_tab_adv_*`.

Removed on 2026-12-24, approved by Khalid: the chart of ColBERT over a first list or over everything (`#rr-cb-d`); its numbers stand in lesson 9, Advanced A1.

Names: in the course "MiniLM" is the embedding model, so ms-marco-MiniLM-L6-v2 is "the small reranker" and Qwen3-Reranker-0.6B "the large reranker".

Numbers, all in `runs/` (commands in the docstrings): `PLAN.md` was written before the runs, with its changes dated; `score.py` (GPU) scores new pairs and times both rerankers (`timing_gpu.json`); `pair.py` (CPU) reads the CTCF pair apart and together (`pair.json`); `loop.py` holds the printed code, runs it (`loop.out`) and times the small reranker on a processor (`timing_cpu.json`); `wren_answers.py` (GPU) asks wren about the four versions of the three abstracts, and uses wren's own model as a reranker; `measure.py` (CPU, seconds) counts everything into `out.json`. The scores and answers themselves are large and stay outside the repository, in `$RAGW/../l8`. `build_lesson.py` (called by build.sh) makes `50_js_rk_data.js` and fills the code, its output, the reading times (`reading_time.json`) and the Advanced tab's `@@key@@` from `facts.json`.

First review (2026-12-24): added question 8, wren with the merged list as it was and reranked (`wren_answers.py merged`, 842 prompts, answers in `$RAGW/../l8/wren_merged.json`), planned before its answers; and question 9, looks at saved scores that the review asked for, marked "not planned" in `out.json`. All 300 decide question 8, and they cannot tell; the rule in the plan then gives wren the first 10 of the merged list reranked by the large reranker, for the better list. Third review: the old section 6 taught two subjects and is now two sections: 6, the list (nDCG@10), and 7, wren's answers (the 2 by 2 table on the 188; the other sets in one closed box; what wren uses from here on). The old sections 7 to 9 are 8 to 10.

Published numbers were read in the PDFs on 2026-12-24: Jacob et al. (2411.11767), Table 1; RankGPT (2304.09542v3), Table 1; the Qwen3 Embedding report (2506.05176v3), Tables 4 and 6.

Checks: `python3 -B check_numbers.py` (the lesson's numbers against `runs/*.json`); `node check_lesson.mjs <shots dir>` (Reading at 390 dark, 920 and 1400 light); `node check_page.mjs ../index.html <shots dir>`, `node check_stages.mjs <shots dir>` and `python3 check_data.py` (Advanced and Depth chooser).

Ledger (`ledger.json`): 303 units, core 168, depth 52, fat 49, owned 34 (lesson 9), problems 0. New as fat: the note on hosted rerankers, and six descriptions of sibling pages that were rewritten. Units that wait here for other lessons: abstaining in A6 for lesson 13, the choosing table in A11 for the last lesson.

## The page before the course

Build: `python3 build_data.py && sh build.sh` writes `../index.html` from `parts/`. `build_data.py` turns `data/*.json` into `parts/22_rr_data.js` (what the JavaScript reads) and `facts.json`; numbers in the prose are written `@@key@@` and filled from `facts.json` by `build.sh`, so prose and data cannot disagree. Checks: `node check_stages.mjs [shots dir]` (2026-11-06: every stage and the 2D animation plays once in view, steps to its last step, one list item per step, nothing moves under reduced motion, flows stop off screen, splits are two columns at 1400 px), `$RAG_SCRATCH/venv/bin/python -I -B check_data.py` (embedded data equal the recorded data, no unfilled or pending fact, every fact present in the text, a sample recomputed independently from the shared artefacts, privacy over the whole folder), `node check_page.mjs ../index.html <shots dir>` (every control at 390 px dark and 920 px light; puppeteer from html_utils via createRequire; npm with `NPM_CONFIG_USERCONFIG` pointing at an empty file), and `sh html_utils/checkpage.sh <this page folder>` from the repo root.

Shape: a child page of Topic: rag-and-retrieval (method `.claude/skills/explainer-page/page-kinds/topic-child.md`, governed by `teaching/teaching-contract.md`). Reading tab in the subject's order: the idea in one screen (core sentence, hero, you need, new terms), 1 why a second stage, 2 cross-encoders, 3 training and distillation, 4 where and how deep (with the reranked-list widget), 5 evaluating and timing, 6 scores and abstaining, 7 LLM rerankers, 8 late interaction (with the MaxSim stepper), 9 PLAID, 10 learned sparse (SPLADE), 11 choosing. Tabs: Reading, Depth chooser (a tool used across sections 1, 4, 5 and 11), Further reading. Prefix `rr` for ids, classes and data keys; storage key `rr-tab`.

## Parts
- `01_head.html` (root's CSS, own title, `.seg` wrapping), `02_split.html` (split layout, skill template), `05z_errbox.js.html`, `10_header.html` (subtitle carries the measured reading time), `21_js_rd_common.js` and `99_js_tabs.js` (the explainer-page skill templates, 2026-11-06: animations play once in view; storage key `rr-tab`), `29_js_s3.js` (the renderer v2, `25_js_s3.js` of the templates, unchanged).
- Reading: `20_read_a.html` (styles, nav, the idea, section 1) to `20_read_f.html` (section 11 and the closed hosted-rerankers and design-question blocks), `20_read_z.html` (footer, closes the tab). `20_read_c.html` and `20_read_e.html` carry the CSS of the two widgets moved in from lab tabs, scoped under `#rr-ba-box` and `#rr-mx-box`.
- JS: `23_rr_lib.js` (chart and legend helpers), `24_rr_rd.js` and `25_rr_rd2.js` (inline charts, widgets and the Fig. 5 sliding-window animation); 3D scenes `30_sc_hero.js` (Fig. 1), `31_sc_be.js` (Fig. 2), `32_sc_rr.js` (Fig. 3, with section 4's claim, first-stage, reranker and K controls), `34_sc_mx.js` (Fig. 4).
- Depth chooser: `33_tab_depth.html` + `33_rr_dc.js`. Further reading: `39_tab_more.html`.
- `22_rr_data.js`: generated, do not edit.
- `inputs/sparse_rp.json`: the learned-sparse run of the sibling Retrieval pipeline page (its `src/out/sparse.json`, script `src/exp/sparse.py`, 2026-10-14), copied with its source named; `build_data.py` embeds the example vector and writes the `sp_*` facts; `check_data.py` checks the embedded copy.
- `ledger.json`: the knowledge ledger (`python3 html_utils/ledger.py check <page>`).

## Scripts (`scripts/`), run as `$RAG_SCRATCH/venv/bin/python -I -B scripts/<name>.py` (ColBERT ones with `$RAG_SCRATCH/colenv/bin/python`)
`RAG_SCRATCH` is the shared setup folder of the parent page (its `src/data/README.md`); every script loads the running example through the parent's `src/data/load.py` (via `rrlib.py`). Large outputs go to `$RAG_SCRATCH/rr/`.
- Deterministic, no lock: `e_depth.py` (K sweeps; checks the 60 cells it shares with the root's `src/pipe/out/rerank.json`), `e_scores.py` (scales, calibration, abstention, NFCorpus transfer), `e_examples.py` (candidate lists for the Before/after lab), `e_tokens.py` (tokens and parameters per pair, FLOPs model), `e_ce_manual.py` (a cross-encoder by hand on CPU, attention for the animation), colenv: `e_colbert.py` (storage, exhaustive MaxSim, query-augmentation ablation, ColBERT as reranker), `e_maxsim_pair.py` (token strings and similarity matrices), `e_plaid.py` (fast-plaid indexes at 2 and 4 bits, search-knob grid; CPU, limited to 2 threads), `e_llm_eval.py` (scores the LLM runs).
- Under the bench lock (MPS, generator or timing): `e_time.py` (per-claim rerank latency against K), `e_rerank_deep.py` (bge-reranker-v2-m3 and Qwen3-Reranker on the hybrid top 100), `e_train.py` (tiny fine-tuning run), `e_llm.py` (Qwen3-4B Q4_K_M in llama-server on port 8340: pointwise, listwise, pairwise).
- Score files shared with the root: `rrlib.rerank_scores` reads the setup's recorded scores, the root Pipeline lab's extra hybrid pairs (`$RAG_SCRATCH/pipe/rerank_extra`) and this page's (`$RAG_SCRATCH/rr/rerank_extra`), same models and settings, so every agent reads one score per pair.

## Downloads
None: every model and dataset came from the shared setup and the inference topic's model store.

## The 2026-10-24 rebuild to the teaching contract (editing, no new runs)
- **Top**: the core idea in one sentence; a hero (static annotated figure) placing bi-encoder, learned sparse, late interaction and cross-encoder by what each stores per abstract, what it pays per candidate and its SciFact nDCG@10 (ColBERT paper Figure 2's idea, redrawn with this page's numbers); "You need"; new terms. The old "six ideas" cards were deleted as restatements (their numbers live in the sections).
- **Labs moved inline**: the Before/after lab became section 4's reranked-list widget (it explains "averages hide losses"); the MaxSim lab became section 8's stepper beside the MaxSim formula. Neither moves until the reader acts: the Before/after list no longer flips to After by itself, and mode switches reset steppers without playing. The Depth chooser stays a tab (a tool used across sections).
- **New section 5, evaluating a reranker**, built from units that were scattered across the old mistakes list and section 4. The mistakes and interview sections were folded: each mistake now sits in the section it belongs to (truncation in 2, hard negatives in 3, recall ceiling in 4, timing in 5, thresholds in 6, template and listwise parsing in 7, uncompressed vectors in 9); interview answers that restated sections were deleted as fat; the system-design question is a closed block.
- **New section 10, learned sparse retrieval (SPLADE)**, which this page owns per the 2026-10-23 ownership plan: mechanism and formula from SPLADE v1 and v2 (pdf text checked 2026-10-24), the FLOPS regulariser, a real sparse document vector from the Retrieval pipeline page's run on SciFact (chart), its measured scores with the in-domain caveat, and published MS MARCO and BEIR numbers. Note: SPLADE v1 sums over positions; max pooling is v2's.
- **Distillation merged into training** (section 3) with Margin-MSE's formula; the per-paper distillation table, MS MARCO counts and the model-card table are in a closed block. Code quotes (sections 2, 7, 8), ECE and Platt scaling, published PRP/Setwise/FIRST numbers, run details of the LLM experiment, the root's agreement timing and the claim-selection rules are closed blocks.
- **Volatile**: hosted rerankers (Cohere, Voyage, Jina) are one compact dated table in a closed block.
- **Not done**: no real image; this is a mechanism page and the one canonical figure (ColBERT's paradigm figure) is redrawn as the hero rather than embedded.

## Length judgement
| | Before (audit 2026-10-23) | After (2026-10-24) |
|---|---|---|
| Reading, core (230 words a minute, `html_utils/audit_pages.mjs`) | 30.8 min | 31.6 min |
| Reading, closed details | 2.9 min | 7.0 min |
| Lab tabs, core | Before/after 2.8 + MaxSim 1.9 + Depth chooser 1.2 = 5.9 min | Depth chooser 1.2 min |
| Core total, excluding Further reading | 36.7 min | 32.8 min |
| Visuals counted in Reading (svg or canvas at least 120 x 80) | 5 | 6, plus the two moved widgets (HTML) and four hero glyphs |

Why about 32 minutes is right: the page now holds what three tabs held, plus a whole new owned subject (learned sparse, about 3 minutes) and an evaluation section, and still reads four minutes shorter in total. About 1.5 minutes of the core count are the 30 abstract titles of the reranked-list widget and its claim menu, which a reader scans rather than reads. Every remaining core unit in the ledger is needed to understand one of the four scorers, where a reranker goes, or what its numbers mean; provenance, code and per-paper tables moved to closed blocks (closed time grew from 2.9 to 7.0 minutes).

## Knowledge ledger (`ledger.json`, `python3 html_utils/ledger.py check`: problems 0)
302 units: core 197, depth 63, fat 42. 288 were drafted from the old page by `ledger.py init`; 14 were added by hand (the new SPLADE section, the hero, and the two script-rendered tables whose summaries are written statically). Fat units carry a `note` (headings, restated "six ideas" cards, interview answers restating sections, tab cards for removed tabs). The hosted-rerankers row is kept here as a dated closed table rather than labelled volatile, because the brief asks for one compact dated table on the page.

## Topic close (2026-10-24)
New closed block at the end of Reading: the root's retired Pipeline lab units this page did not carry (0.765 dense and 0.778 hybrid at K 30, the 40-times cost ratio, the pairs scored for K 50 and why K 100 was not run). References to the root's Pipeline lab now name its shared runs or its sections 2 to 4. Header remeasured: 32 min, plus 8 in closed details. Every quoted sibling time now matches its header (`html_utils/check_times.py`); the ledger keys that quoted old times or tab names were re-pointed to the current text (problems 0).

## The 2026-11-06 pass: split layout, four 3D stages (renderer v2), explained and autoplaying animations
- **Templates**: `02_split.html` (added to `build.sh` after `01_head.html`), `21_js_rd_common.js`, `99_js_tabs.js` (key `rr-tab`), `05z_errbox.js.html` and the renderer as `29_js_s3.js`, all copied unchanged (the renderer sorts after the data and 2D parts, before the scenes).
- **Four 3D stages**, one scene each, driven by `window.RR`:
  - Fig. 1 (`30_sc_hero.js`, 5 steps, replaces the four SVG glyphs and the hero's definition lists): four lanes, one per scorer, the camera moving in on each; the step list carries the hero's numbers. Real: the 20 heaviest SPLADE-style term weights of abstract 4983 (`RR.sparse`) and the storage per abstract to scale (read from the step list's facts). Schematic, and said so: token blocks, which query term or token matches which.
  - Fig. 2 (`31_sc_be.js`, 5 + 5 steps, mode switch, replaces the 2D bi-encoder/cross-encoder stepper and its caption carousel and counters): claim 1180 and PubMed 31272411 apart (two encoders, two vectors, one dot product, the real ten cosines) and together (one 231-token sequence under six layer plates, flows on the real last-layer attention links with density by weight, the lifted targets, the logit 5.68, the real ten logits as signed bars). The stored vectors are drawn empty (their values are not shown).
  - Fig. 3 (`32_sc_rr.js`, 5 steps, replaces the 2D Before/after list): the first stage's real top 30 with its recorded first-stage scores, the K cut as a glass plate, flows from the claim to each of the K pairs while bars become the reranker's recorded scores, the re-sort, and nDCG@10 before and after. Claim, first stage, reranker and K controls replay it; under the step list a readout gives the ranks, nDCG@10 and the top five after reranking (with the first abstract's opening, which the old click-to-read row gave).
  - Fig. 4 (`34_sc_mx.js`, 6 steps, pair switch, replaces the 2D MaxSim stepper of 34 to 36 steps and its single-vector mode and [MASK] checkbox): the real 32 x 197 (or 32 x 225) cosine field, each row's maximum as a pillar, the maxima stacked into a score tower (recorded MaxSim over real tokens, then with [MASK]), and the top 10 rescored by MaxSim and by cosine as rank slots. The readout names every real token's best match and carries the top-10 table in a closed block.
- **2D animation**: Fig. 5, the listwise sliding window (`25_rr_rd2.js`), `RD.anim` with the step list `sx-sw` (4 steps, one per call); its per-step caption moved into the list (details written from the run). Autoplays once in view.
- **Split layout** (Reading): top (Fig. 1 beside the core sentence and steps; You need, terms and How to read full width), 1 (Fig. 2; the cost table, formula and predict full width), 2 (token view), 3 (training table), 4 twice (depth chart; Fig. 3 beside its controls and steps), 6 twice (score distributions; abstention), 7 twice (LLM table; Fig. 5), 8 twice (Fig. 4; ColBERT chart; the storage table full width), 9 (PLAID grid), 10 (sparse vector). Full width: 5, 7's three styles and Qwen3-Reranker template, 11, every closed block after a split. Depth chooser: notes left, controls, stats and chart right. Further reading unchanged.
- **Kept 2D, and why**: depth and ColBERT curves (log K axis), score histograms and abstention bars (distributions and a threshold slider), the PLAID grid (a heatmap), the sparse vector (a ranked bar list), the token view and the training and LLM tables (text), the Depth chooser (a log-log scatter), Fig. 5 (a list reordered by a few calls: flat reads best). Cost against depth stayed the Depth chooser's 2D scatter and the cost table: its message is milliseconds on a log axis.
- **Ledger**: keys 240, 243 and 248 re-pointed to the new wording (the top five readout, the glass plate marking K, the pillar on each row).
- **Checks**: `check_stages.mjs` new (from Embedding models); `check_data.py`'s privacy scan now looks the login name up with `getpass` (case-sensitive) and also scans for home paths; `check_page.mjs` unchanged (it had no never-autoplay assertion).

## Length judgement, 2026-11-06
| | Before (2026-11-06 audit) | After |
|---|---|---|
| Reading core | 7,439 words, 32.3 min | 7,846 words, 34.1 min (header 34) |
| Reading in closed blocks | 1,736 words, 7.5 min | 1,890 words, 8.2 min |
| Depth chooser, Further reading | 270, 499 words | 270, 499 words |
| Visuals inline in Reading (audit count) | 6 | 9 (four 3D stages) |

The core grew by about two minutes, all of it step lists and readouts: the old hero's definition lists, the bi-encoder caption carousel and counters, the sliding-window caption and the MaxSim captions were script text or tiny glyph labels before; they are now the explanation beside each figure. No paragraph was cut; the closed time grew by the top-10 table that moved into a closed block under Fig. 4.

## Ledger, 2026-11-06
303 units: core 198, depth 63, fat 42; `python3 html_utils/ledger.py check` problems 0.
