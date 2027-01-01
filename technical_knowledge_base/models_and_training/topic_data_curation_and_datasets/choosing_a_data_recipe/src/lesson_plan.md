# Lesson 20 plan: Choosing a data recipe (the whole field, read last)

## Part 1. The recipe bake-off: plan and prediction (written 2026-12-31 21:50, BEFORE any run)

### What is compared
Sparrow (the world's model, 60,060,800 weights, the world's tokenizer, context 1,024, batch 32 x 1,024) trained for 160M tokens (4,882 steps) on each arm, 8 evaluations, the world's `train.py` unchanged (run through `l20_train.py`, which only adds one reference set). Every arm has at least 200M unique tokens, so no arm repeats a document: every run sees 160M tokens once (FIXED COMPUTE, same tokens seen, no repetition).

| Arm | Data | Source of the runs |
|---|---|---|
| our pipeline | the world's "first pipeline without quality" on trafilatura text (`first_noqual`, stages 1 to 6, 522.8M tokens) | world runs `first_noqual_s0`, `s1` (queued by the world); rerun by me with the extra reference (bit-identical check) |
| our pipeline with quality | the world's "first pipeline" (`first`, all seven stages, 67.6M tokens, about 2.4 epochs at 160M) | world runs `first_s0..s2` (reused; REPEATS data, said beside it) |
| FineWeb | the world's FineWeb rows (FineWeb v1.4.0 rows of the same 200 WARCs, 474.9M tokens) | world runs `fineweb_s0..s2` (reused); `s1`, `s2` rerun with the extra reference |
| FineWeb-Edu | `HuggingFaceFW/fineweb_edu_100BT-shuffled`, first rows of shard 0 until 200M sparrow tokens | new: `l20_fwedu_s0`, `s1` |
| DCLM-baseline | `HuggingFaceFW/dclm_100BT-shuffled`, first rows of shard 0 until 200M tokens | new: `l20_dclm_s0`, `s1` |
| FinePhrase | `HuggingFaceFW/finephrase` rewrites (`rollout_results[0].text`, as released), 200M tokens split over the four prompt families in the card's completion-token shares (faq 30.5%, math 20.2%, table 19.0%, tutorial 30.3%), files in name order from `000_00000_0` | new: `l20_fphrase_s0`, `s1` |
| raw pool (anchor) | the world's raw pool (6% of the pool's trafilatura pages, any language) | world runs `raw_s0..s2` (reused) |

Caveat stated on the page: FineWeb rows and our pipeline come from one crawl (CC-MAIN-2024-30, 200 WARCs); the FineWeb-Edu, DCLM and FinePhrase slices come from many crawls (DCLM from crawls before 2023). A difference between them is recipe plus crawl, not recipe alone.

