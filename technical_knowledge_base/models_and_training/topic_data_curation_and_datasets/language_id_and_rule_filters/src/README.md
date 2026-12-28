# src: Language ID and rule filters (lesson 4)

`bash build.sh` writes `../index.html` from `parts/`, the course world's `../../src/world/world_data.js` and `world_draw.js` (read only, included after the page's data parts), and `data/make_page_data.py` (stdlib), which writes `parts/22_js_lr_data.js` and `data/facts.json` from `data/counts.json`, `data/recipes.json`, `data/runs.json`, `data/examples.json` and `data/prose.json`; `data/fill.py` fills every `[[key]]` of the prose from `data/facts.json` (an unknown key stops the build). Kind: **lesson** (lesson 4 of the data curation course). Plan: `lesson_plan.md`; terms: `terms.json`; visuals: `viz_ideas.md`; ledger: `ledger.json` (written by `old/make_ledger.py`).

## Runs (all on this machine, December 2026)

Text: trafilatura's text of WARCs 0 to 40 of the pool (the files whose extraction had finished), not WET: WET keeps menus and footers, so the rules would mostly judge boilerplate that extraction removes anyway (lesson 3). Every script reads the world's files and writes only under `$L4` (a private copy of the world's folder layout with links to the pool, models and tests); the world's code is imported unchanged.

- `runs/fates.py`: per WARC, every page that passed the URL filter and extraction: its language scores (from the world's stage files), each family's verdict (first failure and alone), C4 strict and terminal punctuation alone (datatrove's C4QualityFilter), the statistics of the histogram method, token counts; asserts that its chain gives the world's verdict on every page. Writes the texts of six recipes.
- `runs/build_recipes.py`: per recipe, the world's exact dedup and MinHash, then the world's token writer (`$L4/tok/l4_<recipe>.bin`).
- `runs/gpu_queue.sh` with `runs/jobs.txt`: the 8 sparrow runs (the world's `train.py`, 160M tokens, 8 evaluations), one per hold of lock gpu1, card 1 only.
- `runs/label.py` (`sample`, then `grade` under `runs/label_gpu.sh`): the labeller, Qwen2.5-7B-Instruct on card 1, on 7 groups of 80 pages and 800 pages for the histogram method (seed 0).
- `runs/analyse.py` writes `data/counts.json`; `runs/examples.py` writes `data/examples.json` (pages chosen with `runs/candidates.py`, personal data masked); `runs/collect_runs.py` writes `data/runs.json` and `data/recipes.json`.

## Units from the older pages (copied by `old/port_old.py`, unchanged; each keeps its source id)

| Where here | Source page | Source ids |
|---|---|---|
| Advanced, "Older measurements" (`parts/35_tab_adv_c_old.html`) | Extraction and filtering | ef-s6 (language ID, with ef-ft-card and ef-lid-card), ef-s6b, ef-s7 with stg-gate, ef-s7b with ef-rt (rule table), ef-ln-card and ef-s9 (line-level filtering), ef-s10 (URL filters, ef-url), ef-s13 (checklists) |
| Advanced, A6 (`parts/35_tab_adv_b_rd.html`) | Topic root | rd-s3, its aside on defaults that silently change a FineWeb reproduction |
| Tab Rule workbench (`parts/36_tab_rules.html`) | Extraction and filtering | t-rules |
| Tab Label browser (`parts/37_tab_labels.html`) | Extraction and filtering | t-labels |
| Tab Pipeline lab (`parts/38_tab_pipe.html`) | Topic root, Pipeline lab | pip-s-url, pip-s-lid, pip-s-rules, pip-s-labels, pip-s-mist |
| Scripts `40_js_old_ef_*.js`, `41_js_old_pip_*.js`, `25_js_s3.js`, CSS `04_old_ef_css.html` | both | the scripts and data those units read (data reduced to the keys they use) |

Every older number is dated in place: one WARC, Apple M1 Pro, datatrove 0.10.1, labels by Claude (October 2026).

## Rebuilt as lesson 4 (2026-12-16 course)

Built 2026-12-28 as a new page: lesson 4 of the data curation course, from the course plan's brief. What it took over: the older Extraction and filtering page's language-ID and rule sections (6, 6b, 7, 7b, 9, 10, 13) and its Rule workbench and Label browser tabs, and the topic root's Pipeline lab sections on the URL filter, language ID, rules, labels and mistakes, all copied unchanged (table above); none of those pages was edited.

- **Reading** (core path): opening on four real pages; 1 language identification; 2 the 0.65 threshold; 3 the rule filter and FineWeb's chain; 4 Gopher rules; 5 C4 line rules; 6 FineWeb's rules and the histogram method, run once on our pool; 7 paper numbers against library defaults; 8 the rule-family ablation; Summary for later.
- **Reading time**: 25 min (5,872 core words), plus 8 in closed boxes; Advanced: 33 (of which about 20 are the older pages' units) min (words counted by `html_utils/audit_pages.mjs`, 235 words a minute as lesson 2).
- **Ledger**: 258 units of the older pages' language-ID, rule, URL, label and Pipeline lab units: core 72 (taught in the Reading tab), depth 173, fat 13 (headings and one sentence fragment, plus "Click a row to list its documents.") (`old/make_ledger.py`, then `old/ledger_homes.py`, which sets the review's labels and each unit's "home": the Reading section, the Advanced part or the lab tab; then `python3 html_utils/ledger.py check`: every key found).
- **Moved to Advanced**: every family alone, every reason, every run and measure, the URL filter, disputed points, the labeller's prompt and counts, the root's defaults aside (A1 to A6), then the older measurements.
- **Checks**: `bash build.sh` (every printed number filled from `data/facts.json`; an unknown key fails), `python3 html_utils/term_order.py` (0 problems), `sh html_utils/checkpage.sh` (fail=0), `node html_utils/verify_layout.mjs` (one problem, in the copied Pipeline lab: its two visuals sit outside a split, as on the root page), privacy grep.

## Review

Round 1 (2026-12-28): a cold read, an explain-back check and an expert review (reports and the fix list in `review/`). Applied:
- Section 3's token column now adds to 100%: C4's line edits are counted on the pages all four families keep (1.1%, not 2.1%, which double-counted pages FineWeb's rules remove later), with a total row.
- Short text is no longer called a wrong drop (short top-English pages are dropped at 15.3%, all of them at 16.3%); the cookie notice is a right drop; the band's mixed-language wrong drops are the labeller's own GOOD pages (French and English, Romanian).
- Gopher and C4: one table each of every rule's statistic and threshold; C4's swapped numbers, Punkt against spaCy, the six policy phrases, the end marks (datatrove adds the apostrophe) and the unimplemented bad-word list are marked where the code differs from Google's.
- Section 6 opens with FineWeb's two versions of the 2013-48 crawl and why global deduplication kept worse pages; the method's caveats are in an aside; the check-yourself names line breaks per word and keeps the chart's direction.
- Section 8: a plain reading first; one table with C4 and Wikipedia bits per byte, times read and the four accuracies; the noise floor (verdicts never below FineWeb's three-seed spreads: all pooled spreads were larger, so verdicts unchanged: C4 7.0, HellaSwag 2.7, ARC-Easy 2.1 cannot tell, PIQA 4.5, SciQ 3.2) with the spread used beside each; one-seed steps give values only.
- Section 1: lid.176 has 2,040,010 rows (40,010 vocabulary words of at least 1,000 occurrences plus 2,000,000 buckets), learned in training; FineWeb2's threshold rule quoted from its paper (a close cousin needs a lower cut, not a stricter one, as round 0 said); Wilson intervals named.
- Summary table: first-failure token shares beside the first-failure wrong-drop samples; FineWeb's 41.7% alone against its paper's 22% explained in section 6's At scale box.
- Links: lesson 2 by Notion id; Exact deduplication and Quality classifiers in plain text.
- Length: At scale boxes and the world's code moved into closed boxes, recaps shortened: 30.5 min after the additions, 25 min now.

Round 2 (2026-12-28): a cold read and an expert review (`review/*_v2.md`, fix list 2). Applied:
- Section 1: the garbled training sentence rewritten; the softmax named; hashing and the hierarchical softmax moved to a closed box.
- Section 2: the band's three GOOD pages all mix languages (round 2 called one a labeller error; round 3 reverted that); code and maths are no longer called the band's wrong drops (the maths page passes at 0.83, the PHP page was not sampled); the A5 label table says so too. Dolma and Nemotron-CC glossed.
- Sections 4 to 7: one meaning of "word" stated for the Gopher table; the common-words rule counts distinct list words (as the code does); "swapped" explained in section 5; FineWeb's 2013-48 result given its reason in one sentence; "where almost no page lies above it"; the 6 against 64 GOOD comparison flagged as unfair; the 154 pages checked against FineWeb's published rows; the Pipeline lab introduced at first mention.
- Section 8: the definition says families are added one after another; why the counts are lower than sections 2 and 3 (duplicates removed last); a verdict table (means, gap, spread used with its floor, spreads, verdict) replaces the "How sure" paragraph. The aside "Why can a filter that removes good pages still help?" stays closed (no room within 25 minutes) and is pointed to.
- Summary: the table now has one denominator (the four chain families, English tokens, first failure); the threshold and terminal punctuation are in a sentence with their own bases.
- Ledger: unit 73 to core.

Round 3 (2026-12-28): a cold read and an expert review (`review/*_v3.md`, fix list 3). Applied:
- Section 2: doc 517335 is a real wrong drop after all (the same notice in Romanian, English and French; round 2 read only its start): 3 wrong drops in 80 (4%, Wilson 1 to 11%), all mixing English with another language; round 2's "labeller's error" removed everywhere. Wilson's interval said in a clause; Dolma and Nemotron-CC use fastText scores, C4's 0.99 is langdetect's scale.
- Section 6 in the lead's order: the two versions of 2013-48 (A within the crawl, B also against later crawls, about 10% left), A trained better, why B is worse (the page's likely reading; FineWeb's blog saw "far more ads, lists of keywords"), more than 50 statistics, 16 candidates, three rules survived; the three rules' token costs in the main line (10.14%, 12.47%, 3.73%, about 22%), the tie to C4's 30%; the 0.3 cut catches only extreme list pages. The five general steps are now a closed box.
- Section 7: the 0.1 typo argument in three steps; (round 4 corrected the blog's means, see below); why the code keeps 1,965 pages the paper's numbers remove.
- Smaller: lid.176's 40,010 plus 2,000,000 rows and word splitting in the main line; the Pipeline lab moved to the end of section 3; Gopher's 5- to 10-word thresholds listed, words defined, common words case-sensitive, thresholds' origin (Gopher gives none); C4 removes 20,217 pages first, 97,466 alone, 19,117 of the first for too few sentences; blank cells mean "same as Google"; seed cells "a / b"; SciQ below chance explained; why the middle steps have one seed; the HellaSwag remark cut; "a third" replaced by 30% (FineWeb) and 41% (here); "word sequences" in the summary.

Round 4 (2026-12-28, final text round; `review/*_v4.md`, fix list 4). Applied:
- Section 7 step 2: the blog's means per version (0.0053 and 0.0058 in the per-crawl versions, 0.011 and 0.01 in the global ones); most pages have no duplicated line (161,390 of the 175,532 pages FineWeb's rules read here at 0.01 or under, mean 0.0047); at most a tenth of pages above 0.1 with a mean of 0.01; on our pages 0.01 removes 9.7% of the tokens and 0.1 only 0.6% (`src/runs/round4.py`, `data/round4.json`). New table row: the paper's and the code's edges of the other two FineWeb rules (381 pages get the other verdict).
- Section 6: boundaries as the code has them; "appears again" said as the same or nearly the same text in a later crawl; "better" is all of A; the stand-in marked as the page's reading.
- Section 4: a Catches column; how the sequences are counted (as datatrove: first copy not counted, a repeat skips past itself); the four rules that fire most.
- Section 8: the one-seed steps read (Gopher 0.145, C4 0.002, FineWeb's rules 0.012 lower on C4); why every recipe is deduplicated; SciQ's 3.2 a weak verdict (a spread 5% larger makes it cannot tell); "30 to 41% less text".
- Section 2: the middle band counted (178,509 between 0.65 and 0.9). Section 1: the JavaScript line's few pieces give 0.63. Section 3: the lab "kept as this tab". Section 5: braces 829 first, 3,049 alone.
- To stay at 25 min: "What is still open" and "terminal punctuation alone" moved into closed boxes, step 5's note into the steps box, and wording tightened.

