# Source of "Quality classifiers and data selection" (prefix qc)

Child page of Topic: data-curation-and-datasets. Built 2026-10-14/15 on an Apple M1 Pro, CPU only (4 threads, `nice -n 15`,
shared machine). `sh build.sh` writes `../index.html` from `parts/`, embedding `data/qc_data.json` as `window.QC` and filling
`@@key@@` in the prose from `data/facts.json` (both written by `scripts/qc_make_data.py`; an unfilled key means its run is pending).

## Layout
| Path | What |
|---|---|
| `parts/` | `01_head`, `02_split` (split layout, skill template), `10_header`, Reading `20_read_a` (styles, nav, the idea in one screen) to `20_read_i` (sections 1 to 12), `20_read_j` (closed depth), `20_read_z`; `39_tab_more` (Further reading). JS: `21_js_rd_common.js` (skill template, autoplay rules of 2026-11-06), `22_qc_rd1.js` (Pareto curve, predict-then-reveal), `23_qc_rd2.js` (Table 5 bars, reference table, Nemotron-CC matrix, repetition calculator, Qwen histogram), `24_qc_figs.js` (hero, LLM-graded pipeline, DSIR length bars, gradient diagram), `25_js_s3.js` (3D renderer v2, skill template), `31_qc_tr.js` (classifier replay, section 3), `32_qc_th.js` (threshold explorer, section 5), `33_qc_bi.js` (bias heatmap, edits and pairs), `34_js_sc_ft.js` (Fig. 1, section 1), `35_js_sc_ref.js` (Fig. 2, section 2), `36_js_sc_th.js` (Fig. 3, section 5), `99_js_tabs.js` (template, storage key `qc-tab`) |
| `ledger.json` | knowledge ledger of the 2026-10-24 rebuild (`python3 html_utils/ledger.py check`) |
| `check_page.mjs`, `check_stages.mjs`, `shot_el.mjs` | page checks (below), the 2026-11-06 stage checks, element screenshots |
| `scripts/` | every run, below |
| `labels/` | `labels_qc.jsonl`: 200 run0 documents drawn uniformly at random (seed 1, excluding the root's 100), labelled by the agent that built this page (Claude) from the first 1,000 characters: keep y/u/n, WebOrganizer topic and format, region guess, generated-like flag, one-line note. `sample_ids.json`, `explain_docs.json` (16 documents for token-level views) |
| `data/` | `qc_data.json`, `facts.json`, `out/` (small JSON results of every run) |
| `viz_ideas.md` | visual ideas built and rejected |

## Environment
```sh
export DC_SCRATCH=<the shared dc setup folder> HF_HOME=$DC_SCRATCH/hf OMP_NUM_THREADS=4 MKL_NUM_THREADS=4
PY="nice -n 15 $DC_SCRATCH/venv/bin/python -B"     # run from scripts/
```
Reuses the root's `src/data/load.py` (running example) and `src/qual/q_common.py` (published scorers). Downloads are recorded
with revision, size and sha256 in `$DC_SCRATCH/SETUP.md` under "qc downloads"; raw files were deleted after use (disk).

## Runs, in order
| Step | Command | Writes | Time (rough, loaded machine) |
|---|---|---|---|
| 1 | `qc_ftexplain.py check <dclm.bin> 2617` | verifies the hand rebuild of fastText (max diff 1.4e-5) | 1 min |
| 2 | `qc_perturb.py edu 300` | `out/perturb.json` typography, case, bullets edits | 2 min |
| 3 | `qc_dialect.py dclm edu` | `out/dialect.json` pass rate by domain, spelling swaps | 3 min |
| 4 | `qc_sample.py`, then hand labelling | `labels/` | |
| 5 | `qc_refsets.py` | `$DC_SCRATCH/qc/ref/*.txt` reference and negative sets | 20 min |
| 6 | `qc_model_all.py dclm`, then `qc_model_all.py <kind> <n>` for oh_eli5 50000, wiki 50000, owt2 50000, gpt3 50000, oh_eli5 200000 | scores, `out/vocab_*.json`, explanations; each model deleted after use | 15 to 30 min each |
| 7 | `qc_train_ref.py gpt3`, `qc_score_ft.py gpt3_lr`, `qc_score_ft.py edu_ft` | GPT-3-style classifier and the root's fastText scores | 15 min |
| 8 | `qc_encoders.py nemo_mixtral` / `nemo_nemotron` (run0, nemo, fw2k), `qc_nemotron.py` | Nemotron-CC graders, ensemble rebuild `out/nemotron.json` | 40 min |
| 9 | `qc_encoders.py wo_topic run0`, `wo_format run0` | WebOrganizer topic and format of run0 | 20 min |
| 10 | `qc_ppl.py run0` | Pythia-160M perplexity of run0 | 20 min |
| 11 | `qc_dsir.py` | DSIR log weights toward three targets, `out/dsir.json` | 30 min |
| 12 | `qc_pairs.py fetch 60` (download lock), `qc_pairs.py score` | Nemotron-CC rewrites paired with their source pages | network-bound |
| 13 | `qc_make_data.py`, `sh ../build.sh` | the page | 2 min |
| 14 | `node check_page.mjs`, `node check_stages.mjs [shots dir]` | every control at 390 px dark and 920 px light, embedded data, facts, recomputed prose numbers (Fig. 3's counts, DSIR), the stages play on view; then the three stages at 1400, 920 and 390 px: autoplay, one list item per step, stop off screen and under reduced motion, step-list numbers against `QC` (Fig. 1 for all nine page and classifier pairs) | 2 + 6 min |
GPU queue (`scripts/run_pending.sh`): job 1 (encoders on 50,000 FineWeb rows) dropped 2026-10-15; job 2 (Qwen3-1.7B perplexity on 2,000 FineWeb rows, `qc_qwen_ppl.py`, float16 + float32 chunked log-softmax) run 2026-10-16 on mps in 836 s, with the FineWeb-Edu classifier rescored on the same rows.

**Scratch wipe (2026-10-15 reboot).** `$DC_SCRATCH/qc` was lost, so `qc_make_data.py` can no longer be rerun as a whole; `data/qc_data.json` and `data/facts.json` hold every recorded value. `scripts/qc_refresh_pending.py` adds the job 2 results and the root's new Qwen3-0.6B and 50,000-row numbers without touching recorded values (one fact, the reading of the 12 lowest-perplexity rows, was written by hand into facts.json).

## Departures from DCLM's recipe (said on the page)
OpenWebText (Skylion007/openwebtext) for OpenWebText2 (absent from pile-uncopyrighted); Project Gutenberg chunks from the Pile
for RedPajama books; sentence-transformers/eli5 (no vote scores) for DCLM's vote-filtered ELI5; real RefinedWeb for DCLM's
RefinedWeb reproduction; 50k + 50k training sets for the reference-set comparison (DCLM: 200k + 200k, rebuilt once at full size);
hyperparameters read from DCLM's model file (lr 0.05) rather than its training script's default (0.1).

## Privacy
Excerpts only from run0 `final/` (PII-scrubbed), at most 220 to 600 characters; hosts reduced to their top-level domain in the
bias browser; pages about a private individual are never excerpted. Labels hold WARC record ids and short notes, no text.

## The 2026-10-24 rebuild: what changed and why
Rebuilt to the teaching contract (`.claude/skills/explainer-page/teaching/teaching-contract.md`), editing only: no new runs. Every number is from `data/qc_data.json`, `data/facts.json` or `data/out/`, or published with its source.
- **Top**: the core idea in one sentence (a scorer plus a cut; the idea of good decides who survives; only training judges it), a hero figure (pool, the five scorer families, run0's real DCLM logit histogram with the published cut, the kept sets of DCLM and FineWeb-Edu), "You need", new terms, and the five-family comparison table with a "what it bought" column (DCLM Table 4, FineWeb-Edu, DSIR, LESS).
- **The three lab tabs moved inline**, because each explains one mechanism: the Classifier replay into section 3 (what a reference set teaches; the token-level reader in a closed block, since the section 1 animation already shows it), the Threshold explorer into section 5 (with a predict prompt and a closed reveal counted from the data), the Bias browser's heatmap into section 10 and its edit and pair tables into section 3 (closed). Tabs left: Reading, Further reading.
- **New visuals where a mechanism had none**: the LLM-graded pipeline (static), DSIR's length bias on the recorded medians (static bars), gradient alignment (static, labelled illustrative), DCLM Table 4 as bars (it is the owned comparison and keeps every row and "fastText OH-2.5 + ELI5 30.2" in static text).
- **Concrete, then picture, then formula** in section 1: the animation on a real page first, then the logit as the mean of pushes.
- **Closed depth**: fastText's source walk-through and the int32 trap, training provenance and departures, the full edit table, the pair table, the six other LLM-graded classifiers, the Qwen3-0.6B detail, DSIR's cost and KL, why FineWeb-Edu's DSIR selection is long, LESS's steps, the WebOrganizer readout, DCLM's benchmark design, the dropped 50,000-row run, four interview questions.
- **Correction (visible box, section 7)**: the old page said the sign of DSIR's length effect flips toward FineWeb-Edu; the recorded Spearman is negative for all three targets (-0.68, -0.89, -0.30), and the selection is long anyway.
- **Deleted as fat**: the one-screen bullet summary (each bullet restated a section), most of "Common mistakes" (each restated a section; the two that taught something new, the "" join flipping 115 decisions and negatives drawn away from run0, moved into section 12 and section 2's closed block), interview answers restating sections, the old tab intros and pointers.
- **No autoplay**: `21_js_rd_common.js` and `99_js_tabs.js` are the skill templates; `check_page.mjs` scrolls the page under normal motion and finds nothing playing.
- **No real image**: the page is about mechanisms and data, not a physical object.

## Length judgement
| | Before (2026-10-23 audit) | After (2026-10-24) |
|---|---|---|
| Reading, core (230 words a minute, `html_utils/audit_pages.mjs`) | 39.3 min | 38.5 min |
| Reading, closed details | 3.9 min | 13.0 min |
| Lab tabs, core | replay 3.3 + threshold 2.3 + bias 4.4 = 10.0 min | none (moved inline) |
| Core total, excluding Further reading | 49.3 min | 38.5 min |
| Visuals drawn in Reading (svg at least 120 x 80 px) | 4 | 10 |

Why about 39 minutes is right: the page teaches five selection families with their mechanism, measured behaviour on the same 2,617 documents, and published payoff, plus the threshold, the scale trade-off, bias and how a filter is judged; the ledger's core units are all needed for one of those. About 1,800 of the core words are the text of the inline widgets (the bias heatmap's cells, the replay's word lists, the threshold explorer's overlap labels), which is scanning rather than reading, so the prose itself is nearer 31 minutes. What made the old page long (restated summaries, mistakes, interview answers, three tabs repeating Reading sections) is cut or closed.

## Knowledge ledger (`ledger.json`, `python3 html_utils/ledger.py check`: problems 0)
498 units: core 346, depth 90, fat 62. 477 were drafted by `ledger.py init` from the old page; 21 were added by hand for script-rendered tables and the new visuals (section "hand: ..."). Keys were matched to the rebuilt page's static text; fat units carry a `note`.

## Topic close (2026-10-24)
The root was rebuilt as a map; this page's Further reading now quotes the root as "31 min, plus 7" and siblings as their headers, and its ledger keys that quoted old times were re-keyed. The Continued pretraining card (old page, now merged) is folded into the Data mixing card (its section 6).

## 2026-11-09: split layout, three 3D stages, explained and autoplaying animations (the 2026-11-06 rollout)
Editing only, no new runs; every number in the stages is `window.QC` (the recorded runs) or DCLM's published Table 5.
- **Templates** copied unchanged: `02_split.html` (after `01_head.html` in `build.sh`), `25_js_s3.js` (renderer v2), `21_js_rd_common.js`, `99_js_tabs.js` (key `qc-tab`). `build.sh` writes its em-dash check from octal bytes.
- **Fig. 1 `stg-ft`** (section 1, `34_js_sc_ft.js`; replaces the 2D fastText stepper, whose six captions became the step list `sx-ft`): the page's first tokens as tiles, first on a glass page as text (each tile as wide as its characters), then in reading order on a see-through plinth; word pushes stand up toward high quality or hang down toward crawl, fed by flows from the glass word table; bigram shares stack in amber from the bucket table; everything flows into one column on a logit axis (one scale for all nine page and classifier pairs), and a glass plane at the cut's logit decides. The page and classifier chips stay; the step list's numbers follow them; the coloured-token text and counters remain as a live readout under the steps. Data: `QC.a1`.
- **Fig. 2 `stg-ref`** (section 2, `35_js_sc_ref.js`, new): six fastText lanes (DCLM published, the OH-2.5 + ELI5 rebuilds at 200k and 50k, Wikipedia, OpenWebText, GPT-3 approx), rows from front to back for overlap with DCLM's top 10%, hand-label precision (labelled kept in brackets), Llama AUC above chance, and DCLM's published 7B-1x Core for the four reference sets it trained; the camera moves to the row of each step. The old table is a closed block under the steps. Data: `QC.reftab`, `QC.t5`.
- **Fig. 3 `stg-th`** (section 5, `36_js_sc_th.js`, new; replaces the closed "Reveal" in the threshold explorer): the 200 uniformly drawn labelled pages as columns by rank (square-root scale, said on the page), coloured by label; a glass plane rises from the top 60% to 5% with DCLM's precision at each cut (54 of 116, 34 of 63, 16 of 28, 7 of 16), then the columns re-sort to FineWeb-Edu's ranks (56 of 116 at 60%, 13 of 16 at 10%). The threshold explorer stays as a widget beside the bullets.
- **Splits** (Reading): the idea with the hero; 1 (Fig. 1) and GPT-3's Pareto curve; 2 twice (Table 5 bars; Fig. 2); 3 twice (classifier replay; edit table); 4 twice (LLM-graded pipeline; Nemotron-CC matrix); 5 twice (Fig. 3; threshold explorer); 6 (Qwen histogram); 7 (DSIR bars and the correction box); 8 (gradient diagram); 9 (repetition calculator); 10 (bias heatmap); 11 (Table 4 bars). Full width: the families table and running example, closed blocks, the LLM-rewrite pair study, section 12 (code) and the depth section; Further reading unchanged.
- **Kept 2D, and why**: see `viz_ideas.md` (curves, bars on one axis, heatmaps, flowcharts, reader-driven widgets). No DSIR point-cloud scene: only DSIR's summary numbers survived the 2026-10-15 scratch wipe, so per-page points would be invented.
- **Correction**: the paragraph after Fig. 2 said OH-2.5 + ELI5 trains "5 to 6 Core points" ahead of the other three reference sets; Table 5 gives 3.5 (GPT-3 Approx) to 6.3 (OpenWebText2), now written so.
- **Checks**: `check_stages.mjs` (new, from Extraction and filtering's); `check_page.mjs`: the never-autoplay assertion is inverted (each stage plays once scrolled into view) and it reloads with a cleared tab memory first.
- **Ledger**: 24 Further-reading keys that began with a minutes figure re-keyed on the title words after it; 4 units re-keyed to the step lists that now carry them (68, 109, 489, 497); 6 units added for the step lists (section "added 2026-11-09"). 504 units: core 352, depth 90, fat 62; problems 0.
- **Length** (`audit_pages.mjs`, 230 wpm): Reading core 8,862 to 9,633 words (38.5 to 41.9 min), closed 2,988 to 3,035 (13.0 to 13.2); Further reading unchanged (724 words, 3.1). The growth is the three step lists (about 900 words): Fig. 1's text was script-written captions before (not counted), Fig. 3's was a closed reveal, Fig. 2's is new. Visuals counted in Reading 10 to 13. No real image (the page is about mechanisms and data).

## Rebuilt as lesson 7 (2026-12-16 course), 2026-12-28
Title: "Quality classifiers: teaching a model what good text looks like" (pages.json still has the old title; the lead changes it).
Reading time before/after (audit_pages): Reading 43 min plus 13 in closed boxes, before; 26 min plus 4, after (with section 8's verdicts, 2026-12-28 23:10). Advanced 52 min
plus 13 (the old page's sections, kept whole), Quality lab 19 min (copied from the course root).

**Build.** `bash build.sh` (bash now). Parts: `03_ql_css` (lesson CSS), `04_qc_css` (the old Reading CSS rescoped to `#t-adv`),
`10_header`, Reading `20_read_a` (opening) to `20_read_f` (sections 7, 8 and "Summary for later"), `20_read_z`; Advanced
`35_tab_adv_a` (A1 to A5, new), `36_tab_adv_old` (old qc-s0, s1, s2, s3, s5, s10, s12, ids unchanged), `37_tab_adv_l8` (old
qc-s4, s6, s7, s8, s9, s11, s13 and the root's rd-s5, under a heading naming lesson 8, which takes them over); `38_tab_qual_*`
(the root's Quality lab, q-s1 to q-s6 and q-s9 to q-s11; q-s7 and q-s8 go to lesson 8); `39_tab_more`. JS: `22_js_ql_data.js`
(written by `lesson/make_data.py`, world venv), `23_js_ql_figs.js` (the lesson's figures), `30_js_qc_pre.js` (hooks the old
scripts to the Advanced tab), `41_` to `49_` (old scripts), `53_js_q_*` (the lab's scripts). `36_` to `38_`, `4x_`, `53_` are
written by `lesson/make_adv.py` from `old/parts/` (the October page's parts, kept) and the root's parts (read only).
Prose numbers `@@key@@`: `data/facts.json` (old page) and `lesson/facts_l7.json` (this lesson's runs; "pending" until in;
the sentences reading section 8's runs go in `lesson/prose_l7.json`, then `make_data.py` and `build.sh`).

**Runs.** Scripts in `runs/` (copies of the work folder's; paths written with `~`): `s1_pool.py` (the WET pipeline's 208,398
pages with DCLM's scores, two folds), `s2_train.py` (two reference sets x two folds, DCLM's settings, cross-fitted scores; a
held-out OH-2.5 + ELI5 reference set), `s3_recipes.py` (l7_ohe, l7_wiki to 53.6M tokens; l7_dclm30, l7_rand30), `s5_explain.py`
and `ftx.py` (pushes from the weights; matches fastText to 1.4e-5), `s6_analyse.py` (overlaps, cuts, domains), `train_l7.py` (the
world's train.py unchanged plus the extra reference set), `gpu_queue.sh` (6 sparrow runs, card 1, lock gpu1, lowest priority).
Downloads (revisions, sha256 in the work folder's SOURCES.txt): OpenHermes 2.5 @ b8203782 and ELI5 pairs @ 6e3b20a7 (cards
state no licence), Wikipedia 20231101.en @ b04c8d1c (CC BY-SA 3.0, GFDL). Only WET text: lesson 3's
extracted text was not ready; the extracted-text pair is marked pending on the page. The six lesson runs finished 22:58; verdicts in `lesson/prose_l7.json`.

**Checks.** term_order 0 problems (37 terms); ledger check 0 problems (507 units: core 352, depth 94, fat 61; the fat units
were already off the old page; facts kept); checkpage fail=0; `node src/check_l7.mjs` ok (every tab, no script error);
cut_tables ok at 1280 and 1400; verify_layout: one problem, the copied Quality lab's visuals sit outside a split (as on the
root). The old `check_page.mjs`, `check_stages.mjs`, `shot_el.mjs` test the old layout and moved to `old/`.

**Moved to Advanced, unchanged:** every old Reading section with its figures, 3D stages, labs and closed boxes; nothing dropped.

### Review round 1 (2026-12-28)

Reports in `review/round1_*.md` (newcomer cold read, expert check, fix list). Applied: the course's noise floor in `lesson/make_data.py` (a verdict's spread is the pooled spread or FineWeb's three-seed spread, whichever is larger; the spread used is shown beside each verdict); C4 gap of DCLM's top 10% 8.0 spreads (was 8.9), HellaSwag now cannot tell (2.8), ARC-Easy better (3.6). "Reference set" kept for lesson 2's evaluation text only: the classifier's examples are positives and negatives (section 4 renamed). Section 8 reordered: the result, then positives, evaluation text (little power, possible overlap with DCLM's training texts), cut (one seed, direction only), repetition (not ruled out as an interaction), extracted text (pending in the world). Counts corrected to 100,000 + 100,000 per classifier; our positives' differences from DCLM's (half size, no system turns, any ELI5 answer); WET skips extraction; Nemotron-CC's MMLU numbers (57.5 against 54.1); licences as the cards state them; Further reading titles and times by Notion id; fastText's two-label softmax, the 0.00001 print floor, the British-spelling effect size, years and the R-squared scope.

### Review round 2 (2026-12-28)

Reports in `review/round2_*.md`. Section 8 reshaped: the result, the runs table with a note on how the "top pages" rows are matched to the 10% control (same 53.6M tokens; page counts differ with page length), six numbered explanations (positives, evaluation text, cut, repetition, extracted text, sparrow's size) and one verdict per explanation. Lesson 3's repetition split marked "in point estimates, not settled"; "probably behind DCLM's top features". Section 2's push step split into three sentences, sums printed unrounded (175.14). Clauses added: why the two halves share one ranking (each half has 10.0% of its pages in the joint top 10%), the random 5% overlap (1% in both of 19% in either), the end mark as a length signal, our classifiers' .uk and .gov rates in section 6; the earlier version of the page introduced once; the verdict rule split into pooled spread, floor and "cannot tell". Three At scale boxes and section 7's DCLM comparison moved into closed asides to keep Reading at 25 min. The Synthetic data link is plain text while lesson 14 is rebuilt.

### Review round 3 (2026-12-30)

Reports in `review/round3_*.md`. Section 8 now opens with a numbered list of the six explanations, each with the row that tests it (or none), then the table, a paragraph per explanation and the verdict list. Explanation 6 uses the expert's wording (Table 4 at 1B; Table 33, DCLM-Baseline against RefinedWeb at 412M; sparrow 7 times smaller, 50 times shorter). Verdict 2 reads "no control measured at 10%"; "narrow pick" defined; the 4,538 coincidence worded plainly. Section 2 gives the push formula first, then why it is exact; the figure's colour rule no longer uses "push" before it is defined. Clauses added: the 5% chance overlap in section 3, Core's scale beside the 6.3-point gap, FineWeb named as the 15-trillion-token dataset, causes of the .uk disparity beyond spelling not separated, why kept pages stay long despite the end mark. The .gov rates left the summary table; "folds" left the summary's terms; the header says "closed asides". Small trims (the example page moved to section 6, shorter opening) keep Reading at 25 min.

### Review round 4 (2026-12-30)

Reports in `review/round4_*.md`. Section 8 changed approach: after the result and the list of six explanations, six self-contained blocks, each with its heading, its own small table (or one sentence) and its verdict in bold, then the six verdicts as a recap; the single big table left the Reading tab (all runs are in Advanced, A3), and the pending extracted-text row is replaced by one sentence. Explanation 2 says why section 7's contrast-set losses do not count against it, and why the held-out set has no floor. Explanation 6 gives DCLM's 412M run's 8.2B tokens. Section 6 squares the length puzzle with a new kept script (`runs/s7_length.py`, output `data/out/length.json`): the clutter words our classifier punishes most occur 1 to 2 times per page at any length, so long pages escape their pull; it keeps 28% of pages over 3,200 tokens. Opening restores the world's recipe name; section 1 says why fastText prints at least 0.00001; section 2 names the output rows first and says dot product; FineWeb "as released in 2024".

### Review round 5 (2026-12-30)

Reports in `review/round5_*.md`. Text fixes done on CPU: section 6's length paragraph rebuilt around the measured pattern (a small table of keep rates and clutter density by page length) with two labelled mechanisms, clutter fading on long pages ("consistent with", not proven) and the end mark lifting short pages; section 2 says why fastText adds `</s>`, introduces the softmax output before using it, and says what is exact; section 1 explains the 0.00001 print floor; section 3 defines system turns; section 5 says plainly what differs between the 22% and 9.0% pools; the Olmo 3 aside says topics come from WebOrganizer's classifier; the Figure 9 Core values are placed (Appendix N, 1B); sections 7 and 8 name the DCLM run behind each size ratio; section 8 labels the control's seeds and opens explanation 2 with its prediction. To keep Reading at 25 min, the training code, the strictness paragraph, the decomposition check and the people-agreement lead-in moved into closed asides. `runs/s7_length.py` now points at the lesson's work folder. Pending: scoring the 10% random control on the held-out positives-like set (one GPU evaluation after 08:00 on 2026-12-31), then explanation 2's result.
Round 5 GPU job (2026-12-31, card 1, about 22 min): the 10% random control trained again in the lesson's overlay (`~/kb_data/data/l7/w/runs/first_wet_r_s0`, `_s1`; same recipe and seeds, C4 1.4463 and 1.4312, identical to the world's runs) to measure the held-out set like the positives: 1.526 and 1.509. Against it, the OH-2.5 + ELI5 pick is +0.065 (2.0 raw pooled spreads, cannot tell) and the Wikipedia pick +0.097 (10.7, worse); explanation 2 is now "not supported". No checkpoints kept.

### Review round 6 (2026-12-31, last)

Reports in `review/round6_*.md`. Section 8: one spread rule in every table (pooled spread or the measure's floor; the held-out set takes FineWeb-Edu's 0.0102), explanation 2 scores each pick on its own kind of text (the Wikipedia pick on lesson 2's Wikipedia set from existing runs: +0.005, 0.3 spreads; the OH-2.5 + ELI5 pick on the held-out set: +0.065, 2.0), verdicts in four words (supported, not supported, cannot tell, not tested here), which three explanations a run tested, and "Our best reading" at the end. Section 6 names the classifier in every sentence and lists the clutter words; section 3 reconciles 0.78 with 33% (`runs/s8_rank.py`: among the 31,248 pages either keeps, the orders correlate at -0.14); section 2 says exactly what a mean ignores; sections 4, 5 and 1 clarified. Reading is now 27 min (the cap was not restated for this round).

### Polish pass 7 (2026-12-31)

Reports in `review/round7_*.md`. The extraction is described as paused; the logit is stated as the mean of the pushes, with the page vector defined in step 3; a repeated sentence scores almost like one copy; section 8 says why two "cannot tell" gaps leave explanation 2 unsupported and what the held-out texts were held out from; section 3 marks the -0.14 as partly by construction, names the 2,959,602 as a vocabulary and says each half's classifier draws its own positives; section 5's shares are a three-row table; the 0.00001 floor moved to an aside. Reading 27 min, plus 6 in closed asides.

### Lesson 8 takes its sections (2026-12-31)

Lesson 8, "LLM-graded quality, perplexity and data selection", now holds the old page's qc-s4, qc-s6, qc-s7, qc-s8, qc-s9 and qc-s13 and the root's rd-s5 (its A12 and A13 among them); qc-s11 is lesson 2's A7. `lesson/make_adv.py` now writes `parts/37_tab_adv_l8.html` as one pointer line linking both. Ledger: 183 units relabelled owned (152 by lesson 8, 31 by lesson 2's page), each key checked against the owner's built text. Advanced: 35 min, plus 7 in closed asides (was 52, plus 13).
