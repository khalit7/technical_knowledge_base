# Extraction and filtering: from WARC to clean text (source)

Child page of Topic: data-curation-and-datasets (prefix `ef`). `sh build.sh` writes `../index.html`:
`make_data.py` turns `data/*.json` into `parts/22_js_data.js` (window.EF) and `data/ef_facts.json`; `fill.py` puts
those facts into the prose wherever a part says `[[KEY]]`, so prose numbers come from the same data the widgets draw
(the build fails if one is missing). `node src/check_page.mjs` (from the repo root) exercises every control at 390 px
dark and 920 px light, checks the embedded data, that the rule workbench reproduces run0, prose numbers, and that the
animations play once scrolled into view; `node src/check_stages.mjs [shots dir]` checks the 3D stages and the line-level
animation against the 2026-11-06 motion rules and the step lists' numbers against window.EF.

Tabs: Reading, Extraction comparer, Rule workbench, Label browser, Further reading (the Language ID lab was folded into
Reading section 6 on 2026-10-24).
Shape: `.claude/skills/explainer-page/page-kinds/topic-child.md` (a child owns its details); the labs follow the subject's stages
(extract, identify language, apply rules, read what was dropped) rather than one lab per method.

## Measurement scripts (`scripts/`), run order

Environment: `DC_SCRATCH=<shared dc folder>`, `nice -n 15`, one thread per process, at most four processes. Two
venvs, both outside the repo: the topic's shared `$DC_SCRATCH/venv` (datatrove 0.10.1, trafilatura 1.11.0) and this
page's `$DC_SCRATCH/ef/venv` (trafilatura 2.3.1, jusText 3.0.2, readability-lxml 0.9, resiliparse 1.0.9, fastText).
Large outputs go to `$DC_SCRATCH/data/ef/`; downloads are recorded in `$DC_SCRATCH/SETUP.md` (section "ef downloads").

| Script | Venv | What |
|---|---|---|
| `ef_traf111.py nodedup|dedup|shuffled` | shared | trafilatura 1.11 on the 20,280 pages, instrumented branches; its cache on/off; shuffled order |
| `ef_extract_more.py justext|readability|traf231` | own | three more extractors on the same pages |
| `ef_chain.py <names>` | shared | run0's filter chain on every extractor's text (`data/ef_chain.json`) |
| `ef_traf_analysis.py` | own | branch shares and cache effects (`data/ef_traf.json`) |
| `ef_wceb.py <name>` | either | Web Content Extraction Benchmark, bag-of-words P/R/F1 |
| `ef_targeted.py fetch` then `ef_struct.py <names>` | own (traf111: shared) | 131 pages from CC-MAIN-2024-30 via cluster.idx; tables, code, TeX survival (`data/ef_struct.json`) |
| `ef_jt_steps.py candidates|dump`, `ef_jt_fix.py` | own | jusText pass-by-pass data; effect of fixing its dead first pass |
| `ef_lid.py` | own | lid.176, GlotLID, CLD2 per document and per line |
| `ef_url.py` | shared | datatrove's blocklist against today's UT1 (`data/ef_url.json`) |
| `ef_tox.py` | own | C4 bad-words rule and Dolma's Jigsaw classifiers (`data/ef_tox.json`) |
| `ef_lines.py`, `ef_lines.py example <id>` | shared | C4 line edits (checked equal to datatrove), RefinedWeb reconstruction |
| `ef_c4var.py`, `ef_cost.py` | shared | C4's two numbers both ways; rough cost per stage |
| `ef_label_sample.py draw|show`, `ef_labels.py` | shared / own | labelling sample (seed 1) and label aggregation |
| `ef_pages.py`, `ef_collect.py` | own | comparer pages; workbench encoding, WCEB means, timings, LID aggregates |

## Labels

`labels/ef_labels_raw.json` (495 rule-drop and kept documents) and `labels/ef_tox_labels_raw.json` (30 bad-word
matches): labelled by Claude, the agent that built the page, one reader, 2026-10-15. The page says so wherever they are
used. Excerpts shown are cut, PII-scrubbed and withheld for adult pages and private individuals' pages.

## Departures and caveats

