# Lesson 8 (Eigenvectors and symmetric matrices): the plan

Written before the HTML, 2026-12-22. Course plan: `../../src/course.md` (row 8); world: `../../src/world/README.md`. Numbers: the world's `numbers.json` (`habit.*`, `svd.WtW`), or `out/numbers.json` written by `compute.py`; `check_numbers.py` checks the page against both. Second lesson of Part 3; needs lesson 7.

## Opening
- Lesson 7 ended with a matrix that is a single number along (1, 1) and along (1, -1).
- The puzzle: a model that looks only at the last word. Let it talk. After 20 words the probability of "cat" is 0.4, whatever the first word was; the distance shrinks by -1/4 per word, and -1/4 is nowhere in the table.

## Sections: question / instance / idea / wrong idea / figure
1. **Markov chain**: where does the habit settle? One step by hand (three ways to a cat), hence the flipped table P (one column per last word), used from here on. Wrong: the average of the rows (0.417). Bars, stepper.
2. **Eigenvector and eigenvalue**: the three directions of P checked by multiplying (1, 0, -1/4); the start split into them. The puzzle is answered. Then "cat or another word", a 2 x 2 matrix A that can be drawn. Slogan. Wrong: the eigenvalue is the stretch of any arrow. Plane, stepper.
3. **Characteristic equation**: found by hand for A in two steps (sends a vector to 0; so its determinant is 0). Wrong: this is how computers do it. Slider for lambda.
4. **Diagonalisation**: V Lambda V^-1 for A, powers. Then the two failures: quarter turn (none), shear (too few); a repeated eigenvalue is harmless in I. Blocks, stepper.
5. **Power iteration**: code; the 3-word and the 2,000-word habit on a log axis. Wrong: it finds the largest stretch (5 against 6.708). Static log plot.
6. **Spectral theorem**: W^T W; orthonormal, orthogonal matrix, V^T instead of V^-1. Wrong: eigh on any matrix. Circle, stepper.
7. **Positive definite**: lesson 4's bowl as x^T S x; bowl, tilted bowl, trough, saddle. Wrong: positive entries. 3D stage.
8. **Covariance matrix**: four phrases; average products. Wrong: forgetting to centre. Shares its figure with 9.
9. **PCA**: the same phrases, then 2,000 word vectors. Reported plainly: two directions hold 14.7%. Wrong: much variance means important (measured on the loss); the cause is which rows are counted, and how often. Scatter and word map.

**Build it**: eigh and eigvals against PyTorch; the 2,000-word habit; PCA of the word vectors. **Close**: summary, terms, what is missing (lesson 9), interview.

## Not on the main line
Asides: why the long run equals the word frequencies; why different eigenvalues give independent eigenvectors; why perpendicular; why no direction beats the first; the complex pair of the 2,000-word table.
Advanced: the guest [(3, 0), (4, 5)] by hand with trace and determinant; why a habit always has the eigenvalue 1; complex eigenvalues and the 30-degree turn; eigenvalues and vanishing gradients (two counterexamples, the paper's own words); spectral normalisation; four tests for positive definite; level sets; Cholesky; drawing correlated numbers; PCA on four points; why the full theorem holds; how the numbers were made.

## Letters
q: the model's probabilities. P: the habit, one column per last word. A: the 2 x 2 habit "cat or another word" (and a guest in 5). v: an eigenvector, lambda: an eigenvalue. V: eigenvectors as columns, Lambda: eigenvalues on the diagonal. S: a symmetric matrix. X: a data table, C: its covariance. W, x as in the world. a, b: the two entries of a vector. t: words later; k: a power; n: a size. alpha: ridge.
