# Lesson 2 plan: How do you know one dataset is better?

Written 2026-12-28 before any HTML. Course plan: the data curation course's decisions file (lesson 2). World: `../../src/world/README.md`. No new sparrow runs: every number comes from the world's runs (`runs/*/result.json`, `meta/analysis.json`), recomputed by `data/make_data.py`, and from `data/worked_example.py` (CPU, the saved FineWeb-rows model).

## The question
Two datasets come out of the same 200 WARC files of CC-MAIN-2024-30: FineWeb's own rows (573,449 pages, 474.9M sparrow tokens) and our first pipeline's stages 1 to 6 run on Common Crawl's WET text (208,398 pages, 294.0M tokens). Which trains the better model, and how sure can we be?

## Core ideas (standard names; headings "Name: the plain question")
1. **Data ablation**: what does "better data" mean? Good data defined operationally: the data that trains a better model at the same cost. Same sparrow, same 160M tokens (4,882 steps), only the data differs.
2. **Bits per byte**: how well does sparrow predict clean text it never saw? Worked: one C4 sentence token by token (fineweb_s0 model, CPU), then the whole C4 set. The reference set rewards text like it: C4 (main), Wikipedia and FineWeb-Edu (biased contrasts).
3. **Probability of the right answer**: scoring a multiple-choice test without guessing. Worked: two ARC-Easy questions (kitten's fur: accuracy 0, share 0.286 against chance 0.25; what causes sound: share 0.415, accuracy 1, per-character division decides). Chance beside every number.
4. **Seed noise**: how far does a score move when only luck changes? FineWeb rows, 3 seeds: C4 1.380, 1.402, 1.395, sd 0.0114 (n-1 shown).
5. **Signal and noise**: is a gap real? Rule: a gap under 3 seed spreads (0.03 on C4) is "cannot tell". Real: raw pool against first pipeline on WET text, 0.910 on C4 = 80 spreads. Not decided: FineWeb rows against WET pipeline: C4 4.0 spreads (FineWeb better), Wikipedia 1.8 (cannot tell, though the dots do not overlap), FineWeb-Edu 5.0, HellaSwag 0.8 and ARC-Easy 0.1 (cannot tell), PIQA 6.8 (FineWeb), SciQ 13.6 (WET pipeline). A verdict names its measure.
6. **Early-signal tests**: which tests can a small run be trusted on? FineWeb2's three rules (monotonicity, signal to noise, non-randomness) on the three FineWeb runs: kept HellaSwag, ARC-Easy, PIQA, SciQ; dropped LAMBADA (SNR 8.5), Winogrande (rho -0.126), COPA (rho 0.252, non-randomness 1.4).
7. **Transfer across scale**: does the small winner win big? DCLM Pearson r 0.838 / 0.956 / 0.982 (400M, 1B, 3B against 7B); DataDecide about 80% of pairs (150M against 1B); extractor ranking flips between 1B-1x and 7B-1x; the right test scale depends on the target compute (repetition). Evidence, not proof.

## Opening
Last lesson: the pool, pages as rows, tokens, bits per byte. This lesson: the cdss.org contra-dance page, WET text against FineWeb's row: our WET pipeline removed it (duplicate lines), FineWeb kept it; on WARC 0 our pipeline removed 1,704 pages FineWeb kept and kept 312 FineWeb does not have. Reading pages cannot say which set trains better. At the end: run and read a dataset comparison, say "better", "worse" or "cannot tell" with its measure.

## Per section: worked instance, tempting wrong idea, check, recap
- 1: the three recipes table (pages, tokens, share read), the controlled experiment figure; wrong idea: "the pipeline that removes more junk / keeps more is better" (drop count is not quality); "compare whole datasets to their end" (that changes compute). Check: what does a run of each dataset to its end compare? 6ND = 5.76e16 FLOPs (calculation).
- 2: token strip of 37 tokens (bits each), 244.9 bits / 140 bytes = 1.749; whole set 1,295 documents, 3,501,480 bytes, bpb 1.380 (world, GPU bf16) and the CPU check. Same model on three sets 1.380 / 1.527 / 1.174: numbers of different sets are not compared. Why held out (0 overlaps). Wrong idea: "loss on clean text is neutral". Code: the bpb function.
- 3: share = p_right / sum p_i with p_i = exp(logprob_i / characters_i). Kept tests at seed 0 with chance: 0.2529 (0.25), 0.2571 (0.2502), 0.5017 (0.5), 0.3293 (0.25). Why not accuracy: one question flips only when the top answer changes; Winogrande, COPA accuracy flat; DCLM MMLU at 7B-1x 24 to 29. Honest: neither always separates better on sparrow (raw against WET pipeline: ARC-Easy accuracy 7.3 spreads, probability 2.4); the course uses probability as main, accuracy in Advanced.
- 4: three seeds, deviations, sd; the table of sds; what a seed changes (weights and which 34% of FineWeb rows are read). Check: predict whether 1.392 against 1.410 is a difference.
- 5: dot plot (world `metric` drawing) for C4; gap chart in spreads with the cannot-tell band; table of seven measures.
- 6: the rules' formulas with HellaSwag's numbers; curves HellaSwag against Winogrande accuracy; the table; honest note on SciQ's probability failing monotonicity (0.476).
- 7: DCLM bars, extractor flip; DataDecide; disputes in one aside.
- Summary: checklist for every later comparison; core ideas; terms; still broken: why did the WET pipeline remove the contra-dance page that FineWeb kept? Next: extraction (lesson 3).

## At scale boxes
1 FineWeb: 1.71B models on 28B tokens per decision, two models per variant on different subsets and seeds, over 70 models, about 80,000 H100 hours. 3 DataDecide: continuous measures equal or better proxies; MMLU predictable by probability, not accuracy. 4 DataDecide: 1B runs differ by up to 2%; FineWeb's final corpora within 0.84 points from one run each. 6 FineWeb2: 84 of 197 tasks kept over nine languages. 7 DCLM 1B-1x: 240 H100 hours per data point.

## Advanced
A1 how uncertain a 3-seed spread is (95% interval 0.52 to 6.3 times the estimate); A2 the three rules exactly, full table incl. per-character probability; A3 what a seed changes; A4 disputed points (likelihood against accuracy, single scale against extrapolation, the right scale for the target compute); A5 old: which stage buys what (root rd-s1 table and the Patel and Han study); A6 old: five checks before believing a published comparison, the predict, the study viewer (Nemotron-CC Table 5, DCLM Table 4 and others) (pretraining corpora pc-s5); A7 old: DCLM's benchmark (quality classifiers qc-s11): design, Table 4, Appendix N, testing your own filter; A8 old: a drop count is not a quality measure (root Pipeline lab, one WARC, M1 Pro, labels by Claude); A9 reproduce.

## Terms (where shown, named, defined)
data ablation (s1), recipe (s0, re-defined), sparrow (s0), fixed compute (s1), token / tokens seen (s1), epoch (s1), FLOPs 6ND (s1), held-out text (s2), reference set (s2), bits per byte (s2), cross-entropy / nats (s2 clause), C4, Wikipedia, FineWeb-Edu sets (s2), multiple-choice test, ending, chance (s3), probability of the right answer (s3), accuracy (s3), per character (s3), seed (s4), seed spread / sd (s4), signal (s5), cannot tell (s5), early-signal test (s6), monotonicity, Spearman rho, signal to noise, non-randomness (s6), decision accuracy (s7), Pearson r (s7), 1x Chinchilla scale (s7), WET text (s0, from lesson 1), trafilatura (s0 clause), FineWeb rows (s0).
