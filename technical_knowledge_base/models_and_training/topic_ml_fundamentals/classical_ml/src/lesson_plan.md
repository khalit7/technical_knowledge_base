# Lesson 5 (Trees, forests and boosting): the plan

Course plan: `../../src/course.md`; world: `../../src/world/README.md`. Numbers: `out/numbers.json` from `compute.py`. Needs lessons 1 and 2; from lesson 4 only that a loss prices mistakes. This file was put into its final form after the first draft of the page, 2026-12-22.

## Opening
Part 2 begins: tables, when a line is not enough. The line is right on 83.8%, the best possible is 90.5%. A program that asks only yes-or-no questions, and is told nothing about new customers, is right on 90.0%. How does it find the questions?

## Sections: question / instance / wrong idea / figure
1. **Decision tree**: three questions on the eight messages; Maya. A clue can matter for some messages only.
2. **Impurity and gain**: 15/32 to 3/16 for "5 hours or more?", 3/10 for "4 hours or more?"; all ten questions. Then the inbox: account under 30 days; with four questions in a row all eight trees ask about marks. Wrong: count the mistakes instead (aside).
3. **Stopping rules**: depth 2 to no limit; wrong though certain. Two inboxes of 400, two trees; 8.9% and 17.1% disagreement.
4. **Bagging and random forests**: ten trees on one message, 0.8; 63.2 and 36.8%; hiding clues, 85.1 to 84.0 for one tree, 89.3 to 89.7 for 300. Wrong: 300 trees overfit 300 times as much.
5. **Gradient boosting**: four messages, 1176, 20, 8. Why "gradient". Aside: a round for yes or no.
6. **Step size and early stopping**: five step sizes; libraries in a line each; knobs.
7. **Random search**: nine trials, grid against random, 20,000 games on a map measured for both knobs.
8. **Trees or networks**: the cliff at 30 days; then real tables, 2022 and December 2026. Wrong: our inbox proves it for real tables.
9. **Permutation importance**: the free number, twins, causes.
**Build it**, **Summary** with "which one when", **Interview** (closed).

## Letters and words
q, y, p, z from lessons 1 and 2; n once, for the bootstrap. Depth is "questions in a row", as in lesson 2. "Gradient" is explained after the hand example. "Foundation model" only in section 8.

## Left to others
Splits by customer, bias and variance: lesson 2. AUC: lesson 3. Losses: lesson 4. Nearest neighbours, clustering, anomalies, PCA: lesson 6 (until then in Advanced). Newton's step: Gradient descent.
