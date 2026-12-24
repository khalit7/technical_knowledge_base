# src: Search by meaning: embeddings (before the course: Embedding models: training, choosing and fine-tuning)

## Rebuilt as lesson 3 (2026-12-23)

`bash build.sh` writes `../index.html`. New: the Reading tab (`20_read_a` to `_c`, prefix `sm`, CSS `03_sm_css.html`, figures `51_js_sm_figs.js`), with the course's world scripts from `../../src/world`. The old Reading tab is the Advanced tab (`30_tab_adv_*`, ids `emb-*` kept, sections renamed A1 to A13, CSS and scripts moved to `#t-adv`); everything below this section describes it, and says "Reading" for what is now Advanced.

Numbers: `runs/measure.py` (its docstring has the command; CPU, 4 threads) writes `runs/out.json`; `runs/dense.py` is the code printed in section 5 and `runs/dense.out` its output. `build_lesson.py` (called by build.sh) makes `50_js_sm_data.js` from out.json, and fills the code, the reading times (`reading_time.json`) and the Advanced tab's `@@key@@`. Published numbers read in the PDFs on 2026-12-23: Sentence-BERT (arXiv 1908.10084v1, Table 1) and LIMIT (arXiv 2508.21038v2).

Round 1 of the reviews (2026-12-23): `measure.py` gained the parts static-idf, near (17 phrases tried, two shown), compass (section 10's worked case) and linked (every comparison with claims that share an abstract drawn together, lesson 2's method). A conclusion on the page must hold in both ranges, plain and linked. Also read in the PDF: Archish S et al. (arXiv 2603.29519v1).

Round 2 (2026-12-23): the stricter range (linked) decides every verdict of section 6, and its box shows both kinds in one table. `measure.py` gained the part merge: which claims the merged list loses and gains against the two first threes, how many of the 17 phrases are closest to their own sentence, the claims with one marked abstract, and the prefix ranges with linked claims (both verdicts of section 9 stay).

