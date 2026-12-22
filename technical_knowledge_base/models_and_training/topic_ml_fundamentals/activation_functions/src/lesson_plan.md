# Lesson 7 (From a line to a network: hidden layers and activations): the plan

Written before the HTML, 2026-12-22. Course plan: `../../src/course.md` (row 7); world: `../../src/world/README.md`. Numbers: the world's `numbers.json` (`corners.*`, `measured.small.*`), `out/numbers.json` written by `compute.py`, `inputs/configs_2026-12.json` and `inputs/dead_relu_toy.json`; `check_numbers.py` checks the page against them. Needs lesson 1, Math 5, and held-out data (lesson 0).

## Opening
Part 3 in two sentences. Lesson 1: a line cannot let waiting mean the opposite for new and regular customers; a made-up product clue repaired it, and we could make it because we had written the rule. Puzzle: can a program find the missing clue by itself?

## Sections: question / instance / idea / wrong idea / figure
1. **Hidden layer**: can new clues be made from the old ones? h1 = ReLU(long - regular), h2 = ReLU(regular - long), z = 2 h1 + 2 h2 - 1: -1, 1, 1, -1. Wrong: a hidden unit's meaning is given by somebody. Stepper: the network on the four cases.
2. **A ReLU unit is a fold**: 4 - ReLU(hours) + ReLU(hours - 5) + ReLU(hours - 12) at 2, 8, 14 hours: 2, -1, 1. On the plane: a fold along a line. Figures: the bent score; the four cases with two edges; 1 to 8 units copying a real curve.
3. **Nonlinearity**: what if the bend is left out? The same three units give hours - 13; the corner network says -1 everywhere. Inbox, 4 seeds: line 83.1%, two layers of 32 without bend 83.1%, with 88.0%. Wrong: more weights, more ability (1,313 do the job of 7).
4. **Learning the hidden layer**: start 1 first: a unit off in all four cases has slope 0, the run stops at 0.477. 4,000 starts: 15, 35, 53, 89% (200 starts had given 23, 30, 51, 88). Why width helps: no start with fewer than two units on was solved. Figure: loss curves with plateaus.
5. **Width and depth**: the tent once, twice, three times: 2, 4, 8 pieces with 2, 4, 6 units; one layer needs 7 for 8. On the inbox neither matters beyond 8 units. ImageNet: 18 against 34 layers (He et al.). Aside: universal approximation and what it does not promise. Stepper.
6. **Saturation**: four sigmoids in a row from 2: 0.105, 0.0218, 0.0048, 0.0011; ReLU 1. Tanh. Eight layers on the inbox.
7. **ReLU and dead units**: one step of 1 instead of 0.1 kills a unit; how to count them; the digits runs. GELU and SiLU: smooth at the corner.
8. **Gated units**: one unit, gate sum 1 - 2 regular, value 2 long - 1, solves the four cases. Width rule 8 d / 3. Shazeer's table. Released models.

**Build it**: weights by hand (NumPy), learned from 20 starts (PyTorch), counting units that never switch on, a SwiGLU block's weights. **Close**: ideas, slogan, which activation when, terms, what is missing (lesson 8), interview.

## Boxes "In a real system": 3 (two linear layers in a row), 4 (more units than the job needs), 8 (reading a config).

## Advanced
The old Reading tab, whole, with its ids; `#s-out` keeps its table and points to lesson 1. The Activation atlas and Inside real models stay as they are.

## Letters
x the clues, h the hidden layer after its bend, W1 and W2 the tables, b1 and b2 the bases, z the score, q the model's probability; t for the tent's height; g and u the two sums of a gated unit; d the width of the block's input (8). No sigma: "sigmoid" is written out.
