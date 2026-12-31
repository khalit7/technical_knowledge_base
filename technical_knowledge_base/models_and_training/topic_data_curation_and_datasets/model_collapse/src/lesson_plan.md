# Lesson 15 plan: Model collapse: what training on model output really does

Written 2026-12-28 by dc-l15 before any sparrow run. Numbers marked (run) come from `runs/` after they ran; numbers marked (toy) from `toys/` (CPU, run 2026-12-28).

## Question
Lesson 14 trained sparrow on text a model wrote, once. The web now fills with model-written text, so the next models train on the output of the last ones. Does that make them worse, generation after generation, and under what conditions?

## Data and runs (plan fixed before running)
- **CPU toys** (`toys/`):
  - `gauss.py`: a normal distribution refit on its own N = 100 samples, 200 generations, 2,000 chains (seed 15); workflows replace, unbiased replace (divide by N - 1), accumulate, accumulate-subsample. Per generation: percentiles 10/50/90 of the sd, of the mean, of the tail mass P(|x| > 2) (real 4.55%) and P(|x| > 3) (real 0.27%); share of chains with sd under 0.5; chain 0's models for the figure. (toy, done)
  - `collapse_categorical.py`: the old page's toy (1,000 word types, Zipf 1.1, n = 2,000, 30 generations, four workflows, 50 seeds), rerun here: equal to the recorded output except one sixth-decimal digit. (toy, done)
