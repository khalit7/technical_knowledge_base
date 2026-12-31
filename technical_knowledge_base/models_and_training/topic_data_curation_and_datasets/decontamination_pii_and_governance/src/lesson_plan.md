# Lesson 9 plan: Decontamination: keeping the test out of the training data

Written 2026-12-28 before any HTML. Course plan: the data curation course's decisions file (lesson 9). World: `../../src/world/README.md`.
Runs and scripts: `lesson/` (copies of the work scripts: scan, analysis, labeller jobs, injected recipes, per-item scoring).

## The question
Lesson 2 judges a recipe by four tests (HellaSwag, ARC-Easy, PIQA, SciQ). If a test's items are in the training data, the score
measures memory, not skill. How do we find test items in a pool of 5.5 million pages, what does a "match" turn out to be, and how
much does a copy actually change sparrow's score?

## Core ideas (standard names; headings "Name: the plain question")
1. **Benchmark contamination**: what counts as "the test is in the data"? Definition; the six kinds a match can be (copy, variant,
   source, passage, phrase, code), each with a page from our pool (scan + labeller's kind).
2. **n-gram overlap**: how do you find a test item among millions of pages? Unit (normalised words), n (8 or 13), decision
   (GPT-3 any 13-gram; Tulu 3 more than 50% of the item in shared 8-grams; longest match). Worked once, whole, on one real pair
   (PIQA "how to dry flowers" and a Q&A page kept in sparrow's recipe), with the code that ran (scan.py's check, reduced).
   Then the whole pool: pages scanned, pages flagged by each rule, where the flagged pages left the WET pipeline, how many are in
   sparrow's recipe. The published rules table (GPT-3, PaLM, Llama 2, Llama 3, Tulu 3, DCLM, Dolma, datatrove).
3. **False positives**: what does a rule flag that is not the test? Stock phrases on short items (ARC "Which of the following is
   an example of a ..." on 25 pages), quoted passages (a Bible verse in a HellaSwag item), textbook boilerplate ("By the end of
   this section, you will be able to"), sources (SciQ's support paragraphs from open textbooks). Number normalisation
   (datatrove's zeros: the old page's measurement, in an aside). Short items: 13-grams cannot even fire on an 11-token item.
4. **Paraphrased and translated copies**: what does a rule miss? Yang et al.'s side by side (rephrased MMLU, 85.9). Our own
   ARC-Easy items rewritten and translated by the labeller: longest shared run before and after; every n-gram rule passes them.
   The two-stage fix (embedding neighbours, then a judge) and its cost (Tulu 3 dropped it; old page: judge said SAME for 42 of 78
   non-copies) in an aside.
5. **Estimated performance gain** (ConTAM): how do you know a detector finds what matters? Judge it by whether the items it
   flags score higher than the items it does not; longest match best on 10 of 13 benchmarks; n about 8; per benchmark thresholds.
6. **Controlled contamination** (inject, then detect): how much does a copy change sparrow's score? ARC-Easy split by k % 4 into
   verbatim, paraphrased, translated and clean quarters (594 items each); copies inserted 0, 1, 4, 16 times into sparrow's
   recipe at the same 160M tokens; 2 seeds per level (8 runs). Per-quarter accuracy and probability of the right answer, the
   change against the clean quarter; verdicts in pooled spreads with the noise floor (ARC-Easy 0.0041; a quarter's own
   item-sampling noise is larger and used when larger). Which items each detector flags, and the gain of flagged against unflagged.
7. **Memorisation and forgetting**: when does contamination matter? Repetitions and tokens per weight: ConTAM (gains over 15
   points), Bordt et al. (forgotten beyond five times Chinchilla tokens), DCLM (removing HellaSwag overlaps changed nothing),
   Olmo 3 (decontaminated data scored better); sparrow at 2.7 tokens per weight read in that light. Post-training sets carry items
   too (one paragraph; lessons 16 and 17).

## Opening
Last lessons: the pipeline's stages 1 to 7 and lesson 2's measures. This lesson: the problem on the pool, a real page of sparrow's
own recipe that holds a PIQA answer word for word; the scan's headline numbers. At the end: you can decontaminate a pool against a
test suite, read what each rule flags, and say how much a leak could be worth to a small model.

## Per section: tempting wrong idea and check
- 1: wrong: "any overlap is contamination". Check: which kind is the SciQ textbook page?
- 2: wrong: "13-grams are the safe standard". Code: check(). Check: why the index is built from the test side.
- 3: wrong: "flagged share = contamination share".
- 4: wrong: "no n-gram overlap = clean".
- 5: wrong: "the detector that flags most is best".
- 6: wrong: "one copy is enough to memorise" / "contamination always inflates". Check: predict the 16-copy verbatim quarter.
- 7: wrong: "removing the test from pretraining is enough".

## At scale boxes
1: Llama 2 / GPT-3 reported overlaps; 2: Llama 2's suffix-array pass, 1,500 cores, seven hours; 3: GPT-3's frequency exception;
4: Yang et al.'s 85.9; 6: Jiang et al. (GPT-2 from scratch with injected tests); 7: Olmo 3 decon.

## Summary for later
The 7 names, one line each; the rules table (unit, n, decision); the experiment's table; new terms.

## Advanced
A1 every flagged pair of the pool scan (table); A2 the experiment in full (per level, seed, quarter; exposures; detector flags;
the labeller's prompts); A3 disputed and 2025 to 2026 (Olmo 3 decon, Bordt v4, Jiang); then the October 2026 page kept whole
(old dg-s0 to dg-s6 and depth), then the sections lesson 10 takes over (dg-s7 to dg-s9). Contamination checker tab unchanged.

## Terms
contamination, decontamination, test item, kind (copy, variant, source, passage, phrase, code), normalise, n-gram, index, coverage,
longest match, rule, flag, false positive, miss, paraphrase, translation, embedding, judge, estimated performance gain, injected
copy, quarter, exposure, memorisation, forgetting, tokens per weight; from earlier lessons: sparrow, pool, recipe, WET text,
first pipeline without quality on WET text, FineWeb rows, accuracy, chance, probability of the right answer, seed, pooled spread,
noise floor, cannot tell, epoch, the labeller.
