# src: Probability from zero (lesson 12)

Page prefix `pz` (Reading), `rd-`, `stg-`, `dx-` (the earlier page), storage key `prob-tab`. Plan: `lesson_plan.md`. Figure ideas: `viz_ideas.md`.

- **Build**: `bash src/build.sh`: `parts/`, the course's world scripts (`../../src/world`), maths written as `$...$` and printed code in the new parts (`page_text.py`), LaTeX of the earlier parts (`tex2mathml.mjs`), links (`{{text|url}}`).
- **Numbers**: `CUDA_VISIBLE_DEVICES="" python -B compute.py` (torch, numpy, CPU; needs the course's trained weights) writes `out/numbers.json`, `out/blocks.json` (the printed code of `build_it.py` with its real output) and `parts/22_js_pz_data.js`. `grown.py` runs the grown model on all held-out words.
- **Checks of the lesson**: `python -B src/check_numbers.py`; `node src/check_stages.mjs [shots dir]` (eight steppers, five still figures, the browser's random stream against compute.py's, five old anchors opening the Advanced tab).
- **Checks of the Advanced tab**: `node src/check_page.mjs` and `node src/check_adv_stages.mjs [shots dir]` (the earlier page's checks, opening that tab first; the second takes about two minutes).

## Rebuilt as lesson 12 (2026-12-22)
- **Why**: the earlier page assumed a reader who knew probability and opened with densities, MLE and calibration. This lesson starts from lesson 0's open question (0.665 for cat, then sat came) and uses only lessons 0 to 4.
- **Reading time** (audit_pages.mjs, 230 words a minute): Reading 32 min plus 16 closed before, 35 plus 6 now. Eleven ideas and a build; Parts 5 to 7 use all of them. Advanced 35 plus 16 (new tab), 23 plus 9 after A6 to A9 moved, 19 plus 8 since A10 and A11 moved too (2026-12-22), Distribution explorer 2, Further reading 5.
- **Moved to Advanced, whole**: the twelve sections, now A1 to A12 with their old anchors, each with a line naming the lesson sections it extends or the lesson that will own it: A4 for 16; A6 to A9 for 13; A10, A11 for 19; A12 for 18; the reference block for 22. A table translates the letters (p there is the model's bet, q here).
- **A6 to A9 moved to lesson 13** (`../maximum_likelihood`, 2026-12-22), whole: there A1 is the old A6, A2 the old A7, A3 the old A8, A4 the old A9, with the same anchors. Here one link paragraph carries `rd-s6` to `rd-s9`, and A10 to A12 keep their numbers. With them went the coin, the temperature slider, the calibration lab, the MAP triangle, `calib.py`, `calibration.json`, `make_cal_data.py`, two torch excerpts, their part of `recompute.py` and their checks. `23_js_rd_coin.js` is now `23_js_rd_sampler.js`.
- **A10 and A11 moved to lesson 19** (`../sampling_and_gradients_through_randomness`, 2026-12-22): there A1 is the old A10 (`rd-s10`), A3 the old A11 (`rd-s11`), A2 holds importance sampling. Here one paragraph with the link carries both anchors. **A12 keeps its number and `rd-s12`**, because other pages quote it. With them went the two samplers, the two-path diagram, two input excerpts and part of the torch one, their part of `recompute.py`, their checks and four paper cards.
- **Ledger**: 591 units: core 74, depth 197, fat 50, owned 270, problems 0 (212 of the owned ones are on lesson 13, 57 on lesson 19, one on Loss functions). Units now in Advanced are `depth`, with a note naming the lesson. Eleven "fat" units (basics an expert knew) are core again, because the lesson teaches them. The other 50 were read again: headings, wind-up questions, navigation.
- **Errors of the earlier page fixed**: ECE at T = 1.05 is 0.011, not 0.012; the baseline that gives the least variance is 4 (variance 14), not the mean 2 (18); "exactly 0.95" for 1.96 is now "to four places"; 0.832 nats is also given in bits (1.201); the vLLM excerpt is v0.11.0, with a pointer to Sampling and Decoding for 0.35.0.
- **Choices**: the half-and-half split of the two phrases is a recording choice, and the page says so. p(sleepy | sat) and p(sat | sleepy) are both 3/4 by coincidence; a second prior (0.1, giving 0.25) separates them. Expected loss 1.658 is under the truth, 0.832 (Advanced) under the model's own bet.

### Review round 1 (2026-12-22)
- **Section 10 split** (the newcomer scored it 3, everything else 4 or 5): the bell with x = 0.02 put through its formula piece by piece; the central limit theorem as section 11, the eleventh core idea, with what is not normal. The four named distributions are a closed reference there, "draw a word with a uniform" stands in Build it, the two-dimensional normal and its clouds open A2.
- **Claims narrowed**: "prediction minus target" holds for BCE, cross-entropy, squared error and Poisson up to a constant, not for L1; the score function needs a differentiable density and a fixed range; loss plus penalty is MAP only for an NLL with a penalty on the weights alone, and lambda is 1/(2 n tau^2) for a mean loss; the uniform gives draws of any *other* distribution; probability 0 means never only for a list of outcomes.
- **Mood table in Build it**: cat and dog share equally what sat leaves, so that half of each mood gives the habit. Written as decimals, because 3/8 and 1/8 are section 8's joint probabilities.

### Review round 2 (2026-12-22)
- **Section 10**: the constant in four numbered steps (height 1, area 2.5066 for sigma 1, area 0.050132 for 0.02, divide), the half checked with strips in Build it (variance 1 with it, 0.5 without), the square and pi in a closed aside.
- **Sections 6, 7, 9, 11**: where lesson 1's product is approximate; an example before the definition of independent, and independent against "cannot both happen"; probability 0 by shrinking a stretch; the five averages of two losses with their probabilities, and why a finite variance.
- **Claims narrowed**: which losses fall out of "minus the log of the probability" (hinge does not); a Gaussian's natural parameter is mu / sigma^2; batch losses are near normal only for many, nearly independent words.

### Review rounds and scores (records in `review/`)
| Section (score out of 5) | Round 1 | Round 2 | Round 3 |
|---|---|---|---|
| Opening | 5 | 5 | |
| 1 Probability | 5 | 5 | |
| 2 Random variable | 5 | 5 | |
| 3 Expectation | 5 | 5 | |
| 4 Variance | 5 | 5 | |
| 5 Joint and marginal | 5 | 5 | |
| 6 Conditional | 4 | 4 | 5 |
| 7 Independence | 4 | 4 | 4 |
| 8 Bayes' rule | 5 | 5 | |
| 9 Density and integral | 4 | 4 | 5 |
| 10 Normal distribution | 3 | 3 | 4 |
| 11 Central limit theorem | (in 10) | 4 | 4 |
| What is not normal | (in 10) | 4 | (with 11) |
| Build it | 4 | 4 | 4 |
| Summary | 5 | 5 | |
| Interview questions | 4 | 4 | |

Round 3 scored only the sections that had changed. Expert: four claims too broad in round 1, two wording errors in round 2, one contradiction in wording in round 3; no wrong number in any round; all fixed.

**Last polish after round 3**: the area 2.506 and the variance 0.996 added up by hand from seven strips (10); the products behind 5/16 (11); where the reason for adding variances stands (7); "checked in code" in place of "checked by drawing", because densities use strips and the grown model is run; six narrower wordings of the expert.

### Where the old sections went (to repoint links from other pages)
Links with an anchor still land: the anchors did not change. Only the numbers written in words are out of date. Bare numbers now mean the lesson's own sections 1 to 11.

| Old section | Its subject | Now | Anchor | Taught from zero |
|---|---|---|---|---|
| 1 | Random variables and the three distributions | A1 | `#rd-s1` | sections 1, 2, 9 and 10; "What is not normal" (the named distributions) |
| 2 | The multivariate Gaussian | A2 | `#rd-s2` | section 10 for one dimension; lesson 20 will teach it |
| 3 | Expectation and variance | A3 | `#rd-s3` | sections 3 and 4; variances that add: section 7 |
| 4 | Law of large numbers and central limit theorem | A4 | `#rd-s4` | section 11; averages settling: sections 1 and 3; lesson 16 will teach the error bars |
| 5 | Conditioning, independence and Bayes' rule | A5 | `#rd-s5` | sections 5 to 8 |
| 6 | Softmax as a distribution, temperature | lesson 13, A1 | `#rd-s6` there; here, the link paragraph | no section here; softmax is taught in lessons 0 and 1 |
| 7 | From distribution to loss: maximum likelihood | lesson 13, A2 | `#rd-s7` there; here, the link paragraph | no section here; lesson 13 teaches it |
| 8 | Proper scoring rules and calibration | lesson 13, A3 | `#rd-s8` there; here, the link paragraph | section 1 names calibration; lesson 13 teaches it |
| 9 | Priors, MAP and the posterior | lesson 13, A4 | `#rd-s9` there; here, the link paragraph | section 8 for Bayes' rule; lesson 13 teaches MAP |
| 10 | Sampling: inverse CDF, Gumbel-max, Gumbel-softmax | lesson 19, A1 | `#rd-s10` there; here, the link paragraph | Build it draws a word with a uniform; lesson 19 teaches the rest |
| 11 | Reparameterisation; the score function (REINFORCE) | lesson 19, A3 | `#rd-s11` there; here, the link paragraph | no section here; lesson 19 teaches it |
| 12 | Log-probabilities and log-sum-exp | A12 | `#rd-s12` | no section here; lesson 18 teaches the float side |
| Opening ("in one screen") | the overview, new terms, the page in one table | Advanced, Overview | `#rd-top` | |
| Reference | formulas and where next | Advanced, Reference | `#rd-ref` | |
| Distribution explorer, Further reading | | the same tabs | `#t-dist`, `#t-more` | |

## The earlier page (now the Advanced tab)

The notes below are its history: what they say of the coin, temperature, calibration, the losses, MLE and MAP is now in `../maximum_likelihood`, and what they say of the samplers, Gumbel noise, importance weights and reparameterisation in `../sampling_and_gradients_through_randomness`.

Data, in order:
1. The calibration data moved to `../maximum_likelihood/src/` (`inputs/calib.py`, `make_cal_data.py`).
2. `python3 recompute.py` recomputes every number on the page (tiny model, Bayes and base rates, umbrella, moments, the bet at two temperatures, Monte Carlo errors, explorer defaults, and the numbers in `handoff_statistics.md`) into `expected.json` (stdout in `recompute.out`).
3. From the repo root, `node technical_knowledge_base/engineering_foundations/topic_math/probability/src/check_page.mjs` checks 40-odd numbers written in the text and then, at 390 px dark and 920 px light with reduced motion, compares the JavaScript's numbers with `expected.json` and clicks every control (base-rate sliders, Gaussian sliders, every distribution with every slider at its min and max, sample and reset buttons). Since 2026-10-24 it also steps the LLN/CLT stepper against `expected.json` (recompute.py ports the page's mulberry32 generator), and checks with normal motion that each animation plays once scrolled into view and under reduced motion that none moves (inverted on 2026-11-07 from the old never-autoplay check). Last run 2026-11-07: 474 checks, 0 fails (fewer than before because the coin now has 5 steps, not 13).
4. `node src/check_adv_stages.mjs [shots dir]` (from the repo root): every 3D stage and 2D animation plays on view, steps to its end with one list item per step, flows stop off screen, nothing moves under reduced motion, splits are two columns at 1400 px (Reading and Distribution explorer), and the numbers each stage exports (`PM_HERO`, `PM_MVN`, `PM_JOINT`, `PM_BAYES`) match `expected.json`. Last run 2026-11-07: problems 0. `sh html_utils/checkpage.sh` on the folder: fail=0, emdash 0, errbox 1, clipped 0.

Inputs (`inputs/`): `torch_2.14.1_excerpts.txt` (`Categorical.sample`).

Shape: `.claude/skills/explainer-page/page-kinds/topic-child.md`. Departure: the Reading is organised as fifteen numbered sections that can each be read alone, each with "the question", the words, the formula with every symbol defined, a plain-words reading, numbers on the tiny model or a small worked case, and "what it is used for in ML", following the root's teaching pattern for a rusty reader (Khalid's "rebuild it"), instead of a mechanism-by-mechanism layout. One before/after animation (the coin: MLE alone against the posterior, flip by flip, with running log loss), one two-method animation (inverse CDF against Gumbel-max on the tiny model), two inline interactives (base rates, covariance as a shape), two tabs (Distribution explorer; Calibration on real models).

## The 2026-10-24 rebuild to the teaching contract
What changed and why (`.claude/skills/explainer-page/teaching/teaching-contract.md`):
- **Order and scope.** Fifteen from-zero sections ("the question", plain words, "used for" on every one) became twelve sections in the order an ML engineer meets the ideas: distributions and densities, the multivariate Gaussian, expectation algebra, LLN and CLT, conditioning and Bayes, softmax and temperature, distribution to loss (MLE), proper scoring and calibration, priors (MAP and posterior), sampling, reparameterisation, log space. Ground an MSc already has (axioms, PMF definitions, moment definitions, the full distribution table, every loss derivation, the exponential-family derivation, the MLE derivations, the Gumbel-max proof, the score-function variance) moved into closed `details.dp` blocks; "the question" wind-ups and "in plain words" restatements were cut as fat.
- **Ownership per the 2026-10-24 brief.** New: LLN and CLT shown by simulation (section 4), softmax as a distribution and temperature (section 6), log-probabilities and log-sum-exp (section 12), Gumbel-softmax at the level of why. Linked, not taught: estimation, bias, intervals and where the CLT fails (Statistics), entropy and KL (Information theory), the ELBO and VAEs (Variational inference), decoding strategies (Sampling and Decoding; the top-p example is a closed block), float mechanics and the animated stable softmax (Numerical computing).
- **Top.** Core sentence, hero figure (scores, softmax bars, the loss on the true word, the CDF strip with u = 0.7), "You need", eight new terms; the old one-screen table is a closed reference block.
- **Visuals inline: 3 before, 10 after** (audit count). Added: hero, density-is-not-probability plot, LLN/CLT stepper, temperature slider, reparameterisation two-path diagram with variances to scale, log-sum-exp before/after table (HTML). Moved: the Calibration tab's reliability diagram, ECE/NLL curve and temperature slider into section 8 beside the proper-scoring claim (its provenance and three example positions in a closed block); the tab was removed. Kept: base-rate dots, Gaussian covariance slider, coin before/after, inverse CDF against Gumbel-max. The Distribution explorer stays a tab (a tool used by sections 1 and 7). New JS: `24_js_rd_new.js`.
- **No autoplay.** `21_js_rd_common.js` and `99_js_tabs.js` are the skill templates (storage key `prob-tab`); every animation waits on step 0.

## Length judgement
| | Before (audit 2026-10-23) | After (2026-10-24) |
|---|---|---|
| Reading, core | 78.3 min | 42.2 min |
| Reading, closed details | 1.2 min | 29.6 min |
| Distribution explorer | 5.3 min | 5.3 min |
| Calibration tab | 2.5 min | removed (into Reading) |
| Further reading | 4.6 min | 4.5 min |
| Visuals inline in Reading | 3 | 10 |

`audit_pages.mjs` counts every MathML token and the TeX annotation of each formula as words; about 4,000 of the 9,700 core "words" are formula tokens, so the prose is about 25 minutes plus the formulas. Why this length: the page owns twelve ideas that every later math, training and generative page leans on, each now as a claim, its numbers on the tiny model and a picture; what made the old page 78 minutes (from-zero definitions, five full loss derivations, proofs, restatements, mistakes repeating the sections) is closed or cut. Cutting further would remove core units (the ledger has 358).

## Knowledge ledger (`ledger.json`; `python3 html_utils/ledger.py check`: problems 0)
583 units: core 358, depth 165, fat 60 (headings, wind-up questions, plain-words restatements, the stale reading time, the removed tab card and nav; each fat unit has a `note`). 570 were drafted by `ledger.py init` from the old page; 13 were added by hand for the new visuals and sections (section "added in the 2026-10-24 rebuild"), with keys written into static captions where the numbers are drawn by script. No unit is labelled `owned:`: everything not fat still lives on this page.

## Topic close (2026-10-24)
A closed block in section 3 now carries two results from the root's retired Practice drills that no child had: birthday collisions (0.5073 for 23 people; about 77,163 items for even odds of a collision among \(2^{32}\) ids) and the coupon collector (\(10 H_{10} = 29.29\) draws), both recomputed in Python at the close. Header: 42 min, plus 31 in closed details. Stale pointers to the root's old sections and to Numerical computing's old section 9 were updated.

## 2026-10-26: ownership of MLE, losses and the logit gradient
Khalid's decision: this page owns maximum likelihood as the recipe (a distribution gives a loss); Loss functions owns each loss and what the logit gradient means; Calculus owns the derivation steps. Section 7 keeps the recipe, the five-row table and the exponential-family reason; the squared-error-through-a-sigmoid sentence is now one sentence and a link to Loss functions (ledger unit 282 relabelled owned:). Further reading: Statistics no longer lists double descent (Regularisation owns it); quoted times updated. Reading unchanged.

## 2026-11-07: split layout, five 3D stages, explained step lists, autoplay
Khalid's standing rules of 2026-11-06 (`teaching/teaching-contract.md` "Page layout", `visuals/mechanics.md`, `visuals/three-d.md`), with the Attention Is All You Need page's Fig. 3 scene as the style reference and Information theory and Linear algebra as the sibling examples. Nothing was condensed; captions moved into step lists.
- **Templates** copied unchanged from `.claude/skills/explainer-page/build/templates/`: `02_split.html` (in `build.sh` after the head), `25_js_s3.js` (renderer v2), `21_js_rd_common.js`, `99_js_tabs.js` (storage key `prob-tab`).
- **Five 3D stages**, each driven by the page's own numbers and exporting them for the check (`recompute.py` writes the same values: `mvn3d`, `mvn3d_dens`, `mvn3d_maha_short`, `joint3d`, `bayes3d`, `map3d`; shared helpers in `26_js_sc_0util.js`):
  - `26_js_sc_hero.js`, Fig. 1 (replaces the static 2D hero): the tiny model's scores, softmax as a glass plate with flows into the bet (0.665, 0.245, 0.090), the loss column 2.408 on sat, the CDF strip with u = 0.7 landing on dog, the bet at T = 2.
  - `27_js_sc_mvn.js`, Fig. 2 (new, section 2): the density surface for rho = 0, 0.8, 0.95; the first 200 of the slider's seeded draws moved by L; the eigen-axes from above; two points 1.342 from the mean at Mahalanobis 1 (density 0.161) and 3 (0.003); det 0.0975 at rho = 0.95. The covariance slider stays below it as a widget.
  - `28_js_sc_joint.js`, Fig. 3 (new, section 5): the umbrella joint as four bars, marginals with flows, conditioning on the umbrella (0.632), independence lids at P(x) P(y) (0.114, 0.186, 0.266, 0.434).
  - `29_js_sc_bayes.js`, Fig. 4 (new, section 5): prior times likelihood (0.0095 against 0.0495) normalised by P(flag) = 0.059 to 0.161, then the same filter at a 20% base rate (0.826). The base-rate dots stay below it as a widget.
  - `30_js_sc_map.js`, Fig. 5 (new, section 9): the probability triangle; the likelihood of the bigram counts (cat 3, dog 1, sat 0) with the MLE on the edge, the Dirichlet(2, 2, 2) prior, the posterior Dirichlet(5, 3, 2) with the MAP (0.571, 0.286, 0.143), and the cost of "the sat": infinite, 1.946 at the MAP, 1.609 under the posterior mean (0.5, 0.3, 0.2). Each surface is scaled to the same peak height, as the step text says.
- **2D animations with step lists** (`RD.anim({..., list})`): LLN and CLT (`sx-clt`, 7 steps; its caption carousel and the caption's step numbers moved into the list); the coin (`sx-coin-bayes`, `sx-coin-mle`; its 13 frames grouped into 5 explained stretches, each playing its flips one by one, the long-replay rule); inverse CDF against Gumbel-max (`sx-smp-inv`, `sx-smp-gum`, 8 steps; the first three draws written out from `recompute.py`'s port of the seeded generator, `smp_first3`, `smp_err_cat`; a one-line live readout keeps the current frequencies). A mode toggle swaps the list and replays.
- **Split layout**, Reading: the idea (Fig. 1); section 1 opening (density figure); section 2 twice (Fig. 2; the covariance slider); section 4 (LLN/CLT); section 5 three times (Fig. 3 with the table, the three readings and independence; Fig. 4 with Bayes' rule; the base-rate dots); section 6 (temperature slider); section 7 (the five-row table, with the recipe and the exponential-family reason); section 8 (calibration lab with the definition, the model table and the reading of the bars); section 9 twice (Fig. 5; the coin); section 10 (samplers); section 11 (the two-path diagram); section 12 (the log-sum-exp before/after). Full width: "You need", new terms, the page-in-one-table block, the distribution tables, section 3, importance sampling, the chain rule and conditional independence, the three jobs of temperature, the spam-filter numbers and what MLE is, proper scoring, Gumbel-softmax and the exponential race, the reference. Distribution explorer: notes left, the controls and both panels right. Further reading unchanged.
- **Kept 2D**: the density plot, the temperature bars, the reliability diagram and ECE curve, the LLN/CLT chart, the coin posterior, the sampler bars, the reparameterisation diagram and the log-sum-exp table: one variable on an axis, curves and tables read best flat. A 3D likelihood surface over a Gaussian's (mu, sigma) was considered and not built: the triangle stage shows MLE and MAP together on the page's own counts.
- **Checks**: `check_stages.mjs` (new, adapted from Information theory's); `check_page.mjs` (coin stretches; autoplay inverted); `checkpage.sh`: tabs 3, emdash 0, errbox 1, clipped 0, fail=0; `ledger.py check`: problems 0.

| | Before (2026-11-07) | After |
|---|---|---|
| Reading core (230 words a minute) | 27.1 min (6,225 words) | 33.1 min (7,612) |
| Reading closed details | 16.1 min | 16.1 min |
| Distribution explorer / Further reading | 2.1 / 4.7 min | unchanged |
| Visuals in Reading (audit) | 10 | 14 (five stages; the 2D hero replaced) |

The six extra minutes are the eight step lists (each step says what its picture shows, with its numbers); about half of it is text the old caption carousels drew by script, which the audit could not count, and the sampler and coin each carry a second list for their other mode, counted though only one is shown at a time. Ledger: 591 units, core 364, depth 165, fat 61, owned 1; one unit re-keyed (572, the CLT spread, now in the step list) and eight added for the stages and step lists (section "added in the 2026-11-07 pass").
