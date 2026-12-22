# Lesson 1 (Linear and logistic regression): the plan

Written before the HTML, 2026-12-22. Course plan: `../../src/course.md` (row 1); world: `../../src/world/README.md`. Numbers: the world's `numbers.json` (`times.*`, `first.*`, `updated.*`, `best.*`, `model.*`, `corners.*`, `measured.table`), or `out/numbers.json` written by `compute.py`; `check_numbers.py` checks the page against both. Needs lesson 0, Math 4 and 7.

## Opening
Lesson 0: a rule with two weights, moved by the machine, judged on held-out messages. This lesson: how the numbers in the rule are found, and what they mean. Puzzle: a customer asks "how long will it take?". Four old messages with their length and minutes. Where does the best line go? And can the same idea answer "is it urgent?", whose answer is no number?

## Sections: question / instance / idea / wrong idea / figure
1. **Linear regression**: where does the best line go? Guess = weight x clue + base. By eye 10 x + 12: errors 2, -10, 12, 8, mean square 78; 14 x + 5: 5, -11, 7, -1, mean square 49; always 40: 294. Why squares: one clause. Wrong: the best line goes through as many points as it can. Widget: two sliders, bars for errors.
2. **Fitting the line**: solve, or walk down. Slopes 0 gives 30w + 10b = 470, 10w + 4b = 160, so 14 and 5; from (10, 12) slopes -25 and -6, step 0.05, 58.63 after one, 49 in the end. Wrong: descent gives an approximation of another line. Stepper: the line after 0, 1, 10, 100, 1,000 steps.
3. **Reading a weight**: two clues (length; damaged goods, 0 or 1) on the inbox: 1.38 per word, 14.9 if damaged, 6.2. "All else equal". Wrong: the weight is a cause. Figure: two parallel lines through 260 messages.
4. **Collinearity**: two clues that say the same thing (words, characters). Six inboxes: word weight 1.37 to 1.42 alone, 0.96 to 1.68 beside its twin, same guesses. Figure: 30 inboxes on one slanted line.
5. **One-hot encoding**: a word as a clue. One column per topic; numbering topics fails (16.80 against 16.82 without, 15.41 one-hot, 15.40 the least possible). One column left out is the reference; kept, it is section 4's twin (add 5 to all, take 5 off the base).
6. **Feature scaling**: (clue - mean) / sd. Raw 1.38 against 14.9; per sd 18.8 against 5.6: the order turns round. Descent: 4,990 steps in words, 65 in tens of words, 1 scaled. Curves.
7. **Logistic regression**: score, sigmoid, probability. A line on 0/1 labels gives Tom -0.11 and a 14-hour, 3-mark message 1.71. Hand-made model: z = 5 ... q. Odds: one point of score multiplies the odds by 2.718. Wrong: a weight adds to the probability. Figure: the eight on the S-curve.
8. **Fitting it**: the loss is minus ln of the probability given to the truth; slope q - y; one update on the eight, 0.678 to 0.319; no formula, so walk; best 0.258 with two mistakes. Stepper on the plane.
9. **Decision boundary**: score 0 is probability one half; hours + 2 marks = 8; z > 2.5 trades Hugo for Omar. Wrong: 0.5 is a law.
10. **Softmax regression**: one line per class; three teams (1, 2, -1); two classes give the sigmoid of the gap.
11. **Feature engineering**: what a line cannot do. Four corners, two sums that contradict; the product clue: 2 long + 2 regular - 4 product - 1. Inbox: 0.838 against 0.905, best possible 0.905. Reading the weights back: -0.84 + 1.19 = +0.35, the rule's own. Figure: share urgent against waiting for the two kinds; corners.

**Build it**: the four times (lstsq, descent); the eight in PyTorch and scikit-learn, penalty on and off; the inbox with three made-up clues. **Close**: summary with a decision table, terms, what is missing (lesson 2), interview.

## Boxes "In a real system": 2 (nn.Linear), 8 (BCEWithLogitsLoss), 10 (output head), 11 (baseline, linear probe).

## Advanced
A1 linear regression in matrices (closed form, Gaussian noise, polynomials, R squared), ridge, lasso, elastic net; A2 separable classes: weights without end; log-odds and hyperplane, circles; A3 scikit-learn's penalty; A4 naive Bayes, whole, with its picture; A5 scaling methods, condition numbers, scikit-learn's example corrected; A6 which output for which target, softmax in four facts, the cost of a large vocabulary; A7 how the numbers were made.

## Letters
x a clue (one number in 1 and 2, the list of clues from 3), w, b (the base; "bias" in code), y the target, ŷ the guess in minutes, L, η, z, q, e, ln. Errors have no letter: error = real minus guess. No subscripts: weights are named by their clue. No λ, σ, p (A6 keeps p nowhere).
