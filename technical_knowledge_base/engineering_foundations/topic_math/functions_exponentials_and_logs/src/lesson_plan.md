# Lesson 1 (Functions, exponentials and logs): the plan

Written before the HTML, 2026-12-22. Course plan: `../../src/course.md` (row 1); world: `../../src/world/README.md`. Numbers: the world's `numbers.json` (`three.*`), or `out/numbers.json` written by `compute.py`; `check_numbers.py` checks the page against both.

## Opening
- Last lesson: one prediction and one update of the three-word model; it used "e to each score divided by the total" and "minus the natural log" without saying why.
- The puzzle, as a failure: the grown model reads the first held-out story (217 words). Multiply its shares for the words that came and Python prints exactly 0.0. A log rescues it. Why e, why a log, and how do you read L = −Σ y_i ln q_i?
- 9 core ideas: function; sum and product; exponential and e; logarithm; softmax; sigmoid; the negative log loss; log axes; the five steps.

## Sections: question / instance / idea / formula / wrong idea / figure
1. **Function**: what does f(x) say? sat's score as dogs are heard, f(d) = 2 − 2d; relu after f, order matters. Wrong: f(2) is f times 2. Figure: machine and graph (stepper).
2. **Sum and product**: what do Σ and Π do? Shares 0.5, 0.1, 0.8 (chosen): 1.4 and 0.04. One-hot and indicator as a switch; loop index against free index, z_i ÷ Σ_j z_j. Wrong: the letter under Σ matters outside. Figure: the loop's table (stepper).
3. **Exponential and e**: what does a number in the exponent do? 2^x; the product rule; e as (1 + 1/n)^n: 2, 2.25, 2.441, 2.613, 2.705. Not used: its slope (lesson 4). Wrong: x² and 2^x. Figure: growth in ever smaller steps (stepper).
4. **Logarithm**: e to what power? ln 7.389 = 2; rules on 2 × 3; near 1 and near 0; log₂, log₁₀, nats and bits. Slogan. Wrong: ln of a sum. Figure: the graph (static).
5. **Softmax**: scores to shares: 7.389, 2.718, 1 over 11.107; a gap of 1 is a factor of e; adding 5 changes nothing; why not divide the scores; why e and not 2; proportional to; argmax. Figure: blocks (stepper).
6. **Sigmoid**: softmax with two words, one score at 0: 0.731; its inverse, the logit. Wrong: a sigmoid on each of three scores. Figure: the S curve (static).
7. **The negative log loss**: product to sum on 0.5, 0.1, 0.8, then on the story (0.0 at word 213; 762.26); its shape (0.408, 1.408, 2.408; "an important moral", 16.93). Lesson 13 says why it is the right loss. Figures: the story (stepper), the loss curve (static).
   **Build it**: softmax and the loss in NumPy, checked with PyTorch, then the story.
8. **Log axes**: equal distance is equal factor; the grown model's learning curve; a power law is a line. Figure: two views (buttons). Since review round 1 the power law's formula and figure are on Advanced, and "probability" replaces "share" on the page.
9. **Five steps**: name, shape, read, plug, extremes, on the cross-entropy loss, then on equation 1 (page 2) of Hinton, Vinyals and Dean 2015, softmax with a temperature (sums and exponentials only, letters z and q as here). Then a table of marks: log, argmax, indicator, ∝, hats, bars. Figures: one stepper each.

## Closing
Summary for later, terms, interview questions (closed), what is missing: where the scores (2, 1, 0) come from (lesson 2, vectors).

## Advanced
The attention equation read with the five steps (old root, section 5; needs lessons 2 and 3); GPT-1's objective, the story's log share as a paper writes it; more notation habits; any base will do; run details.

## Terms, in order of definition
share, function, input, output, graph, relu, composition, parameters; Σ, index, Π, one-hot, indicator, free index; power, exponent, base, exponential, e, exp; ln, inverse, log₂, log₁₀, nat, bit; score (logit), softmax, ∝, argmax; sigmoid, logit function; loss, negative log-likelihood, cross-entropy; log axis, power law; shape, temperature, hat, bar.
