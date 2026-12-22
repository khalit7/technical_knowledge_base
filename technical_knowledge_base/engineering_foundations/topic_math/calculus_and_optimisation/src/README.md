# src: Gradient descent: curvature and step size (lesson 10)

Page prefixes `gd` (the lesson), `rd-`, `stg-`, `lab-` (the earlier page), storage key `co-tab`. Plan: `lesson_plan.md`. Figure ideas: `viz_ideas.md`.

- **Build**: `bash src/build.sh`: `parts/`, the course's world scripts (`../../src/world`), maths written as `$...$` and printed code in the new parts (`page_text.py`), LaTeX of the earlier parts (`tex2mathml.mjs`), links (`{{text|url}}`). Reading times on the page come from `out/times.json`.
- **Numbers of the lesson**: `CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 python -B compute.py` (numpy, torch, CPU, about a minute; needs the course's trained weights) writes `out/numbers.json`, `out/blocks.json` (the printed code of `build_it.py` with its real output) and `parts/20_js_gd_data.js`. `compute.py grown` (about 25 minutes) writes `out/grown.json`: curvature, step tests and batches of the grown model. `compute.py crossing` (about 3 minutes) writes `out/crossing.json`: what happens above the grown model's limit. `grown.py` loads that model.
- **Numbers of the Advanced tab, the lab and the sharpness figure**: `recompute.py` (`uv run --no-project --with numpy --with sympy python recompute.py`, writes `numbers.json`, `recompute.out`); `inputs/lr_real.py` (the medical data), `inputs/eos.py`, `inputs/eos_extra.py` (sharpness runs, 1 min each); `mk_data.py` writes `parts/21_js_co_data.js` from `inputs/`.
- **Checks of the lesson**: `python -B src/check_numbers.py` (chains of arithmetic, about 165 statements against the numbers, printed code run again); `node src/check_stages.mjs [shots dir]` (three steppers, the sharpness figure, all tabs).
- **Checks of the Advanced tab and the lab**: `node src/check_adv_page.mjs`; `node src/check_adv_stages.mjs [shots dir]` (about three minutes).

## Rebuilt as lesson 10 (2026-12-22)
- **Why**: the earlier page took twelve subjects at once and assumed a reader who knew them. This lesson uses lessons 0 to 8 and one question: how large a step can training take?
- **Reading time** (`audit_pages.mjs`, 230 words a minute): Reading 32 min plus 11 closed before, 35 plus 9 now (29 plus 5 before review round 1). Advanced 30 plus 9 (new tab), Optimisation lab 1, Further reading 4.
- **Ledger**: 552 units: core 112, depth 277, fat 56, owned 107. Units that now live only in the Advanced tab are `depth`, with a note naming the section. Units 1 to 4, 9, 20, 488 and 529 became `fat` (title, tab names, remarks about the page). 23 units are new.
- **Lesson 4 owns** the derivative, the rules, the gradient and the slopes of the standard losses (old sections 1, 2, 3 and 5 of the first version); the text is gone here, A2 is a pointer. The secant and direction figures went with it.
- **Moved to lesson 11 when it was published (2026-12-22)**: A5 (Newton), A6 (quasi-Newton and the race), A8 (convexity), A9 (constraints) and their rows in A1's tables and A12. A7 (XGBoost) could move to Classical ML. A10 goes on from lesson 16.
- **Errors of the earlier page fixed**: the 203 times smaller slope of squared error is with the convention without the half (405 with it: the reference table names the convention); SGD's noise floors are not proportional to the step in our run, only the theory's bound is; the sharpness first passes the limit 10 at update 975 (825 was 9.81); weight decay equals a norm ball by KKT for convex losses, for networks only the stationary points match; the provenance note no longer names files that do not exist.
- **The strip of the sharpness figure** now shows updates 1,460 to 1,560 (the first burst: 0.020 to 0.050 and back). The old strip, 3,260 to 3,360, showed wobbles too small to see.
- **To know**: nudging the gradient of the grown model fails at the corners of relu (0.773 for a nudge of 0.00001, -0.469 for 0.000001, against 0.911), so its curvature is checked with three losses and a longer move, and with SciPy's Lanczos solver.

| Old section | Its subject | Now | Anchor | Taught from zero |
|---|---|---|---|---|
| Top, 1 | local models, Taylor | A1 | `#rd-one`, `#rd-tay` | sections 1, 2 (slopes: lesson 4) |
| 2 | slopes of the losses | lesson 4 (stub A2) | `#rd-loss` | lesson 4 |
| 3 | Hessian, critical points | A3 | `#rd-hess` | sections 4, 5 |
| 4 | step limit, rate, momentum | A4 | `#rd-gd` | sections 3, 5, 6, 7 |
| 5 | Newton | A5 | `#rd-newton` | lesson 11 |
| 6 | quasi-Newton, race | A6 | `#rd-qn` | lesson 11 |
| 7 | XGBoost's leaves | A7 | `#rd-xgb` | |
| 8 | convexity | A8 | `#rd-cvx` | lesson 11 |
| 9 | constraints | A9 | `#rd-lag` | lesson 11 |
| 10 | stochastic gradients | A10 | `#rd-sgd` | lesson 16 |
| 11 | deep landscapes, sharpness | A11; the figure is in section 9 | `#rd-land` | section 9 |
| 12 | which method, mistakes | A12 | `#rd-which` | |

### Review (2026-12-22), five rounds
Raw reports: `review/2026-12-22_coldread_v1.md` to `_v5.md`, `review/2026-12-22_expert_v1.md` to `_v5.md`.

| Round | Cold reader's scores, "could I follow?" (1 to 5) | Expert | What the round changed |
|---|---|---|---|
| 1 | 3 to 5; at 3: sections 2, 4, 5, 6, 8, interview | five errors, fixed | one place for what crossing the limit means; skipped steps written out |
| 2 | 3 to 5; at 3: section 5 (the bounce); section 8 at 3 to 4 | two errors, fixed | the bounce as measured jumps; section 8 reordered; the walk at 0.9 times also crosses the limit |
| 3 | targeted read (2, 4, 5, 8, 9, summary); at 3: sections 5, 8 | one old error, fixed | the bounce with section 3's factor; section 8 with one message and one caveat; the late first rise in section 9 explained |
| 4 | targeted read (4, 5, 8, 9, summary): 4, 3, 4, 3 to 4, 5 | none | one jump worked in four lines before the rule and the table; section 9's step 0.3 with fewer numbers |
| 5 | targeted read (5, 9, summary): 3, 3 to 4, 4 | three wordings, fixed | the average curvature defined before any number; the table of jumps, the settling and the story of step 0.3 in asides. |
| 6 | targeted read (5, 9, summary): 4, 4, 5: passed | one sentence in section 9, one doubtful wording, both fixed | the minus sign and why the factor also multiplies the slope, a clause each; the reason why the loss of step 0.3 does not rise at once back in the main line; published 2026-12-22 |

### Review round 1 (2026-12-22)
- **What crossing the limit means** now stands in one place (section 5, `#gd-cross`): an exact bowl explodes, the eight examples bounce because sat's q(1 - q) falls along the line of the jumps, a network spikes and may fall or run away. The core of the average-curvature argument moved from an aside into the main line. "Bends less further out" is claimed for that line only (elsewhere the curvature reaches 1.309).
- **Section 8's table** shows the average of the last ten losses, not the last one. The last one is luck: 2.505 at four times the limit, 3.04 with step 8.7, 2.47 with 8.8. New: 267 updates at 0.9 times the limit cover the same distance and reach 2.10; at 5 times the loss ends above its start, at 6 times it runs away.
- **Skipped steps** written out: W and its gradient, 1.040, the slope of the bowl, the inequality, v^T H v on (-1, 2), why the gradient is H w, ln 0.980, 1 / (1 - beta), why the Hessian is symmetric.
- **Errors fixed**: sign and 1/n of the influence of removing an example (A11); 0.23 and 0.27 is the best long-run pair, not the fastest for this count (0.21 and 0.38 needs 7); power iteration finds the curvature largest in size; meanings of beta, mu and lambda in the letters table; beta-smoothness; Adam.
- **Section 9** says what pushes the sharpness back (Damian et al. 2022) and that why it climbs is open (Cohen et al. say so).

### Review round 2
- **Section 5's bounce** is a followed calculation: five measured jumps of one walk (`numbers.json` `jumps`), slope, length, average curvature, slope on arrival. The argument with s, 2s and 2.5s is one sentence. A new aside goes from q(1 - q) = 0.25 to the curvature 0.97.
- **Section 8**: the row of the 4-times step is the run with exactly 8.78 (the earlier one had 8.7821 and other last losses, which is the point of "the end is luck"). Around 5 times the limit 10.978 and 11 survive 60 updates, 10.97 and 10.98 do not. The 267 updates at 0.9 times cross the limit too, because the curvature grows on the way (`crossing.json`, `curvature`).
- **Section 9**, step 0.3: the first drop of the sharpness is the dip every step size shows; the push back is the fall from 8.18 to 6.14 between updates 225 and 250. The valley picture stands for Damian et al.; it is quoted, not derived.
- **Advanced A4** now derives the square root in momentum's rate.

### Review round 3
- **Section 5's bounce** uses section 3's factor with the average curvature of a jump, 1 - 2.5 x average, in a table of consecutive jumps (`numbers.json` `jumps`, from 0.079 on), and the balance at 0.80 from both sides.
- **Section 8's experiment** has one message (the prediction holds) and one caveat; the costs of a far too large step and the walk at 0.9 times are asides.
- **Section 9**: `inputs/eos_early.py` measures the sharpness with Lanczos at chosen updates (`eos_early.json`). The estimates of `eos_out.json`, which draw the curve, lag when the sharpness changes fast: 5.42 instead of 5.64 at update 25 and 6.14 instead of 6.49 at update 250 (step 0.3), 9.49 instead of 9.74 at update 1,525 (step 0.2). The text uses the Lanczos values. The same script shows why the loss of step 0.3 first rises at update 224: the gradient along the steepest direction dies out while the sharpness is below the limit and grows again from update 110 on.

### Review round 4
- **Section 5's bounce**: one jump in four lines (after four jumps the slope is 0.079), then the rule, then the table. Checked: along the line of a jump the slope on arrival is the gradient's length to three digits. The jumps do not swing about the final size: from 0.7 beside the bottom they are 1.34, 1.25, 1.23, 1.22 long (`numbers.json` `jumps_from_outside`). From 1.0 or further the second jump is too short, then they grow to 1.22.
- **Section 5's wrong idea** is now that above the limit a walk always just bounces; the earlier one (one steep direction hardly matters) repeated the definition.
- **Section 9**: the reason for the late first rise stands in the main line, its measurements in an aside. `eos_early.py` also pushes the weights along the steepest direction at update 110: the first rise comes at update 178, 159 and 132 for a push of 0.000001, 0.0001 and 0.01, instead of 224.
- **Moved**: the pair 0.23 and 0.27 of section 7 to Advanced A4. **Dropped** as repetition: "flatter places" in section 9's ML box (A11 has it), "if the climb is gone, it was probably the step" (section 3).

### Review round 5
- **Section 5's bounce**: idea, definition of the average curvature, one worked jump, 0.80 = 2 / step. The further jumps and why the size settles are one aside.
- **Section 5's wrong idea** is refuted by the ravine and by section 8's model at 6 times its limit. The eight examples themselves never run away: with steps 5, 10 and 50 the loss stays between 2.5 and 33.5 (`numbers.json` `far_above`). The 1.309 stands in the aside only.
- **Section 9**: the main line says that a jump above the limit shows only when it is large enough. In the first three updates of step 0.3, above the limit, the part along the steepest direction is not small (0.33 to 0.58 of a gradient of 2.6 to 0.93); the fall along the others is larger. From update 110 on it is tiny.
- **Summary**: "do not sit right at the limit" (1.876 is 91% of 2.063).

---
Below: the earlier page's records. "Reading" there is today's Advanced tab, `check_page.mjs` is `check_adv_page.mjs`, `check_stages.mjs` is `check_adv_stages.mjs`.

## The 2026-10-24 rebuild to the teaching contract
- **Top**: the core sentence; a new static hero (`26_js_rd_new.js`): the real one-weight logistic loss at \(w_0 = 1.5\) with the tangent, the gradient-descent step-penalty parabola and the true-curvature parabola, and where each method lands (1.920, 2.518; optimum 3.551; recomputed in `recompute.py` as `hero_*`); "You need" (eigenvalues, positive definite) and where matrix calculus, optimisers in practice and numerics live; eight new terms; the old one-screen table is a closed reference block.
- **Nineteen sections became twelve**, in the subject's order: local models (old 1 to 4), loss gradients, Hessian, gradient descent with its step limit, rate and momentum (old 7 to 9), Newton, quasi-Newton, XGBoost, convexity, constraints (old 14 and 15), stochastic gradients, deep landscapes, which method plus common mistakes.
- **Known ground skipped for an MSc reader** (expertise reversal): the limit definition, secant figure and six rules are one closed refresher; the core keeps the reading that matters, the derivative as the best linear approximation with its \(h^2\) remainder.
- **Derivations into closed blocks**: each loss's derivation and worked numbers, the descent lemma, momentum's settings and Nesterov's form, the Newton approximations, the BFGS update, the XGBoost derivation, softmax as maximum entropy, TRPO's step, duality, the sharpness measurement and other second-order quantities.
- **New visual**: section 2's gradient in the logit under cross-entropy and squared error on a sigmoid (the 203x gap at \(z = -6\) drawn, not only stated). Prediction prompts added before the rate slider, the Newton animation (start at \(w = 8\)) and the edge-of-stability picker.
- **No autoplay**: `21_js_rd_common.js` and `99_js_tabs.js` are the skill templates (storage key `co-tab`); the Newton animation's mode buttons now reset to step 0 without playing.
- **The Optimisation lab stays a tab**: it is a tool used by sections 4, 5 and 11 (eight methods on four landscapes), not the explanation of one mechanism.
- **No real image**: the page is about mechanisms; the one canonical figure (Cohen et al.'s edge of stability) is reproduced from this page's own run rather than embedded.
- **Deleted as fat** (48 ledger units, each with a note): the "The question" wind-ups, the old nav and stale reading-time line, colour legends and notation remarks, one mistake that restated section 6.

## Length judgement
| | Before (audit 2026-10-23) | After (2026-10-24) |
|---|---|---|
| Reading, core (230 words a minute, `html_utils/audit_pages.mjs`) | 75.7 min | 44.0 min |
| Reading, closed details | 2.8 min | 22.2 min |
| Optimisation lab | 1.0 + 0.8 closed | unchanged |
| Further reading | 3.6 min | 3.6 min |
| Visuals drawn in Reading | 14 | 16 (hero and loss-gradient chart added; the secant figure moved into the closed refresher) |

The audit counts every MathML token and the hidden TeX annotation as words: of the 10,122 core words, 3,887 are inside formulas, so the prose is about 27 minutes and the rest is formula reading. Why 44 measured minutes is right: the page owns twelve foundations that four other pages lean on (the step limit, Newton, convexity, KKT, minibatch noise, sharpness), each now with its picture, its numbers and one formula; every core ledger unit is needed for one of them. What made the old page long (a rebuild from the limit definition, every derivation inline, nineteen question wind-ups) is now closed or deleted.

## Knowledge ledger (`ledger.json`, `python3 html_utils/ledger.py check`: problems 0)
529 units drafted by `ledger.py init` from the 2026-10-05 page (sentence level): core 354, depth 127, fat 48, owned 0, volatile 0. Keys are verbatim phrases of the new page (unique in its text), chosen by a script and checked by hand for the 58 units that were rewritten. No unit is labelled owned: the Loss functions page (which OWNERS.md gives "the gradient on the logits") does not yet carry this page's derivations or the 203x number, so they stay here.

## Departures from the child method
No "in production now" section: the production content is the real runs (logistic regression as scikit-learn solves it, a real network's curvature) and the links to the Optimisers page, which owns practice. Page size about 410 KB, over the 300 KB guide of the time (retired 2026-10-17; now about 1 MB for a child page): about 60 KB is real data (the run curves and the two data slices) and most of the rest is MathML for about 810 formulas.

## 2026-10-26: section 2 keeps the derivation steps
Khalid's decision: Loss functions owns each loss and what the logit gradient (prediction minus target) means; Probability owns maximum likelihood as the recipe; this page owns the derivation steps. Section 2 is now one paragraph (the result in one sentence with links to both owners, and the cancellation step) plus the stability and cost paragraph and the closed derivations. The table of pairings, the generalised-linear-model statement and the squared-error-on-a-sigmoid figure moved their content to Loss functions (which carries the 203-times number; the figure itself was dropped there in favour of its existing four-loss widget); `26_js_rd_new.js` lost `lg()`, `check_page.mjs` its screenshot. Ledger: 7 units relabelled owned: Loss functions. Reading unchanged at 29 min core, 11 closed.

## The 2026-11-06 pass: split layout, five 3D stages, explained step lists, autoplay
Khalid's standing rules of 2026-11-06 (`teaching/teaching-contract.md` "Page layout", `visuals/mechanics.md`, `visuals/three-d.md`), with the Attention Is All You Need page's Fig. 3 scene as the style reference. Nothing was re-condensed; text the step lists now carry (the hero's caption, the Hessian gallery's and Lagrange figure's captions, section 5's numbers box and per-step captions) moved into the lists.
- **Split layout** (`02_split.html`, included after the head). Reading: the hero; section 1 twice (derivative and one-variable Taylor | the Taylor slider; the gradient | the direction dial); section 3 (stage); section 4 twice (the quadratic | stage; the rate, the real-data check and what it means | the rate slider); section 5 (the animation, first in the DOM with `s3stick`); section 6 (race chart with its table); section 7 (XGBoost calculator); section 8 twice (definition, three tests and table | chord slider; why networks are not convex | stage); section 9 (stage); section 10 twice (noise chart; SGD floors); section 11 (edge of stability). Full width: "You need", terms, the reference table, section 1's many-dimensional Taylor model and trust table, section 2, the first part of 4 (GD from the first-order model, descent lemma), momentum, Newton's properties and cost, Jensen, KKT and the multipliers in ML, the Dauphin paragraph, the sharpness depth block, section 12. Optimisation lab: notes, function description, step inspector and "What to try" left; controls, contour plot and loss chart right. Further reading unchanged.
- **Five 3D stages** (`25_js_s3.js`, renderer v2), all driven by functions and iterates computed on the page:
  - `32_js_sc_hero.js`, Fig. 1 (replaces the static 1D hero): the lab's real two-weight logistic loss (mean radius, mean texture; `CO_DATA.X2`) as a surface with contours; at w = 0 the tangent plane (glass) and steepest descent (flowing dots), the touching Hessian bowl (eigenvalues 0.171, 0.333), one gradient-descent step at 1/beta (1.06, 0.60) and one Newton step (1.28, 0.39), then both paths (83 against 5 steps to a gap under 1e-6). Recomputed in `recompute.py` as `hero2_*`. The old 1D hero numbers (1.920, 2.518 at w0 = 1.5) were new on 2026-10-24 and carried no ledger unit; `hero_*` left `numbers.json`.
  - `33_js_sc_hess.js`, Fig. 3 (replaces the 2D contour gallery): the section's table functions morphing into one another, eigen-arrows with length proportional to the eigenvalue, the surface along each eigen-direction, dots sliding off the saddles.
  - `34_js_sc_gd.js`, Fig. 4: diag(1, 10) from (1, 1) with eta 0.1 (66 steps), 2/11 (35), 0.21 (illustrative, diverges) and heavy ball with Goh's settings (16 steps; the 0.519 rate is approached only slowly, so more than the 11 it predicts). Recomputed as `gd_steps_*`, `hb_steps_best`.
  - `35_js_sc_cvx.js`, Fig. 8: the chord above the real loss (0.582 against 0.290 at the midpoint, `cvx_*`), tangent planes below and the flat plane at the optimum; then the lab's x^2 + y^4/4 - y^2/2 (two minima at -0.25, midpoint 0) read as the permutation argument.
  - `36_js_sc_lag.js`, Fig. 9 (replaces the 2D circle slider): f = x + y as a plane, the circle lifted onto it, the gradients at the floor point, the optimum (1.414, lambda 0.707), the circle loosened to c = 2.
- **Section 5's animation** (`24_js_rd_anim.js`) is now one six-step `RD.anim` with both methods at once and the list `sx-nw` (was a method toggle and a start toggle with up to 60 frames: the long-replay rule).
- **Motion**: `21_js_rd_common.js` and `99_js_tabs.js` are the current templates (storage key `co-tab`).
- **Kept 2D**: the Taylor slider and the direction dial (one variable, or a direction on a contour map, read best flat), the rate slider (a parameter against a curve), the race, noise, SGD floors and edge of stability (log axes), the XGBoost calculator, the chord slider (one variable) and the lab (paths read best from above on contours).
- **Images**: still none (a mechanism page).

| | Before (2026-11-06) | After |
|---|---|---|
| Reading core (230 words a minute) | 28.8 min (6,631 words) | 32.3 min (7,439 words) |
| Reading closed details | 11.5 min | 11.5 min |
| Optimisation lab | 1.0 + 0.7 closed | unchanged |
| Visuals in Reading | 15 | 17 (five stages; the 1D hero, gallery and Lagrange figure replaced) |

The 3.5 extra minutes are the five step lists (each step says what its picture shows and why, with the numbers) and the step list for section 5, which absorbed its numbers box. Ledger: 529 units, core 346, depth 128, fat 48, owned 7; 11 units re-keyed to the step lists' wording; `ledger.py check` problems 0.
