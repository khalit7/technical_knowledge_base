# Lesson 13 (Maximum likelihood: where losses come from): the plan

Written before the HTML, 2026-12-22. Course plan: `../../src/course.md` (row 13); world: `../../src/world/README.md`. Numbers: the world's `numbers.json` or `out/numbers.json` from `compute.py`; `check_numbers.py` checks the page against both.
The reader has lessons 0 to 5 and 12. No entropy, KL, convexity, least-squares theory or ridge on the main line; lesson 7's words (ridge) only as a pointer.

## Opening
- Lesson 12 left the question: training sees words, never the habit. Which model should it prefer?
- The puzzle: a simpler loss, 1 minus the probability given to the word that came. The model that states the toddler's true habit has average loss 0.625, the model "sat, always" 0.5. With minus ln: 1.040 against infinite. Which principle picks the loss?

## Sections: question / instance / idea / slogan or formula / wrong idea / figure
1. **Likelihood**: how well does a model explain the words that came? cat, dog, sat, sat: 0.665 x 0.245 x 0.090 x 0.090 = 0.00132 against 1/64 = 0.0156. Read as a function of the model's numbers. Wrong: "the likelihood is the probability that the model is right". Stepper: the product grows factor by factor.
2. **Maximum likelihood and cross-entropy**: which model wins? ln turns the product into a sum; minus and divide by n: average minus ln, 1.658 against 1.040. One knob s (probability of sat, the rest split evenly): top of the likelihood = bottom of the loss. Wrong: "the average changes the winner". Stepper with two curves.
3. **Counting is the maximum-likelihood answer**: slope of each score = q - fraction counted. 0 at (1/4, 1/4, 1/2). Descent goes there. Wrong: "so the answer is the truth": ten moments of lesson 12 give (0.3, 0.1, 0.6); two sats give dog 0. Stepper: bars.
4. **A loss that rewards honesty** (proper): why does 1 minus q fail? Moving 0.01 from cat to sat: 1 minus q gains 1/2 and loses 1/4 per unit, wherever you are, so it runs to the corner; minus ln pays p / q, which is equal for all words only at q = p. Wrong: "minus ln is the only honest one" (squared error on the probabilities is honest too; likelihood is what picks ln). Lesson 14 proves the general inequality. Figure: two curves.
5. **Noise model**: what if the target is a number? Three phrases of 1, 2, 3 words lasting 2, 3, 7 seconds; w seconds per word; normal noise around w x. Minus ln = half the squared errors + constant. Coin: binary cross-entropy. Laplace: absolute error (aside, 1, 2, 9: mean 4, median 2). Slogan. Wrong: "squared error is a neutral default". Stepper: sideways bells.
6. **Prediction minus target**: why is the slope the same? minus ln = L(z) - z y + rest, slope of L = the prediction. Softmax, coin, normal. Condition: output function that matches the noise model. Wrong: "any loss with the right bottom trains as well": squared error through a sigmoid at z = -5: slope -0.013 against -0.993. Figure: the two curves.
7. **Prior and weight decay (MAP)**: what if there is little data? w = 29/14 = 2.071, with N(0, 1) prior 29/15 = 1.933. Posterior in proportion to likelihood x prior. Slope w / tau^2: each step shrinks w. Ten times the data: 2.057. Wrong: "weight decay is a trick without meaning / the prior always matters". Stepper: three curves.
8. **Calibration and temperature**: a model that claims too much. Grown model with scores divided by 0.7: claims 0.529, right 0.362 (report half). Fit one T on the other half: 1.446; gap 0.168 to 0.004. By construction near 1 / 0.7 = 1.429, say so. Wrong: "temperature makes it more accurate". Stepper: reliability diagram.

**Build it**: scores by descent; torch twin; temperature on the grown model. **Summary**: puzzle, table, terms, what is missing (how low can the loss go: lesson 14). **Interview**: closed.

## Order
1 needs lesson 0's bet; 2 needs 1 and ln; 3 needs 2 and lesson 4's slope; 4 replaces the counted words by the habit; 5 replaces words by numbers; 6 compares the slopes of 3 and 5; 7 adds a factor to 5's likelihood; 8 uses 2's loss and 6's slope on one knob.

## Advanced (lesson 12's sections A6 to A9, same anchors rd-s6 to rd-s9, g-*)
Letters; A1 softmax and temperature; A2 the five losses, exponential family, two MLEs, guarantees; A3 proper scoring and calibration on three real models; A4 priors, the triangle, the coin, ridge by hand, invariance.

## Letters
p truth, q model, y target, z score, w weight, x input, m a predicted number, sigma sd of the noise, tau sd of the prior, T temperature, n number of examples, eta step size.

After round 1: section 6 goes word, yes or no, number, then the table; section 7's wrong idea has three cases of the constant 1 / (n tau^2): 1.933, 2.057, 1.933.
