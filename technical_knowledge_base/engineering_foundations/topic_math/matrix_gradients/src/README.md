# src: Matrix gradients (lesson 6)

Page prefix `mg`, storage key `mg-tab`; the shared classes keep lesson 5's prefix `bp`, the Advanced tab's ids keep `mc`. Plan: `lesson_plan.md`. Figure ideas: `viz_ideas.md`.

- **Build**: `bash src/build.sh`: assembles `parts/`, the world's scripts (`../../src/world`), maths written as `$...$` or `<p class="bp-eq">` (`expand.py`), links (`{{text|url}}`), the printed code (`insert_code.py`) and the Advanced tab's LaTeX (`html_utils/tex2mathml.mjs`).
- **Numbers**: `CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B src/compute.py` writes `out/numbers.json`. Every rule is computed twice, by the formula and by nudging or PyTorch.
- **Printed code**: `build_it.py`, in five blocks; its output is `out/build_it.txt` (`python -B build_it.py > out/build_it.txt`, inside `src/`). `grown.py` loads the grown model (seed 0) and 128 held-out texts; it needs the world's files in `~/kb_data/math/world`.
- **100 steps with a wrong product**: `train_wrong.py` writes `out/train_wrong.json`.
- **Advanced tab**: `adv/`. `recompute.py` (NumPy, PyTorch, finite differences, saved JAX results) writes `expected.json`; `make_data.py` writes `parts/22_js_data.js`; `check_js.mjs` compares the page's maths with it. `inputs/hvp.json` was measured on 2026-10-05 by `inputs/hvp.py`; `inputs/sources_quotes.md` holds the quotations.
- **Checks** (repo root): `python -B <page>/src/check_numbers.py`, `node <page>/src/check_stages.mjs [shots dir]`, `node <page>/src/adv/check_js.mjs`, `node <page>/src/adv/check_stages.mjs [shots dir]`, `node <page>/src/adv/test_adv.mjs [shots dir]`, then `checkpage.sh`, `term_order.py`, `ledger.py check`, `verify_layout.mjs`.

## Built as lesson 6 (2026-12-22)
- **Why**: lesson 5 finds slopes box by box. This lesson gives each layer's backward step as one formula for a batch, and a way to derive it.
- **The thread**: the opening's batch, "cat dog cat" then sat and "dog" then cat, has a square X, so a wrong product fits and still lowers the loss. Section 4 explains it, and Build it meets it again on the trained model (128 texts, a 128 x 128 table).
- **Next word after "dog"**: cat, one of the world's eight examples.
- **Notation**: g and G for the slopes arriving; no bars in Reading. Softmax's Jacobian is symmetric, so the 3 x 2 table W carries the question of sides.
- **Two-layer model avoided in batches**: "dog" gives unit 1 a sum of exactly 0, a corner of relu, where nudging and the rule differ.
- **Ledger**: 315 units from lesson 5's page (ids kept) and 42 new ones. 18 of the 315 are owned elsewhere (lesson 4: the gradient refresher; lesson 5: autograd's pitfalls), 6 are fat (a pointer and one example lesson 4 replaces).
- **Advanced**: copied from lesson 5's Advanced tab on 2026-12-22. M1 to M4 are A1 to A4, M6 is A5, M7 is A6, the Depth block is A7. Changed: section references, the refresher on partial derivatives cut, the logistic unit moved to A5a, two mistakes kept of eight, the four references to lesson 5's sections named.
- **Sources**: the PyTorch calls named in the text are run in `check_numbers.py`; the quotations in `adv/inputs/sources_quotes.md`.

## Review round 1 (2026-12-22)
- **Section 6**: what layer norm ignores (a shift, a stretch) comes before the formula, with both sums worked; the formula takes those two parts out. The roads of the number 1.5 are in one closed aside.
- **Section 2**: row and column worked on `W`; softmax's short form in numbers, then in letters. **Section 7**: one forward run gives a column of `J`, one backward run a row. **Section 5**: a gain with both its slopes; a bias is a weight whose input is 1.
- **Why a wrong product can lower the loss**: its cosine with the right slopes (0.82 in the opening; 0.031, 0.030 and -0.005 on the grown model, `train_wrong.py`).
- **Name**: "the gradient's shape rule", because lesson 3 has a shape rule for products.
- **Corrected** (expert): softmax is not the only symmetric Jacobian; its nine numbers can repeat at other scores; layer norm of equal numbers; when a backward einsum has the same letters; mean against sum holds for plain SGD; the path of `hvp.py`. Conditions added to the log-determinant and least squares.

## Review round 2 (2026-12-22)
- **Section 6** derives the step box by box on one number (1.5, two roads), then writes the two boxes as one line. What the layer ignores is only a check at the end.
- **Corrected** (expert): ignoring a change limits the slopes a layer sends back; it does not say which part of the arriving slopes to take out (softmax ignores a shift, and g minus its average is not its answer). Same fix in A5e, the recap, the summary and the RMSNorm exercise. This replaces round 1's order.
- **Section 2**: the total is named where it is made; why 11.107 appears twice. **Section 4**: one name, the gradient's shape rule, and why papers fold the row the other way round. **Section 7**: the slope of 1 / T from the power rule.

## Review round 3 (2026-12-22)
- **Section 6**: the road through the spread is in the main line, in two halves written with the outputs `o` (-0.4025 / 1.118 and 1.3416 / 4), so the one-line formula follows from it. The aside keeps the slope of the root.
- **Section 4**: why the numerator layout is folded that way is in Advanced, A2, with one number. **Section 2**: digits that give the printed result, and the two cancelling steps.

## Review round 4 and final polish (2026-12-22)
The reports as written (cold reader, checker of the reader's explanations, expert) are in `review/`.

| Round | Cold reader's scores, "could I follow?" (1 to 5) | Checker | Expert |
|---|---|---|---|
| 1 | 3 to 5; at 3: sections 2, 6, 7 and Build it | no explanation contradicts the lesson; one slip in Build it, fixed | six errors, fixed |
| 2 | 3 to 5; at 3: section 6 | three half-right explanations | one error, a wrong reason in section 6, fixed |
| 3 (sections 2, 4, 6, 7, summary) | 3 to 5; at 3: section 6, the two boxes in one line | not run (targeted re-read) | no errors |
| 4 (sections 4 and 6) | 4.5 and 4 (parts of the division step and its aside at 3.5): passed | not run (targeted re-read) | no errors |

- **Polish**: section 6 gives the reason for the slope -o / s in the main line and says why it is a quarter; the wrong idea stands where the wrong slopes are; the common factor of the stretch is divided out. A nudge of 0.0001 and not 0.001, because 0.001 gives 0.0003355, whose last digit is the bend of the root.
- **Further reading**: the Probability page's new title and times.
