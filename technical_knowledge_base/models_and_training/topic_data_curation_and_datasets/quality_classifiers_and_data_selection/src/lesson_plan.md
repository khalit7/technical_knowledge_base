# Lesson 7 plan: Quality classifiers: teaching a model what good text looks like

Written 2026-12-28 before any HTML (numbers filled in as the runs land). Course plan: the data curation course's decisions file (lesson 7). World: `../../src/world/README.md`. Scripts and large outputs: the lesson's work folder outside the repo (copied into `src/runs/` when final: the scripts, and the small JSON outputs the page reads).

## The question
Rules and dedup (lessons 3 to 6) leave the pool of the first pipeline without quality, on WET text: 208,398 pages, 294.0M sparrow tokens, clean, unique, mostly English. Most of it is still not worth training on. How does a cheap model learn which pages look like good text, and what does "good" turn out to mean? And the world's own surprise: on WET text the quality top 10% trained sparrow WORSE than random pages of the same size (2 seeds each). Why?

## Text source
Lesson 3's trafilatura text is not ready (the world's extraction ends about 03:30 on 29 December; `finish*.sh` then trains the first pipeline and its random control on it). Everything here is on WET text and says so. The trafilatura pair (first against first_r) is the one row left open; the page marks its place.

## Core ideas (standard names; headings "Name: the plain question")
1. **Quality classifier**: what is a learned quality score? Positives (a reference set) against negatives (random pool pages); the score is the classifier's probability of "reference"; keep the top share.
2. **fastText**: how does a linear model read a page? Hashed word and word-pair features, one row of 100 numbers each, averaged, one straight line: the logit is the mean of the features' pushes. Worked on one real pool page with our own classifier (every number from the model file).
3. (plain heading) **Training one on our pool**: the whole run once, as numbered steps: positives, negatives, one line per document with its label, DCLM's hyperparameters, train, score every page, rank. Cross-fitting in a "Why two classifiers?" aside.
4. **Reference set**: what does "good" mean? DCLM Table 5 (four reference sets, everything else fixed). Ours: OH-2.5 + ELI5 against Wikipedia on the same pool: what each keeps, how little they share.
5. **Keep rate**: where to cut? The score is not a probability; DCLM's 0.018112 keeps 10% of DCLM's pool, 9.0% of ours (WET), 22% of the old page's one-WARC trafilatura pages (old result). Cut as a share of the pool you filter. DCLM 10% > 15% > 20% at 7B-1x; the precision against recall dispute in At scale (Olmo 3 repeats the top 5% up to 7 times).
6. **What the classifier learned** (features and bias): the words that push hardest (Q&A shape, "Answer:", code fences, years and curly quotes against); keep rate by domain on our pool (.uk, .au, .nz, .edu, .gov kept at about half the rate of .com); DCLM Appendix N as predict then reveal (people agree most with AskLLM, which trains worst); two classifiers pick different pages (Nemotron-CC Table 8: 10.1% of the union by both; ours measured).
7. **Random control**: did the quality stage help sparrow? Same tokens chosen at random; the world's result on WET text, said plainly: quality top 10% worse on all three bits per byte (C4 1.523, 1.537 against 1.446, 1.431), ARC-Easy accuracy higher (0.310, 0.307 against 0.292, 0.296); verdicts by pooled spreads.
8. (plain heading) **Why did the quality pick lose?** The tests, each run on sparrow at fixed compute (160M tokens): (a) reference set: our OH-2.5 + ELI5 classifier and our Wikipedia classifier, top pages to the same 53.6M tokens, 2 seeds each; (b) keep rate: DCLM's top 30% against random 30% (1 seed each: direction only); (c) the evaluation text picks the winner: bits per byte on held-out OH-2.5 + ELI5 text, where the OH-2.5 + ELI5 picks should win by construction; (d) WET against extracted text: the trafilatura pair, pending. The evidence decides; no explaining away.

## Opening
Where we are: lessons 3 to 6 took pages from HTML to text, kept English pages that pass the rules, removed exact and near copies: 208,398 pages. Two real pool pages that pass every rule (one an explanation that teaches, one a thin page), shown short with personal data masked; DCLM's scores for each. The question. What he will be able to do: train a quality classifier, read what it learned, choose a cut, and test whether it helped. The 8 sections' names (7 core ideas plus the investigation).

