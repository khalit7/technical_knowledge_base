# src: Overfitting and honest splits (lesson 2)

Page prefix `os`, storage key `os-tab`. Plan: `lesson_plan.md`. Figure ideas: `viz_ideas.md`.

- **Build**: `bash src/build.sh`: assembles `parts/`, the world's drawings (`../../src/world/world_draw.js`), maths, links and the printed code with its real output (`page_text.py`).
- **Numbers**: `CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 python -B compute.py` (numpy, scikit-learn, lightgbm, CPU, about 15 s) runs `build_it.py` block by block and writes `out/blocks.json`, `out/numbers.json` and `parts/22_js_os_data.js`.
- **Double descent** (Advanced A2 to A4): `double_descent.py` and `weak_features_dd.py`, copied from Regularisation with their inputs; data in `parts/31_js_dd.js` and `parts/32_js_wf.js`.
- **Figures**: `parts/23_js_os_figs.js` (all of them; plots and bars are the world's).
- **Checks** (repo root): `python -B <page>/src/check_numbers.py`, `node <page>/src/check_stages.mjs [shots dir]`, then `checkpage.sh`, `term_order.py`, `ledger.py check`, `verify_layout.mjs` (it reports only the buddy's `kb_index.json`, which a local file cannot fetch).

## Built as lesson 2 (2026-12-22)
- **Why**: no page taught this. The pieces lay in Regularisation (bias and variance, double descent), Classical ML ("Common mistakes") and one sentence of Normalisation.
- **Order**: the failure (1), its two faults (2), how to choose without fooling yourself (3, 4), what to do next (5), then the ways a held-out set lies (6 to 9).
- **200 inboxes, not the world's 12**, for sections 1 and 2: with 12 the lowest held-out error fell at 3 or 4 questions; with 200 it lies at 2 to 4, all within 0.003.
- **Words**: "mistakes" for the share of wrong answers; "error" was real minus guess in lesson 1, and section 1 says so. "Validation" and "test set" not before section 3.
- **Letters**: q the model's probability, p the true one. Nothing else outside the asides.
- **Chosen examples** (disclosed in Advanced A7): the fenced message, the message of section 2, the slow customer, seed 4 of Build it.
- **Ledger**: 30 entries from 59 units of three pages: core 7, depth 23, fat 0.

## Review round 1 (2026-12-22)
- **Section 1**: the shop's rule and its luck, before the first number that needs them; what 7.5%, 5.5% and 7 of 77 are; the shop's 15.7% is an average of 200 inboxes.
- **Section 7**: the remembering model described on its own; the worked customer reproduces (22.7 × 2.38 = 54.0). **Section 2**: the check in the aside reproduces; luck is not in the distances.
- **Build it**: seed 4 is no longer called typical; measured on 60 inboxes (`compute.py`, `sixty`).
- **Corrected** (expert): 294 papers (published version), Wild-Time's drops from its table 20 and not from its abstract, 3.2 points, KFold does not shuffle, the theorem on model size holds for random projections only, GSM1k's 8 is percentage points.

## Round 2 and polish (2026-12-22)
- **Section 2**: bias has one meaning everywhere, how far the average answer is from the truth; one tree can be far off all the same.
- **The best possible**: section 1 shows what the rule can expect (90.4%), sections 6 and 8 what it got; Advanced A7 has both for each.
- **Build it**: why the winner flatters less there, measured (`compute.py`, `flattery`): 0.95, 2.29, 1.32 and 2.85 points.
- **Sections 6 to 8**: what the rule itself finds (68 of 100), the 2.38 written out, 3.2 points before rounding.

## The reviews (2026-12-22): two rounds and a last polish
Raw reports: `review/2026-12-22_*`.

| Section (score out of 5) | Round 1 | Round 2 |
|---|---|---|
| Opening | 5 | 5 |
| 1 Overfitting and underfitting | 4 | 5 |
| 2 Bias and variance | 4 (aside 3) | 4 |
| 3 Three sets | 5 | 5 |
| 4 Cross-validation | 5 | 5 |
| 5 Learning curves | 4 | 4 |
| 6 Data leakage | 4 | 4 |
| 7 Group split | 4 (worked customer 3) | 4 |
| 8 Time split | 4 | 4 |
| 9 Benchmark contamination | 4 | 5 |
| Build it | 4 | 4 |
| Summary | 4 | 5 |
| Interview (closed) | 3 | 4 |

Reading time after the polish: Reading 32 min, closed asides 5, Advanced 12.

- **Sources read**: Patterns 2023, 10.1016/j.patter.2023.100804 (abstract) and arXiv 2207.07048, 2311.04850 (tables 2 and 4), 2405.00332 v4, 2504.20879 v2; 2211.14238 (table 20, appendix C.1); abstract of 1712.00409; the papers of A2 to A4 as quoted on the Regularisation page.
