# Lesson 12 (Probability from zero): the plan

Written before the HTML, 2026-12-22. Course plan: `../../src/course.md` (row 12); world: `../../src/world/README.md`. Numbers: the world's `numbers.json` (`habit.*`, `truth.*`, `mood.*`, `grown.*`) or `out/numbers.json` written by `compute.py`; `check_numbers.py` checks the page against both.
The reader has lessons 0 to 4 only. No covariance matrix, eigenvector, entropy, KL or likelihood theory on the main line.

## Opening
- What Part 5 is for: what the probabilities mean (12), why the loss is this formula (13, 14), whether an improvement is real (16, 17).
- The puzzle: the model says 0.665 for cat, 0.090 for sat; sat comes. Was it wrong? What does a number between 0 and 1 claim, and how could anyone check it?
- One moment cannot settle it. The answer needs many moments (section 1), and the rest of the lesson is what can be done with probabilities.

## Sections: question / instance / idea / wrong idea / figure / minutes
1. **Probability**: what does 0.665 claim? The toddler's habit after "cat dog cat": 1/4, 1/4, 1/2. A stream of 10,000 such moments: the fraction of cat goes 0, 0.3, 0.24, 0.265, 0.2508. So the model is wrong about cat, and the one sat did not show it. Three rules (between 0 and 1, add up to 1, "or" adds). A moment that never returns: pool moments with the same claim (27,227 words of the grown model: claimed 0.652, came true 0.643). Wrong: "sat came, so 0.665 was wrong". Stepper. 4
2. **Random variable and distribution**: the loss of the next word is a number that chance decides: 0.408, 1.408, 2.408 with 1/4, 1/4, 1/2. p truth, q model. Wrong: three outcomes, so 1/3 each. Static figure. 2
3. **Expectation**: long-run average of the loss = 1.658. Slogan. Shift rule; sums add; the average of a 0-or-1 is a probability. Wrong: the expected value is what to expect. Stepper. 3
4. **Variance and standard deviation**: 11/16, 0.829. Why square. Scale rule. Stepper. 3
5. **Joint and marginal**: 800 moments, two phrases half each (our recording choice): eighths 1 1 2 / 2 1 1. Stepper. 2.5
6. **Conditional**: keep a row, divide by its total. Product rule, chain of words. Wrong: p(sat | phrase) = p(phrase | sat): 1/2 against 2/3. Stepper. 3
7. **Independence**: dog (1/8 = 1/2 × 1/4) against sat (1/4, not 3/16). What it buys: products, and variances that add (1.375 against 2.75 for the same loss twice). In ML: 5.404 against 2.950. Figure. 3
8. **Bayes' rule**: the mood; sat heard; sleepy 1/2 to 3/4. Same rule with sleepy 1 in 10: 0.25. Coincidence flagged: p(sat | sleepy) is also 3/4. Check: the toxicity filter. Unit-square stepper. 3.5
9. **Density and integral**: the 64,000 starting numbers of the grown model's word table; bars whose area is the fraction; the curve; area 0.01 to 0.02 with 5 strips, 0.1499, against 9,421 of 64,000 = 0.1472. A height of 19.9 is no error. rand() first. Stepper. 4
10. **Normal distribution**: the formula in three steps, then x = 0.02 through it piece by piece (1, 0.5, 0.607, 19.95, 12.1); 0.683 / 0.954 / 0.997; N(mean, variance). Wrong: code wants the variance. Figure. 3
11. **Central limit theorem**: why the bell turns up (average loss of 1, 2, 4, 30 moments, exact), its width, what is not normal (1.0% of held-out losses beyond 3 sd above, against 0.13%). Wrong: all data is normal. Four names in a closed reference. Stepper and figure. 3.5 (Sections 10 and 11 were one section until review round 1; the two-dimensional normal is now in A2.)

**Build it** 2.5: 800,000 moments in NumPy against every claim; the mood; strips against torch.distributions; the puzzle's check on the grown model. **Close** 3.

## Not on the main line
Asides: probability as belief; why the variances of independent variables add; why slopes undo areas (the running total, CDF); where 1/√(2π) comes from.
Advanced: the page's first version, sections A1 to A12, whole: A1 to A3 and A5 extend this lesson; A4 waits for lesson 16; A6 to A9 went to 13 (moved 2026-12-22); A10 and A11 went to 19 (moved 2026-12-22); A12 for 18; the multivariate normal (A2) for 20. EM and hidden causes: the old page has none beyond the list of methods in A9.

## Letters
q model, p truth. L the loss, now a random variable. X in a general rule is any random variable (not lesson 3's batch: said). μ mean, σ standard deviation. x a value. "phrase" and "word" are written out in p(phrase, word). No H, no W for words. In Advanced the old letters stay (p is the model's bet): a table says so.
