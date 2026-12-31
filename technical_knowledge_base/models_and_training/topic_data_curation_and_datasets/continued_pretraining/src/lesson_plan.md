# Lesson 13 plan: Continued pretraining: adding a domain without forgetting

## The experiment (written before the runs, 2026-12-28 20:10)

**Question.** sparrow is finished (trained on web text). We keep training it on a domain it saw little of. What does it forget, how fast, and how much of its old data must come along to stop that?

**Base.** The world's run `fineweb_s0`: sparrow (60,060,800 weights) trained on FineWeb rows for 160M tokens (seed 0), AdamW peak 2e-3, warmup 2%, cosine to 2e-4. Its weights were saved (bf16); its optimizer state was not, so every continuation starts AdamW fresh. No new base run.

**New domains.**
- Strong shift: German pages of the pool. Lesson 4's language ID (fastText lid.176) on the trafilatura text of pool WARCs 0 to 40: top language German with probability at least 0.65; exact duplicates (same text) removed. 53,543 pages to train on (68.6M tokens), 1,278 held out (3.5 MB). sparrow's tokenizer was trained on English, so German costs more tokens per byte (about 2.3 bytes a token against about 4.2 for English): said on the page.
- Mild shift: English Wikipedia (20231101.en, shard 1 of 41, the file lesson 7 downloaded), whole articles in a seeded order, none equal to an article of the world's Wikipedia reference set (0 found). 31,075 articles, 32.0M tokens. Held out: the world's Wikipedia reference set (shard 0).

**Fixed compute.** Every arm: 30M tokens (915 steps of 32 x 1,024), the same base, the same model. Replay is compute-equivalent: a replay share r means r of the 30M tokens are FineWeb rows and 1 - r are new-domain tokens.

