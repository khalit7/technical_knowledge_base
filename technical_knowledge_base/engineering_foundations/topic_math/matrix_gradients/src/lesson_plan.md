# Lesson 6 (Matrix gradients: Jacobians and vector-Jacobian products): the plan

Written 2026-12-22 before the page. Course plan: `../../src/course.md` (row 6); world: `../../src/world/README.md`. By-hand numbers: the world's `numbers.json`; the rest: `out/numbers.json` (`compute.py`) and `out/build_it.txt` (`build_it.py`).

## Opening
Two texts at once ("cat dog cat", then sat; "dog", then cat). Lesson 5's slope table for each text, added, equals one line, (Q - Y)ᵀ X. Several other products of the same two tables also give a 3 x 2 table without an error. Question: where does the line come from, and how do you find it for a layer you have never seen?

## Decisions
- g: the slopes arriving at a box's outputs (lesson 5's words), G for a batch. No bars in Reading; the Advanced tab explains them once.
- Softmax's Jacobian is symmetric, so it cannot show on which side the row goes. The 3 x 2 table W carries that point.
- 11.107 is the softmax total and 1 / q(sat) only because sat's score is 0: said.
- One entry in full before every rule: softmax (cat for cat, dog for cat), the table (sat's weight for cats over two texts), layer norm (the slope for the 2).
- Derivation first (section 3), the shape rule as the shortcut after it (section 4), with the case where it fails: X is 2 x 2; in Build it, 128 texts and a 128 x 128 table.
- In closed asides or Advanced: why the rows add to 0, the slope of the spread, the trace trick, general index notation, Hessian-vector products.

## Sections: question / instance / formula / wrong idea / figure
1. **Jacobian**: what is the slope of three outputs for three inputs? Nudge cat's score, read a column. q_i (1 - q_i) and - q_i q_j. Jacobian of a table is the table; of relu, a diagonal. Wrong: one slope per output. Figure: stepper, columns fill.
2. **Vector-Jacobian product**: why does nobody build it? (0, 0, -11.107) times the table is q - y; then times W is the slopes for x. Without the table: g q - q (sum of g q). Sizes. Wrong: autograd builds Jacobians. Figure: stepper, from the loss end.
3. **Gradient of a linear layer**: one weight, one text; two texts; recognise the product: Gᵀ X. Slopes for X: G W. Average: divide by n. Figure: stepper on tables.
4. **Shape rule**: gradient has the weight's shape; sizes in letters; try, then nudge one entry. Wrong: it fits, so it is right (Gᵀ Xᵀ). Layout box.
5. **Broadcasting**: repeat forward, add backward: the bias.
6. **Layer norm**: three roads; the slopes with the average removed and the part along the output removed. Wrong: treat average and spread as fixed.
7. **Jacobian-vector product** (forward mode): one run per input; temperature: one knob, all probabilities.
- **Build it**: backward functions in NumPy for table + bias + layer norm + relu + table, against PyTorch; exercise RMSNorm; the grown model on 128 texts, where every product of the two 128 x 128 tables fits.
- Summary, terms, what is missing (lesson 7), Part 2 recap with one problem, interview.

## Advanced
From lesson 5's Advanced tab: M1 to M4, M6, M7, Hessian-vector products, einsum, mistakes, research, the workbench; anchors `mc-*` kept.
