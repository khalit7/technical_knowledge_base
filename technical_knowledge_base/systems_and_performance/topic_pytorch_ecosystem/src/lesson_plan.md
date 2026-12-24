# Lesson 0 (Topic: pytorch-ecosystem, the course root): the plan

Written before the HTML, 2026-12-24. Course plan: `course.md` (row 0); world: `world/README.md`, the by-hand table, stages 0 to 2. Numbers: `lesson0/l0.json` (`lesson0/l0_runs.py`), `world/numbers.json`.

## Opening
First page of the subject, no prerequisites but Python. Puzzle: two programs guess the next character, NumPy (27 lines) and PyTorch (24 lines), and print the same losses. So what is PyTorch for? Answer: change the model and look again (section 7); then everything a loop on paper does not have (section 8).
Core ideas (9): the model, the loss, the slope, the update, the five pieces of a training script, the tensor, autograd, what else PyTorch brings, what it does not do.

## Sections (question; instance; statement; wrong idea; check)
1. **The model**: 'e' in "seehesees": scores 0, 1.7918, 1.0986; exp 1, 6, 3; shares of 10. Stepper, 4 steps.
2. **The loss**: minus ln of the probability given to the character that came; eight losses, mean 1.3002; knowing nothing 1.10.
3. **The slope**: raise the score of 'h' in row 'e' by 0.01. Where 'h' came: -0.40; where it did not: +0.60. Rule: probability, minus 1 where it came. (4 x 0.60 - 0.40) / 8 = 0.25. Why: aside.
4. **The update**: 1.7918 - 4 x 0.25 = 0.7918; all nine at once: 1.3002 to 0.8886.
5. **The five pieces** (data, model, loss, slopes, update) in NumPy on the first page: 1,849 numbers, 3.7612 to 2.1250. (Pieces: data, model, loss, slopes, update.) The slope lines hold for this model only.
6. **Tensor and autograd**: the same in PyTorch; largest difference of a slope 4.1e-08 over 300 steps. Only three lines fewer: that is not the reason. Box: a team's training script.
7. **A second layer**: NumPy with the old slope lines runs, no error, the loss climbs to 29.5362; one number moved by 0.1 shows a slope with the wrong sign; 577 of 1,290 signs wrong. PyTorch: four lines for the new table, none about slopes; 2.2439. Aside: with another start the loss falls and hides it. Aside: the right NumPy lines.
8. **What else**: a table, one count per row, and the lesson: GPU, layers, batches, saving, speed (eager, compiled), several cards.
9. **What PyTorch does not do**: model, data, step size; a wrong loss (8 perfect guesses, 10.5): lesson 2 answers.
(Section 8 counts operator calls as 142 + 295 = 437, forward and backward: the world's 1,083 for a step includes a first optimiser step, which also makes AdamW's memory, and the older pages' 923 a later one.)
Then summary, interview, course map with the six earlier pages (closed).

## Departures from the brief, with the reason
- The second layer does not cost "one line" in PyTorch but four (make, use, step, clear) and an import; counted and said. What holds is: no line about slopes.
- 27 lines of NumPy, not 25, with loading the text.
- With the second layer NumPy's loss rises, so it does show that something is wrong; it does not say what. The silent case (loss falls to 2.13 to 2.14 in six starts) is in an aside, because there the wrong program happens to end lower than the right one, which would need a paragraph of its own.

## Not in the main line
Dispatcher, storage, modules, the optimiser object, broadcasting's cause, timings.

## Advanced tab
The old Reading tab, whole, with its ids; sections 0 to 10 are A0 to A10. The other tabs unchanged after it.
