# src: Convexity, constraints and second-order methods (lesson 11)

Ids `cv-` (Reading), `rd-`, `stg-cvx`, `stg-lag` (Advanced, from lesson 10's page), storage key `convexity-tab`. Plan: `lesson_plan.md`. Figures: `viz_ideas.md`.

- **Build**: `bash src/build.sh`: `parts/`, the course's world scripts (`../../src/world`), maths as `$...$` and printed code in the new parts (`page_text.py`), LaTeX in the Advanced parts (`tex2mathml.mjs`), links (`{{text|url}}`). Reading times: `out/times.json`.
- **Numbers**: `CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 python -B compute.py` (NumPy, PyTorch, CPU, two to three minutes) writes `out/numbers.json`, `out/blocks.json` (the printed code of `build_it.py` with its real output) and `parts/20_js_cv_data.js`. `compute.py grown` trains the grown model's last table from four starts (needs the course's trained weights) and writes `out/grown.json`. `recompute.py` writes `numbers.json`, the Advanced tab's worked numbers; `mk_data.py` its real data from `inputs/`.
- **Checks**: `python -B src/check_numbers.py` (chains of arithmetic, numbers, claims, the printed code rerun; under a minute); `node src/check_stages.mjs [shots dir]` (three steppers); `node src/check_adv.mjs [shots dir]` (the Advanced figures against `numbers.json`).

## Built as lesson 11 (2026-12-22)
- **Reading time** (audit_pages.mjs, 230 words a minute): Reading 35 min plus 8 closed; Advanced 16; Further reading 2.
- **Advanced** holds lesson 10's sections A5, A6, A8 and A9 as A2 to A5 with the same anchors, their rows of its A1 and A12 as A1 and A6. The multiplier of an equality was λ there and is μ here.
- **Ledger**: 143 units from lesson 10's ledger (ids kept; `make_ledger.py` with `rekey.json`): depth 134, fat 9, problems 0.
- **Choices**: one sign convention (minimise a loss, used ≤ limit), so the multiplier is the price from the start and ridge's α comes out as the same number. The constraint's function is a word, "used", because g reads as the gradient. The bowl with a budget is lesson 4's, moved to (5, 2). The two-layer model is shown not convex by a product of two weights without relu; that it stops at 1.069 and 1.099 is due to units that are off.
- **The counts 40, 48, 12** belong to step 0.5, normal starts of spread 1 and 20,000 updates; steps 0.1 and 1 give other counts, on the page.
- **Newton's method** fails from lesson 0's weights with full jumps (1.628, 2.173, 3.119, over 1,000, then off; the printed code gives inf from jump 3 on, and later values depend on the 0.000001). The two zero curvatures are handled with 0.000001 on the diagonal, as ridge does.
- **L-BFGS** is run as one `step()` with `max_iter=10`: 10 updates, 11 gradients. With `max_iter=1` and ten steps PyTorch computes every end point twice (20).

## Review rounds
| Round | Date | Read by | Result | What changed |
|---|---|---|---|---|
| 1 | 2026-12-22 | newcomer, expert (`review/2026-12-22_*_v1.md`) | sections at 4 or 5, sections 2, 6, 7 and 8 at 3; seven claims too broad | section 2 gives its reason with numbers; section 6 repeats lesson 7's data; section 7 derives $Hd$; the relatives of section 8 moved to A3; conditions added (convexity for exchanging a limit for a price, positive curvature for halving, at most one lowest point) |
| 2 | 2026-12-22 | newcomer (sections 2, 3, 5 to 8, interview), expert on the changes (`review/2026-12-22_*_v2.md`) | sections 2, 3, 5, 6 pass; 7 and 8 at 3; three sentences too broad | section 7 follows from one rule (along each eigenvector the jump is minus slope over curvature); BFGS as a table in the place of 1 ÷ curvature; the reason why the four KKT checks are enough |
| 3 | 2026-12-22 | newcomer (whole lesson, report on sections 3, 6, 7, 8), expert on the changes (`review/2026-12-22_*_v3.md`) | sections 3 and 8 pass; 6 and 7 at 3; one condition missing | section 7 shows slope, curvature and jump in all six directions before the rule; section 6 goes from price to limit openly and shows with two points why the four checks are enough; halving needs every curvature positive |
| 4 | 2026-12-22 | newcomer (sections 3, 6, 7), expert on the changes (`review/2026-12-22_*_v4.md`) | section 3 passes, 7 between 3 and 4, 6 at 3; no mathematical error | section 6 does ridge in numbers first and in letters after, and its proof is an aside; section 7 says where the slopes along the eigenvectors come from |
| 5 | 2026-12-22 | newcomer (sections 6, 7), expert on the changes (`review/2026-12-22_*_v5.md`) | section 6 passes; 7 at 3; no error | section 7 splits the gradient along the eigenvectors of the two-weight bowl, with a figure in the place of the ravine; the six directions of the eight examples are an aside |
| 6 | 2026-12-22 | newcomer (section 7), expert on the changes and section 7's figure (`review/2026-12-22_*_v6.md`) | passed: every section at 4 or 5; no error | polish only: the two failures of Newton's method as two labelled blocks, after the line that a number on the diagonal adds to every curvature |
