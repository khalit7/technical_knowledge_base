# src: Functions, exponentials and logs (lesson 1)

Page prefix `fx`, storage key `fx-tab`. Plan: `lesson_plan.md`. Figure ideas: `viz_ideas.md`.

- **Build**: `bash src/build.sh`: assembles `parts/`, the world's scripts (`../../src/world`), stacked fractions (`[[top//bottom]]`), links (`{{text|url}}`), the printed code (`insert_code.py`) and MathML on the Advanced tab.
- **Numbers**: `CUDA_VISIBLE_DEVICES="" python -B compute.py` (torch and numpy, CPU, run inside `src/`) writes `out/numbers.json`, `out/build_it.txt` and `parts/22_js_rd_data.js`. By-hand numbers come from the world's `numbers.json`.
- **Printed code**: `build_it.py`, in three blocks; its output is the real one. `story.py` runs the grown model on one story.
- **Reading formulas** are HTML text, not MathML, so that they read well as plain text and wrap on a phone; hidden brackets (class `vh`) keep fractions and exponents readable when flattened.
- **Checks** (repo root): `python -B <page>/src/check_numbers.py` (arithmetic of the prose, numbers against their sources, code and output), `node <page>/src/check_stages.mjs [shots dir]` (steppers, buttons, closed blocks, errors, at 1400, 920 and 390 px), then `checkpage.sh`, `term_order.py`, `ledger.py check`, `verify_layout.mjs`.

## Built as lesson 1 (2026-12-22)
- **Why**: the old course started from vectors and used e, ln, Σ and softmax without teaching them. Lesson 0 now shows them at work once; this lesson says what each one is and why it is there.
- **The thread**: multiplying the grown model's 217 shares of one story prints 0.0; the log repairs it (762.26). Every section is a step from there to reading the loss formula.
- **Reading time**: Reading 34 min, closed asides 6, other tabs 9. Nine ideas at under four minutes each: every one has a definition, a worked instance, a formula, a wrong idea and an ML use, because all later lessons lean on them. The proofs of the rules are closed; the attention equation and further notation are on Advanced.
- **Ledger**: 52 units, core 19, depth 29, fat 4 (each with its reason); ids are new, not the old root's. Written by hand from the old root's section 5 ("How to read an equation in a paper") and its convention cards on log, argmax, the indicator, hats and bars, proportional to, definitions, indices and two-job letters. The old 0.788 nats example became the course's 2.408.
- **Advanced**: the attention equation in five steps (needs lessons 2 and 3), GPT-1's equation 1 on the same story, any base as a temperature with tanh, preference and geometric mean, more notation, how the numbers were made.
- **Precision**: the product is computed in float64 (0.0 at word 213 of 217). In float32 every held-out story underflows; in float64 393 of 2,199.
- **Sources read at the primary**: Hinton et al. 2015 v1 equation 1 (page 2), Kaplan et al. 2020 v1 equation 1.1 (page 4), GPT-1 equation 1 (PDF page 3), Attention Is All You Need equation 1 and the footnote on page 4.

## Review round 1 (2026-12-22)
- **One word**: "probability" everywhere, as in lesson 0 ("share" only once, for a part of the total). Letters that name quantities are italic; the place line under the title is lesson 0's.
- **Holes closed in the main line**: powers of powers and powers that are not whole numbers (section 3), the reason for the base change (4), 2^z = e^(0.693 z) and why not relu or squaring (5), odds and the logit derived, and that a softmax score is not the logit of its own probability (6), t for a place in the text against i for a word (7), what perplexity means (7), the indexing line and Python's e-16 (Build it).
- **Section 8**: the curve is described as measured (nearly flat from 29,000 to 73,804; the last drop comes after the step size starts to shrink). Kaplan's power law, its figure and the table of straight lines moved whole to Advanced, with the points beyond the largest trained model (1.5 billion parameters) drawn as an extension; the main line keeps the definition and one number, 0.839.
- **Corrected**: "moral" had 0.0000000443, which costs 16.93; conditions on the log rules; the slope question; the overflow limits (709 and 88).
- **Length**: Reading 37 to 34 min. Trimmed: repeats of lesson 0, the marks already met in sections 2, 4 and 5 (the rest of that table is a closed aside), the "you can now" list.

