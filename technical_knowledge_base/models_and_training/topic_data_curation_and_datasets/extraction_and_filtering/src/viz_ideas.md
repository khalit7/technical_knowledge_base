# Visualisation ideas: Extraction and filtering

Question the page keeps returning to: what does each extraction and filtering choice keep or drop, and is it right?

| # | Idea | Placement | Status | Data |
|---|---|---|---|---|
| EF1 | jusText pass by pass on a real page, toggle to trafilatura and resiliparse on the same page (before/after) | Reading s2 | built | ef_jt_steps.py; passes split at the library's comments, checked equal to justext.justext |
| EF2 | trafilatura's branch shares (own XPath, baseline, readability, jusText) | Reading s2 | built | ef_traf111.py nodedup (instrumented) |
| EF3 | Six extractors, same filters: kept, FineWeb overlap, characters | Reading s3, comparer tab table | built | ef_chain.py |
| EF4 | WCEB accuracy beside the paper's table | Reading s3 | built | ef_wceb.py; published rouge_micro.tex |
| EF5 | trafilatura cache: off / on / shuffled | Reading s4 | built | ef_traf_analysis.py |
| EF6 | Tables, code, TeX survival by extractor on targeted pages | Reading s5, comparer | built | ef_struct.py |
| EF7 | Extraction comparer: any page, two extractors, lines only on the right marked | Own tab | built | ef_pages.py |
| EF8 | Threshold curves for lid.176 and GlotLID, presets for each corpus's threshold, FineWeb2's rule | Reading s6, LID tab | built | ef_lid.py, ef_collect.py |
| EF9 | 2-D English-score heat map, disagreement examples, confusion pairs, low-resource, code-switching | LID tab | built | same |
| EF10 | Rules table with labelled wrong-drop share and Wilson interval | Reading s7 | built | labels |
| EF11 | Rule workbench: every threshold at once, presets (datatrove, papers, Gopher only), labelled losses | Own tab | built | ef_collect.py workbench encoding (reproduces run0 6,971/6,971) |
| EF12 | Default traps table | Reading s8 | built | root Pipeline lab variants, ef_c4var.py, labels |
| EF13 | One document under three line-level schemes, animated | Reading s9 | built | ef_lines.py example |
| EF14 | Blocklist composition against UT1 | Reading s10 | built | ef_url.py |
| EF15 | Toxicity tiles and labelled bad-word matches | Reading s11 | built | ef_tox.py, labels |
| EF16 | Cost per stage | Reading s12 | built | ef_cost.py (rough) |
| EF17 | Label browser | Own tab | built | labels |
| EF18 | Hero: run0's funnel, documents per stage to scale with the largest drop reason | Reading top | built 2026-10-24 | pipe.run0, wb.reasons |
| EF19 | trafilatura cascade diagram with branch shares (replaces EF2's bars) | Reading s2 | built 2026-10-24 | ef_traf.json |
| EF20 | fastText LID mechanism: features, hashing, averaging, softmax | Reading s6 | built 2026-10-24 | lid.176 settings |
| R1 | Animated DOM tree of a page with nodes pruned by each extractor | none | rejected: the jusText block list and the comparer show the same thing with real data; a tree for a real page is unreadable at 390 px |
| R2 | Funnel animation | none | rejected as an animation: the root's Pipeline lab animates it; a static hero funnel (EF18) was built on 2026-10-24 because this page owns what each filter removes |
| R3 | Training proxy models per extractor | none | rejected: GPU scale far beyond one WARC; FineWeb and DCLM published results quoted instead |
| R4 | Per-line LID heat strip per document | none | rejected for now: the code-switching table carries the finding; a per-line strip needs per-line text, too large to embed |

What the methodology lacked here: a rule for hand labels (who labelled, sample design, intervals); this page states
labeller, seed and Wilson intervals everywhere labels are used.

## 2026-11-09 (the split-layout and 3D rollout)
| Id | Visual | Where | Status | Data |
|---|---|---|---|---|
| EF21 | Fig. 1: jusText on a real page as 37 block plates, a glass bar walking each pass, boilerplate peeled away; comparison rows for trafilatura and resiliparse | Reading s2 | built (3D; replaces the 2D stepper) | EF.jt, EF.pages |
| EF22 | Fig. 2: six extractor lanes, rows for characters, English and kept documents, FineWeb overlap | Reading s3 | built (3D; replaces the metric-chip bars) | EF.chain |
| EF23 | Fig. 3: rule gates per family with a pile per rule and the labelled wrong-drop share | Reading s7 | built (3D) | EF.wb.reasons, EF.pipe.run0, EF.labels.summary |
| R5 | 3D hero funnel | none | rejected: counts per stage on one axis read best flat, and Fig. 3 already carries the gates in 3D |
| R6 | Cost-ordered pipeline in 3D | none | rejected: rough timings on a shared machine, four orders of magnitude; a bar chart says it |

## 2026-11-19 3D step polish
- 2026-11-19, Fig. 3 (stg-gate, `29_js_sc_gate.js`): the close-ups (steps 2 to 5) showed earlier gates as faded ghosts cut at the left edge, and the pile names sat on the bars and plates. Now each close-up shows only its gate and its two columns (the previous gate fades out during the move, later gates and their empty slots are hidden), centred on the gate with a slightly higher camera; the pile names sit on the floor in front of the piles with a leader to each pile (hidden on phones, where the step list names them); the "dropped" count moved above the gate name. Step 6's labelled shares use the same floor labels, so none overlap the bars. Every number stays.

## Lesson 3 rebuild (2026-12-28): the Reading tab's figures (`parts/41_js_x3_figs.js`, data `window.X3D`)

| # | Figure | Section | Status | Data |
|---|---|---|---|---|
| X3-0 | The puzzle page's 93 WET lines as bars, page text in blue, kinds labelled | opening | built | lesson 1's `l1_record.json` |
| X3-1 | The page's tree as nested boxes (text-holding branches only, tag.class, characters) | 1 DOM tree | built | `lesson/l3_page.py` |
| X3-2 | Evidence table: branch, chars, link density, page or site | 2 Boilerplate removal | built | same |
| X3-3 | trafilatura step by step on the same boxes (7 steps, step list on the left) | 3 trafilatura | built | same (each step a call inside trafilatura 1.11, output asserted equal) |
| X3-4 | The 93 lines three ways (WET, trafilatura, resiliparse kept) | 4 resiliparse | built | same |
| X3-5 | Kept pages by combination of recipes (overlap bars) | 5 Token yield and overlap | built | `lesson/l3_pool.py` |
| X3-6 | Code indentation, MathML and table rows kept per text | 6 Linearisation | built | `lesson/l3_struct.py` |
| X3-7 | C4 bits per byte per run and recipe mean | 7 Extraction ablation | built | `lesson/l3_runs.py` |
| idea | Rename one class in the page and rerun both extractors live (needs the extractors in the browser: not possible; the comparer tab shows stored outputs) | 3, 4 | not built | |
