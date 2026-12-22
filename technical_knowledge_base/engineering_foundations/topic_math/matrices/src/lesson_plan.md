# Lesson 3 (Matrices: shapes, products and maps): the plan

Written before the HTML, 2026-12-22. Course plan: `../../src/course.md` (row 3); world: `../../src/world/README.md`. Numbers: the world's `numbers.json` (`three.*`, `matrices.*`, `eight.*`), or `out/numbers.json` written by `compute.py`; `check_numbers.py` checks the page against both.

## Opening
- Last lesson: a dot product is a score. W is three rows of weights, one per word, and z = W x was never opened.
- The puzzle, as a failure: a layer with weights (1, 1) counts words; its predictions 1, 2, 3 are exactly right, and three lines of PyTorch print a mean squared error of 1.3333 without a warning. Answering 2 every time would score 0.667, better than being right.
- Two questions: what does each operation do to shapes (sections 1 to 5), and what does a weight matrix do to its input (6 to 9)?

## Sections: question / instance / idea / wrong idea / figure / minutes
1. **Matrix times vector**: rows or columns? W x = (2, 1, 0) as three dot products, then as 2 × cats column + 1 × dogs column. Slogan. Wrong: `*` for `@`. Stepper. 3.5
2. **Matrix times matrix**: two phrases side by side as columns. Shape rule; multiply-adds (12; 272,384 for the grown model). Wrong: the order can be swapped. Stepper. 3.5
3. **Transpose and batch**: one example per row, so Z = X Wᵀ; why nn.Linear(2, 3) holds a 3 × 2 weight; row times column against column times row. Stepper. 4
4. **Broadcasting**: the rule in three lines, a bias, then the puzzle: a 3 × 3 table of differences, 12/9. Wrong: a wrong shape raises an error. Stepper. 3.5
5. **Einsum**: letters are loops; no transpose needed; the cost is the product of the letters. Table. 2.5
6. **Linear map**: X sends a word's two weights to its two scores: (1, 0) to (2, 0), (0, 1) to (1, 1), sat (1, −2) to (0, −2). W's sheet in 3-D. Wrong: a matrix can bend or shift. Animated plane. 3.5
7. **Composition**: stretch and quarter turn in both orders; two layers without relu are one (15 weights do the work of 6). Animated planes. 3.5
8. **Inverse**: the best weights of the eight examples from X w = ln p, by school algebra; the undoing read off the solution. Wrong: training could do this. Lines crossing. 4
9. **Determinant**: area 2 for X; 0 when the second phrase is the first one twice, so nothing can undo it. Wrong: it measures size. Presets with buttons. 3

**Build it** 2.5: matmul with three loops, the grown model on three phrases, the check against nn.Linear, the solve. **Close** 3: summary, Part 1 recap, one problem over lessons 0 to 3, interview questions.

## Not on the main line
Asides: why flipping a product reverses it; why relu cannot be folded into a matrix; the 2 × 2 inverse formula; why the best weights are not unique (the world's `eight.W_best` is the centred version); why ad − bc is an area.
Advanced: four readings of one product (outer products), three weight layouts (papers, PyTorch, GPT-2's Conv1D), attention as shapes, einsum strings of attention and einops, elimination on 3 × 3 and what it costs, determinants beyond 2 × 2, FLOPs, how the numbers were made.

## Letters
x, W, z, q, X, Z as in the world README. w: one word's two weights, written as a column. A, B: any two matrices. n: examples; d: numbers per input; m: outputs. i, j, k: places. a b c d: the entries of a 2 × 2 matrix (section 9 only). p is avoided: "wanted probabilities".