## Per section
- 1: diagram: reference set and pool pages into one classifier, a score per page, a cut. Wrong idea: "the classifier finds good writing" (it finds text like its positives). Check: what would a classifier trained with Wikipedia as positives prefer?
- 2: one real page token by token, pushes coloured; the sum, N, logit, sigmoid; formula logit = (1/N) sum push_f; the code that computed it. Wrong idea: longer pages with more good words score higher (the mean). Aside: hashed bigrams, the int32 trap (Advanced).
- 3: numbered steps with sizes and times; the printed code is the training call that ran; agreement of our OH-2.5 + ELI5 classifier with DCLM's on our pool (Spearman, top-10% overlap). Aside: Why two classifiers (cross-fitting).
- 4: Table 5 bars; our two classifiers' picks: overlap, median page length, a kept example each. Wrong idea: "Wikipedia is the obvious good text".
- 5: histogram of DCLM scores on our pool with the cuts; table of shares; DCLM keep-rate rows. Check: predict the share DCLM's cut keeps of our pool.
- 6: top pushes table for DCLM's model and ours; domain keep rates; App N predict then reveal; overlap. Old heatmap and controlled edits in Advanced.
- 7: the dot plot of C4 bits per byte, the table of seven measures in pooled spreads (verdicts), chance beside accuracies. Wrong idea: "a filter that keeps nicer pages must help".
- 8: one table of the test runs (one table at most), then verdicts in words; what is left open.

## At scale boxes
1 DCLM: about 400k documents (half OH-2.5 + ELI5, half random RefinedWeb), top 10% of a 240T-token pool. 2 fastText scores about 2.2 ms per document per core (old page, M1 Pro, rough): a crawl is a CPU job. 4 DCLM Table 5 at 7B-1x: OH-2.5 + ELI5 41.0 Core against Wikipedia 35.7. 5 Olmo 3: per-topic buckets, bottom discarded, top 5% repeated up to 7 times. 6 Nemotron-CC Table 8. 7 DCLM Table 4: fastText 30.2 against 27.5 without a model filter (1B-1x).

## Advanced
A1 fastText from its source (old aside, hashing, int32 trap); A2 cross-fitting and every departure from DCLM in our training; A3 the probability of the right answer for the runs (secondary); A4 disputed points (precision against recall at different budgets; bigrams +1.0 Core but -0.7 Extended); A5 2025 to 2026 (FinePDFs top 10%, Essential-Web metadata, Olmo 3 quality-aware upsampling, generative curation Dec 2026, host-aware crawling); then the old page, measured on one WARC (October 2026, M1 Pro, labels by Claude; the qc scratch was wiped): qc-s0 hero, qc-s1 with Fig. 1 (stg-ft) and GPT-3's Pareto keep, qc-s2 with Fig. 2 (stg-ref) and Table 5 bars, qc-s3 replay and controlled edits, qc-s5 Fig. 3 (stg-th) and the threshold explorer, qc-s10 bias heatmap, qc-s12 building it; and, under a heading naming lesson 8 (LLM-graded quality, perplexity and data selection), qc-s4, s6, s7, s8, s9, s11, s13 unchanged with their ids; the root's section 5 (rd-s5) copied.
Tab "Quality lab (one WARC)": the root's lab sections q-s1 to q-s6 and q-s9 to q-s11, copied (q-s7, q-s8 go to lesson 8).

## Terms (where shown, named, defined)
pool (s0, re-defined), recipe (s0), sparrow (s0), WET text (s0), bits per byte (s7 clause), quality classifier (s1), reference set / positives (s1), negatives (s1), score P(hq) (s1), keep the top share (s1), fastText (s2), token (s2: what lies between spaces), feature, word bigram, hashing / bucket (s2), row / embedding (s2), push (s2), logit, sigmoid (s2), hyperparameters (s3), epoch of fastText (s3), cross-fitting / fold (s3 aside), Spearman (s3 clause), overlap / Jaccard (s4), DCLM, Core (s4), keep rate, cut (s5), percentile (s5), random control (s7), seed, pooled spread, cannot tell (s7 re-defined), chance (s7), epoch (s7: one pass over a recipe).