- The RefinedWeb line-wise filter is a reconstruction from the paper's description (its code was not released).
- WCEB scores here are bag-of-words F1, not the paper's ROUGE-LSum; the page compares rankings.
- Timings are rough (load average 20 to 90 on a shared machine). Counts and decisions are deterministic.
- No GPU run is needed for this page (no `scripts/run_pending.sh`): every model used is a fastText model run on CPU.
  Not run here, and why: proxy-model training ablations of extractors and filters (FineWeb's 1.71B-parameter,
  28B-token runs are far beyond one WARC file's 8 million kept characters).

## The 2026-10-24 rebuild to the teaching contract (editing only, no new runs)

What changed and why:
- **Top**: the core idea in one sentence, a hero figure (`26_js_ef_figs.js`: run0's funnel from 20,991 responses to
  2,692 kept, bars to scale, the largest drop reason per stage, each stage pointing at its section), "You need"
  (Pretraining corpora for WARC/WET) and new terms. The seven-findings table and the versions are closed blocks.
- **Visuals inline beside their claims**: new static diagrams of trafilatura's cascade with the measured share of each
  branch (replaces the branch bars) and of fastText language ID (one word's ten features, hashing, averaging, softmax;
  the mechanism had no visual). The Language ID lab's threshold slider and presets now drive the threshold curve in
  section 6 (one widget, one variable, a prediction prompt first); the lab's score map, disagreements, label pairs,
  rare-language and second-language tables sit in a closed block there. The tab is gone.
- **Depth into closed blocks**: file:line walk-throughs of resiliparse, trafilatura, jusText (with issue #45) and
  readability; WCEB accuracy; published numbers in full and timings; the three failure case studies; the cache's
  source; how the structure pages were fetched; LID provenance; how FineWeb found its rules; the C4 swap history;
  URL list curation and the case bug; Dolma's classifier detail and the word-list examples; cluster transfer; the
  mistakes (now a one-line checklist, two items merged into sections 6 and 7), the interview rehearsal and the old-page
  corrections.
- **No autoplay**: `21_js_rd_common.js` and `99_js_tabs.js` are the skill templates (storage key `ef-tab`); the jusText
  and line-level animations no longer start on a mode switch. `check_page.mjs` asserts it.
- Tabs kept because they are tools used across the page: Extraction comparer (sections 2 to 5), Rule workbench
  (sections 7, 8, 12), Label browser (sections 7, 8, 11).
- No real image: the page is about software, and the canonical figures (FineWeb's ablation curves) are plotted
  curves the page deliberately does not read.

## Length judgement
| | Before (2026-10-23 audit) | After (2026-10-24) |
|---|---|---|
| Reading, core (230 words a minute, `html_utils/audit_pages.mjs`) | 43.7 min | 29.8 min |
| Reading, closed details | 3.5 min | 23.7 min |
| Other tabs (comparer, LID lab, workbench, labels, further reading) | 5.2 + 6.3 + 9.2 + 27.0 + 3.3 = 51.0 min | 5.2 + 9.2 + 27.0 + 3.3 = 44.7 min |
| SVG or image visuals drawn in Reading | 1 | 4 (plus about 14 HTML bar charts, tables and steppers) |

Why 30 minutes is right: the page owns four extractors, language ID, about 25 heuristic rules, the library defaults,
line-level edits, URL and toxicity filters and their measured effects; every core unit is needed to understand one of
those, and about a fifth of the core words are the content of visuals (the jusText stepper's blocks, the rules table,
the traps table, the line-level document). What made the old page long (source walk-throughs, provenance, case studies,
mistakes, interview answers) is closed and optional. The Label browser's 27 minutes are its listed excerpts, read on
demand.

## Knowledge ledger (`ledger.json`; `python3 html_utils/ledger.py check`: problems 0)
383 units drafted by `ledger.py init` from the 2026-10-19 page: core 259, depth 108, fat 16 (headings, wind-ups, the
old reading-time line, pointers to the removed Language ID tab, control labels; each fat unit has a `note`). Keys were
chosen by script as the most distinctive number or phrase of each unit still on the built page, then checked by hand.

## Topic close (2026-10-24)
The root was rebuilt as a map; this page's Further reading now quotes the root as "31 min, plus 7" and siblings as their headers, and its ledger keys that quoted old times were re-keyed. The correction to the Pipeline lab's caption now says the root was fixed.

## 2026-11-09: split layout, three 3D stages, explained and autoplaying animations (the 2026-11-06 rollout)
- **Templates** copied unchanged: `02_split.html` (after `02_css.html` in `build.sh`), `25_js_s3.js` (renderer v2), `21_js_rd_common.js`, `99_js_tabs.js` (key `ef-tab`). `build.sh` writes its em-dash check from octal bytes.
- **Fig. 1 `stg-jt`** (section 2, `27_js_sc_jt.js`; replaces the 2D jusText stepper, whose six captions became the step list `sx-jt`): the WARC record (49,971 characters of HTML) turned into the page's 37 blocks, left to right in page order, each plate as deep as its text is long; a glass bar walks the page for each pass and plates take their new class as it passes; pass 2 and pass 4 draw flows from each changed block's deciding neighbours; the last step peels the boilerplate away (12 blocks, 3,156 of 4,291 characters). The comparison mode (`sx-jtc`, 3 steps) puts the same blocks through trafilatura 1.11 and resiliparse as three rows, their kept text streaming into an output box. Data: `EF.jt` (jusText's own features and classes per pass), `EF.pages` (HTML size). The block texts at the current step stay as a readout in a closed block, with the counters.
- **Fig. 2 `stg-x6`** (section 3, `28_js_sc_x6.js`, new; replaces the 2D bar chart with its five metric chips): six extractor lanes, rows from front to back for extraction (glass plates), characters extracted (own scale), English documents and kept documents (one scale), then the FineWeb overlap coloured into the kept columns. Data: `EF.chain`. Every number is also in the Extraction comparer's table.
- **Fig. 3 `stg-gate`** (section 7, `29_js_sc_gate.js`, new): run0's 6,971 English documents through one glass gate per rule family, one pile per rule (first rule to fire), survivors as columns, the camera moving in on each gate; the last step tops each pile with the wrong-drop share of its labelled sample (a share, said on the page; caps too thin to read are left out). Data: `EF.wb.reasons`, `EF.pipe.run0`, `EF.labels.summary`.
- **Fig. 4, the line-level animation** (section 9, 2D, `RD.anim` with `list`): its script-written captions became three step lists (`sx-ln-fw`, `sx-ln-c4`, `sx-ln-rw`), swapped by the mode chips; the caption box and the paragraph that repeated the verdicts were cut to one sentence.
- **Splits** (Reading): the idea with the hero funnel; section 1 with the illustrative page tree; section 2 twice (resiliparse and trafilatura beside the cascade; jusText beside Fig. 1); 3 (Fig. 2); 4 (cache table); 5 (structure bars); 6 twice (fastText diagram with the model table; the threshold widget); 7 twice (Fig. 3; the labelled rules table); 9 (Fig. 4); 10 (UT1 bars); 11 (toxicity tiles); 12 (cost bars). Full width: the findings and provenance blocks under the idea, readability and the prediction in section 2, section 8 (the defaults table), section 13 (checklists), and the Extraction comparer, Rule workbench and Label browser tabs (reader-driven tools used across the page; their intros are one paragraph above the controls).
- **Kept 2D, and why**: the hero funnel (counts per stage on one axis, and Fig. 3 carries the rule stage in 3D), trafilatura's cascade (a flowchart with shares), the cache table, the structure-survival bars (shares of a whole), the fastText mechanism diagram (a flow of operations, no spatial structure), the threshold curves (a curve with a slider), the rules table (Wilson intervals read best flat), the defaults table, URL, toxicity and cost bars (numbers on one axis), and the LID score map and tables in closed blocks.
- **Checks**: `check_stages.mjs` (new, from Decontamination's): the three stages and Fig. 4 play on view, step to their end with one list item per step in every mode, stop off screen and under reduced motion; step-list numbers equal what the page computes from `EF`. `check_page.mjs`: the never-autoplay assertion is inverted (the animations play once scrolled into view); its element shots now include the stages.
- **Ledger**: 21 Further-reading keys that began with a minutes figure re-keyed on the title words after it; unit 66 (the old chart's metric chips) re-keyed to Fig. 2's step list; 12 units added for the step lists (section "added 2026-11-09"). 395 units: core 271, depth 108, fat 16; problems 0.
- **Length** (`audit_pages.mjs`, 230 wpm): Reading core 6,844 to 7,655 words (29.8 to 33.3 min), closed 5,452 to 5,779 (23.7 to 25.1); other tabs unchanged (comparer 5.2, workbench 9.2, label browser 27.0, further reading 3.4). The growth is the five step lists (about 1,000 words), whose text was script-written captions before (the jusText and line steppers, not counted) or did not exist (Figs. 2 and 3); two paragraphs that the step lists now carry were cut to a sentence. Visuals counted in Reading 4 to 7. No new runs; no real image (the page is about software).

## Rebuilt as lesson 3 (2026-12-28 course)
Title "Extraction: from a page's HTML to its main text"; lesson 3 of the data curation course. Plan (written before any run): `lesson_plan.md`; terms: `terms.json` (`term_order.py` 0 problems). Prefix `x3` for the lesson, `ef` for the older page.
- **Reading tab** (new, 7 core ideas): opening (lesson 1's 93 WET lines of one page, 20 of them the page); 1 DOM tree (the page as its tree); 2 Boilerplate removal (names, link density, position); 3 trafilatura (its cascade as 7 steps on the page, each step a call inside trafilatura 1.11, output asserted equal to the one call; the class-rename check run by `l3_rename.py`); 4 resiliparse (DCLM's call; one class name, "previous", matched by a compiled pattern, deletes the whole page); 5 Token yield and overlap (stages 1 to 4 on 20 WARCs, three texts); 6 Linearisation (code, MathML, tables on WARCs 0 to 2); 7 Extraction ablation (6 sparrow runs); Cost; What extraction cannot fix; What you can now do; Summary for later.
- **Data and runs**: `lesson/` scripts, outputs in `lesson/out/`, merged by `make_l3.py` into `parts/22_js_x3_data.js` (window.X3D) and `data/x3_facts.json` (`@@key@@` in the parts; build.sh warns on any left). `l3_page.py` (the page), `l3_rename.py`, `l3_struct.py` (WARCs 0 to 2), `l3_time.py` and `l3_cost.py` (speed; pool cost from the world's log), `l3_pool.py` (funnels, overlap, FineWeb rows), `make_recipes.py` (the three recipes' tokens), `l3_runs.py` (results, pooled spreads, verdicts; tests by accuracy, the lead's change of 2026-12-28). resiliparse text: extracted outside the repo (`~/kb_data/data/l3/scripts/extract_resi.py`, DCLM's call, the world's decoding and doc numbering) from WARCs 0 to 2 (kept by the world), the world's downloads before deletion (41 on) and one extra download stream (3 to 7); stages 1 to 4 by the world's `run_per_warc.py` unchanged, pointed at that text. S, the WARCs with all three texts at 15:44: 0 to 7 and 41 to 52.
- **Advanced tab** (`t-adv`, parts `30_tab_adv_a` to `_d`, `_z`): an intro dating the older numbers (one WARC, M1 Pro, October 2026), a new "Published extraction comparisons" table (DCLM, Beyond a Single Extractor, Nemotron-CC, AICC; Generative Curation listed as not checked); A1 extraction in depth (ef-s0 to s5, s8, s12) for this lesson; A2 for lesson 4 (ef-s6, s6b, s7, s7b, s9, s10, s13); A3 for lesson 10 (ef-s11). Moved by `lesson/move_old.py`, unchanged with ids; older style scoped to `#t-adv` (`04_ef_old_css.html`); `RD.onRender` serves both tabs; `check_page.mjs` and `check_stages.mjs` now open `t-adv`. The older lab tabs stay (Rule workbench and Label browser after a separator "Older labs, for lesson 4"). Further reading gains a "For this lesson" group.
- **Runs** (6, card 1 under lock gpu1, one per hold; `l3_runs.py`): C4 bits per byte, mean of seeds 0 and 1: trafilatura 1.3966, resiliparse 1.4285, WET 1.4810 (epochs 2.9, 3.0, 5.1). The plan's 3 seeds became 2. Verdicts after review round 1 use the noise floor (see below).
- **Reading time** (`audit_pages.mjs`, 230 wpm): before, Reading about 33 min; after, Reading 6,032 words (26.2 min) plus 1,160 closed (5.0); Advanced 8,036 (34.9) plus 5,780 (25.1).
- **Ledger**: 397 units: core 272, depth 108, fat 17; problems 0 (unit 1, the old title, relabelled fat; unit 4 re-keyed). Units waiting for another lesson: 149 in A2 (lesson 4), 17 in A3 (lesson 10); each unit's `home` field (A1, A2, A3 or its tab) is written by `lesson/ledger_homes.py`, which reproduces the counts.
- **Checks**: `checkpage.sh` fail=0 (clipped 0, emdash 0, buddy 1, errbox 1); `cut_tables.mjs` ok at 1280 and 1400; `verify_layout.mjs` problems 0; `check_page.mjs` all ok (its autoplay check now opens `t-adv`); `term_order.py` 0 problems. The root's Pipeline lab sections pip-s-extract and pip-s-source were not copied here (the root page is not this lesson's to edit).

## Review, round 1 (2026-12-28)
Reports: `review/2026-12-28_coldread_v1.md`, `review/2026-12-28_checker_v1.md`, `review/2026-12-28_expert_v1.md`, fix list `review/2026-12-28_fixlist_v1.md`.
- Section 7: verdicts recomputed with the course's noise floor (spread used = pooled spread, never below the FineWeb-rows three-seed spread; for the two contrasts the same computation, not in the course rule), spread shown beside each verdict, star when the floor was used. trafilatura against WET: better on C4 (+7.4) and ARC-Easy (+5.6); resiliparse against WET: better on C4 (+4.6), ARC-Easy cannot tell (+2.2); trafilatura against resiliparse: cannot tell on C4 (+2.8) and HellaSwag (+2.97), better on ARC-Easy (+3.4). Repetition logic fixed (the extractors' recipes repeat less; the gain mixes both); epochs beside every comparison; an aside compares the trafilatura recipe with the FineWeb rows (1.3966 against 1.3923, mean of three seeds: within one floor). Spread formula worded as the code computes it; the two-seed risk stated (one time in five under half the true spread).
- Section 3: link test defined as the code does; the rename step's 21 removed formatting tags (`l3_page.py` now records them); counting difference between steps 5 and 7 said; duplicate rule stated one way; 76 name tests, article and main inside the lists; readability's switch cases named; trafilatura keeps line breaks and strips leading spaces.
- Sections 1, 4, 5, Cost: page text adds to 20 lines (caption); "block" and "id", hidden markers defined; script elements counted (372 and 3,979 without); why the cookie notice survives (resiliparse filters.rs v2.1.0, lines 83 and 132); renamings told apart (2,937 neutral word, 2,818 main-content); set S named with its reason; WET's 5,570 fewer pages explained; WET-only overlap; At scale says the yield order is reversed there; datatrove's 1 s timeout and DCLM's UTF-8 decode in Sources; speed ratios reconciled (17 sample, 22 pool logs, about 8 DCLM).
- Main line trimmed (precision and recall, FineWeb rows check moved to closed boxes; several paragraphs shortened). audit_pages.mjs: Reading 5,850 words (25.4 min) at the last browser check, then 115 more words cut (counted from the parts): about 5,735 (24.9 min), plus 1,581 closed (6.9); Advanced unchanged. Checks in the browser (checkpage fail=0, cut_tables ok, verify_layout problems 0, check_page all ok) passed on the build before the last 115-word cut, which only removed text.
- For the lead: the world README says resiliparse is "30 times faster"; this lesson measures about 17 (sample) and 22 (pool logs). Not edited here.

## Review, round 2 (2026-12-28)
Reports in review/*_v2.md. Applied: speed ratio printed from unrounded values (the pool logs had grown since the review:
l3_cost.py now reads 89 world files at 28.2 ms against resiliparse's 1.29 ms over 23, about 21.8 times); the rename step's
21 formatting elements (12 em, 9 strong, checked on the page) told apart from the clean step's 21 kinds; summary "not told
apart on C4, trafilatura ahead on ARC-Easy only"; probability floors printed to 5 places and listed in Sources; resiliparse
matches class or id; a plain-words reading before section 7's tables; HellaSwag z 2.974 from unrounded means ("just under 3");
accuracy worded as in lesson 2; the reason for 2 seeds; the opening names lesson 1's page; id defined in section 3; WET's
skipped pages, layout tables, the 3 kept HTML files and the cost's 23 files and WARC 0's page count each in a clause.
Repetition control: recipe l3_traf_cut (src/lesson/make_cut.py, lesson_plan.md amendment), runs queued on gpu1 behind
dc-l5's and dc-l6's queues by ~/kb_data/data/l3/scripts/runs_after.sh; its cells say "pending" until they land.
Control results (runs landed 20:12): trafilatura cut 1.4494 on C4 (seeds 1.4355, 1.4634, the widest seed gap of any pair),
against WET 1.4810: cannot tell (2.3 spreads, spread 0.0139); better on ARC-Easy (4.9). Full trafilatura against cut: better on
C4 (3.8) and SciQ (3.6). Page: plain-words reading gives this with the spreads and the caution; the per-cell reading moved into
a closed box; figure x3-f7 has the cut row. Main line trimmed to 24.9 min (audit_pages, 5,736 words), 8 in closed boxes.
Checks in one browser hold: checkpage fail=0, cut_tables ok at 1280 and 1400, verify_layout 0 problems, check_page all ok.

## Review, round 3 (2026-12-28)
Reports in review/*_v3.md. trafilatura 1.11.0 checked in the world venv before writing: main_extractor.py extract_content runs
recover_wild_text when the result is empty or its text under MIN_EXTRACTED_SIZE (250), and it EXTENDS the result (appends);
external.py compare_extraction tests its conditions in order, and "over 500" (min_extracted_size x 2) applies only to the last
two (no paragraph text; more tables than paragraphs); jusText is tried if the result has a SANITIZED_XPATH tag or is under 250.
Section 3: "Two paths" sentence first, each step one sentence of what and one of why, counts in a closed table with distinct
names (deleted kinds 50, unwrapped kinds 21, formatting elements 21), breadcrumbs defined. Section 7 reordered: question,
repetition control, a 3 x 2 verdict table (C4, ARC-Easy), plain words with the split in point estimates (sh_rep 63%,
sh_text 37%, from l3_runs.py; not settled), noise floor clause naming lesson 2's section 4, full grids and the cell-by-cell
reading in one closed box. The 6-run cap stated as the plan, control added after review (8 runs). Cost: 27,900 HTML pages
each, 28.2 against 1.29 ms beside 21.8, why the ratios differ. Smaller: position measured, why "previous" misleads, CSS,
hiding markers, set S defined with the order of events, rule-filter row named, "about three times" (and 2.4 for resiliparse),
"hand marks" instead of "lesson 1's marks".
Checks (one browser hold): checkpage fail=0, cut_tables ok at 1280 and 1400, verify_layout 0 problems, check_page all ok; main line 25.0 min (5,748 words), 10 in closed boxes.

## Review, round 4 (2026-12-28)
Reports in review/*_v4.md. Section 5: the kept-page gap decomposed from l3_pool.json's funnel in make_l3.py (g_* facts,
asserted to add up): 48,624 = 5,570 more in - 119 URL filter - 24,255 extraction + 33,756 language ID + 33,672 rules.
Section 7 main line is now exactly: question; noise floor (what, why: WET's seeds agree to 0.0001); four-recipe table
(epochs, C4, ARC-Easy); the control; the three-row verdict table; the split as arithmetic (0.0844 = 0.0316 text + 0.0528
repetition, sh_* facts from l3_runs.py; not settled); ARC-Easy from the text. The plan, all comparisons in words, DCLM at
scale, the grids and the cell-by-cell reading are in one closed box. Section 3: steps numbered in the text, "Two paths" after
the list; pruning defined from trafilatura 1.11.0 (prune_unwanted_sections: OVERALL_DISCARD_XPATH names such as footer,
related, share, social, cookie, tags; delete_by_link_density on boxes, lists and paragraphs with link_density_test: 200
characters for a paragraph in precision mode, 100 or 300 for other elements, 80%, short links under 50); step 5 refers back.
Smaller: neighbours (not depth), the world named once, set S fixed first so no result could bias it, a MathML formula's
text and TeX defined, "measured on different pages and machines", resiliparse 2.4 times, FineWeb rows against the recipe
(MinHash dedup is the next FineWeb stage; extra pages not traced), lxml.
Checks (one browser hold): checkpage fail=0, cut_tables ok at 1280 and 1400, verify_layout 0 problems, check_page all ok; main line 24.5 min (5,631 words), 12 in closed boxes.

## Review, round 5, final polish (2026-12-28)
Reports in review/*_v5.md. Both FineWeb asides say "FineWeb's next stage, MinHash deduplication within each crawl (lesson 6)"
(section 5's clause adds that it also removes near-copies of pages in the crawl's other files). Section 7 gains why repetition
matters (Muennighoff et al. 2023, arXiv 2305.16264: up to about 4 epochs nearly as useful as fresh data) and the design line;
the verdict divides by the larger of the pooled spread and the noise floor. Section 3: link-test limits per element
(htmlprocessing.py:146-151: 300 when last of its siblings, else 100; 200 for a paragraph in precision mode) and "short anchor
text". The world defined at its first use (section 3); "the older page" introduced once (section 1's Sources). Section 6's
WET code indentation: no cause sourced, left as measured.
Checks (one browser hold): checkpage fail=0, cut_tables ok, verify_layout 0 problems, check_page all ok; main line 24.9 min (5,733 words), 12 in closed boxes.