Checks: `python3 -B check_numbers.py` (the page's numbers against out.json); `node check_lesson.mjs <shots dir>` (Reading at 390 dark, 920 and 1400 light); `node check_page.mjs ../index.html <shots dir>` and `node check_stages.mjs <shots dir>` (Advanced); `python3 -I -B check_data.py`.

Section A7 (2026-12-24): smaller vectors (text, slider figure `emb-mq`, data `EMB.mq`, checks) moved to lesson 6, `../../compressed_and_filtered_indexes` (Advanced A3); A7 keeps its number, two sentences and the link. The notes below on section 7 and Matryoshka describe the page before that.

## The page before the course

Build: `python3 build_data.py && sh build.sh` writes `../index.html` from `parts/`. `build_data.py` turns `data/*.json` (plus two committed outputs of the parent's Vector search lab, `../../src/vec/out/contrastive.json` and `models.json`) into `parts/22_emb_data.js` and `facts.json`; numbers in the prose are written `@@key@@` and filled from `facts.json` by `build.sh`, so prose and data cannot disagree. A result whose GPU run has not been made shows a visible "pending run" marker (listed in `facts.json` under `_pending`).

Checks: `$RAG_SCRATCH/venv/bin/python -I -B check_data.py` (or plain `python3 -I -B check_data.py`, which skips the recompute; embedded data equal the recorded data, Fig. 3's batch equal to the parent's contrastive.json, no development data, every fact present, literal numbers from the parent and siblings recomputed from their committed outputs, one value recomputed from the shared artefacts, privacy, size); `node check_page.mjs ../index.html <shots dir>` (every control at 390 px dark and 920 px light; puppeteer from html_utils via createRequire; npm with `NPM_CONFIG_USERCONFIG` pointing at an empty file); `node check_stages.mjs <shots dir>` (the four 3D stages at 1400 light, 920 light and 390 dark: autoplay on view, one step-list item per step, last step reached in every mode, no redraws off screen, nothing moves under reduced motion); `sh html_utils/checkpage.sh <this page folder>` from the repo root.

Shape: a child page of Topic: rag-and-retrieval (`.claude/skills/explainer-page/page-kinds/topic-child.md`), rebuilt on 2026-10-24 to the teaching contract (`teaching/teaching-contract.md`). Prefix `emb` for ids, classes and data keys; storage key `emb-tab`. Tabs: Reading and Further reading.

## Parts
- `01_head.html` (the root's CSS, own title), `02_split.html` (split layout, skill template), `05z_errbox.js.html`, `10_header.html` (subtitle with the measured reading time), `21_js_rd_common.js`, `27_js_s3.js` (renderer v2, the template `25_js_s3.js` unchanged) and `99_js_tabs.js` (skill templates).
- Reading: `20_read_a.html` (styles, nav, the idea in one screen: core sentence, hero, you need, new terms; section 1), `20_read_b.html` (2 to 4), `20_read_c.html` (5, with the training view), `20_read_d.html` (6 to 9), `20_read_e.html` (10 to 12 and the closed depth block), `20_read_z.html` (footer, closes the tab).
- JS: `22_emb_data.js` (generated, do not edit), `23_emb_lib.js` (charts, bars, intervals), `24_emb_rd.js` (code quotes, pooling table, false negatives, predict boxes), `25_emb_rd2.js` (fine-tune results, prompts, lengths, domains, MTEB, subsampling), `26_emb_rd3.js` (similarity figure), scenes `28a_sc_hero.js` (Fig. 1), `28b_sc_pa.js` (Fig. 2, pooling), `28c_sc_bt.js` (Fig. 3, the batch), `28d_sc_tl.js` (Fig. 4, the training view), `31_emb_tl.js` (the runs table), `32_emb_ch.js` (the chooser, section 11; was the Model chooser tab). Further reading: `39_tab_more.html`.

## The 2026-10-24 rebuild: what changed and why
- **Top**: the core sentence, a static hero (query and document through the same model separately, meeting at the cosine, each part labelled with its section), "You need", nine new terms. The seven "bets" cards were deleted as restatements of their sections (ledger: fat, each pointing to the section that keeps the number).
- **Every core idea has its visual inline**: pooling (existing stepper), bi- against cross-encoder (cost table), similarity (new 2-D figure of the worked example), the loss (new batch-matrix diagram, then the formula), false negatives (existing bars and one example; two more in a closed block), the fine-tune (existing seed chart), what training does to the vectors (the Training lab, moved inline), prompts (existing interval chart), smaller vectors (new slider over the parent's `mrl_quant.json`, see below), long inputs, domain shift, MTEB, choosing (the Model chooser, moved inline), subsampling.
- **Ownership** (OWNERS.md: this page owns Matryoshka truncation and quantised embeddings): section 7 now draws truncation x precision x rescoring from the parent's committed output (`../../src/vec/out/mrl_quant.json`, read by `build_data.py` into `EMB.mq`), where it used to defer to the parent's Vector search lab. InfoNCE in general links to Contrastive and self-supervised learning (its tab "One real batch" is now inline there, so the link names the section), CLIP-style encoders to Vision encoders, indexes to Vector indexes, rerankers and ColBERT to the rerankers page.
- **Added**: multilingual models (Qwen3-Embedding card: 100+ languages; BGE-M3, arXiv 2402.03216; MMTEB's 250+ languages), read 2026-10-24; three remedies for false negatives and the "setup" reason for leaderboard gaps (both from the old interview answers).
- **Depth in closed blocks**: pooling code and the five-model table, the library's loss and gradient caching, the fine-tune setup and result table, every run, e5's document prefix, the per-limit truncation table, SciFact's train/test shift, MTEB scoring per task type, the chooser's full table, the training-loop code, the dated roster table (volatile; one table, built by `build_data.py` as `roster_table`), two system-design questions.
- **Deleted as fat**: the bets, the common-mistakes block (each restated a section), six interview questions whose answers restated sections, tab pointers and wind-ups. `tr_reading` (in `build_data.py`) became a numbered list with the same numbers.
- **No autoplay** (superseded 2026-11-06, see below): both animation controllers were `RD.anim` from the template; `check_page.mjs` steps every control.

## Length judgement
| | Before (audit 2026-10-23) | After (2026-10-24) |
|---|---|---|
| Reading, core (230 words a minute) | 34 min | 27 min |
| Reading, closed details | 3 min | 10 min |
| Other tabs, core (Training lab, Model chooser) | 4.7 min | none (moved inline) |
| Further reading | 2.3 min | 2.2 min |
| Visuals drawn in Reading | 10 (2 more in tabs) | 16 |

Why 27 minutes is right: the page owns a wide subject (architecture and pooling, the loss, negatives, a measured fine-tune, prompts, Matryoshka and quantisation, length, domains and languages, MTEB, choosing, fine-tuning) and nearly every remaining core unit is a measured number with its interval or a rule the measurements justify; about a fifth of the core words are captions and readouts of the visuals. Core reading over the whole page fell from about 39 to 27 minutes while the labs moved inline and section 7 gained its explorer; the closed time grew because code, tables, the run list and the setup now sit in closed blocks instead of the core.

## Knowledge ledger (`ledger.json`; `python3 html_utils/ledger.py check`: problems 0)
338 units: core 235, depth 31, fat 67, owned 2 (InfoNCE's temperature, at Contrastive and self-supervised learning), volatile 3 (the hosted-model roster, EmbeddingGemma 2, the dated roster table: kept in the one closed dated table). 325 drafted by `ledger.py init` from the 2026-10-19 page; 13 added by hand for script-drawn visuals, the new section 7 numbers, the multilingual facts and the roster table (`added`). Fat units carry a `note`.

## Checks (2026-10-24)
`sh html_utils/checkpage.sh` fail=0, emdash 0, errbox 1, clipped 0; `node check_page.mjs ../index.html <shots>` OK (tabs now Reading and Further reading); `check_data.py` ALL OK (the independent recompute is skipped without `RAG_SCRATCH`); ledger problems 0.

## Scripts (`scripts/`), run as `$RAG_SCRATCH/venv/bin/python -I -B scripts/<name>.py`
`RAG_SCRATCH` is the shared setup folder of the parent page; every script loads the running example through the parent's `src/data/load.py` (via `emblib.py`). Large outputs go to `$RAG_SCRATCH/emb/`.
- Deterministic, CPU, no lock (done): `e_pooling.py` (pooling and normalisation rebuilt by hand for five models; code quotes), `e_anim.py` (one claim through three models), `e_mine.py` (hard-negative pools for the fine-tune, false-negative rates, examples), `e_losscheck.py` (our loss against sentence-transformers' MNRL; gradient cache against plain back-propagation), `e_prefix.py queries` (query-side prefixes and instructions, CPU float32), `e_long.py stats` (token lengths, evidence positions), `e_choose.py` (bootstrap intervals, paired comparisons, subsampling, choose-on-train), `e_mteb.py` (run with `$RAG_SCRATCH/mapenv/bin/python`, which has mteb 2.24.13).
- GPU, bench lock: `e_prefix.py e5` and `e_long.py embed` were run on 2026-10-15 00:50 to 00:59 (MPS, load average 31 to 61 from another topic's niced CPU jobs; the relevance numbers are deterministic, the seconds per corpus in data/ are distorted). The fine-tune (`e_train.py`, 18 runs) was run on 2026-10-15 07:36 to 09:04 (MPS, load average 4 to 21, browser and light jobs; one run per process after an MPS out-of-memory in a long multi-run process), then `e_ftstats.py` and `e_lab.py`. An earlier attempt (2026-10-15 00:59 to 01:59) was stopped: the machine was swapping (27.5 GB of swap used, 20% memory free) and another process kept the GPU about 48% busy, so a single forward and backward pass of 16 abstracts did not finish in 5 minutes; the base evaluation (inference only) did reproduce 0.7127 / 0.343. Exact sequence in `scripts/run_pending.sh`. `e_train.py --smoke` runs end to end on CPU at toy size (used to build the Training lab with `EMB_DEV=$RAG_SCRATCH/emb/lab_dev.json`; `check_data.py` fails if development data is embedded).

## Pending runs
None. `scripts/run_pending.sh` records the sequence used.

## Downloads
- intfloat/e5-small-v2 at revision ffb93f3b (safetensors sha256 checked), under the download lock, recorded in the shared SETUP.md.
- The MTEB results repository (github.com/embeddings-benchmark/results), blobless sparse clone of 45 file patterns (41 MTEB(eng, v2) tasks, SciFact, NFCorpus, HotpotQA, model_meta) at commit 34a44096 (2026-10-14), in `$RAG_SCRATCH/emb/dl/`, under the download lock.

## Inputs read from other agents' scratch outputs
- `$RAG_SCRATCH/pipe/scifact_orig/` (the original SciFact release extracted by the parent's Pipeline lab): evidence sentence positions and claim kinds.

## Topic close (2026-10-24)
New closed block at the end of Reading ("Measured on the topic's shared runs"): the root's retired Vector search lab units this page did not carry (cosine ranges per model, the 2-D map's limits, cost per document, HotpotQA order, provenance). References to the root's Vector search lab and Pipeline lab now name its shared runs (`src/vec`, `src/pipe`). Header remeasured: 27 min, plus 12 in closed details. Every quoted sibling time now matches its header (`html_utils/check_times.py`); the ledger keys that quoted old times or tab names were re-pointed to the current text (problems 0).

## The 2026-11-06 pass: split layout, four 3D stages (renderer v2), explained and autoplaying animations
- **Templates**: `02_split.html` (added to `build.sh` after `01_head.html`), `21_js_rd_common.js`, `99_js_tabs.js` (key `emb-tab`) and `05z_errbox.js.html` from the skill; the renderer `25_js_s3.js` copied unchanged as `27_js_s3.js` (after the data and the 2D parts, before the scenes `28a` to `28d`).
- **Four 3D stages**, one scene each, every number from `window.EMB` (nothing typed):
  - Fig. 1 (`28a_sc_hero.js`, 4 steps, replaces the static SVG hero): the shortest SciFact test claim and its labelled abstract through bge-small (`EMB.anim`): 19 query tokens (prefix grey), the abstract's 275 tokens, one pair of glass plates (transformer; pool + normalise) spanning both lanes, the query vector's first 16 of 384 numbers (normalised, real), the cosine 0.633, then the query streaming to the stored vectors (5,183; 10.0 ms and 0.5 ms from section 1's table). The abstract's own numbers were not recorded, so its vector is an empty plinth.
  - Fig. 2 (`28b_sc_pa.js`, 6 steps, replaces the 2D pooling stepper): the real hidden states (`EMB.anim`, three models, first 16 numbers per token) as a bar field, tokens in depth; pooling streams the CLS row, every row or the last row into the pooled vector; a length bar (9.2, 6.1, 107) shrinks to 1; the cosine to the labelled abstract, with the trained pooling's value beside it when the wrong pooling is chosen. Bars are scaled to the model's 98th percentile of |value| and capped at 1.25 times that (Qwen3 has a few outlier numbers). The caption carousel became the step list plus a readout.
  - Fig. 3 (`28c_sc_bt.js`, 5 steps, replaces the illustrative B = 4 matrix SVG): the parent's real batch (`../../src/vec/out/contrastive.json`, now read by `build_data.py` into `EMB.batch`): 8 train claims x 8 labelled abstracts as bge-small cosine bars, then each row's softmax at tau = 0.05, then each row's own dense-mined hard negative as a ninth column (the parent's construction), then row 1's hard negative, which reads as relevant (a likely false negative). Derived facts `bt_*` (losses 0.333 and 0.979; parent sweep means 0.266 and 0.825; hard negative beats positive in 4 of 8 rows) fill the step list; `check_data.py` checks the embedded batch against the parent's file.
  - Fig. 4 (`28d_sc_tl.js`, 4 steps, replaces the 2D radial training view of 15 frames): the same exact picture (distance = 1 - cosine) on a floor disc; the 15 snapshots play as stretches (before; steps 4 to 16; steps 20 to 56; the gap, with rings at the labelled abstract's and the nearest other abstract's cosine). Arm switch replays; claim select redraws; the twelve-claim margin bars and a live readout follow the step. Facts `tl_*` (in-batch arm means) fill the step list.
- **Split layout**: top (Fig. 1 beside the core sentence and its steps; You need, terms and How to read full width); 1 (cost table full width; Fig. 2 beside the pooling paragraph, switches, steps, readout, predict); 2 (the 2D similarity figure); 3 (Fig. 3 beside its steps, the formula, InfoNCE, batch size and duplicates); 4 (false-negative bars beside the text and examples); 5 twice (seed chart beside the question and findings; Fig. 4 beside its text, switches, steps and margin bars); 6 (prompt intervals); 7 (the Matryoshka explorer beside the predict and findings); 8 (lengths); 9 (domains); 10 (MTEB scatter); 11 twice (the chooser beside the protocol; subsampling). Full width: the closed blocks, the prompt table, the formulas' introductions, section 12, Depth, Further reading.
- **Kept 2D, and why**: the similarity example is literally two-dimensional; every other chart is a number on an axis, an interval, a curve over dimensions, a scatter or a table (seed dots, prompt intervals, Matryoshka share-of-quality curve, token lengths, domain intervals, MTEB scatter, chooser, subsampling, false-negative bars). Matryoshka truncation stays the 2D slider: its message is a curve, and the page has no full 1,024-number vectors to draw.
- **Removed**: the SVG hero, the batch-matrix SVG and its key, the pooling stepper's caption, the training view's caption and radial SVG; their content is in the step lists. Fixed: the chooser verdict pointed to section 10 for the train/test split; it is section 9.
- **Checks**: `check_stages.mjs` new (from Agentic retrieval); `check_page.mjs` now steps the stages; `check_data.py` checks the batch, writes the em-dash as an escape and skips the git-ignored `.shots` in its size check (its login-name scan was already case-sensitive).

## Length judgement, 2026-11-06
| | Before (2026-11-06 audit) | After |
|---|---|---|
| Reading core | 6,228 words, 27.1 min | 6,967 words, 30.3 min (header 30) |
| Reading in closed blocks | 2,757 words, 12.0 min | 2,757 words, 12.0 min |
| Further reading | 504 words | 504 words |
| Visuals inline in Reading (audit count) | 16 | 16 (four now 3D stages) |

The core grew by about three minutes, all of it step lists: Fig. 3's five steps carry the real batch's numbers (new: the measured loss with and without hard negatives, how often the hard negative wins, a likely false negative in the batch), Fig. 4's four the mean cosines that the old radial view showed only one frame at a time, and Fig. 1 and 2 the section map and per-model numbers the old hero and caption carousel held. No paragraph was cut: each still carries ledger units the steps do not.

## Ledger, 2026-11-06
338 units: core 235, depth 31, fat 67, owned 2, volatile 3; problems 0. Four keys re-pointed to the new text (units 36, 82, 243, 328: the old pooling caption, the batch figure's caption and the temperature term).
