# src: Vectors: length, angle and similarity (lesson 2)

Page prefix `vc`, storage key `vc-tab`. Plan: `lesson_plan.md`. Figure ideas: `viz_ideas.md`.

- **Build**: `bash src/build.sh`: assembles `parts/`, the world's scripts (`../../src/world`), maths written as `$...$` or `<p class="vc-eq">` (`expand.py` sets single letters in italics), stacked fractions (`[[top//bottom]]`), links (`{{text|url}}`) and the printed code (`insert_code.py`).
- **Numbers**: `CUDA_VISIBLE_DEVICES="" python -B compute.py` (torch and numpy, CPU, run inside `src/`) writes `out/numbers.json`, `out/build_it.txt` and `parts/22_js_rd_data.js`. It needs the world's trained tables (five seeds; `../../src/world/README.md`) and reads GPT-2's cosines from `../../linear_algebra/src/inputs/gpt2_la.json`.
- **Printed code**: `build_it.py`, in four blocks; its output is the real one. `word_table.py` loads the grown model's table.
- **Checks** (repo root): `python -B <page>/src/check_numbers.py`, `node <page>/src/check_stages.mjs [shots dir]`, then `checkpage.sh`, `term_order.py`, `ledger.py check`, `verify_layout.mjs`.

## Built as lesson 2 (2026-12-22)
- **Why**: the old course taught vectors as one section of Linear algebra for ML and assumed trigonometry. This lesson starts from a measured puzzle, that cat and dog's lists are alike and cat and sat's are not, and builds the measure.
- **Reading time**: Reading 30 min, closed asides 5, other tabs 7 (27, 6 and 6 in the first draft). Seven ideas at about three minutes each, plus the build; every later lesson uses dot products, lengths and angles.
- **Ledger**: 60 units: core 44, depth 14, owned 1, fat 1 (with its reason). They cover the old page's units 19 to 58 (vectors), 205 to 220 and 232 (vector norms), 481 to 483, 517 and 619 (uncentred embeddings). Those now live here, so lesson 9 can drop them from `linear_algebra`. Units 221 to 231 (matrix norms) stay with `linear_algebra`. Dropped from old unit 56: projection as attention reading values (attention pages own it).
- **Advanced**: the law of cosines proof, other notations, what makes a norm and why L1 gives zeros, small print of the cosine, GPT-2's cosine table with its baseline, how the numbers were made.
- **Wording kept careful**: cat and sat are "no closer than a random pair" (seed 0; the other seeds run from -0.055 to 0.265), never "unrelated"; the 2 over root d rule states its two conditions; the swap run is one word's result, with the other list scaled to cat's length (unscaled, sat's loss is 3.746, much of it from length); the cause of cat and dog's closeness is said as likely.
- **Next-word counts are not the whole cause**: big and small share 47% of their next words, the same as cat and cats, with cosines of 0.788 and 0.391. The page says so.
- **Sources**: abstracts read for Arditi et al. 2024 and Steck et al. 2024; the full text of Elhage et al. 2022 for "almost orthogonal" directions (exp(n) of them in n dimensions).

## Review round 1 (2026-12-22)
- **Errors corrected**: cat's first three numbers (typed by hand; now written by `expand.py` from `out/numbers.json` and checked); cosine and distance agree for any common length; which shape grows in the L1 argument; L2 shrinks the weights as a whole; the clip before `arccos`.
- **What the model does with its lists** is now in the opening: four lists side by side, 128 numbers, 2,000 scores. The lists belong to words it hears, lesson 0's rows to words it can say. The summary answers with the same split.
- **Section 7** shows coin tosses (4, 100, 10,000) before the rule; the proof that the total grows like root d stays in the aside.
- **Section 4** shows the identity on (1, 0), (3, 0) and the slanted (3, 4) before stating it. **Section 6** has one step per line, from section 2's three rules.
- **Swap run on all 1,999 other words** (`swap_all_words`): rank correlation of cosine and rise in loss -0.78; rise 0.02 to 0.12 above a cosine of 0.6, 0.12 to 0.97 between 0.2 and 0.4. "hey" is in the table and the main text.
- **Letters**: the two general vectors are u and v, as in the world's list; c is a plain number.

## Reviews
Raw reports: `review/`.

| Section (score out of 5) | Round 1 | Round 2 |
|---|---|---|
| Opening | 4 | 5 |
| 1 Vector | 5 | 5 |
| 2 Dot product | 5 | 5 |
| 3 Length | 5 | 5 |
| 4 Cosine similarity | 4 | 4 |
| 5 Unit vectors | 4 | 5 |
| 6 Projection | 4 | 4 |
| Build it | 4 | 5 |
| 7 Near-orthogonality | 3 | 4 |
| Summary, interview | 4 | 5 |

Expert: 5 errors in round 1 and 3 in round 2, all fixed. After round 2 a last polish: the coin tosses worked with 100 before any letters, and "typical" defined; where the slanted row's point comes from; why the right angle may be used to find *c*; an arrow may be moved; the average rise in loss by cosine; in the summary, what a score is taken between. No newcomer round followed this polish.
