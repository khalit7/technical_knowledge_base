# Lesson 0 (Topic: ml-fundamentals, the course root): the plan

Written before the HTML, 2026-12-22. Course plan: `course.md` (row 0); world: `world/README.md`. Numbers: `world/numbers.json` (`eight.*`, `first.*`, `updated.*`, `best.*`, `new.*`, `measured.table`); everything else from `lesson0/l0_numbers.py` (out: `lesson0/l0.json`).

## Opening
- First lesson; needs arithmetic and Math lesson 0 (score, softmax, loss, slope, update).
- Puzzle: eight marked messages; Maya's arrives unmarked. How can a program never told the rule answer, and how would you know it is right?
- Core ideas (7): Example, feature and label; Model and prediction; Loss; Training; Memorising and generalising; Held-out data; The kinds of learning.

## Sections (question; instance; statement; wrong idea; check)
1. **Example, feature and label**: what does the program get? Nadia's message becomes (9, 2) and 1. What is lost: Omar and Hugo look alike as numbers. Check: Maya's row.
2. **Model and prediction**: a rule with adjustable numbers. "Waited at least 4 hours": Victor and Hugo wrong. Slider over the cut (mistakes 5, 4, 3, 2, 1, 2, 2, 3, 2, 3). Then three numbers: half a point an hour, one a mark, base -7: calls nothing urgent, three mistakes. Wrong: the model understands urgency.
3. **Loss**: how wrong, as one number? The count does not move between 4.1 and 4.9 hours. Score to probability by softmax against a score of 0 (0.607 / 1.607 = 0.378); -ln; Nadia 0.974, Hugo 0.127; mean 5.421 / 8 = 0.678 against ln 2. Sigmoid named only.
4. **Training**: one update with every number for the hours weight (-15.106 / 8 = -1.888; 0.5 to 0.878); the two others in an aside; then 20,000 updates. Loss 0.678, 0.319, 0.258; mistakes 3, 1, 2: training lowers the loss, not the count, and no line gets all eight right (Omar between Ines and Hugo). Stepper on the plane.
5. In code: PyTorch, then scikit-learn (1.10: alpha=0), same weights.
6. **Memorising and generalising**: the lookup table, 8 of 8 and nothing on Maya; five new messages (0, 2, 3 right). Slogan. Check: a lookup table with a million messages.
7. **Held-out data**: the simulated inbox, five numbered steps, the table (100 / 82.2; 81.8 / 82.2; 83.5 / 83.8; 90.5 / 90.5), what it says, why the best is not 100%. Aside: is 1.6 points luck?
8. **The kinds of learning**: six labels in one table, an inbox question and an LLM example each.
9. The four parts, each with what section 7 left open (small network 88.4%, boosted trees 90.0% on the same hidden messages).
Then Summary for later, interview questions (closed), the course map, the nine earlier pages (closed).

## Not in the main line
Sigmoid's formula, odds, the letter L or η, overfitting by name (lesson 2), precision and recall, penalties (alpha=0 gets one clause).

## Advanced tab
The old Reading tab, whole, with its ids; the other tabs unchanged after it.
