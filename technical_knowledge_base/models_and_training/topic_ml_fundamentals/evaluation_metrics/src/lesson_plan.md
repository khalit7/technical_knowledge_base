# Lesson plan: Evaluation metrics (lesson 3)

**Question**: a program that never finds an urgent message is right 82% of the time. Which number should you judge a model by?
**Slogan**: Choose the number that hurts when the users hurt.
**Prerequisite**: lesson 2 (held-out data, choosing on validation data); it brings lesson 1 (scores, probabilities, the hand-made model).

| Section | One idea | Numbers |
|---|---|---|
| 1 Accuracy | right answers can hide that nothing was found | 1,821 held-out messages, 332 urgent; average over eight inboxes: silent 0.822, plain 0.838, better 0.905 |
| 2 Four counts | every answer is one of four kinds | hand-made model on the eight: 3, 1, 0, 4; three programs on the inbox |
| 3 Precision, recall, F1 | a share of the calls and a share of the urgent | 219/271, 219/332, F1; why not the plain average |
| 4 Threshold | a decision, set by what mistakes cost | miss 45 min, false alarm 5: act from 0.1; 5,443 to 2,723 minutes |
| 5 ROC area | the chance that an urgent message ranks above another | 14 of 15 pairs; 0.940 and 0.734 |
| 6 Precision against recall | the curve, walked on the eight; then ROC holds and precision falls when few are urgent | 1/1, 2/2, 2/3, 3/4, 3/8; one urgent in ten kept: precision 0.27 |
| Lab | sections 3 to 6 on real sentences | SST-2, 872 sentences |
| 7 Calibration | do the probabilities come true? | five groups; scores doubled keep order and accuracy, cost 3,328 |
| 8 MAE, RMSE, R² | how far off, in minutes | errors 5, -11, 7, -1; then a fifth of 374 |
| 9 Ranked lists | only the top is read | eight by hand, average precision read off section 6, top 50 of an inbox; then grades 0, 2, 1: reciprocal rank, DCG, nDCG |
| 10 Many classes | whose average is it? | the silent program with two classes; six kinds of glass |
| Every score is an estimate | the range over eight inboxes | F1 0.669 to 0.730 |
| Build it | all of it in NumPy, checked by scikit-learn | two blocks |

**Closed asides**: why the two forms of F1 are the same, more of the lab, scikit-learn code, terms table, answers to the checks.
**Letters**: q, z, TP, FP, FN, TN, k. **Not here**: how a score is trained (lesson 4), error bars and tests (Math 16 and 17), text scores and perplexity (Advanced A7 to A9), judges (Eval statistics and its neighbours).
**Advanced**: A1 to A10, the page's earlier reading.
**Time**: Reading 33 min, 6 closed; Advanced 28, 5 closed (after round 2).
