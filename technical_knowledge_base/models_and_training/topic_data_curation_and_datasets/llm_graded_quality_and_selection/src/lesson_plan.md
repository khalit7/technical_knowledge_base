# Lesson 8 plan: LLM-graded quality, perplexity and data selection

Written 2026-12-28 before any HTML and before the runs (dc-l8). Numbers marked RUN come from the runs below; nothing is
filled from memory.

## The experiment, decided before the runs
- **Pool**: the first pipeline without quality, on WET text (world recipe `first_wet`: stages 1 and 3 to 6, kept after
  MinHash): 208,398 pages, 294,037,036 sparrow tokens. WET text because it is the only text with finished recipe runs on
  28 December (the trafilatura recipes land overnight); said beside every comparison.
- **Keep rate**: every selector keeps the pages it ranks best until it holds 53,585,223 sparrow tokens, the size of the
  world's quality top 10% on WET text (`first_wet_q`, DCLM's fastText). That is 18.2% of the pool's tokens; sparrow's
  160M tokens read each recipe 2.99 times (said beside the table: every row of the contest repeats its pages about 3 times).
  Equal tokens, not equal pages: pages differ in length (fastText's 10% is 20,840 pages; random pages of the same size are
  38,260).
- **Rows** (all WET text, 160M tokens, sparrow 60,060,800 weights, seeds 0 and 1):
  1. random pages of the same size (world `first_wet_r`, 2 seeds): the baseline;
  2. DCLM's fastText top 10% (world `first_wet_q`, 2 seeds): lesson 7's selector (lesson 7 rebuilds its own; the world's
     is the one with runs);
  3. LLM-graded student, highest first (`l8_edu`, 2 seeds);
  4. perplexity, lowest first (`l8_ppl_low`, 2 seeds);
  5. perplexity, middle band (`l8_ppl_mid`, 2 seeds);
  6. DSIR toward Wikipedia (`l8_dsir`, 2 seeds).
  High perplexity is selected and described (what it keeps), not trained: the brief allows 8 runs and 2 seeds per row.
- **Measures**: main = bits per byte on C4, 100 domains, and accuracy on HellaSwag, ARC-Easy, PIQA, SciQ (chance 0.25,
  0.25, 0.5, 0.25 beside each). Contrasts: Wikipedia bits per byte (biased towards DSIR, whose target is Wikipedia
  articles, though never the reference articles themselves) and FineWeb-Edu bits per byte (biased towards the LLM-graded
  student, whose rubric is FineWeb-Edu's). Probability of the right answer: Advanced only.
- **Verdicts**: each row against random pages, per measure, gap / pooled spread of the two rows (each from its own 2
  seeds); under 3 is "cannot tell"; 2 seeds a side make a spread rough (a factor of about 2): said once.
- **Prediction written before the runs** (from facts_b 8.6): low perplexity loses to medium on tests (Ankner); fastText and
  the LLM student beat perplexity on tests (DCLM Table 4); bits per byte on C4 may favour random or low perplexity where tests
  disagree (Ankner's worse held-out perplexity); DSIR toward Wikipedia wins Wikipedia bits per byte by construction.

## Selectors, as run
1. **Labeller**: Qwen2.5-7B-Instruct (Apache-2.0, rev a09a3545), vLLM 0.35, card 1, greedy, FineWeb-Edu's prompt verbatim
   (HuggingFaceFW/fineweb-edu-classifier `utils/prompt.txt`, rev 284663cb), pages cut to their first 1,500 labeller
   tokens; 20,000 pool pages drawn at random (seed 0).
2. **Student**: frozen Snowflake-arctic-embed-m [CLS] vector (the body of FineWeb-Edu's classifier, frozen in its own
   training) + a head of FineWeb-Edu's shape, trained on 16,000 grades on the CPU; epoch picked on 2,000; F1 at score 3
   reported on the rest. Contrast: FineWeb-Edu's published classifier (trained on Llama-3-70B grades) on the same pages.
3. **Perplexity**: sparrow trained on FineWeb rows (world run `fineweb_s0`, its saved weights) reads the first 1,024 tokens
   of each page. It read 34% of FineWeb's rows once: a check measures whether pages it read score lower than pages it did
   not (same recipe, so same quality).
4. **DSIR**: p-lambda/dsir's hashed n-gram features (10,000 buckets, sha256, word-punct split, unigrams and bigrams, pages
   under 100 words not eligible), target = 2,177 Wikipedia articles not in the course's Wikipedia reference set, raw = the
   pool, Gumbel noise seed 0.
5. **Ensemble (no run)**: Nemotron-CC's rule on our pool: three scores (DCLM fastText, our student, FineWeb-Edu's
   classifier) each turned into 20 rank buckets of 5% of pages; a page's bucket is the maximum; how many pages each level
   holds, and how little the three top-5% sets overlap.