### Measures
- Main (world README as changed by the lead 2026-12-28): bits per byte on C4, 100 domains; accuracy on HellaSwag (chance 0.25), ARC-Easy (0.25), PIQA (0.5), SciQ (0.25).
- The two references of the bake-off: clean encyclopedic text = Wikipedia bits per byte (the world's set; a contrast biased toward encyclopedic style, said so); held-out raw web = NEW set `raw_web`: random pages of Common Crawl's WET text from WARC ix 352 of CC-MAIN-2024-30 (in FineWeb's file but outside the 200-WARC pool), kept if fastText lid.176 says English with score at least 0.65 and nothing else removed (menus, cookie notices and spam stay), about 3.5 MB, pages whose URL or text hash is in any arm's sample removed. FineWeb-Edu bits per byte stays as the world's third contrast.
- Verdicts: pooled spread of the two arms compared, never below the course floor (C4 0.0114, Wikipedia 0.0139, FineWeb-Edu 0.0102; HellaSwag 0.0015, ARC-Easy 0.0041, PIQA 0.0033, SciQ 0.0053); raw web's floor = FineWeb's three-seed spread on it (from the reruns). Under 3 spreads: "cannot tell".
- Seeds: 2 per new arm first; a third only where a verdict is within 3 spreads and one more seed could decide it.

### Prediction (before any run)
1. Wikipedia bits per byte: FineWeb-Edu and FinePhrase best, then DCLM, then FineWeb and our pipeline; raw pool worst.
2. C4 bits per byte: DCLM and FineWeb-Edu best or tied; FinePhrase worse than both (rewritten text is not everyday web text); FineWeb and our pipeline close to each other.
3. Raw web bits per byte: FineWeb and our pipeline (least filtered) best among the filtered arms, FinePhrase worst; the raw pool may beat all (it saw boilerplate).
4. Tests: FineWeb-Edu and FinePhrase best on ARC-Easy and SciQ (knowledge-style), DCLM best on HellaSwag and PIQA (everyday language; SmolLM2 Table 1 at 1.7B, per the old page); many differences "cannot tell" at this size.
5. The ranking changes with the reference: no arm is best on every measure. That is the lesson's point: "best dataset" is defined by the evaluation.

### GPU plan
Card 1, lock gpu1, owner dc-l20, one run per hold (about 11 minutes), released between runs, wait until gpu1 has been free for 130 s in a row (lowest tier, after l19's 120 s), QUIET honoured. Order: new arms s0 (fwedu, dclm, fphrase), new arms s1, eval-only job on saved world models (fineweb_s0, first_s0, raw_s0) with raw_web, reruns fineweb_s1, fineweb_s2, first_noqual_s0, first_noqual_s1 (for raw_web; must reproduce the world's numbers bit for bit).

## Part 2. The page (written 2026-12-31 before any HTML)

Kind: the course's synthesis page, a REFERENCE read last (page-kinds/topic-root.md, "The synthesis page"): it opens with the answer, re-teaches no mechanism (one clause per foundation, then the link to the lesson by title), and owns the comparisons across lessons, the chooser, the field-wide data (corpora, lineage, licences, tools) and the cross-cutting confusions.

The question: you know every step from crawl to trainer. Given a budget, a goal and licence constraints, which corpus or pipeline do you start from, what do you add, and how do you know it worked?

Reading tab (prefix rc-; each section a named heading, the plain question after it):
0. rc-start, "The answer first": the answer in five lines (start from a published corpus that fits budget, goal and licence; add the sources your goal needs; check every change with a fixed-compute ablation on your own measures; "best" is defined by the evaluation; record versions). What this page compares: the seven parts by name. You need: the course (lessons 0 to 19), linked by title.
1. rc-steps, "The whole pipeline: what each step bought on sparrow": F1 the pipeline map (every step a box, coloured and marked by its verdict; click for its row) + the measured table (src/data/steps.json, every row a lesson's run; cannot-tell rows kept; lesson 16 to 19 rows marked "in review", 18 pending). The verdict rule in one clause. Reading: the big wins on sparrow are the whole pipeline over raw text, extraction and the rules; most later steps cannot be told apart at 60M weights and 160M tokens, which is a statement about sparrow's resolution, not about the steps (published large-scale effects: Advanced A2). At scale box.
2. rc-bake, "The recipe bake-off: best is defined by the evaluation": setup (seven arms, fixed compute, no arm repeats except the first pipeline), the prediction as written before the runs, F2 (a dot per seed, one measure at a time, the arms that cannot be told from the best marked), the table, the reading (prose.json, written after the runs). Caveat: crawls differ between arms.
3. rc-corp, "Open corpora today, and where each came from": the table of current corpora (facts_c, read 2026-12-28, versions re-checked when building), F3 the lineage tree (pretraining_corpora's, alive, with FinePhrase, Dolma 3.5 and Nemotron-CC v2.1 added), the two misconceptions (FineWeb stops at June 2025 crawls; "open" is not "free for anything").
4. rc-trade, "Keep the top slice, or keep more and rewrite it": the two answers with their numbers (FineWeb-Edu 8% of FineWeb; DCLM top 10%; Nemotron-CC 4.4T real + 1.9T synthetic; v2.1 93.6% synthetic), F4 the root's corpus-size chart (alive) and F5 the root's sizing calculator (alive), the budget rule, what sparrow showed (lessons 7, 8, 11, 14 and the bake-off).
5. rc-choose, "Choosing a recipe by budget, goal and licence": the decision table (old "what to use", updated, each cell linking its lessons) and "how do you know it worked": the course's check in five steps (lesson 2).
6. rc-conf, "Confusions that only show across lessons": the commonly repeated claims checked against their source, each with its owning lesson; closed: the root's nine cross-stage mistakes.
7. rc-tools, "Tools today": the tool table with versions (re-checked on PyPI or GitHub on 2026-12-31, each dated); the Tool map tab for the rest.
8. rc-end, "Summary for later".

Advanced (t-adv): A1 the bake-off in full (per seed, verdicts against FineWeb rows, the samples, the raw web set, the rerun check); A2 published effects of each stage (the root's worth table, October 2026, with the Patel and Han and T5 paragraphs); A3 the lineage in depth (pretraining_corpora section 3: generations, Fig. 1 stg-lin, the closed tables); A4 measured corpus samples (pretraining_corpora section 8, M1 Pro, October 2026); A5 the October 2026 "what to use" table and the old small-model correction (dated); A6 the four kinds of post-training row (root section 9); A7 interview rehearsal (root rd-iq and pretraining_corpora's depth section). Tabs after it: Tool map, Corpus comparer, What to train on (all copied whole from HEAD), Further reading.

Terms: this page defines no new mechanism; every term it uses is defined in a clause with a link to its lesson (src/terms.json). New only here: arm (one dataset in the bake-off), the raw web reference set, synthesis page.