- **sparrow generations** (`runs/`, card 1 under gpu1, owner dc-l15):
  - Generation 0: sparrow (the world's `train.py` unchanged) on `real0`, 24,039 FineWeb rows documents (20.0M tokens) drawn in a seeded order (seed 15) from the world's FineWeb rows tokens; 20M tokens = 610 steps (one epoch), seeds 0 and 1. A world checkpoint at this budget does not exist (all are 160M).
  - Sampling (`sample.py`): from scratch (each document starts after <|endoftext|>), plain softmax at temperature 1.0 (0.7 for one arm), no top-k or top-p, until <|endoftext|> or 1,024 tokens; 20M tokens per corpus.
  - Workflows, generation k = 1, 2, 3, each a fresh sparrow from scratch at seed 0:
    - replace (`rep_gk`): 20M tokens sampled from generation k - 1 only; generations 1 to 3.
    - accumulate (`acc_gk`): one epoch over real0 plus every earlier corpus: (k + 1) x 20M tokens, so compute grows; generations 1 and 2.
    - accumulate-subsample (`sub_gk`): the same growing pool, 20M tokens drawn from it (fixed compute); generations 1 to 3.
    - temperature 0.7 replace (`t07_gk`): generations 1 and 2.
    - Second seed (seed 1, same data) on replace and accumulate-subsample at generation 3, and on generation 0. 14 training runs.
  - Measures: (main) bits per byte on C4, 100 domains (the world's bench), plus the four tests' accuracy with chance beside (expected near chance at 20M tokens; reported, not used for verdicts unless they leave chance by 3 spreads); (this lesson's) on 2.0M tokens of held-out FineWeb rows (never trained on): bits per byte, **rare mass** = the model's average probability on the rare set (the 8,192 least used vocabulary entries in real0, 4.14% of real0's tokens, 4.27% of the held-out text's), bits per token at rare and at common positions. Per corpus: share of tokens from the rare set, distinct tokens used, document length.
  - Verdicts: NOISE FLOOR rule; the short budget's own seed spread from g0_s0/g0_s1 (and the two generation-3 pairs), never below the course floor (C4 0.0114). Under 3 spreads: cannot tell. Two seeds give a rough spread.
  - Prediction (from Gerstgrasser Table 2, Kazdan, Shumailov): replace's C4 bits per byte rises every generation and its rare mass falls first; accumulate stays near generation 0 (with more compute); accumulate-subsample rises a little and levels off; temperature 0.7 replace rises faster than 1.0.

## Core ideas (section headings; 8)
Opening: lesson 14's one round; the web's model-written share (Brooks et al.: over 5% of new English Wikipedia articles flagged, a lower bound; a vendor's detector-based estimate labelled as vendor; no peer-reviewed estimate for Common Crawl); the loop; the question. You need: lessons 2 and 14.
1. **Model collapse**: Shumailov et al.'s definition (early: tails lost; late: converges to a narrow distribution unlike the original), the generation loop; the word's drift (FinePhrase: single-round synthetic-only training; Dohmatob's strong collapse: scaling stalls with a fixed generator). Box: which meaning this lesson uses.
2. **Sampling error**: the Gaussian refit worked once (N = 100: fit mean and sd; draw; refit); chain 0 drawn; median sd 0.99 to 0.61 at generation 50 while tail mass beyond 3 falls 0.26% to 0.001%; the mean's median stays at 0. Why: each finite sample misses some spread; errors compound because nothing pulls the model back. Aside: why dividing by N - 1 does not save it (median still falls: 0.78 at 50).
3. **Tail loss**: rare items first; categorical toy (1,000 types, 2,000 words: 402 seen; replace keeps 120 at generation 10, median 64 at 30); formula (1 - p)^n; the rare set defined for sparrow (least used half of the vocabulary); slogan: "rare items vanish before averages move".
4. **Replace workflow**: Shumailov's experiment exactly (OPT-125m fine-tuned on wikitext2, 64-token blocks, 5-way beam search, all real data replaced each generation; setting B keeps 10%); what it does not show; then sparrow under replace, 3 generations (run).
5. **Accumulate and accumulate-subsample**: Gerstgrasser (accumulate stops the rise: 1.74 against 2.39 at iteration 4, but more data and steps); Kazdan (fixed compute: rises then plateaus); sparrow's three workflows on one axis, one table (run).
6. **Sampling temperature**: what temperature does to the distribution (one line); Gerstgrasser at 0.3: 9.85 against 2.91 at iteration 10; sparrow at 0.7 (run).
7. **Real data: count, not share**: Kazdan: count explains test loss better than proportion (R^2 0.59 against 0.34); scarce real data: some synthetic helps; plentiful: harms. Where sparrow sits.
8. **The theory dispute**: three results, three assumptions (Dohmatob: fixed imperfect generator, as little as 1% stalls scaling; Seddik et al.: a maximal synthetic amount below which collapse is avoided; Turgeman and Tirer: recursive Gaussian estimation with any fixed real share above zero stays consistent). Taught as assumptions, no winner.
End: checklist for a data team, "Summary for later" (numbered core ideas, table of workflows, terms), what is still open: data written to teach a model to answer (lesson 16, Post-training data I: instructions and answers).

## Tempting wrong ideas
- "AI trained on AI text collapses": the Nature setting replaces all real data, fine-tunes a 125M model, decodes with beam search.
- "Accumulate solves it": more data and more steps; at fixed compute it still rises, then plateaus.
- "Collapse shows in the average first": tails go first; the median mean stays put.
- "Any synthetic data causes collapse": lesson 14's single round from a strong generator is a different case (Kang et al. "empirically challenge"); the word drifted.
- "Lower temperature gives safer synthetic data": it narrows faster (Gerstgrasser 0.3).
- "Dividing by N - 1 fixes the bias": the median still falls.

## At scale boxes
- After section 5: frontier corpora keep their real data and add synthetic text in one round from a separate generator (Nemotron-CC v2.1, 93.6% synthetic by token count, derived from its card; FinePhrase); no published lab recipe retrains on only its own outputs.
- After section 8 or the opening: crawls after 2022 already hold model-written pages; no peer-reviewed estimate for Common Crawl; keeping older snapshots is cheap insurance.

## Advanced (t-adv)
A0 this lesson's depth: the sparrow run's details (sampling code, per-run table with all measures, tests near chance, corpus statistics), Gerstgrasser Table 2 in full (Llama-2 sizes, replace-multiple), Shumailov's three error sources, the Oct to Dec 2026 papers (Le; Srivastava's diversity measures that disagree; Metta; Sheen and Zhou), the "web share" numbers in detail (old page's 4.36% reading, vendor figure).
A1 the old page's section 7 (synthetic_data sy-s7, copied from HEAD with its visuals alive): Fig. 4 (stg-col), 7a with the categorical widget (sc-rank, sc-alive, sc-card), the survival calculator (sy-surv-card), 7d the experiment exactly with Shumailov's Figure 1 (img), 7e the bigram toy (sy-bg), 7f follow-ups and depth tables, "What a data team takes from this"; the "Not run here" note is kept with a line that lesson 15 now runs it.

## Terms (where defined)
model collapse, generation (of models), recursive training, synthetic data/model-written text, real data, sampling error, maximum likelihood fit, standard deviation, tail, tail mass, chain, word type, rare set, rare mass, replace, accumulate, accumulate-subsample, fixed compute, beam search, fine-tuning, temperature, strong model collapse, real-data count, real-data share. From earlier lessons (re-defined in a clause): sparrow, token, bits per byte, C4 100 domains, FineWeb rows, seed, seed spread, pooled spread, noise floor, cannot tell, accuracy, chance, epoch, recipe, rephrasing (lesson 14).
