# Visual ideas: Decontamination, PII and data governance (dg)

The question the page keeps returning to: **what does each rule actually remove, and is it what you meant to remove?**
Every visual makes a rule's output inspectable on real data.

| # | Idea | Placement | Score (of 14) | Status |
|---|---|---|---|---|
| dg1 | **One real pair, four rules, animated**: item and matched document tokenised, 8-gram index, matches marked on both sides, coverage and longest run counted, then GPT-3 / Tulu 3 / ConTAM / datatrove verdicts on the same marks; 8 vs 13-gram toggle; four pairs (copy, passage, phrase, diagram) | Reading, section 2 | 12 | built |
| dg2 | Documents flagged per corpus by each rule (5, 8, 13-gram, Tulu, datatrove), with the two whole FineWeb files | Reading, section 3 | 10 | built |
| dg3 | What the flagged pairs really are: stacked bars of hand labels per corpus | Reading, section 3 | 11 | built |
| dg4 | **Contamination checker**: every flagged item, its documents, rule chips, coverage mask on the item tokens, matched window, label; precision-by-rule table | Own tab | 12 | built |
| dg5 | Embedding nearest neighbours table with labels, plus the LLM judge's agreement | Reading, section 4 | 8 | built |
| dg6 | **PII detector lab**: 41 synthetic sentences, gold vs detected marks, false alarms, masked-output view, Presidio threshold and type controls, real-text counts | Own tab | 11 | built |
| dg7 | Opt-out signals then (2024 WARC) and now (robots.txt fetched 2026-10-15), blocked counts per AI token | Reading, section 8 | 9 | built |
| dg8 | **Provenance chain**, animated: one FDA page from website to FineWeb-Edu, real identifiers at each step, licence layer, removal path; run0's datasheet | Own tab | 10 | built |
| dg9 | Removal unit cost (document / paragraph / span / strings), as a line of measured characters | Reading, section 6 | 7 | built as text |
| dg10 | Min-K% / loss / zlib AUC table per benchmark and model (Qwen3 0.6B, 1.7B; original vs number-shifted items) | Reading, section 5 | 8 | built from the GPU run |
| dg11 | Score-inflation simulator (clean vs dirty accuracy) | rejected: no data of our own; the published tables (GPT-3, Llama 2, Llama 3) are quoted instead |
| dg12 | Court-case timeline, licence-layer widget, robots.txt share across crawls | rejected: owned by the Pretraining corpora sibling (linked) |
| dg13 | Map of corpora by PII policy | rejected: a table says it; no quantity to move |

Inspiration: the root's n-gram coverage demo (kept, not rebuilt; this page uses real pairs and adds rules),
Singh et al.'s ConTAM comparisons, Presidio's demo UI, Data Provenance Explorer.

What the methodology lacked: a way to score "precision by reading" visuals; here labels on every flagged pair are the
reproduction target (the counts must match the labelled data, checked by `scripts/check_numbers.py`).

## 2026-10-24 rebuild (teaching contract)
| # | Idea | Placement | Status |
|---|---|---|---|
| dg14 | Hero: the three checks, tool, catch and cost each | Reading, top | built (`24_js_dg_vis.js`) |
| dg15 | Share of documents sharing an n-gram, n = 5 / 8 / 13 (one control) | Reading, section 2 | built |
| dg16 | Pairs per rule split into copy / grey zone / false positive, web against post-training | Reading, section 3 | built |
| dg17 | datatrove answer-only against question n-grams on RLVR | Reading, section 3 | built |
| dg18 | Similarity bands and the judge by label | Reading, section 4 | built (dg5's table moved to a closed block) |
| dg9, dg10 | Removal units, Min-K% AUC | Reading, sections 6 and 5 | redrawn as SVG |
| dg6, dg8 | PII lab, provenance chain | moved from tabs into sections 7 and 9 | moved |
| dg19 | A real image | rejected: no physical object; mechanisms are drawn |

## 2026-11-09 rollout (split layout, renderer v2 stages)
| # | Idea | Placement | Status |
|---|---|---|---|
| dg20 | Fig. 1: one real pair as two rows of token blocks, a glass n-gram window sliding into the index and along the document, covered tokens rising against Tulu 3's 50% plate, four verdict plinths | Reading, section 2 | built (`26_js_sc_ng.js`; replaces the 2D stepper, whose captions became the step list) |
| dg21 | Fig. 2: the running example as two fields of document sets, each rule's flagged pairs lifted into a column split by label | Reading, section 3 | built (`27_js_sc_fld.js`; dg16 kept as a closed flat chart) |
| dg22 | Fig. 3: a too-short copy as two glass plates, then the 72 nearest pairs at radius 1 - cosine with the 0.95 and 0.88 rings, then the judge's verdicts | Reading, section 4 | built (`28_js_sc_emb.js`) |
| dg23 | Removal cost as nested volumes cut from one document | section 6 | rejected: the message is four numbers on a log axis; the 2D bars stay |
| dg24 | Documents removed against benchmark score change | section 6 | rejected: the page has no score data; score effects are Topic: benchmarks' |
| dg8 | Provenance chain | section 9 | kept 2D, step list `sx-pv`, only the current step expanded so the card stays in view |

## 2026-11-19 visual pass (3D step fixes)
- Fig. 2 (`27_js_sc_fld.js`): earlier rules' columns were faint unlabelled ghosts (alpha .16) beside the current rule; they are now muted references (alpha .26) with their totals in grey (hidden under 520 px), so "far fewer flags" in steps 3 and 4 reads against 713 and 159 on the figure. Step count and list text unchanged.

## Lesson 9 (2026-12-28 rebuild): the Reading tab's visuals
The dg ideas above now live in Advanced (the October 2026 page) or with the sections lesson 10 takes over; their status is unchanged.

| # | Idea | Placement | Status |
|---|---|---|---|
| l9a | The opening: PIQA item 110 as tested beside the recipe page holding its right ending, the shared words highlighted | Reading, opening | built |
| l9b | The six kinds of the flagged pool pairs, bars by the labeller's kind | Reading, section 1 | built |
| l9c | **The scan, step by step** (stepper, autoplay): normalise, index the item's 8-grams, stream the page, mark covered words and the longest match, three verdicts | Reading, section 2 | built |
| l9d | Each rule's flagged pool pairs, stacked by kind (copy in red) | Reading, section 3 | built |
| l9e | A paraphrased and a translated ARC-Easy copy beside their items, shared 8-gram words marked | Reading, section 4 | built |
| l9f | Gain of each copied quarter against copies per item (0, 1, 4, 16), seeds as dots, the 3-spread band | Reading, section 6 | built |
| l9g | Every flagged pair of the pool, the recipe and FineWeb rows as a table with a collection switch | Advanced A1 | built |
| l9h | Per-item accuracy before and after 16 copies as a scatter (V against C) | not built: the quarter means carry the point | idea |
