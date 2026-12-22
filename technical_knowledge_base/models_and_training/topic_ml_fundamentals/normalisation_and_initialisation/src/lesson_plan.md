# Lesson 8 (Initialisation and normalisation: how a signal survives many layers): the plan

Written before the HTML, 2026-12-22. Course plan: `../../src/course.md` (row 8). Numbers: `out/*.json`, written by `compute.py`; `check_numbers.py` checks the page against them. Needs lesson 7; Math 5 (slopes pass back through the weights) and standard deviation (lesson 1) in a clause.

## Opening
Lesson 7's network, twenty layers deep, weights started with standard deviation 0.01: after six passes it gives every message the same probability. With 0.177 it learns. The only difference is the size of the random numbers. Why?

## Sections: question / instance / idea / wrong idea / figure
1. **Signal size**: (2, 1) through three layers with the table (1, 1), (1, -1): sizes 1.58 to 4.47; weights times 0.1: 1,000 times smaller; times 0.707: unchanged. Then twenty measured layers: 10^-26, 0.77, 10^14. Slopes about 10^-28, so only the last base learns. Wrong: small is careful, more steps will do. Figures: three starts by hand (choice), twenty layers (log).
2. **Fan-in**: 3 and 4 with weights +1 or -1: 7, -1, 1, -7; average square 25 = 9 + 16. Size out = size in x sd x root n. Predicts 0.08 a layer, measured 0.056. Figure: size against n.
3. **Xavier and He**: 1/root n; ReLU throws away half the average square (7, 0, 1, 0: 12.5), so root(2/n). 20 layers, plain steps, 32 runs each: only He learns (28). He et al. 2015: 30 layers. Check yourself: why 4 suits the Math course's 32 x 32 tables. Aside: why random (two equal units stay equal). Figure: the half that is cut.
4. **PyTorch's default start**: 1/root(3n), neither rule. Lesson 7's eight tanh layers: how different the messages still are at each layer, 0.007 against 0.223 at layer 8; loss 0.342 against 0.291, better in 32 of 32 pairs. Why nobody notices: Adam learns from it at 20 layers (32 of 32), not at 60 (0). Figure: spread by layer.
5. **LayerNorm**: hours next to order values, then (1, 7, 9, 15) to (-1.4, -0.2, 0.2, 1.4). RMSNorm in two sentences. Wrong: then the start no longer matters. 0 of 32 from 0.01: the first step changes the weights by 61%. Aside: why, with the two-way control. Stepper.
6. **BatchNorm**: the same four numbers as one unit's sums for four messages; the 9 gets 0.2 or -1.4 depending on the company. Running averages; a batch of 2 gives -1 and 1. Figure: row or column.
7. **Residual connection**: section 1's 0.1 table with the shortcut; slope 1 + 0.1. The sizes add up: He without a norm reaches 290. Stepper: a block, forward and back.
8. **Together, measured** (Adam, 20 and 60 layers, five networks, 32 runs a cell). LayerNorm alone does not help, shortcut + LayerNorm is the only row that learns from every start. ResNet's table and what it does not say. Figure: every run as a dot. Aside: the same with plain steps.

**Build it**: the signal through twenty layers in NumPy for three starts; three networks in PyTorch on the inbox; BatchNorm's kept averages. **Close**: ideas, slogan, what to take when, terms, what is missing (lesson 9), interview.

## Advanced
The old Reading tab, whole, with its ids; headings A0 to A6 keep the old numbers. Corrected: decision 12 (Xavier and the sigmoid), "barely cares about its initialisation", N1 to N3, versions.

## Letters
n the fan-in, sd the standard deviation of the starting weights, x a list, f(x) what a block adds. No sigma, no mu.
