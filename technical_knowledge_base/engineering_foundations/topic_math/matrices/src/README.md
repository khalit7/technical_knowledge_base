# src: Matrices (lesson 3)

Page prefix `mx`, storage key `mx-tab`. Plan: `lesson_plan.md`. Figure ideas: `viz_ideas.md`.

- **Build**: `bash src/build.sh`: assembles `parts/`, the world's scripts (`../../src/world`), stacked fractions (`[[top//bottom]]`) and links (`{{text|url}}`). `page_text.py` turns `$...$` and `$$...$$` into HTML maths, `[m 2 1; 0 1]` into a small matrix (hidden brackets keep it readable as plain text), and inserts the printed code with its real output.
- **Numbers**: `CUDA_VISIBLE_DEVICES="" python -B compute.py` (torch and numpy, CPU, inside `src/`) runs `puzzle.py` and `build_it.py` block by block and writes `out/blocks.json` and `out/numbers.json`. `grown.py` only loads the course's trained matrices. By-hand numbers come from the world's `numbers.json`.
- **Figures**: `parts/23_js_mx_figs.js`. Blocks of numbers use the world's drawings; the planes are drawn here so that each label has its own place.
- **Checks** (repo root): `python -B <page>/src/check_numbers.py`, `node <page>/src/check_stages.mjs [shots dir]`, then `checkpage.sh`, `term_order.py`, `ledger.py check`, `verify_layout.mjs`.

## Built as lesson 3 (2026-12-22)
- **Why**: the old linear algebra page taught matrices as four sections of a reference. This lesson starts from a loss that is wrong without an error, and gives shapes first (sections 1 to 5), then the picture (6 to 9).
- **The thread**: the puzzle is solved in section 4. The batch X returns as the map in section 6, the system in section 8 and the square in section 9, so one 2 × 2 matrix carries the second half.
- **X as a map**: X sends a word's weights to its scores for the two phrases. Its columns (2, 0) and (1, 1) are the landing places. The world's demo page draws the transpose of X.
- **Best weights**: section 8 gives the solution that `solve` returns; the world lists the version whose columns add up to 0. A closed aside says why both are right.
- **Reading time**: Reading 35 min, closed asides 8, other tabs 10: nine ideas at about three and a half minutes, all of which later lessons use.
- **Ledger**: 114 units inherited from the linear algebra page (its sections 2, 3, 4 and 16, and the lookup and attention units of 15; ids kept): core 42, depth 46, owned elsewhere 8, fat 18 (old opening questions, headings, captions and pointers, each with its reason). One unit was corrected: with tied weights the output side gives every row of the table a slope, not only the rows that were looked up.
- **Advanced**: four readings of one product, three storage layouts, embedding lookup, attention by its shapes, elimination, more on maps and determinants, the cost of one GPT-2 matrix, how the numbers were made.
- **Sources read at the primary**: PyTorch's nn.Linear documentation, NumPy's broadcasting page, Hugging Face's `Conv1D` docstring, OpenAI's GPT-2 `model.py`.

## Review round 1 (2026-12-22)
- **Corrected** (expert): einsum also depends on the order of the letters; broadcasting may repeat both shapes; the wrong idea about determinants is now "a determinant of 1 does little"; when forming A B can pay; a squashing matrix shrinks grid lines to a point; the determinant is an area factor up to a sign; what is and is not applied number by number.
- **Holes closed** (newcomer): relu defined where it first appears and worked number by number in section 7, with the first row of W2 W1; the change of roles before section 6, prepared by a worked paragraph in section 3 (X times a word's weights); the rows of the inverse and one loss by hand in section 8; both directions of the determinant test; the grown model introduced in section 2, and its names one at a time in Build it.
- **Added**: the forgotten transpose that runs silently because W1 is square (`compute.py`, `forgotten_transpose`).
- **Notation**: no H for a hidden batch or a token matrix (the course keeps H for entropy and the Hessian); T in (B, T, d) stays, with a clause.
- **Moved or cut**: LoRA's bracket count to Advanced; the "you can now" list, some repeats in the Part 1 recap and in Build it.

## Review round 2 (2026-12-22)
- **Section 6 changed its approach**: the picture is taught on a plain matrix A; only the last step says that A has the numbers of the batch X, with a word's weights going in. Section 3's paragraph on this moved there.
- **Section 3 lighter**: lesson 0's slopes as an outer product are now a closed aside, with the rounding of 0.489.
- **Section 8**: three stages with bold leads, the inverse derived line by line with letters, the 2 x 2 formula in the main line (its check stays closed) so that section 9 can use it.
- **Corrected** (expert): when forming A B pays, with the single-row case that lesson 5 needs; the determinant test holds for every size; "2,000 words and marks".
- **Small**: matrices are written row by row; one entry of turn times stretch; what relu gains although (2, 1, 0) is also what W gives; why reshape is right in Build it; the shear named.

**Review (2026-12-22)**, three rounds; raw reports in `review/2026-12-22_*`.

| Section (score out of 5) | Round 1 | Round 2 | Round 3 |
|---|---|---|---|
| Opening | 5 | 4 | 5 |
| 1 Matrix times vector | 5 | 4 | 5 |
| 2 Matrix times matrix | 4 | 4 | 4 |
| 3 Transpose and batch | 4 | 3 | 4 |
| 4 Broadcasting | 5 | 5 | 5 |
| 5 Einsum | 4 | 4 | 5 |
| 6 Linear map | 4 | 3 | 4 |
| 7 Composition | 3 | 4 | 4 |
| 8 Inverse | 4 | 3 | 4 |
| 9 Determinant | 4 | 4 | 4 |
| Build it | 3 | 3 | 4 |
| Summary, Part 1 | 5, 5 | 5 (together) | 5, 5 |
| Interview | 4 | 4 | 4 (its cost question 3) |

Expert: no wrong worked number in any round; wording errors in rounds 1 and 2 (fixed), one in round 3 (the single-row case of A B x; fixed in the last polish).

**Final polish after round 3**: the proof that relu breaks the rule moved from a closed box to a small table in the main line (7); the two cost counts of A B x with one example (interview); the determinant test named for every size, and why base times height holds (9); section 2's input named as the transpose of X (3); where the inverse formula comes from (8); which blocks run without the weights file (Build it). Repeats were cut to stay at 35 min. No newcomer round followed this polish.