6. **LESS (no run)**: one short section, the old illustrative figure, LESS's published table.

## Core ideas (headings; the list in the opening and the summary)
1. **Data selection**: score every page, keep the best share. One question for every selector: which pages look like a
   target? (CS336's frame: generative score, classifier, importance ratio.) Worked: the pool, the keep rate, two pages.
2. **LLM grading with a rubric**: the prompt shown; grade-school framing and why; the labeller's grades on our pages
   (distribution, two pages with their justifications); a grader is a modelling choice (the jury; FinePDFs).
3. **Labeller and student**: why the labeller cannot read the whole crawl (measured pages per hour vs student pages per
   second); the student on frozen vectors; how well it copies (F1 at 3); what it keeps.
4. **Perplexity filtering**: one page read token by token by the reference model; perplexity = exp(mean loss); low,
   middle, high bands with a page from each; predict which band trains best, reveal Ankner; CCNet's head/tail judged on
   word vectors, not on trained models.
5. **Importance resampling (DSIR)**: the target's word-count features against the pool's; the log weight worked on one
   short page; Gumbel top-k; the length habit (a sum, not an average); quality only if the target is good.
6. **Gradient selection (LESS)**: what an example's gradient says about a target task; LESS's numbers; only for small
   fine-tuning sets (cost).
7. **Ensembles and buckets**: Nemotron-CC's maximum of three in 20 buckets; on our pool.
8. The contest (no new term): the table at fixed compute, verdicts against random, what each selector removed (pages,
   lengths, overlaps), what sparrow gained or lost.

That is 7 named ideas plus the comparison section.

## Opening
Where we are: lesson 7 trained a classifier (fastText) on a reference set and kept the pool pages most like it; on WET text
the world's DCLM classifier's top 10% trained a worse sparrow on C4 bits per byte than random pages of the same size, and a
better one on ARC-Easy. The problem: a classifier learns what its reference set looks like. Three other ways to choose: ask
a language model with a written rubric; let a model's surprise choose; match a target set's word statistics. Which wins at
the same keep rate? At the end: build each selector, run it on a pool, and judge it as lesson 2 teaches.

## Terms and symbols (shown, named, defined)
selector; keep rate; target set; raw pool; labeller; rubric; additive scale; student; frozen vectors (embedding); F1;
perplexity; reference model; head / middle / tail; importance weight; hashed n-gram bucket; Gumbel noise; gradient
feature; cosine; ensemble; bucket; level; and from earlier lessons: recipe, pool, WET text, sparrow, bits per byte,
accuracy, chance, seed, pooled spread, cannot tell, epoch, fastText, reference set.

## Advanced
A1 the old page's LLM-graded section (qc-s4 with qc-llmg and qc-nemo, the six-classifier table, numbers corrected: the
"10 times fewer tokens" sentence fixed to Matrix, 7.9x); A2 perplexity filters as the old page measured them (qc-s6 with
qc-qwen and its aside; the root's Quality lab q-s8 CCNet histogram text); A3 DSIR as the old page measured it (qc-s7 with
qc-dsir, correction box, asides); A4 influence and gradient selection (qc-s8, qc-grad, LESS steps, MATES); A5 selection for
small and large models (qc-s9 with the repetition calculator; the 16-epoch sentence corrected); A6 Nemotron-CC buckets
(root Quality lab q-s7); A7 the probability of the right answer for the contest's rows; A8 run details (seen-page check,
labeller speed, student training curve, DSIR settings); A9 newer LLM-graded scorers (Ask-LLM detail, Thrush et al.,
generative curation, Essential-Web).

## Still broken (next lesson's opening)
Every selector here keeps what looks like a target; some targets are the tests themselves. If the test questions are in the
pool, a selector that rewards test-like text can raise test scores by memory. Lesson 9, Decontamination: keeping the test out.
