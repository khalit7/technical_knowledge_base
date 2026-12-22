# src: Rank, projections and least squares (lesson 7)

Page prefix `rk`, storage key `rk-tab`. Plan: `lesson_plan.md`. Figure ideas: `viz_ideas.md`.

- **Build**: `bash src/build.sh`: assembles `parts/`, the world's scripts (`../../src/world`), maths, links and the printed code with its real output (`page_text.py`).
- **Numbers**: `CUDA_VISIBLE_DEVICES="" python -B compute.py` (torch and numpy, CPU, inside `src/`) runs `puzzle.py`, `ranks.py` and `build_it.py` block by block and writes `out/blocks.json`, `out/numbers.json` and `parts/22_js_rk_data.js`. `grown.py` loads the course's trained matrices and stories. It needs the course's weights file; the page itself does not.
- **Figures**: `parts/32_js_sc_sheet.js` (three 3D stages: the sheet, the third column, the closest point), `parts/23_js_rk_figs.js` (strengths, normal equations, sliders, ridge).
- **Checks** (repo root): `python -B <page>/src/check_numbers.py`, `node <page>/src/check_stages.mjs [shots dir]`, then `checkpage.sh`, `term_order.py`, `ledger.py check`, `verify_layout.mjs` (it reports only the buddy's `kb_index.json`, which a local file cannot fetch; the published lessons show the same).

## Built as lesson 7 (2026-12-22)
- **Why**: the old linear algebra page taught this as four sections of a reference. Lesson 3 solved two equations for two weights; this lesson adds a third equation and follows what breaks.
- **Two problems, one picture**: the model's W with a wanted score list (sections 1 to 5), then a table of counts with measured seconds (6 and 7). A table in the opening sets them side by side.
- **Letters**: s wanted scores, y measured numbers, w fitted weights, α ridge strength (λ is kept for eigenvalues). The error has no letter.
- **3D**: a sheet in a room of three scores is the idea itself. In the last step of the first two stages the camera turns to the sheet's edge, because from the front a point beside the sheet looks as if it lay on it.
- **Reading time**: Reading 34 min, closed asides 8, Advanced 10.
- **Ledger**: 117 units inherited from the linear algebra page (sections 5, 6, 8, 9 of its ledger, which are sections 5 and 7 of the page as it stands now, and the matching lines on mistakes and interviews; ids kept): core 28, depth 75, owned by that page 5, fat 9. Two corrections: a computed matrix looks full rank from rounding only without a tolerance; ridge on the whole diagonal also prices the intercept.
- **Errors of the old page fixed**: ridge pricing the intercept, unstated there; least squares taught twice on two pages with the same data, now both ways in one section; no bare percentage for the digits lost by the normal equations.
- **Advanced**: basis and dimension, rank by elimination, null space and rank-nullity, the four subspaces, the softmax bottleneck, the projection as a matrix, Gram-Schmidt and QR, a straight line in three ways, what forming XᵀX costs, how the numbers were made.
- **Chosen for the lesson**: the stopwatch times and the long phrases, so that each step can be done on paper.

## Review round 1 (2026-12-22)
- **Section 3**: strengths are taught on [(1, 2), (2, 4)] and its rounded twin with 4.001 before the table of two million scores.
- **Section 7**: its centre is now a small table, the sum (multiplied by 15,201) against the difference (multiplied by 1), and the cause has two halves: a mix the data hardly settles, and an error to enlarge.
- **Build it**: the same two halves explain the bad fit with 140 places, in the main line. `compute.py` tests the second half: with an exactly linear target the same 140 rows need no ridge. It also chooses α on one half of the new places and judges on the other: 10 in all 30 draws.
- **Corrected** (expert): the cause above; rounding does not make a matrix full rank under the default tolerance; a layer does not project by itself; the one-line formula needs independent columns; errors add up to 0 only without ridge.
- **Reasons added**: full rank and the inverse, the dot product of a mix, the closest point in one sentence, why the normal equations can be solved, why ridge has one answer. The first two 3D figures got their labels apart.

## Review round 2 (2026-12-22)
- **Section 7**: the error comes first, then why the sum and the difference (the check on (1, 1) and (1, −1), moved up from the summary), then the word "factors", then a table with one stopwatch error of 3 seconds in phrase 2 (it moves the sum by 0.02 and the difference by 3).
- **Section 3**: what is special about the directions, two arrows to check on the matrix with 4.001, and low rank defined where it is first used.
- **Build it**: why 140 rows can leave mixes of 128 weights unsettled; "long" is measured against the best copy's own length, 5.89.
- **Small**: the dot product of a mix on numbers (4), multiplying into the bracket (5), two reasons in the interview answers.

## Review round 3 (2026-12-22)
- **Simplified, not added to.** Section 3 only reads strengths; what a strength is exactly sits in one closed aside (the mechanism is lesson 9's). Section 7 keeps the story's own errors, +1.5 and −1.5, and adds and subtracts two written-out equations; the vector form appears only in "What is still missing". This replaces round 2's order for that section.
- **Corrected** (expert): rows that give almost 0 in a mix make its factor small, not rows that are alike.

**Review (2026-12-22)**, four rounds and a final polish; raw reports in `review/2026-12-22_*`.

| Section (score out of 5) | Round 1 | Round 2 | Round 3 | Round 4 |
|---|---|---|---|---|
| Opening | 5 | 5 | 5 | 5 |
| 1 Span | 5 | 5 | 5 | 5 |
| 2 Independence | 5 | 5 | 5 | 5 |
| 3 Rank | 3 | 3 | 3 | 4 |
| 4 Projection | 4 | 4 | 5 | 5 |
| 5 Normal equations | 4 | 4 | 4 | 5 |
| 6 Least squares | 4 | 5 | 5 | 4 |
| 7 Ridge | 4 | 3 | 3 | 4 |
| Build it | 3 | 4 | 4 | 4 |
| Summary | 4 | 5 | 5 | 5 |
| Interview | 4 | 4 | 4 | 4 |

Expert: no wrong worked number in any round; two wrong sentences in round 1 and one in round 3 (all fixed), none in rounds 2 and 4.

**Final polish after round 4**: the sums of squares behind the two factors (7), what a strength measures in the main line (3), the wrong idea of section 4 compared with step 2's own try, the smallest factor named in Build it and its checks tied to α = 0, how a fact becomes a column (6), the link to lesson 4. No newcomer round followed this polish.
