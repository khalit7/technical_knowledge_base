# Lesson 11: Why won't it learn? Debugging a training run

Course plan: `../../src/course.md` (row 11); world: `../../src/world/README.md`. All numbers: `compute.py`, 32 runs a row (8 starts on 4 inboxes).

**Question.** Two runs end at the same bad loss, one with mixed-up labels, one with dead units. The curve cannot tell them apart. Which question can, and in what order do you ask when you do not know what is wrong?

**One idea.** A run is an experiment. Each check cuts the possible causes in two, and the cheapest check comes first.

| Section | Core idea | World numbers | Figure |
|---|---|---|---|
| Start | the puzzle | held-out 0.49 and 0.48, healthy 0.30 | two curves that become one |
| 1 | first loss; loss of always giving the share | 0.690; about 0.48; digits 2.306 | healthy run with its lines |
| 2 | looking at a batch | age in minutes: first loss 8,500; hours by label 15.0/9.8 against 10.9/10.7 | averages by label |
| 3 | overfitting one batch | 32 of 32 against 0 of 32 | loss on the same 16 messages |
| 4 | silent units, update ratio, loss of a perfect answer | 100% and 0; a ruined run: 0, 4, 22, 26 of 32 saved by four repairs | ratios at step 1 and 50 on a scale of powers of ten |
| 5 | loss curve | four faults; never cleared 0.494, its twin 0.380 | four curves to choose from |
| 6 | training, held-out, new data | leak 96.0% in the test, 83.2% in use | four bars and the share |
| 7 | changing one thing at a time | batch 256 and step size 0.01; batch 32 in pairs, 26 of 32, but 1 of 32 at equal steps | 32 pairs |
| 8 | the order of the checks | run C: scores (64, 1) against labels (64,) | the path of the six checks; run C, step by step on the main line |

**Slogan.** Make it fail small, then change one thing.

**Recalled in a clause and linked, not taught**: leak (2), measures (3), dead units (7), starts, sizes, BatchNorm (8), step size, equal tries (9), overfitting and its brakes (10).
**Closes Part 3**: a line for each lesson and one optional combined problem.
**Advanced**: symptom table, first NaN, loss scaling, non-determinism, large runs, more checks, how the numbers were made.
**Taken over from the root**: the tabs "When training goes wrong" and "Training lab", with all their ids.
