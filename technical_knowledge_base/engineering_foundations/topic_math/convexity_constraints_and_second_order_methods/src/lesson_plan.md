# Lesson plan: Convexity, constraints and second-order methods (lesson 11 of 22, part 4, a wider lesson)

**Question**: two people train the three-word model from different starts and end at the same loss; with the two-layer model they end at different ones. When is the bottom guaranteed, and what if some answers are not allowed?
**Slogan**: A multiplier is the price of a constraint.
**Needs**: lesson 10 (Hessian, step limit), 8 (eigenvalues, bowls), 7 (least squares, ridge), 4 (contours, gradient), 5 (two-layer model). Lessons 12 to 19 are not read yet: entropy and KL are named only.
**Budget**: 31 to 33 minutes, about 7,300 words.

| Section | Idea | Worked instance | Figure |
|---|---|---|---|
| Start | the puzzle | 100 starts of each model: 100 at 1.040; 40, 48 and 12 at 1.040, 1.069, 1.099 | loss curves |
| 1 Convex function | the chord never runs below the graph | w² from -1 to 3; (ab - 1)², two weights in a row: 0, 0 and 1 in the middle | stepper, chords |
| 2 Curvature test | no negative curvature anywhere | Hessian of (ab - 1)² at (0, 0): -2 and 2 | both models on a line between two weight tables |
| 3 Global minimum | flat = lowest; not speed, not that a bottom exists, not one place | the dead units: ln 3 and the average | A and B; the single example that never arrives |
| 4 Constrained minimum | no downhill direction left that is allowed | (a - 5)² + 3(b - 2)² with a + b = 3: (2, 1) | contours and the line, stepper |
| 5 Lagrange multiplier | the price of the limit | μ = 6; limit 3.1 saves 0.5925 | best loss against the limit |
| 6 KKT conditions | at most: price 0 or limit reached | lesson 7's stopwatch with a limited squared length: price 1 = ridge α 1 | disc and rings, stepper |
| 7 Newton's method | jump to the bottom of the local bowl | 2a² - 4ab + 5b² from (2, 1); the eight examples fly off, halving repairs | jump against bowl |
| 8 Quasi-Newton and relatives | curvature from what gradients already say | two slopes give a curvature | race on the eight examples |
| Build it, Summary, Part 4 recap and problem, Interview | | | |

**One sign convention**: minimise the loss while used ≤ limit; minus the gradient of the loss = μ × the gradient of used. Only the Advanced tab keeps the book's λ for an equality.
**Letters**: μ multiplier, α ridge strength, λ eigenvalue, m a share between 0 and 1. The limit's function is a word, "used" (g would read as the gradient).
**Traps**: a dead unit is why the two-layer model stops here, but the product of weights (not relu) is why it is not convex; the counts 40, 48, 12 belong to one step size and one way of drawing; full Newton jumps fail on a convex loss.
