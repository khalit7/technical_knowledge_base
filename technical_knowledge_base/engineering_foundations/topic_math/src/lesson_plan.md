# Lesson 0 (Topic: math, the course root): the plan

Written before the HTML, 2026-12-22. Course plan: `course.md` (row 0); world: `world/README.md`. Numbers: `world/numbers.json` (`three.*`, `grown.*`); everything else from `lesson0/l0_numbers.py` (out: `lesson0/l0.json`).

## Opening
- First lesson; needs multiplication, addition and a calculator. What Part 1 is for, in two sentences.
- Puzzle: the toddler said "cat dog cat"; the model bet on cat (0.665); the word was sat (0.090). What arithmetic made the guess, how wrong was it, what changes?
- Core ideas (5): Scores; Softmax; The loss; The gradient; The update.

## Sections (question; instance; statement; wrong idea; check; in ML)
1. **Scores**: how does the model rate each word? x = (2, 1) counts, W six weights, z = (2, 1, 0). Stepper, one row at a time. Wrong: a score is a probability. Check: after "dog". In ML: nn.Linear, GPT-2's 50,257 x 768 last layer. Aside: what counts leave out.
2. **Softmax**: from scores to probabilities. e^2, e^1, e^0 = 7.389, 2.718, 1, total 11.107. Stepper. Wrong: divide the scores by their total (0 for sat; negative after "dog"). Aside: why e. Check: add 10 to every score.
3. **The loss**: how wrong was the guess? ln on three numbers (1, 0.665, 0.090). -ln q(sat) = 2.408; 1.099 for an even guess. Plot. Wrong: a loss is a percentage. Aside: why not 1 - q. Check: which probability gives 0.693.
4. **The gradient**: which way should each weight move? One nudge of 0.001: -0.910. Plot with the slope line. Then q - y times the count for all six. Wrong: the slope is the amount to move. Aside: all six nudges against the shortcut. In ML: loss.backward().
5. **The update**: new weight = old - step x slope. Stepper: new weights, scores, probabilities, loss 1.773. Repeated updates plot. Box: one example has no best weights. Aside: why 0.635 and not 0.665. Check: what happened to the guess after "dog".
6. In code: NumPy, then PyTorch, real output. Exercise: the word was dog.
7. The same arithmetic at real size: the grown model, 336,384 weights, two real predictions, three losses.
8. Where the seven parts enter: the trace with the part badges, one step per part.
Then Summary for later, interview questions (closed), the course map.

## Not in the main line
Transpose, nabla, rank, eigenvalue, curvature, learning-rate symbol. "Vector", "matrix" and "gradient" named once with a plain definition. No step limit (lesson 10).

## Advanced tab (on lesson 22 since 2026-12-22)
The old root's map, step table, hats, symptom table, reading an equation, glossary, with the four errors of the inventory fixed.
