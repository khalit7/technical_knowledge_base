# Lesson 4 (Derivatives and gradients): the plan

Written before the HTML, 2026-12-22. Course plan: `../../src/course.md` (row 4); world: `../../src/world/README.md`. By-hand numbers: the world's `numbers.json` (`three.*`); the rest: `out/numbers.json`, written by `compute.py`. `check_numbers.py` checks the page against both.

## Opening
- Part 2's purpose in three sentences (first lesson of the part). Last lesson: scores as W x. Lesson 0 (final): one nudge of 0.001, six slopes, and q − y on trust: recalled in two lines, never redone.
- The puzzle: 336,384 weights need 336,384 extra predictions for one update; 187,824 updates make 63 billion. Where does the exact slope come from, and why q − y?
- 9 core ideas: derivative; derivative rules; the slopes of e^w and ln w; chain rule; partial derivative and gradient; the loss's gradient, q − y; linear approximation; gradient check; kinks and zero slopes.

## Decisions
- **Letters**: w is one number (one weight), W the table; u, v numbers in between; a, b the two inputs of the bowl; Δ a change; f any function. x, y, z, q, L, h as in the course. The nudge is Δw, never h (h is the hidden layer).
- **The order is final**: every rule that section 6 needs (sum, ln, e^w, chain, partial) stands in the main line of sections 1 to 5.
- "The linear approximation" is defined once, in section 1, and used by that name in 4, 5 and 7.
- Section 6 starts from lesson 1's L = ln(total) − z(sat): no quotient rule, no Jacobian. One entry in full (cat, count 2, so score slope 0.665 and weight slope 1.330 differ), then sat.
- The rule (q − y) xᵀ carries its condition: the table whose scores go straight into the softmax. 256,000 of the grown model's 336,384 slopes; the other 80,384 are lesson 5.
- Uphill fastest: among small moves of the same ordinary length. Minus the gradient does not point at the bottom.
- Numbers in the chain rule section are chosen so that the wrong idea (slope taken at w) gives a different answer.

## Sections: question / instance / idea / formula / wrong idea / figure
1. **Derivative**: how steep is a curve at one point? w² at 3: 7, 6.1, 6.01, 6.001; done once in full: 6 + Δw, then 2w + Δw. Linear approximation: 0.6 promised, 0.61 real. Wrong: slope 6 means one step up adds 6. Figure: zoom stepper.
2. **Derivative rules**: must we do this for every function? Table, each row with a nudge. Product: the rectangle 3 by 6. Wrong: multiply the two slopes (1 instead of 9). Figure: the rectangle (static).
3. **Slopes of e^w and ln w**: (b^Δw − 1)/Δw settles on 0.693, 1, 2.303. Pays lesson 1's promise. ln read backwards: 1/w. Wrong: the power rule on e^w. Figure: tangents stepper.
4. **Chain rule**: u = 3w − 1, f = u² at 2: 3 × 10 = 30, nudge 30.009, multiplied out 18w − 6. Wrong: outer slope at w (12). Figure: nudge through two boxes.
5. **Partial derivative and gradient**: a² + 3b² at (1, 1): (2, 6); small moves add up to a dot product; six directions. Slogan. Wrong: it points at the bottom. Figure: map with rings.
6. **The loss's gradient**: above. p − y said once. Wrong: only sat's slopes count. Figures: the road of the nudge (stepper); (q − y) xᵀ (static).
7. **Linear approximation at work**: steps 0.001 to 1: promised 6.652, real 2.396. Figure: loss along the step with the line.
8. **Gradient check**: one-sided, two-sided, too small. Figure: error against nudge, two log axes. **Build it**: three-word model, PyTorch, 12 weights of the grown model, then all 256,000 at once.
9. **Kinks and zero slopes**: relu at 0 (0, 1, PyTorch 0, two-sided 0.5); bottom, top, level point, flat stretch. Figure: stepper.

## Closing
Summary, terms, interview questions; what is missing: the slopes of the weights further back (lesson 5).

## Advanced
Quotient rule, sigmoid, tanh, softplus; the same gradient for squared error, least squares, binary, Poisson and soft targets; the way through the softmax's own slopes; best straight line; steepest under another length; gradient checks in practice; what PyTorch returns at a kink; how the numbers were made.

## Terms, in order of definition
slope, nudge, Δ, tangent, limit, derivative, f′, df/dw, linear approximation; rules; with respect to; chain rule; partial derivative, ∂, gradient, ∇, contour, steepest ascent; total, q − y, ∇_z L, ∇_W L, outer product; η; finite difference, one-sided, two-sided, gradient check; kink, zero slope.
