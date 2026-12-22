# src: Linear and logistic regression (lesson 1)

Page prefix `ll`, storage key `ll-tab`. Plan: `lesson_plan.md`. Figure ideas: `viz_ideas.md`.

- **Build**: `bash src/build.sh`: assembles `parts/`, the world's drawings (`../../src/world/world_draw.js`), maths, links and the printed code with its real output (`page_text.py`).
- **Numbers**: `CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 python -B compute.py` (torch, numpy, scikit-learn, CPU, inside `src/`, about 10 s) runs `build_it.py` block by block and writes `out/blocks.json`, `out/numbers.json` and `parts/22_js_ll_data.js`. `scaling_wine.py` writes `out/wine.json` (Advanced A5).
- **Figures**: `parts/23_js_ll_figs.js` (all of them; planes, plots and bars are the world's).
- **Checks** (repo root): `python -B <page>/src/check_numbers.py`, `node <page>/src/check_stages.mjs [shots dir]`, then `checkpage.sh`, `term_order.py`, `ledger.py check`, `verify_layout.mjs` (it reports only the buddy's `kb_index.json`, which a local file cannot fetch).

## Built as lesson 1 (2026-12-22)
- **Why**: Classical ML teaches linear models in one paragraph for a reader who knows them. This lesson starts from four times and a line by eye, and ends at what a line cannot do, which lessons 2 and 7 pick up.
- **Two problems**: minutes to solve (sections 1 to 6), urgent or not (7 to 11). The hand examples are the course's four times, eight messages and four cases; everything called "inbox" is the simulated one.
- **Start line 10 × length + 12**, not + 10: with + 10 the numbers 14 and 196 appear twice with different meanings.
- **Chosen for the lesson**: the three teams, their three yes-or-no clues and weights (section 10) are not in the world.
- **Letters**: x, w, b, y, ŷ, L, η, z, q, e; the error has no letter. Advanced uses q too.
- **Reading time** (after round 1): Reading 35 min, closed asides 7, Advanced 11.
- **Ledger**: 36 units from three pages (ids are `page:id`): Classical ML section 1 with the naive Bayes picture; feature scaling from Normalisation and initialisation; the output layer from Activation functions. Core 7, depth 26, owned 3 (the ravine on raw proline stays for lesson 8), fat 0.
- **Errors of the old pages fixed**: scikit-learn's `C` is deprecated since 1.10, now written with `alpha`, and its claim "with C = 1" reads as `alpha` = 1; "scaling helps convergence" now has a measured case and its limit.
- **Advanced**: closed form, Gaussian noise, R squared, polynomials, ridge and lasso; separable data; scikit-learn's penalty; naive Bayes; scaling methods, condition numbers and the corrected scikit-learn example; the output layer and softmax in four facts; how the numbers were made.

## Review round 1 (2026-12-22)
- **Section 2**: the normal equations are built from four rows, one per message, with their sum; why the 2 and the ÷ 4 may go; why the base first goes up.
- **Section 6**: one step that is too long (loss 78 to 4,148) and one that is short, then the steps with their step sizes. Subtracting the average and dividing by the standard deviation do different work (143 steps against 1).
- **Section 8**: the rule "score above 0", why no formula solves the equations, whose loss fell and whose rose, and why the hand-made model with one mistake is not better.
- **Section 10**: a table of weights, one row per team. **Section 4**: one message under two splits, and why ridge settles the split.
- **Corrected** (expert): Rosa did not become surer; the loss 0.469 belongs to a flat 18%, not to a flat "not urgent"; Math 1 calls it negative log loss; naive Bayes beat support vector machines on short sentiment texts only; "small units need large weights" was the wrong way round.
- **Moved into closed asides**: the best line in scaled units, reading the rule back from the weights, which alpha and what C is, 14.9 against 15.5.

## Review round 2 (2026-12-22)
- **Section 6** (the only one below 4): where the slope of -250 comes from; the one scaled step by hand, each slope exactly twice its own way to go, so a step size of 0.5 arrives in one step; why that is so. The row with only the average subtracted moved to Advanced A7.
- **Section 8**: a score column in the table of eight, Omar's score written out, the costs of four messages before, after one step and at the end as a table.
- **Smaller**: a weight of 2 as the example for the odds (7); Hugo and Omar quoted where they are used (9); output head and the border between two classes (10); why new × marks (11); conditions made exact in 1, 2 and 5.
- **Paid for** with closed asides: why the root is 7 and not 6, why a price on squares settles the split, how the four numbers of the product model were found.

## Review round 3 and polish (2026-12-22)
- **Section 6, use 2, explained anew**: how much slope does one unit of error in a number give? 1,500 for the weight and 2 for the base in words, 15 and 2 in tens, 2 and 2 scaled. The walk in scaled units, with the derivation of its numbers, is one closed aside.
- **Section 8**: why q - y holds for a sigmoid (softmax with the second score fixed at 0); why the base's column is q - y itself. **Section 10**: the border condition with three teams.

## The reviews (2026-12-22): four rounds and a last polish

Raw reports: `review/2026-12-22_*`. Rounds 3 and 4 read only the sections still open.

| Section (score out of 5) | Round 1 | Round 2 | Round 3 | Round 4 |
|---|---|---|---|---|
| Opening | 5 | 5 | | |
| 1 Linear regression | 5 | 5 | | |
| 2 Fitting the line | 3.5 | 4.5 | | |
| 3 Reading a weight | 5 | 5 | | |
| 4 Collinearity | 4.5 | 4.5 | | |
| 5 One-hot encoding | 4 | 4.5 | | |
| 6 Feature scaling | 3.5 | 3.5 | 3.5 | 4 |
| 7 Logistic regression | 4.5 | 4.5 | | |
| 8 Cross-entropy and its slope | 3.5 | 4 | 4 | |
| 9 Decision boundary | 4.5 | 4.5 | | |
| 10 Softmax regression | 4 | 4.5 | | |
| 11 Feature engineering | 4 | 4.5 | | |
| Build it | 4 | 4.5 | | |
| Summary | 4.5 | 5 | | |
| Interview | 4 | 4.5 | | |

| Round | What it changed |
|---|---|
| 1 | normal equations row by row (2), the step that is too long (6), who got surer and why a mistake came back (8), a weight table per team (10); six errors |
| 2 | the scaled step by hand (6), score column and table of costs (8); one small error in the summary |
| 3 | section 6, use 2, explained anew by the slope a number gives when it is 1 away; why q - y holds for a sigmoid (8) |
| 4 | the last polish: one false sentence in section 6 (dividing alone does not make the average square 1), why the unscaled walks are slower still, Omar's row as a list (8). No newcomer round followed it |
