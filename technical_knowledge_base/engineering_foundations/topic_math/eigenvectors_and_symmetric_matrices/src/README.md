# src: Eigenvectors and symmetric matrices (lesson 8)

Page prefix `eg`, storage key `eg-tab`. Plan: `lesson_plan.md`. Figure ideas: `viz_ideas.md`.

- **Build**: `bash src/build.sh`: assembles `parts/`, the world's scripts (`../../src/world`), maths, links, the printed code with its real output and the reading times of `out/times.json` (`page_text.py`).
- **Numbers**: `CUDA_VISIBLE_DEVICES="" python -B compute.py` (torch and numpy, CPU, inside `src/`) runs `steps.py` and `build_it.py` block by block and writes `out/blocks.json`, `out/numbers.json` and `parts/22_js_eg_data.js`. `grown.py` loads the course's trained matrices and stories. It needs the course's weights file; the page itself does not.
- **Figures**: `parts/23_js_eg_figs.js` (all flat ones), `parts/32_js_sc_forms.js` (the 3D stage of section 7).
- **Checks** (repo root): `python -B <page>/src/check_numbers.py`, `node <page>/src/check_stages.mjs [shots dir]`, then `checkpage.sh`, `term_order.py`, `ledger.py check`, `verify_layout.mjs` (it reports only the buddy's `kb_index.json`, which a local file cannot fetch).

## Built as lesson 8 (2026-12-22)
- **One matrix first**: the habit flipped once (P, one column per last word), then "cat or another word" (A, 2 × 2), which can be drawn and solved by hand. A real 2,000-word habit was counted for section 5.
- **Letters**: V and Λ for the eigenvectors and eigenvalues (P is the habit), K for the Cholesky factor (L is the loss), α for ridge.
- **Reading time**: Reading 35 min, closed asides 7, Advanced 12.
- **Ledger**: 82 units inherited from the linear algebra page (its sections on eigenvalues and on symmetric matrices, the PCA part of the SVD section, matching mistakes and interview lines; ids kept): core 58, depth 21, fat 3.
- **Errors of the old page fixed**: the vanishing-gradient rule is stated for one matrix with nothing in between and in the long run only, with two counterexamples in Advanced; power iteration on A finds an eigenvalue, on AᵀA the stretch.
- **PCA reported as it is**: two directions hold 14.7% of the word vectors' variance. Cut to 24 directions, PCA over the word list (3.895) loses to random directions (3.566); with each word counted as often as it is said (weights: word frequencies of the training stories) it wins (3.126). The map here uses all 2,000 words; the world's own map (`grown_fig.js`) uses 47 words, so its percentages differ.
- **Chosen for the lesson**: the four phrases, the trough and the saddle.

## Review round 1 (2026-12-22)
- **Arithmetic now on the page**: the quadratic formula with its numbers (section 3), the inverse formula of lesson 3 (section 4), two heights that add up (section 7), the weighted average on (1, 0) (section 9).
- **Second eigenvector is (0, −1, 1)**, so its amount in "cat was just said" is +0.25 and is not mixed up with the eigenvalue −0.25.
- **Complex numbers** left the main line: the quarter turn has no eigenvalue among ordinary numbers; the pairs are in Advanced and in the note on `eigvals`.
- **For lesson 9**: S is this page's symmetric matrix WᵀW. If lesson 9 uses S for the singular values, it must say so.

## Review round 2 (2026-12-22)
- **Reasons, not only results**: how the amounts of a mix are found (section 2), the quadratic formula derived on the numbers (section 3), the height of a mix written out (section 7) and used for PCA (section 9).
- **The matrix that grows first** is [(0.9, 5), (0, 0.5)], with two eigenvectors, so section 4's method explains it. Advanced uses it too.

## Review round 3 (2026-12-22)
- **Section 9 slowed down**: one shadow worked out, why a shadow is an amount when the directions are perpendicular with length 1, why the squares add up to 1; the 24-direction test is a numbered procedure, then the table, then the finding.
- **Two kinds of variance held**, named the same everywhere: of the words (each counted once) and of the text (each word as often as it is said).

**Review (2026-12-22)**, four rounds and a final polish; raw reports in `review/2026-12-22_*`. Round 4 was a targeted read: sections 7, 8, 9, Build it and the summary.

| Section (score out of 5) | Round 1 | Round 2 | Round 3 | Round 4 |
|---|---|---|---|---|
| Opening | 5 | 5 | 5 | |
| 1 Markov chain | 4 | 5 | 5 | |
| 2 Eigenvector and eigenvalue | 4 | 4 | 4 | |
| 3 Characteristic equation | 3 | 3 | 4 | |
| 4 Diagonalisation | 3 | 4 | 4 | |
| 5 Power iteration | 4 | 4 | 4 | |
| 6 Spectral theorem | 4 | 4 | 4 | |
| 7 Positive definite matrix | 3 | 4 | 4 | 4 |
| 8 Covariance matrix | 5 | 5 | 5 | 5 |
| 9 PCA | 3 | 3 | 3 | 4 |
| Build it | 3 | 4 | 4 | 4 |
| Summary | 5 | 5 | 5 | 5 |
| Interview | 4 | | 4 | |

Expert: two errors in round 1, one in round 2, none in round 3, two small wording errors in round 4 (all fixed).

Final polish: section 9's claim now matches its table (variance over the word list misleads, over the text it tracks the loss in these three rows; the loss appears nowhere in C); power iteration starts from a random vector.
