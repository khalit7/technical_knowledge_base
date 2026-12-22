# src: Sampling, and gradients through randomness (lesson 19)

Ids `sg-` (Reading), `sa-`, `rd-s10`, `rd-smp-*`, `rd-s11`, `rd-rep*`, `vi-s5`, `vi-est-*` (Advanced; the last ones keep the anchors of the pages they come from), shared classes `pz-`, storage key `sampling-tab`. Plan: `lesson_plan.md`. Figure ideas: `viz_ideas.md`.

- **Build**: `bash src/build.sh`: `parts/`, the course's world scripts (`../../src/world`), maths as `$...$` and printed code in the new parts (`page_text.py`), LaTeX in the Advanced parts (`tex2mathml.mjs`), links (`{{text|url}}`).
- **Numbers**: `CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 python -B compute.py` (torch, numpy, CPU, under a minute; needs the course's trained weights) writes `out/numbers.json`, `out/blocks.json` (the printed code of `build_it.py` with its real output) and `parts/22_js_sg_data.js`. `grown.py` gives the grown model's scores after a few words. Every draw in sections 1 to 4 and 9 comes from the world's stream `rng(7)`; the figures redraw it in the browser.
- **Checks**: `python -B src/check_numbers.py` (arithmetic chains, numbers, claims, the printed code rerun); `node src/check_stages.mjs [shots dir]` (nine steppers, the browser's draws against `out/numbers.json`, the Advanced sampler and optimiser, anchors).

## Built as lesson 19 (2026-12-22)
- **Reading time** (audit_pages.mjs, 230 words a minute): Reading 35 min plus 10 closed (first draft: 32 plus 6); Advanced 13 plus 1; Further reading 2. Nine ideas with one figure each and a build; the sections on stacking, Gumbel noise and Markov chains are short on purpose. The limit is 35.
- **Advanced** holds lesson 12's A10 and A11 (as A1 and A3, model's probabilities `q` there now) and section 5 of the variational page (A4). New: Gumbel top-k and straight-through, importance weights in practice (best q, self-normalised, effective sample size), variances for many numbers and the wave where pathwise loses, an optimiser on x squared, Metropolis-Hastings with the walk's table. A4's variances are exact here (`compute.py`: 403,571 and 1,250 at 100 dimensions), where the variational page has simulated ones (403,466 and 1,256). A4 keeps the papers' letters (p the model, q the helper); the Letters table says so.
- **Ledger**: 101 units from two ledgers as they stood before the move (`make_ledger.py` reads them at commit 41e530770, `rekey.json`; the variational page's ids + 10000, field `source`): core 4, depth 85, fat 10, owned 2, problems 0. The fat ones were read: headings and wind-up questions. The two owned ones describe the variational page's ELBO widget, which stays there.
- **Choices**: the same random numbers give sat with Gumbel noise and cat by stacking, and the lesson says so. The baseline 0.090 helps little (0.260 to 0.235; all three scores together 0.1090 to 0.0914), so rewards 10, 10, 11 show what a baseline is for. The average reward is not called the best baseline (0.245 is, for the sum over the scores). "Score" always means z; the statistics word is named once. Gumbel-softmax's bias is stated with its size for each score at T = 1 (cat 5%, sat 7%, dog 39%).
- **Known**: `verify_layout.mjs` reports only the buddy's `kb_index.json` fetch on `file://`, as on every page opened from disk.
- **After round 1 of the review** (2026-12-22): section 7 keeps one comparison (2x against x squared times the noise), derives the slope of ln q for the mean step by step and ends on two conditions (is the draw a number, has the reward a slope there); 100 numbers and the cosine are only in Advanced A3, and the main line's example of a noisy pathwise slope is a steep sigmoid step (`compute.py`, key `step`; figure `sg-step` in an aside). Section 9 gives the reason of the acceptance rule first, keeps the toddler's walk apart from the built one and derives the factor 1.66. Section 4 opens with when it is needed; section 8 says why softening lifts sat's share. The summary has a decision table.
- **After round 2 of the review** (2026-12-22): sections 2 and 7 keep only the idea in the main line. Section 7's comparison is one sentence of reason and 5.5 against 2; the density, the slope of ln q and the 30 are in one aside, line by line. Section 2 states the softmax claim as a claim and says what the trick is for: each score is added to its own noise, so "the largest" is the only jump left. The test for reparameterisation is now "a number on a continuous scale, and a reward without jumps" (a thumb has a slope of 0 nearly everywhere, so "has a slope" let it pass). Section 9 no longer says that lesson 20 needs a walk. Section 3's rule for the variance has its own line, the algebra an aside; `exact` is explained before the code. A5's reason for "from any start" is the coupling bound, checked in `check_numbers.py`.
- **After round 3 of the review** (2026-12-22): section 5 runs its three steps on sat with numbers beside the words (0.0819 ÷ 0.0900 = 0.910, and back), with the slope of q(sat) from the opening's nudge. Section 7's step 5 says in the main line that the slope of ln q is the distance from the mean. Section 6's rule for a baseline is that it does not depend on the draw it is used for. Section 9 has an example of the need and one sentence on the toddler's walk; the check of its shares and the whole of 1.66 (the pair terms, the sum of powers) are asides. The summary says that its table is for slopes only. The rule in `exact` and the double role of 0.0819 moved to asides for the time limit.
- **Final polish after round 4** (2026-12-22, passed): section 7 says what q is for a number before the comparison, and why the score function is noisier there: it uses only how large the reward is at the draw, not how it changes. Tested on 4 million draws: adding 10 to the reward x squared takes its standard deviation from 5.5 to 14.5 and leaves the chain rule at 2; for the steep step the order turns round (0.58 against 1.78), so the sentence says "here". Section 9 offers the acceptance rule as something to try, with the check after it; the diffusion link moved to that section.

### Review rounds and scores (reports in `review/`)
| Section (score out of 5) | Round 1 | Round 2 | Round 3 | Round 4 |
|---|---|---|---|---|
| Opening | 4 | 5 | | |
| 1 Sampling | 5 | 5 | | |
| 2 Gumbel-max trick | 4 | 3 | 4 | |
| 3 Monte Carlo | 4 | 4 | | |
| 4 Importance sampling | 3 | 4 | | |
| 5 Score function | 4 | 4 | 4 | 4 |
| 6 Baseline | 4 | 5 | | |
| 7 Reparameterisation | 3 | 3 | 3.5 | 4 |
| 8 Gumbel-softmax | 3 | 4 | | |
| 9 Markov chains | 3 | 4 | 3.5 | 4 |
| Build it | 4 | 4 | | |
| Summary | 4 | 5 | 4.5 | |
| Interview | 3 | 4 | | |

Expert, round 1: three errors, all outside the main results (all fixed), six doubtful points (all taken).

Expert, round 2: no arithmetic error; three errors in wording (one of them, that lesson 20 needs a walk, came from the round 1 fix list) and four doubtful points, all taken.

Round 3 read only sections 2, 5, 7, 9 and the summary. Expert, round 3: no arithmetic error; one wrong sentence (the baseline rule in section 6) and two doubtful points, all taken.

Round 4 read sections 5, 7 and 9: passed. Expert, round 4: no error, three doubtful points, all taken in the polish.
