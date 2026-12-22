# src: Derivatives and gradients (lesson 4)

Page prefix `dg`, storage key `dg-tab`. Plan: `lesson_plan.md`. Figure ideas: `viz_ideas.md`.

- **Build**: `bash src/build.sh`: assembles `parts/`, the world's scripts (`../../src/world`), maths written as `$...$` or `<p class="dg-eq">` (`expand.py` sets single letters in italics), stacked fractions (`[[top//bottom]]`), links (`{{text|url}}`) and the printed code (`insert_code.py`).
- **Numbers**: `CUDA_VISIBLE_DEVICES="" python -B compute.py` (torch, numpy and sympy, CPU, run inside `src/`) writes `out/numbers.json` and `parts/22_js_dg_data.js` (the errors of nudged slopes).
- **Printed code**: `build_it.py`, in six blocks; its output is `out/build_it.txt`. `grown.py` loads the grown model (seed 0, `../../src/world/README.md`) and the example "girl learned an important", "moral".
- **Checks** (repo root): `python -B <page>/src/check_numbers.py`, `node <page>/src/check_stages.mjs [shots dir]`, then `checkpage.sh`, `term_order.py`, `ledger.py check`, `verify_layout.mjs`.

## Built as lesson 4 (2026-12-22)
- **Why**: the old page (Calculus and optimisation for ML) began with a limit in general letters and stated q - y among four losses. This lesson starts from lesson 0's open question, why the slope of a score is q - y, and brings in each rule because the derivation needs it.
- **Reading time**: Reading 35 min, closed asides 6, Advanced 10, Further reading 1 (32 before review round 1). Nine ideas and a build; every lesson of Parts 2 to 4 uses the chain rule, the gradient and the linear approximation.
- **Ledger**: 70 units: core 31, depth 31, owned 5, fat 3 (each with its reason). They cover the old page's sections 1, 2, 3 and 5 (units 21 to 98 and 114 to 162) and panel 1 of the Gradient lab (root units 955, 956, 959, 996, 997). Contour, the curly ∂ and ∇ were "fat" in the old ledger, as known to an expert; here they are core. Section 4 (Taylor, curvature) is left for lesson 10.
- **Advanced**: quotient rule, sigmoid, tanh, softplus; the other losses with prediction minus target; least squares; the way through the softmax's own slopes; the remainder; steepest under another length; gradient checks in practice; what PyTorch returns at corners.
- **Conventions**: squared error on a sigmoid is 203 times smaller than cross-entropy at z = -6 without the half (as on Loss functions) and 405 times with it; the page gives both. The chain rule's example is 3w - 1 and not 3w - 4, because at w = 2 the latter gives the wrong method the right answer.
- **Sources**: CS231n's notes for relative errors; PyTorch's autograd notes for corners, and PyTorch 2.15.0 run here for the values.

## Review round 1 (2026-12-22)
- **ln's slope** is now derived as w squared was: a table of nudges at 2 and 4, then one step per line. The slope of a power is written once for any base b.
- **Section 6** sets the slope for sat's probability (-11.107) beside the slope for its score (-0.910), and says that a weight further back reaches the loss by many routes whose slopes add up (lesson 5).
- **Section 7** shows the overshoot on the world's eight examples: one update from W with a step of 0, 0.5, 1.5, 3 and 5 gives 1.628, 1.409, 1.224, 1.545 and 2.318 (`check_numbers.py` recomputes them).
- **Section 8** multiplies out the two-sided nudge; **Build it** prints the grown model's prediction and loss, so `grown.py` only loads tables, runs PyTorch and picks the twelve places.
- **Conditions added** (expert): a valley when columns of X depend on each other, division by the batch size, saddles, softmax only for slopes that add up to 0, the plain formula for the 32-bit error.
- The negative power moved to a closed aside: the main line never uses it.

## Review round 2 (2026-12-22)
- **Section 8**: the recipe is a list with a pass mark, a relative difference below 0.0000001 (CS231n's "good"), the same in Advanced and the interview answer; the twelve grown weights reach 4e-9. 0.00001 is the best nudge, 0.0000001 still accurate enough (error 4e-10), which section 9's two-step list uses near a corner.
- **Corrected**: the eight-example loss is back at its start at a step of 3.24; a weight before the last table has at least one route through each of the 2,000 scores (a number in E has one for every pair of unit and score); any positive base.
- **Section 6**: q(1 - q) derived in a closed aside. **Section 5**: the turn from the map to the weights is in the main line.

## Review round 3 (2026-12-22)
- **Pass rule** (measured in `check_numbers.py`): relative difference below 0.0000001; a slope below about 0.01 can miss that through rounding alone, then the difference itself below 0.000000001; at section 9's smaller nudge of 0.0000001, a difference below 0.0000001. The twelve places are unchanged and are drawn at random where slopes are mostly large enough to test (W2: the rows of the three likeliest words and the true one).
- **Section 3** stands alone: why e's number is 1 is worked with 1.01005; why base 2 gives ln 2 is a worked chain at the end of section 4.
- **Build it**: the grown model comes in two steps, prediction then check; `build_it.py` has six blocks.

## Review round 4 and final polish (2026-12-22)
The reports as written (cold reader, checker of the reader's explanations, expert) are in `review/`.

| Round | Cold reader's scores, "could I follow?" (1 to 5) | Checker | Expert |
|---|---|---|---|
| 1 | 3 to 5; at 3: section 3, sections 8 and Build it, interview | `review/2026-12-22_checker_v1.md` | errors, fixed |
| 2 | 3 to 5; at 3: section 8 | `review/2026-12-22_checker_v2.md` | errors, fixed |
| 3 | 3 to 5; at 3: section 3, section 8 with Build it | `review/2026-12-22_checker_v3.md` | errors, fixed |
| 4 | 4 or 5 everywhere: passed | no explanation contradicts the lesson | one error of wording, fixed |

- **Polish**: what a two-sided nudge leaves over comes from the bend changing along the curve; slope in a direction = 6.325 × cosine as a formula; a power of a power before 2 to the w; the pass rule says what to do with a slope smaller than the mark; a dead relu needs a change in `E`.