## Review round 2 (2026-12-22)
- **Steps written out**: dividing results subtracts powers, and the power rules hold for every power (section 3); why the smooth curve is e^x (3); the totals cancel, so a gap of 1 is a factor of e (5); 1 - q before the odds (6); why a story's probability is a product, moved from an aside to the main line (7); why e to the loss is a number of words (7).
- **Section 8**: the power law is earned on y = x^2 with a third figure button (equal steps right, equal steps up on two log axes); the buttons now say which axis changes.
- **Section 9**: why distillation raises T, from Hinton et al. pages 2 and 3; T above 0 for the order; the accuracy exercise uses one index.
- **Section 6**: the warning about logits uses sat (score 0, logit -2.313), so 3.718 no longer stands for two things.
- **Length**: still 34 min. Cut: the opening's list of goals (the core list stays), the recap in the middle of section 7, repeats in captions, the base 2 probabilities.

## Review round 3 (2026-12-22)
- **Section 8, a new approach to the power law**: the main line only shows it (a small table for y = x^2 counted in factors of ten, one step right is two steps up, the figure, the name). Why the slope is the power, the general rule and Kaplan's 0.839 are on the Advanced tab; this replaces what rounds 1 and 2 say about them above. The rule of a straight line with a log axis along the bottom is stated, with where it holds.
- **Steps written out**: dividing by e^z (6), 4^(1/2) = 2 (3 and the interview answer), the base change (4), the sign step, and that raising a word's own score by 1 lowers its loss by less than 1 (7; sat 2.408 to 1.551), why np.exp stops at 709 (Build it).
- **Moved**: the warning that a softmax score is not a logit is one sentence, with its reason in a closed aside.

## Review (2026-12-22)
Four rounds of a newcomer read, an expert check and a checker of the newcomer's explanations; raw reports in `review/2026-12-22_*`.

| Section (score out of 5) | Round 1 | Round 2 | Round 3 | Round 4 |
|---|---|---|---|---|
| Opening | 4 | 5 | 4 | 5 |
| 1 Function | 5 | 5 | 5 | 5 |
| 2 Sum and product | 4 | 5 | 4 | 5 |
| 3 Exponential | 4 | 4 | 4 | 4 |
| 4 Logarithm | 4 | 4 | 4 | 4 |
| 5 Softmax | 4 | 4 | 5 | 5 |
| 6 Sigmoid | 4 | 3 | 4 | 4 |
| 7 Negative log loss (two halves in rounds 1 and 2) | 4, 4 | 4, 4 | 4 | 4 |
| Build it | 3 | 5 | 4 | 5 |
| 8 Log axes | 3 | 3 | 3 | 4 |
| 9 Reading an equation (two halves in round 2) | 4 | 5, 5 | 4 | 5 |
| Marks | 3 | 5 (its aside 3) | 4 | not scored |
| Summary, interview | 5, 4 | 5 | 5 | 5 |

Expert: errors in round 1 (fixed), two small wordings in round 2 (fixed), none in round 3, one small one in round 4 (a softmax score is only in general not the logit of its probability; fixed in the last polish).

**Last polish after round 4**: the rule behind the logit warning and when it does hold (6); 1.551 worked in full, apart from the rule it seems to contradict (7); the wait at the start of the curve explained and scaling law defined (8); "class" and "if one score is highest" (9); positive numbers in the power law (Advanced); where ln 2, ln 3 and ln 6 come from (4); the half power one step at a time (3). Repeats were cut to stay at 34 min. No newcomer round followed this polish.
