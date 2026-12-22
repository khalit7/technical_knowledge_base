# Lesson 7 (Rank, projections and least squares): the plan

Written before the HTML, 2026-12-22. Course plan: `../../src/course.md` (row 7); world: `../../src/world/README.md`. Numbers: the world's `numbers.json` (`rank.*`, `three.*`), or `out/numbers.json` written by `compute.py`; `check_numbers.py` checks the page against both. First lesson of Part 3; needs lessons 2, 3 and 4.

## Opening
- What Part 3 is for (three sentences), then lesson 3's solve: two phrases, two weights.
- The puzzle, as a failure: three timed phrases, two weights ("seconds per cat", "seconds per dog"), and `solve` refuses. The same wall from the other side: W can never give the scores (0, 0, 1).
- A table says what is the matrix, what is chosen (two numbers) and what is wanted (three numbers) in each: scores, matrix W, unknown x; times, matrix X, unknown w.

## Sections: question / instance / idea / wrong idea / figure
1. **Span**: what can a matrix reach? All mixes of W's two columns: a sheet; third score = first minus twice the second. Wrong: three outputs, so any three numbers. 3D stage.
2. **Independence**: does another column add anything? A third input ("bell") with column (2, 1, 0), then (0, 0, 1). One recipe or many. Wrong: independent means at a right angle. 3D stage.
3. **Rank**: how many directions really count? W, the rank-1 update, a product through a narrow middle; 1,000 × 2,000 scores of the grown model measure 128 with a tolerance and 1,000 without. Wrong: full rank means that every direction matters. Log plot.
4. **Projection onto a span**: the closest reachable scores to (0, 0, 1): (1/6, −1/3, 5/6). Slogan. Wrong: get two right and leave the third. 3D stage.
5. **Normal equations**: how to find it: column · error = 0, twice. Two equations by hand, then W^T W x = W^T s. Wrong: W has an inverse. Blocks.
6. **Least squares**: the timed phrases, by the right angle and by slope 0 (one partial derivative in full): the same equations, w = (0.6, 0.5). Wrong: least squares is the only "best". Widget: two sliders.
7. **Ridge**: three long phrases with nearly equal counts give −1 and 2 seconds; α on the diagonal. Wrong: ridge finds the truth. Slider for α.

**Build it**: fit() against lstsq and autograd; the least-squares copy of the grown model's scores (100,000 places, one matrix); 140 examples with and without ridge. **Close**: summary, terms, what is missing (lesson 8), interview.

## Not on the main line
Asides: softmax sees only gaps, so other scores would do; one recipe exactly when independent; rows and columns give one rank; Pythagoras; why independent columns give one solution; how the copy was judged.
Advanced: basis and coordinates; elimination; null space, rank-nullity and its proof; the four subspaces; the softmax bottleneck; projection matrix; orthonormal columns, Gram-Schmidt and QR; the line through three points; squared conditioning; how the numbers were made.

## Letters
W, x, z, q, y, X as in the world README. s: wanted scores (lesson 3's letter). w: the weights that are fitted (one row of W before). y: the numbers to be matched; in lesson 0 the one-hot target. f: the sum of squared errors. a, b: amounts in a mix. α: ridge strength (the old page's λ is kept for eigenvalues). The error has no letter. No n, e or H for vectors.

## Terms, where shown and defined
mix, column (1); span (1); independent, dependent (2); null space (2, named only); rank, tolerance, strength (3); projection, error (4); normal equations (5); least squares, bias as a column of ones (6); ridge, α, weight decay (7).