**Replay source.** FineWeb rows (the base's own data) in a new random order, excluding the general held-out rows. About a third of FineWeb rows were seen by the base (193,074 of 573,449), so replay is part repeated, part unseen, as in practice.

**Learning rate.** Re-warm: linear warmup over 2% of steps (18) to the base's own peak 2e-3, cosine to 2e-4. Variants: peak 6e-4 (cosine to 6e-5); no re-warm: constant 2e-4, the rate the base ended at.

**Measures** (at 6 points of each run, plus the base at step 0):
- Forgetting: bits per byte on C4, 100 domains (the course's main measure) and on 3.5 MB of FineWeb rows the base never saw (986 rows outside its 160M-token stream, never used as replay), rising from the base's value; the four kept tests' accuracy (chance beside each).
- Adaptation: bits per byte on the held-out German pages (strong) or the Wikipedia reference set (mild), falling from the base's value.
- Wikipedia and FineWeb-Edu bits per byte as contrasts (Wikipedia is the mild shift's own domain).

**Arms (10).** Strong shift: replay 0, 1, 5, 25% (seed 0); a second data seed on 0% and 5%; 0% without re-warm; 0% with peak 6e-4. Mild shift: replay 0 and 5% (seed 0). The seed changes the order of new pages, which replay rows and how they interleave; the starting weights are the same.

**Verdicts.** The course's noise floor: spread = max(pooled spread of the two arms compared, the reference seed spread: C4 0.0114, accuracy HellaSwag 0.0015, ARC-Easy 0.0041, PIQA 0.0033, SciQ 0.0053, Wikipedia 0.0139, FineWeb-Edu 0.0102). Differences under 3 spreads are "cannot tell". For the held-out web text and German sets there is no reference seed spread: use C4's floor (0.0114) and say so. Note that the reference spreads come from whole runs from scratch, which vary more than continuations from one base do, so the floor is conservative.

**Share of forgetting removed** = (forgetting at 0% - forgetting at r) / forgetting at 0%, forgetting measured on C4 at the end of the run.

**Predictions** (facts_b 13.6, Ibrahim et al.): German at 0% forgets a lot; 1 and 5% remove some, 25% most; Wikipedia forgets little and 5% removes most of it; replay barely slows adaptation; no re-warm forgets little and adapts little; the lower peak sits between.

**Run plan.** `src/runs/gpu_queue.sh` (lowest priority, 540 s free window), `cpt.py` holds of at most 23 minutes on card 1, about 3 minutes an arm.

## The lesson (written 2026-12-28, before the runs land)

**Opening.** Where we are: lesson 12 changed the mix near the end of one training run (annealing, mid-training) and every mix before trained from scratch. The problem: sparrow is finished (160M tokens of FineWeb rows). We want it to know German, which it saw almost none of. Show a real German page from the pool and what the finished sparrow does with an English prompt; then the question: if we just keep training it on German, what does it forget, and how much English must come along? At the end you can plan a continued-pretraining run: learning rate, replay share, what to measure.
Core ideas (7): 1 Continued pretraining, 2 Forgetting, 3 Adaptation (and the two axes), 4 Re-warming the learning rate, 5 Replay, 6 Shift strength, 7 Critical mixture ratio.

**1 Continued pretraining: training a finished model further on new data.** Defined; the same objective and all weights, a new run that starts from someone's finished checkpoint (usually without its optimizer state or its data). Told apart: from pretraining (random start), from mid-training (lesson 12: the same run's last stretch, lr falling to zero, the builder's own data), from fine-tuning (demonstrations, millions of tokens, behaviour; LLM training course, by title). Our setup in numbers: base = sparrow after 160M tokens of FineWeb rows; new data = 53,543 German pages (68.6M tokens) or 31,075 Wikipedia articles (32.0M); budget 30M tokens each. Visual: a timeline of the four stages with sparrow's numbers. Tempting wrong idea: "CPT is fine-tuning with more data" (fine-tuning changes format; CPT changes what the model knows, and its losses are what forgets). At scale: Olmo 3's long-context stage (50B tokens at 7B: 34% long documents, 66% midtraining data mixed back in).

**2 Forgetting: the old loss rises.** Defined (catastrophic forgetting): loss on the old data distribution rises while training on new data. Measured how: bits per byte on C4 (main measure) and on FineWeb rows the base never saw; accuracy of the four tests with chance. Worked instance: German, no replay, re-warmed: the curve at 7 points. When it happens (first sixth?). Samples: base vs after. Tempting wrong idea: forgetting means the facts are erased (it is the loss on old text rising; some returns quickly with a little old data: Advanced pointer, not claimed unless measured). Check: predict when the rise is biggest.

**3 Adaptation, and the two axes.** Defined: loss on held-out new-domain text falling. The plane: across, adaptation (fall in German bits per byte); up, forgetting (rise in C4 bits per byte). Every run is a point; the base is the origin; the ideal is far right and at zero height. Ibrahim et al.'s picture. This is the lesson's main visual, reused in 4 and 5.

**4 Re-warming the learning rate.** The base ended its cosine at 2e-4. Three arms on German, no replay: constant 2e-4 (no re-warm), re-warm to 6e-4, re-warm to 2e-3 (the base's peak), each cosine to a tenth. On the plane: lower peak = less adaptation and less forgetting. Ibrahim: constant at the old minimum still raised Pile loss 2.17 to 3.22 (re-warmed: 3.56), German 1.21 vs 1.11: most forgetting is the data. Slogan: the learning rate slides you along the trade; it does not escape it. Advanced: schedules that need no re-warm (A4).

**5 Replay.** Defined: a share of the old data mixed into the new; compute-equivalent (replay tokens replace new tokens; total fixed). The loop: draw r of the 30M tokens from FineWeb rows, 1 - r from German, shuffle whole documents together, train. Sparrow: 0, 1, 5, 25% on German (2 seeds on 0 and 5), 0 and 5% on Wikipedia. Share of forgetting removed. Ibrahim's: 1% 52%, 5% 71%, 25% 89% at 405M, German loss 1.11 to 1.12, 1.12, 1.16. Verdicts with the noise floor. Code shown: the stream function from cpt.py.

**6 Shift strength: why published shares disagree.** Mild (Wikipedia: English, near the base's data) vs strong (German). Base bits per byte on each tells how far the new domain is. Published shares: Bethune 1% (fine-tuning, mild), Ibrahim 5% weak / 25% strong, DeepSeek-Coder-V2 30% natural language, Zamba 60% in a decay phase (also an anneal), Olmo 3 long-context 66%. Explained by shift strength, model size, whether the stage is also an anneal. Pointer to the recipes tab.

**7 Critical mixture ratio.** Defined (Gu et al.): the largest domain share whose general loss ends within a tolerance of the base's (epsilon 0.05) while domain loss falls. Rises with size 29.8 to 47.8% (finance, 20B tokens). Sparrow's own reading with our 4 shares at a stated tolerance. Calculator (moved from the old page) as visual.

**Summary for later**, checklist (what to measure from step 0; re-warm; replay from the base's own data; pilots for the share), still open: the new data might be written by a model (lesson 14).

**Advanced:** A1 to A9 copied (src/README.md lists them), plus the run details (data, seeds, timings).
