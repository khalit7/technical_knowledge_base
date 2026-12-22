# Lesson 10 (Gradient descent: curvature and step size): the plan

Written before the HTML, 2026-12-22. Course plan: `../../src/course.md` (row 10); world: `../../src/world/README.md`. Numbers: the world's `numbers.json` (`eight.*`, `bowl.*`), or `out/numbers.json` and `out/grown.json` written by `compute.py`, or `inputs/eos_out.json` (the old edge-of-stability run). First lesson of Part 4; needs lesson 8. Rebuilds "Calculus and optimisation for ML" in place.

## Opening
- What Part 4 is for: lesson 4 said which way is down; now how far to go.
- The puzzle: eight examples, same model, same gradient. Step 2 settles at the lowest loss, step 2.5 bounces between 1.204 and 1.202 for ever. What sets the limit, and can you know it before you train? Answered in section 5 (what), 8 and 9 (before, and during).

## Sections: question / instance / idea / wrong idea / figure
1. **Second derivative**: how fast does the slope change? w cubed at 1 (6.3, 6.03, 6.003); sat's score, 0.0819, and the label is gone. Wrong: steep means curved. Curve and its slope, static.
2. **Taylor approximation**: how far is the line off? w cubed multiplied out; then one update of the eight examples: line, bowl, real. Wrong: the bowl knows where the bottom is (2.58 against 1.46). Static plot.
3. **Step limit**: a bowl by hand, 2w^2 from 1, five steps. Slogan. Wrong: a large slope makes it blow up. Stepper.
4. **Hessian**: lesson 8's turned bowl; its columns by nudging one weight. Wrong: only each weight's own second derivative. Stepper (blocks).
5. **Largest curvature**: every eigenvector is a bowl of its own; the ravine; 2.06 for the eight examples, tested by running. Why it bounces and does not explode: average curvature 0.8 = 2 / 2.5. Wrong: one direction in many cannot matter. Log plot; curvature along the bounce.
6. **Condition number**: why is the walk slow? Three steps on the ravine; the best step 2/11; 23 against 231 updates for ratios 10 and 100. Wrong: just under the limit is fastest. Stepper. One clause for lesson 16 (a round bowl: ratio 1).
7. **Momentum**: the bouncing direction b with step 0.2, by hand. Limit 2(1 + beta)/lambda. Wrong: more is better (0.9 takes longer than none on the ravine). Two paths.
8. **Hessian-vector product**: the largest curvature of the grown model without its Hessian; power iteration (lesson 8). Test by running, reported as it came out. Wrong: power iteration finds the largest (it finds the largest in size: it fails at the start weights). Plot of the runs.
9. **Sharpness**: 8,970 weights, the old run: curvature climbs to 2 / step and stays. Wrong: it is a fixed property of the problem. The old interactive figure.

**Build it**: Hessian by nudging, the limit test, PyTorch's Hessian, a Hessian-vector product, the grown model. **Close**: summary, terms, what is missing (lesson 11), interview.

## Not on the main line
Asides: why a two-sided nudge misses by d^2 (promised by lesson 18); why the bounce at 2.5 does not grow; the best step; momentum's limit.
Advanced: the old page's sections 1 to 12 as A1 to A12 with their anchors; derivatives and the gradients of the losses are lesson 4's and dropped (a pointer stays at `#rd-loss`). A5, A6, A8 and A9 are lesson 11's subject and wait there.

## Letters
w: one weight; d: a nudge or a move; a, b: two weights; f: a function; g: a gradient; eta: step; lambda: a curvature (an eigenvalue of the Hessian); H: the Hessian; v: a direction of length 1; beta: momentum. In Advanced beta is also the smoothness bound: said in its letters table.
