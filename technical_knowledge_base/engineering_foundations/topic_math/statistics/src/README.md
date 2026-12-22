# src: Averages and error bars (lesson 16)

Page prefixes `er` (Reading figures and sections) and `pz` (lesson styles shared with lesson 12), `rd-`, `stg-` (the earlier page), storage key `stat-tab`. Plan: `lesson_plan.md`. Figure ideas: `viz_ideas.md`.

- **Build**: `bash src/build.sh`: `parts/`, the course's world scripts (`../../src/world`), maths written as `$...$` and printed code in the new parts (`page_text.py`), LaTeX of the earlier parts (`tex2mathml.mjs`), links (`{{text|url}}`).
- **Numbers of the lesson**: `CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 python -B compute.py` (torch, numpy, scipy, CPU, under half a minute; needs the course's trained weights) writes `out/numbers.json`, `out/blocks.json` (the printed code of `build_it.py` with its real output) and `parts/22_js_er_data.js`. `grown.py` gives the grown model's loss and story number for every held-out word. `cv_coverage.py` writes `out/cv.json` for section A13.
- **Numbers of the Advanced tab**: `sims.py`, `recompute.py`, `mk_stage.py`, `mk_data.py`, as described in the dated sections below.
- **Checks of the lesson**: `python -B src/check_numbers.py`; `node src/check_stages.mjs [shots dir]` (nine steppers, two still figures, the browser's 100 tests against compute.py's, five old anchors opening the Advanced tab).
- **Checks of the Advanced tab**: `node src/check_page.mjs`; `node src/check_adv_stages.mjs [shots dir]` (about two minutes).

## Rebuilt as lesson 16 (2026-12-22)
- **Why**: the earlier page ("Statistics for ML") assumed a reader who knew the subject and covered estimation, tests, Bayes and regression at once. This lesson uses only lessons 0 to 4 and 12, and one question: how far can you trust an average loss?
- **Reading time** (`audit_pages.mjs`, 230 words a minute): Reading 33 min plus 6 closed before, 35 plus 7 now (30 before review round 1). Advanced 30 plus 6 (new tab; 37 plus 6 before A7 to A9 left), Further reading 4.
- **Moved to Advanced, whole**: the overview (A0) and sections 1 to 12 and 14 (A1 to A13), with their anchors, figures and both 3D stages. New there: letters and population, log scales, correlation, moving average with bias correction, log-log lines.
- **Moved to lesson 17 (2026-12-22)**: A7, A8 and A9 (now its A1 to A3, same anchors) and the whole CI and test lab (now its Power lab), with their figures, data, checks and 108 ledger units. The numbers A10 to A13 did not change. `inputs/sims_grid.json` and its part of `sims.py` stay: A4 to A6 quote coverages from it (`mk_data.py` passes only the three the 100-intervals figure needs).
- **Ledger**: 504 units; units that now live only in Advanced are `depth`, with a note naming the section.
- **Two populations**: the lesson draws words from the toddler's habit (mean 1.658, sd 0.829); A0 to A13 from the model's own bet (0.832, 0.651). The Advanced tab says so first.
- **Errors of the earlier page fixed**: averages of two words take five values, not six; the naive cross-validation interval covers about 87% (three sets of 8,000 datasets: 86.9, 87.1, 86.5), 85.8% was one low draw; the unsupported aside on RLHF data selection is gone; McNemar's statistic is uncorrected here unless said otherwise, and the corrected form of Eval statistics is named; `recompute.out` was rerun and no longer lists double descent (`expected.json` unchanged); the empty section 13 is deleted; the box about "the old notes" now only states the numbers.
- **Coincidence to know**: the sd of the four fixed pairs' slopes (0.4146) equals the standard error of a test of 4 words. The page does not print it, and shows minibatch noise with random batches.

### Review round 1 (2026-12-22)
- **Section 9 and the interview**: the advice on batch size was wrong in general. Now: four times the batch gives nearly four times the progress while noise dominates (step size chosen anew), almost nothing above the critical batch size (McCandlish et al. 2018, eq. 2.7, with this page's two measured lengths; not trained here). Where one slope comes from, and the spread of the eight, are worked in full.
- **Section 7**: the recipe is five steps, done on two small stories and on the grown model's real sums; the shortcut by story averages (0.0077) and why it differs.
- **Section 4** ends with the recipe on the first test; sections 2, 3, 5 say where 33, 34 of 100, 1.96 and 0.952 come from; section 6 says why a sample may be resampled.
- **Errors fixed**: 271 losses above 14 are 0.06%; the t-interval on the model's bet at n = 30 covers 93.3% (enumerated), 92.7% was the simulation; the bet is after "cat dog cat"; the drawn shuffle has sd 0.180; Gosset, James-Stein and Cramer-Rao worded with their conditions; the remark on reinforcement learning has its source (Henderson et al. 2018, read).

### Review round 2 (2026-12-22)
- **Section 7**: the known formula rewritten into the table's form, and the reason for squaring story totals now in the main line.
- **Section 9, second half**: vector length and how the error was measured; the gradient noise scale (48,000; McCandlish et al., eq. 2.9) worked from squared lengths and kept apart from the critical batch size (found by training); why the progress formula has its form, and its conditions.
- **Smaller**: 29 of the normal curve removed from section 3; where 1.96 and 2.131 come from; roundings that now match by hand.

### Review round 3 (2026-12-22)
- **Section 9, second half**: the main line reaches the noise scale with this lesson's own rule only (38.6 times too long, so 38.6 x 38.6 times the batch); the derivation of 3.99 and 1.07, its conditions and the learning rate moved to a closed aside.
- **Section 7**: small stories at +2, +2 and -2, -2 (sum of squares not equal to n), the algebra in two steps, the reason for the totals before the table.
- **Section 5**: t explained by counting each test's own standard errors; block 2 of `build_it.py` prints 1.96 and 2.131.

### Review round 4 (2026-12-22)
- **Section 7**: the error of the average is the sum of the distances from the true mean (those from the sample's average add up to 0); the paragraph now goes error, totals, variances, squares, sample average as a stand-in.
- **Section 9, aside**: the cross term is 0 on average because the gradient is unbiased. **Summary**: even independent words would have to number about 870,000.

### Review rounds and scores (records in `review/`)
| Section (score out of 5) | Round 1 | Round 2 | Round 3 | Round 4 | Round 5 |
|---|---|---|---|---|---|
| Opening | 5 | 5 | 5 | | |
| 1 Histogram, median and quantiles | 5 | 5 | 5 | | |
| 2 Estimate and its sampling distribution | 4 | 5 | 5 | | |
| 3 Standard error | 4 | 4 | 5 | | |
| 4 Sample standard deviation | 4 | 4 | 4 | | |
| 5 Confidence interval | 4 | 4 | 4 | 4 | |
| 6 Bootstrap | 4 | 4 | 4 | | |
| 7 Clustered data | 3 | 3 | 3 | 3 | 4 |
| 8 Spread over seeds | 4 | 4 | 4 | | |
| 9 Minibatch noise | 3 | 3 | 3 | 5 (first half), 4 (second half) | |
| Build it | 4 | 4 | 4 | | |
| Summary | 5 | 5 | 5 | | 4 |
| Interview questions | (with the summary) | 4 | 4 | | |

Rounds 4 and 5 were targeted reads of the sections that had changed. The explain-back check ran in round 1 only. The expert's last read (round 5) found no errors.

**Last polish after round 5**: section 7 runs the two small stories first, with the reason beside the numbers, and the old formula after them as the comparison; the three counts of words stand side by side; 869,000 independent words and 18,400 stories (3.7 million words) are worked out there and only quoted in the summary. To stay within 35 minutes, the remark on 0.180 against 0.167 moved to that section's closed aside.

### Where the old sections went (to repoint links from other pages)
Links with an anchor still land, except those of A7 to A9 and the lab, which are on lesson 17's page: the anchors did not change. Only section numbers written in words are out of date. Bare numbers now mean the lesson's sections 1 to 9.

| Old section | Its subject | Now | Anchor | Taught from zero |
|---|---|---|---|---|
| (opening) | The idea in one picture, terms, one-screen table | A0 | `#rd-top`, `#rd-top2` | sections 2, 3, 5 |
| 1 | Estimators: bias, variance, MSE; entropy estimators | A1 | `#rd-s1`, `#rd-s1b` | section 2 (unbiased) |
| 2 | Maximum likelihood as an estimator | A2 | `#rd-s2` | lesson 13 will |
| 3 | Why n - 1 | A3 | `#rd-s3` | section 4 |
| 4 | Where the central limit theorem fails | A4 | `#rd-s4` | section 3; lesson 12 |
| 5 | Confidence intervals | A5 | `#rd-s5` | section 5 |
| 6 | The bootstrap | A6 | `#rd-s6`, `#rd-s6b` | section 6 |
| 7 | Tests, p-values, power, A/B, peeking | lesson 17, A1 | there: `#rd-s7`, `#rd-s7b` | lesson 17 |
| 8 | Which test: t, McNemar, permutation | lesson 17, A2 | there: `#rd-s8`, `#rd-s8b` | lesson 17 |
| 9 | Many tests at once | lesson 17, A3 | there: `#rd-s9` | lesson 17 |
| 10 | Bayesian estimation | A10 | `#rd-s10` | lesson 13 will |
| 11 | Regression as statistics | A11 | `#rd-s11` | |
| 12 | Concentration bounds | A12 | `#rd-s12` | section 3 (closed aside) |
| 13 | Pointer to Regularisation | deleted | none (nobody links to it) | Regularisation |
| 14 | Cross-validation | A13 | `#rd-s14` | |
| (lab tab) | CI and test lab | lesson 17, Power lab | there: `#t-lab` | lesson 17 |
| (notation) | Notation table | Notation | `#rd-not` | |

## The earlier page: sources and history (sections and tabs are named as they were then)
Source of the interactive HTML on the Notion page "Statistics for ML: estimation, bias and variance, bootstrap, hypothesis tests" (child of Topic: math).

Build: `sh build.sh` writes `../index.html`: parts `01_head`, `10_header`, `20_read_a` to `20_read_j` and `20_read_z` (Reading), `31_tab_lab`, `39_tab_more`, then every `*.js` in name order in its own `<script>` (`20_js_data.js` first), `99_js_tabs.js` last. LaTeX in `\( \)` and `\[ \]` becomes MathML through `html_utils/tex2mathml.mjs` (530 formulas).

Data, in order:
1. `sims.py` (run from `src/` with `uv run --no-project --with numpy==2.5.3 --with scipy==1.18.1 python sims.py`, threads capped at 2; about 3 minutes) writes seeded simulations to `inputs/sims_<part>.json`: `grid` (coverage, misses, width and power of z, t, percentile and BCa intervals; 6 populations x 7 sample sizes x 5,000 experiments x 999 resamples), `anim` (100 experiments for the Reading animation), `clt` (sampling distribution of the mean, 20,000 per cell), `boot` (one sample, its bootstrap and the truth), `entropy` (exact multinomial enumeration), `dd` (weak-features double descent, 1,000 training sets per p, four ridge strengths), `conc` (exact binomial tails), `peek` (optional stopping, 200,000 runs), `cv` (naive 10-fold CV interval coverage, 4,000 datasets).
2. `recompute.py` (same command) recomputes every number written on the page, recounts the animation's coverage, checks the double-descent run against Belkin, Hsu and Xu's Theorem 1, and writes `expected.json` (stdout in `recompute.out`).
3. `mk_stage.py` (stdlib, under a second; since 2026-11-07) writes `inputs/stage.json` for the two 3D stages from the sims inputs.
4. `mk_data.py` writes `parts/20_js_data.js` (window.SD) from the inputs, `stage.json` and `expected.json`.
5. From the repo root, `node technical_knowledge_base/engineering_foundations/topic_math/statistics/src/check_page.mjs` checks about 140 numbers written in the text, then at 390 px dark and 920 px light with reduced motion clicks every control (CLT populations and steps, every animation scenario and multiplier to step 100 with exact counts, bootstrap samples, every bounds n, ridge toggle, every lab population, n and method, every double-descent signal, ridge and p extreme) and compares the JavaScript's numbers with `expected.json`. Last run 2026-10-24: 594 checks, 0 fails (now also the new Reading figures: log-likelihood, power, posterior, ridge, permutation, and that every static figure draws). `sh html_utils/checkpage.sh` on the folder: fail=0, emdash 0, errbox 1, clipped 0.

Inputs (`inputs/`): the `sims_*.json` files; `belkin_hsu_xu_2020_theorem1.txt` (pdftotext excerpt of Theorem 1 and Corollary 1, arXiv 1903.07571v2); `asa_2016_pvalue_press_release_excerpt.txt` (the six principles, from the ASA's release PDF); `pytorch_v2.14.1_variance_excerpts.txt` (BatchNorm biased and unbiased variance, `torch.std` correction default).

Shape: `.claude/skills/explainer-page/page-kinds/topic-child.md`, following the root and probability pages' teaching pattern for a rusty reader (until 2026-10-24 each section followed a fixed question, words, formula, plain words, numbers, used-for pattern; see the rebuild notes below). Departure: the running example is the tiny model's sampled loss rather than a real model, because a known truth (entropy 0.832 nats) is what lets coverage, bias and power be measured; real model comparisons live on Eval statistics. Real things: seeded simulations computed in Python and reproduced, a published closed form (Theorem 1) reproduced independently, library source quoted at pinned versions.

## The 2026-10-24 rebuild to the teaching contract
**Shape.** Reading now opens with the core idea in one sentence and a hero figure (population, sampling distribution of the mean at n = 30, one sample's interval; `25_js_rd_fig.js`), "You need", the new terms and the one-screen table. Fourteen sections in the subject's order: estimators, maximum likelihood, n - 1, where the CLT fails, intervals, bootstrap, tests with power and A/B sample size, which test, many tests, Bayesian estimation, regression, bounds, model bias and variance with double descent, cross-validation. The rote per-section boxes (question, plain words, "used for") were folded into prose or cut; proofs, derivations, BCa formulas, generalisation bounds, the exact entropy table, BatchNorm's quote and the notation table are in closed `details.dp` blocks.

**Ownership.** Added what OWNERS gives this page and it lacked: MLE read as an estimator (invariance, curvature as the error bar, Cramér-Rao, with the coin and the 30-word sample), A/B sample size for two proportions (14,749 per arm for 10% to 11%), conjugate Beta priors with a prior toggle, and regression as statistics (SE and t-test of a slope, ridge as a Gaussian prior with a slider). Section 4 no longer re-teaches the LLN and CLT statement: it links Probability section 4 (rebuilt 2026-10-24) and keeps the error-bar numbers and the failure modes (skew, infinite variance, the CLT animation). Bias-variance for model choice is ml-fundamentals'; it does not carry the units yet, so section 13 keeps them.

**Visuals.** Inline before 5 (CLT, CI 100 intervals, bootstrap, bounds, double descent), 4 more in two lab tabs. Inline now 17 (audit count, SVGs over 120 x 80): added hero, estimator bias² + variance bars, log-likelihood against its parabola (n toggle), sum of squares against the centre, coin null distribution, power curves (n slider), McNemar table, permutation dot plot, Bonferroni/Holm/BH thresholds, conjugate posterior (prior toggle), ridge line (lambda slider), CV folds. Moved: the Double descent lab tab became Reading section 13's figure (all signals, ridge strengths, p slider, singular values); the old two-button inline copy was removed. The CI and test lab stays a tab (it spans six populations, seven n and four methods, used by sections 5 to 7). Animations no longer autoplay (template `21_js_rd_common.js`; `99_js_tabs.js` from the template, key `stat-tab`). No real image: nothing physical to show (statistics), so none was added.

**New numbers.** All derived in `recompute.py` (MLE, A/B, power at n = 10, 32, 100, regression, ridge, conjugate posteriors) and checked against the page by `check_page.mjs`; `mk_data.py` passes them as `SD.E` with the fixed examples `SD.ex`.

**Length.** Audit before: Reading 57 min core + 2 closed, lab tabs 4 min, visuals inline 5. After: Reading 46 min core + 13 closed, CI lab 1 min, Further reading 4 min, visuals inline 17. The audit counts every MathML token and the TeX annotation tex2mathml keeps inside each formula: of 10,490 core words about 6,975 are prose (about 30 min), 3,200 formula tokens and 320 script-written captions. Why this length: the page owns a whole subject of fourteen parts that eval, training and research pages lean on, three of them (MLE as an estimator, A/B power, regression and conjugacy) added here; everything cut was fat (wind-up questions, restatements, "in plain words" recaps, a mistakes list that repeated the core) or moved to closed blocks, and the basic CLT statement now lives on Probability.

**Ledger.** `src/ledger.json`: 504 units (502 drafted plus 2 for script-rendered tables): core 383, depth 68, fat 48, owned 5 (the LLN and CLT statement, at Probability). `python3 html_utils/ledger.py check`: problems 0.

2026-10-26 (final follow-up sweep): two stale section numbers for Probability for ML corrected: "You need" now names its sections 1, 3 and 5 (was 4, 6 and 12), and the weight-decay prior names section 9 (priors; was 11).

## 2026-10-26: model bias-variance and double descent handed to Regularisation
Khalid's ownership decision: Regularisation owns bias-variance for model choice and double descent; this page keeps estimator bias and variance (section 1). Section 13 is now one sentence and a link to Regularisation sections 1 and 8, which first absorbed everything it taught (the decomposition and its derivation, ensembles against boosting, Belkin et al., the weak-features run with its interactive card and singular values, which descent wins, more data hurting, the Yang et al. caveat) and the six double-descent papers of Further reading. The simulation (`sims.py` part dd), its checks (`recompute.py` section 11, `check_page.mjs`), `inputs/sims_dd.json`, the Theorem 1 excerpt and `26_js_rd_dd.js`/`32_js_dd.js` moved there (`weak_features_dd.py`, reproduced identically). `recompute.py` rerun: every remaining expected value unchanged; `20_js_data.js` regenerated, equal to the old one without `dd`. Ledger: 57 units relabelled `owned:models_and_training/topic_ml_fundamentals/regularisation` with keys present there. Reading 34 to 31 min core, 7 to 6 closed (audit_pages.mjs).

## 2026-11-07: split layout, two 3D stages, explained step lists, autoplay
Khalid's standing rules of 2026-11-06 (`teaching/teaching-contract.md` "Page layout", `visuals/mechanics.md`, `visuals/three-d.md`), with the Attention Is All You Need page's Fig. 3 scene as the style reference and Information theory and Calculus and optimisation as sibling examples. Nothing was re-condensed; per-step captions moved into step lists.
- **Templates** copied unchanged from `.claude/skills/explainer-page/build/templates/`: `02_split.html` (added to `build.sh` after `01_head`), `25_js_s3.js` (renderer v2), `21_js_rd_common.js` and `99_js_tabs.js` (storage key `stat-tab`).
- **Split layout**, Reading: the idea (Fig. 1 stage); section 1's three entropy estimators (bias² + variance bars; the vocabulary, darts and derivations before it stay full width); 2 (log-likelihood); 3 (sum of squares); 4 (CLT animation); 5 (CI animation); 6 (Fig. 6 stage; intervals, struggles, paired bootstrap and the depth block after it full width); 7 twice (null distribution; power, with A/B, peeking and the p-value box on its left); 8 twice (McNemar table; permutation dot plot); 9 (Bonferroni, Holm, BH); 10 (posterior); 11 (ridge); 12 (bounds); 14 (CV folds). Full width: "You need", new terms, the one-screen table, section 13 (a pointer), the notation block. Lab: notes left, controls, charts and table right. Further reading unchanged.
- **Two 3D stages** (`34_js_sc_0util.js` shared helpers: rows of bars, a front value axis with a histogram, the standard-error bracket, the truth marker), data from `mk_stage.py` (new, stdlib, under a second) via `SD.stage`:
  - `35_js_sc_hero.js`, Fig. 1 (replaces the static three-panel 2D hero): the population as one strip (widths the probabilities, heights the losses), the first eight seeded samples of 30 of `sims_anim.json` as rows of bars stacked in depth with dots flowing from the strip, their means landing on a value axis, the 20,000 means of `sims_clt.json` (n = 30) as a bell with the 0.119 standard error, then one sample (22 cat, 5 dog, 3 sat) and its t-interval (0.525, 1.024).
  - `36_js_sc_boot.js`, Fig. 6 (replaces the 2D bootstrap-against-truth histogram): the same picture with the sample in place of the population. One sample, six resamples drawn by `mk_stage.py` with `random.Random(2026)` (dots flow from each picked point; points never picked fade, multiplicities marked), their means on the axis, the 4,000 bootstrap means and the 20,000 fresh-sample means of `sims_boot.json` as orange glass behind them. Mode toggle: tiny model at n = 30 (0.122 against 0.119) and lognormal at n = 10 (0.208 against 0.696), each with its own step list; the stats readout (`24_js_rd_boot.js`) stays on the left.
  - The 40-bin histograms of a mean of 30 tiny-model losses alias against the lattice those means live on (spacing 1/30); `mk_stage.py` places each bin's count on its lattice value (bins are narrower than the spacing; a value on a bin edge split by float rounding is merged back; the first and last bins also hold `sims.py`'s clipped 0.5% tails). Recomputed standard deviations: 0.1222 (bootstrap, as `sims.py`) and 0.1187 (truth, 0.1189 in `sims.py`; the difference is the clipped tails).
- **Why depth helps here**: both stages are "many samples stacked in depth, each giving one estimate, landing on one axis at the front", which is the sampling distribution as a mechanism rather than a result; drawing the bootstrap the same way makes "the resample is to the sample what the sample is to the population" literal.
- **Kept 2D**, because they read best flat: the CLT and CI animations (histograms and intervals on a value axis), the estimator bars, log-likelihood, sum of squares, null distribution, power curves, McNemar table, permutation dot plot, multiple-testing thresholds, posterior, ridge line, bounds (log axes), CV folds and the lab. A paired-comparison stage (two rows of per-item results and their differences) was considered and not built: the page has no per-item paired data (only McNemar's 2 x 2 counts and eight illustrative differences), the table and the 256-pattern dot plot read in one glance, and Eval statistics owns paired comparisons on real models. A stage of models fitted on many training sets (bias and variance of a model) belongs to Regularisation, which owns it.
- **2D animations with step lists**: the CLT animation (`sx-clt-*`, one list per population, six items each) and the 100-intervals animation, which broke the long-replay rule (101 frames): it is now six explained stretches (0, 1, 10, 25, 50, 100 experiments; `sx-ci-*`, one list per population), each stretch playing its experiments frame by frame when stepped forward (a scrub or click jumps; none under reduced motion), with a faint band for the experiments still to run. Their caption carousels (`an-cap`) were removed; the live counters stay.
- **Checks**: `check_stages.mjs [shots dir]` (both stages and both animations play on view, step to the end with one list item per step in every mode, flows stop off screen, nothing moves under reduced motion, splits are two columns at 1400 px, the stages' sample means, left-out counts, standard errors and interval match `inputs/stage.json` and `expected.json`, every number the step lists quote is in them, and the CI counter at the end of each stretch is the number its list item quotes); `check_page.mjs` updated (CI stretches, Fig. 6 shots, no 2D hero): 451 checks, 0 fails.

| | Before (2026-11-06) | After |
|---|---|---|
| Reading core (230 words a minute, `audit_pages.mjs`) | 30.8 min | 35.2 min |
| Reading closed details | 5.9 min | 5.9 min |
| CI and test lab / Further reading | 1.5 / 3.8 min | unchanged |
| Visuals in Reading (audit) | 15 | 15 (two stages replace the 2D hero and bootstrap histogram) |

The four extra minutes are the step lists (hero 5, bootstrap 2 x 5, CLT 4 x 6, CI 3 x 6 items). The audit counts every mode's list, but a reader reads one per figure, so the read length grows by about two minutes; the lists carry the numbers the caption carousels used to show one at a time. Ledger: 504 units, core 339, depth 55, fat 48, owned 62; 3 units re-keyed to the new wording (138, 165, 167); `ledger.py check` problems 0.
