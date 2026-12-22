# Lesson 2 (Overfitting and honest splits): the plan

Written before the HTML, 2026-12-22. Course plan: `../../src/course.md` (row 2); world: `../../src/world/README.md`. Numbers: the world's `numbers.json` (`measured.splits`) or `out/numbers.json` from `compute.py`. Needs lessons 0 and 1.

## Opening
Lesson 1 ended with: more clues never raise the training loss, so why not add hundreds? Puzzle: a model answers all of last month's 400 messages perfectly; this week 15.7% wrong, where calling nothing urgent gives 18.6%. No bug. What happened, and how could you have seen it coming?

## Sections: question / instance / idea / wrong idea / figure (minutes, main line)
1. **Overfitting and underfitting** (4): a tree fences one unlucky message with ten questions; 77 new messages fall inside, 7 are urgent. Then the dial: 0 to 14 questions in a row, 200 inboxes of 400. Wrong: training error 0 means finished. Figures: messages left after each question; the two curves. Aside: double descent.
2. **Bias and variance** (3): one message with p = 0.715 and the answers of 12 trees: off by 0.44 with a spread of 0.12, off by 0.05 with a spread of 0.47. Table over 20,000 messages. Aside: why the two add up.
3. **Training, validation and test sets** (3.5): 100 coin tossers, best 61 of 100, then 490 of 1,000. The dial itself: 10.3% against 12.9%. Aside: how big.
4. **Cross-validation** (2.5): 5 folds, 11 + 10 + 10 + 12 + 5 = 48 of 400. Stepper.
5. **Learning curves** (2.5): line and boosted trees, 100 to 6,400 messages.
6. **Data leakage** (3.5): `escalated`, 96.9% in the test, 87.0% in use, 91.2% without it. Box: preparing before the split (choosing 88.5% against 49%; scaling no difference).
7. **Group split** (2): the slow customer; 23.8 against 39.6 minutes.
8. **Time split** (2): 87.7% at random, 84.3% on the last 30 days; share right in later blocks.
9. **Benchmark contamination** (2): GSM8K 28.7 to 95.3 after training on reworded test questions; 27 private variants.
**Build it** (2), **Summary** (2) with "which split for which data" and "what the two errors tell you", **Interview** (3).

## Advanced
A1 the split of the error, exactly, with its proof; averaging and boosting; A2 double descent on digits; A3 weak features: which part makes the peak; A4 which descent wins, more data can hurt, deep networks; A5 cross-validation: variants, nesting, the one-standard-error rule; A6 the eight kinds of leakage and the preparation leak measured; A7 how the numbers were made.

## Letters and words
q the model's probability, p the true one (first here); no other letter in the main line. "Error" in lesson 1 was real minus guess: here "mistakes" for the share of wrong answers. "Bias" is not the base. "Validation" and "test set" not before section 3. The dial counts questions in a row for one message, not questions in the whole tree.

## Departures from the world's table
`splits.tree_depth_400_messages` has 12 inboxes and its lowest held-out error at 3 or 4 questions; with 200 inboxes 2, 3 and 4 are within 0.003 and 2 is lowest. Its "bias squared" still contains variance / 12. The page uses 200 inboxes for both.
