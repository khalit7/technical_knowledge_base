# Expert check of the polish, lesson 4

## Change

1. **Section 9: "Is the gain large? Not here."** There was no gain at all: hinge came out lower, 89.7% against 90.1%. Write: "**Does it pay here?** No."
2. **Section 9: "(With the six clues alone, hinge called nobody urgent.)"** True, but the reader will blame the fitting. It is neither the penalty nor the fitting: I solved hinge exactly without any penalty (linear programming), and on all 12 inboxes tried the best line calls nobody urgent on the held-out messages; its average price equals that of always scoring −1, 2 × the urgent share (0.364). It is not a law of hinge either: with the made-up clues it calls 10 to 14% urgent. Write: "(With the six clues alone, hinge called nobody urgent. That is no accident of the training: on these messages no line has a lower hinge price than always answering 'not urgent'.)"

## Right

- **Hinge numbers:** my reruns on the six inboxes give 89.7% (LinearSVC, C = 1), 89.8% (SVC) and 90.2% (no penalty) for hinge, 90.3% for cross-entropy without penalty, against your 90.1% with one. So the two are practically level. Six more inboxes: 90.6 to 90.7% against 91.3%.
- **Section 2:** 1.39 ÷ 0.1 = 13.9; the guesses of a line do move together.
- **Section 3:** "pulls neither way" agrees with the box (0 lies between −1 and 1) and with the figure's sum of the pulls.
- **Section 4:** 78.4 is the lowest average absolute error of the three lines ("has the lowest one" is a loose "one"; "has the lowest average absolute error" is clearer). The box now stands alone: the rule for error 0 comes before its use, and both sums are 0. No text still points to section 2 for that rule.
- **Section 6:** the brackets, the Huber clause, 0.86 against the hand-made 1, and the shorter LLM sentence.
- **Section 9:** 1 − sigmoid(z) = sigmoid(−z); hinge's score is not tied to the share; weight decay is in Math 13, section 7; the triplet sentence.
- **Summary and interview:** nothing there relies on a cut sentence.

Script: expert_l4/hinge.py.
