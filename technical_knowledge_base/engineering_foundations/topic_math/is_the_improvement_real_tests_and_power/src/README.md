# src: Is the improvement real? Tests and power (lesson 17)

Ids `ts-` (Reading), `ta-`, `rd-`, `lab-` (Advanced and lab, from lesson 16's page), shared classes `pz-`, storage key `tests-tab`. Plan: `lesson_plan.md`. Figures: `viz_ideas.md`.

- **Build**: `bash src/build.sh`: `parts/`, the course's world scripts (`../../src/world`), maths as `$...$` and printed code in the new parts (`page_text.py`), LaTeX in `30_tab_adv_b.html` and the lab (`tex2mathml.mjs`), links (`{{text|url}}`).
- **Numbers**: `CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 python -B compute.py` (CPU, seconds; needs the course's saved losses and weights) writes `out/numbers.json`, `out/blocks.json` (the printed code of `build_it.py` with its real output) and `parts/22_js_ts_data.js`. `grown.py` reads the losses and counts hits. `recompute.py` writes `expected.json` and `parts/20_js_adv_data.js` for the Advanced tab and the lab, from `inputs/sims_*.json` (`sims.py`).
- **Checks**: `python -B src/check_numbers.py` (chains of arithmetic, numbers, claims, printed code rerun); `node src/check_stages.mjs [shots dir]` (ten steppers, one still figure); `node src/check_adv.mjs [shots dir]` (Advanced and lab against `expected.json`).

## Built as lesson 17 (2026-12-22)
- **Reading time** (audit_pages.mjs, 230 words a minute): Reading 35 min plus 10 closed; Advanced 10; lab 2; Further reading 2. Ten ideas, a build and the recap of Part 5; the limit is 35.
- **Ledger**: 105 units from lesson 16's ledger (ids kept; `make_ledger.py` with `rekey.json`), all `depth`, problems 0. None is fat.
- **Advanced** holds lesson 16's sections A7 to A9 whole, as A1 to A3 with the same anchors, and three short new sections. The lab is lesson 16's CI and test lab, whole, with power first; lesson 16 drops its copy and links here.
- **Choices**: the twenty words are the world's fixed sample, and they miss the real gain on purpose of the lesson. The one-sided p-value (0.040) is shown and refused. The real test uses the first 20 held-out stories, chosen because they come first, and the text gives the share of all 109 consecutive sets that find the gain. Twenty equal rivals and peeking use real gains with random signs. Tricks A and B are seeds 4 and 3 of the baseline.
- **Seeds**: the lesson treats the ten runs as independent (standard error 0.00135, interval ± 0.0031). They are not quite: runs with the same seed start from the same word vectors and, for the 128 hidden units both have, the same weights into them, `W1` (checked in the checkpoints, all five seeds; the 32 extra units, the output weights and the order of the examples differ). The two recipes' losses correlate at 0.91 over the five seeds. That probably makes the printed interval too wide, not too narrow: paired by seed it is ± 0.0012 (from the world's `grown_rival.gain_se`, 0.00043). The page says so and keeps the wider one, with only five pairs.

### Review rounds and scores (records in `review/`)
| Section (score out of 5) | Round 1 | Round 2 | Round 3 | Round 4 |
|---|---|---|---|---|
| Opening | 4 | 5 | | |
| 1 Null hypothesis and permutation test | 5 | 5 | | |
| 2 p-value | 5 | 5 | | |
| 3 Paired difference | 4 | 4 | 4 | |
| 4 Paired t-test and the interval | 4 | 4 | | |
| 5 Power and sample size | 4 | 3 to 4 | 3 | 4 |
| 6 Clustered pairs | 3 | 3 | 3 | 4 |
| 7 Many comparisons | 4 | 4 | | 4 |
| 8 Peeking | 5 | 5 | | |
| 9 McNemar's test | 4 | 5 | | |
| 10 Reading an ablation table | 4 | 4 | 4 | 4 |
| Build it | 3 | 4 | | |
| Summary | 4 | 4 | 5 | |
| Interview questions | 5 | (with the summary) | | |

Rounds 3 and 4 were targeted reads of the sections that had changed. The expert checked every round; the last read found one error (summary, card 10), fixed in the final polish.

- **Round 1**: how often each gain comes stands on the main line (section 5), the stories needed are worked out (section 6), seeds that share starting weights (section 10).
- **Round 2**: one calculation on section 6's main line; the working of 2,500 and 580 in asides.
- **Round 3**: a second figure in section 5 (0, 1.960 and 2.802 on one axis); "recipe" means only design and training, section 5's rule is "the formula"; section 7's 3.02 in an aside.
- **Final polish**: the answer of section 5 checked in units of the loss; Holm's three-test example, the 100-good-ideas example and accuracy on all words moved to asides to stay within 35 minutes. Dropped: that 100 words have more than 10^30 sign patterns.
