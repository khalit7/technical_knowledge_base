# Source of "Math for ML: the map, and how to read a paper"

**Kind**: synthesis page (reference), lesson 22, read last. **Build**: `bash src/build.sh`. Links to lessons are written `<<10#gd-top>>` (ids, folders, section numbers: `lessons.json`; reader: `page_text.py`), others `{{text|url}}`; `$..$` is simple maths, `\(..\)` LaTeX.

**Parts**: `10_header`, `20_read_a..h` (opening, sections 1 to 7, the answer, interview questions), `22_js_mp_data.js` (written by `compute.py`), `23_js_mp_figs.js` (five figures), `30_tab_adv`, `31_*` Notation decoder, `32_*` Gradient lab, `39_tab_more`. `course_rows.py` writes section 1's table from the world's course list.

**Copied from the root on 2026-12-22** (they left the root when this page was published): the decoder (`notation/`), the Gradient lab (`grad/`) and its Advanced sections 2, 3, 5 and 6 (here A1 to A4). Its sections 1 and 4 became sections 2 and 6 of the Reading tab. In Advanced the letters are now the course's (q the model, p the truth).

**Numbers**: `compute.py` to `out/numbers.json`; the course's numbers come from `../../src/world`. Decoder: `notation/build_equations.py`, then `render_tab.py`; the lesson of every symbol is in `notation/lesson_of.py`. All fifteen equations were compared with the papers' PDFs on 2026-12-22.

**Checks**, from the repository root
- `sh html_utils/checkpage.sh <page>`, `ledger.py check`, `term_order.py`, `audit_pages.mjs`, `verify_layout.mjs`
- `python3 -B src/check_numbers.py`: arithmetic chains, quoted numbers, lesson titles, every link and anchor
- `node src/check_stages.mjs [shots]`: five figures at 1400, 920 and 390 px, light and dark, reduced motion; hashes into tabs
- `python3 src/notation/recompute.py`, `node src/notation/check_page.mjs`; `node src/grad/check_js.mjs`, `python3 src/grad/recompute.py`

**Ledger**: `root_units.py` finds a home for every unit of the root's three tabs (changed wording: `root_keys.json`), then `ledger.py init` and `make_ledger.py`. Units from the root carry "from the root, its unit N". The tabs left the root when this page was published, so `root_units.py` has nothing left to compare: its last result is kept in `out/root_units.json`, which `make_ledger.py` reads.

**Reviews** (reports in `review/`)

| Section (can the reader follow it, out of 5) | Round 1 | Round 2 | Round 3 |
|---|---|---|---|
| Opening | 4 | 4 | 4.5 |
| 1 The course on one page | 4 | table looked up only | not scored |
| 2 The map | 4 | table looked up only | not scored |
| 3 Cross-entropy, four ways | 4 | not read | not scored |
| 4 Curvature, three ways | 2 to 3 | 3.5 | 4 |
| 5 Side by side | 4 | 3.5 | 4 |
| 6 Symptom to tool | 4 | table looked up only | not scored |
| 7 Reading an equation | 4 (LoRA 5, InstructGPT 4, VAE 3) | 4 (LoRA 5, InstructGPT 4, DPO 3, VAE 4) | 4 (LoRA 5, InstructGPT 4, DPO 3.5, VAE 4) |
| The answer | 5 | not read | not scored |
| Interview | 4 | not read | not scored |

Expert, round 1: every recomputed number agrees; six statements to repair and eight doubtful points, all taken.

Changes after round 1: section 4 sets the two error bars side by side (a counted share, 0.029; a fitted score, 0.35) and says why they go opposite ways, names Fisher information as new, and moves the deep network and the empirical Fisher to a closed aside; section 5 gains Adam and the reason for the natural gradient; section 7 derives the best answer 0.212 and, from the same recipe solved for the reward, the DPO loss of the opening; tables gain rows for layer norm and attention's softmax, overfitting and gradient spikes.

Expert, round 2: the six errors are repaired and the DPO derivation is right; one wrong sentence (the natural gradient does not fix how far the predictions move), three that said more than was shown and four doubtful points, all taken.

Changes after round 2: section 7 gives the reason for the best model in the main line and takes the step to DPO in four steps (every model is the best one for some rewards, so its log ratios can be read as rewards); the natural gradient, the comparison of Hessian and Fisher information and the second form of the Fisher information moved to closed asides; section 2 has a row for weight decay; rows 6, 11, 13, 15 and 21 of section 1 name their letters and models.

Round 3: passed. Expert: no wrong maths or number; two sentences to reword and two doubtful points, all taken.

Final polish: DPO step 4 has its numbers (the opening's update read as rewards returns itself, and its 0.788 should be 1), why one trains although the best model can be written down, and small repairs in sections 4, 5 and 7, paid for by cuts elsewhere.
