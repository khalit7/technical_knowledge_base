# src: Maximum likelihood (lesson 13)

Ids `ml-` (Reading), `ma-`, `rd-`, `g-`, `cal-`, `stg-map` (Advanced, from lesson 12's page), shared classes `pz-`, storage key `maxlik-tab`. Plan: `lesson_plan.md`. Figure ideas: `viz_ideas.md`.

- **Build**: `bash src/build.sh`: `parts/`, the course's world scripts (`../../src/world`), maths as `$...$` and printed code in the new parts (`page_text.py`), LaTeX in the Advanced parts (`tex2mathml.mjs`), links (`{{text|url}}`).
- **Numbers**: `CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 python -B compute.py` (torch, numpy, CPU, about a minute; needs the course's trained weights) writes `out/numbers.json`, `out/blocks.json` (the printed code of `build_it.py` with its real output) and `parts/22_js_ml_data.js`. `grown.py` runs the grown model and splits the held-out stories by even and odd story number. `recompute.py` writes `expected.json` for the Advanced tab; `make_cal_data.py` writes its calibration data from `inputs/calibration.json` (`inputs/calib.py`).
- **Checks**: `python -B src/check_numbers.py` (every chain of arithmetic, the numbers, the claims, the printed code rerun); `node src/check_stages.mjs [shots dir]` (seven steppers, one still figure); `node src/check_adv.mjs [shots dir]` (the Advanced tab's figures against `expected.json`).

## Built as lesson 13 (2026-12-22)
- **Reading time** (audit_pages.mjs, 230 words a minute): Reading 35 min plus 5 closed (30 before the review); Advanced 15 plus 8; Further reading 2. Eight ideas and a build, one figure each. The aim was 25 to 35.
- **Advanced** holds lesson 12's sections A6 to A9 whole, as A1 to A4 with the same anchors (`rd-s6` to `rd-s9`, `g-*`), and one new section on why ln is the only smooth local proper loss (Bernardo, 1979). The model's bet is `q` there now and the true probability `p`, as in the course; a table translates the other letters.
- **Ledger**: 219 units from lesson 12's ledger (ids kept; `make_ledger.py` with `rekey.json`): core 1, depth 203, fat 14, owned 1, problems 0. Most stand in Advanced, so they are `depth`. The fat ones were read: headings and wind-up questions.
- **Choices**: the four words have exactly the habit's fractions on purpose, and section 3 says so and shows ten moments that do not. The likelihood with the knob is symmetrical (two of four words are sat). The overconfident model is made on purpose (scores divided by 0.7), so the fit had to land near 1.429; the page says so. Losses there are of one half of the stories (3.199, 2.944), not the world's 3.208 and 2.950 of all.
- **Old errors kept out**: ECE at T = 1.05 is 0.011.
- **Not taken over**: the course plan sends the root Gradient lab's Bernoulli curvature panel to lesson 13. It stays on the root as practice (this lesson does not teach curvature; A2 quotes 0.25 and 0.09 and links there); the lead decides.
- **After round 1 of the review** (2026-12-22): section 6 works the yes-or-no case and the number before its table, and shows the cancelling; section 7 follows one decay constant through 3 and 30 phrases (checked with PyTorch's weight_decay); section 5 writes the normal's formula; section 2 says why maximum likelihood is a fair choice; section 8 says how a model trained on minus ln can still claim too much. The grown model has no biases, so section 3's "average prediction equals the count" is stated only for a model with a bias.
- **After round 2** (2026-12-22): section 6 derives the sigmoid's slope from the two slopes already found; section 7 gives the decay constant in numbers first and names PyTorch's factor 2 for `F.mse_loss`; section 2's stepper has three models; a score is `z` everywhere. The printed output comes from PyTorch 2.15.0 and NumPy 2.5.5 (`check_numbers.py` checks the versions); `inputs/torch_2.14.1_excerpts.txt` and the three real models of A3 are from 2.14.1.

### Review rounds and scores (records in `review/`)
| Section (score out of 5) | Round 1 | Round 2 | Round 3 |
|---|---|---|---|
| Opening | 5 | 5 | |
| 1 Likelihood | 5 | 5 | |
| 2 Maximum likelihood | 5 | 4 | |
| 3 Counting | 4 | 4 | |
| 4 Proper loss | 4 | 4 | |
| 5 Noise model | 3 | 4 | 5 |
| 6 Prediction minus target | 3 | 3 | 4 |
| 7 Prior on the weights | 3 | 3 | 4 |
| 8 Calibration and temperature scaling | 4 | 4 | 4 |
| Build it | 3 | 4 | 4 |
| Summary | 4 | 5 | |
| Interview questions | 4 | 4 | |

Round 3 scored only the sections that had changed. Expert: four errors in round 1 (all fixed), none in rounds 2 and 3.

**Last polish after round 3**: section 6 shows both multiplications behind the sigmoid's slope and gives rounding as the reason for raw scores (z = 20 in 32 bits); section 7 names the slope arriving, tau squared = 3/30 and the factor 2 of `F.mse_loss`; section 8 calls 1/T `k` (also in the code) and gives the expected score, 16.50, against the score that came, 15.08; Build it says why the step is 0.05.
