# Lesson 14 (Entropy, cross-entropy and KL): the plan

2026-12-22. Course plan: `../../src/course.md` (row 14); world: `../../src/world/README.md`. Numbers: the world's `numbers.json` or `out/numbers.json` from `compute.py`; `check_numbers.py` checks the page against both.
The reader has lessons 0 to 5, 12 and 13. No Taylor series, curvature or convexity on the main line.

## Opening
The honest model's average loss on the habit is 1.040, not 0. Why? And how much of lesson 0's model's 1.658 is its own mistake?

## Sections: question / instance / idea / wrong idea / figure
1. **Surprise**: how much does one word tell you? sat 1 bit, cat 2 bits, the model's sat 3.473 bits = 2.408 nats. Halvings; bits and nats. Wrong: "a word has one surprise". Stepper.
2. **Entropy**: how unpredictable is the toddler itself? 1/4 x 2 + 1/4 x 2 + 1/2 x 1 = 1.5 bits = 1.040 nats; 24 questions for 16 words. Wrong: "it counts the possible words" (98% sat: 0.161 bits). Stepper and curve.
3. **Cross-entropy**: what does believing the wrong habit cost? The questions for "dog" cost 1.75; the name: frequencies of one crossed with surprises of the other; the model 2.391 bits = 1.658 nats, lesson 13's loss. Wrong: "it is symmetric" (1.585 against 1.667). Stepper of blocks.
4. **KL divergence**: how much is the mistake? 1.658 - 1.040 = 0.618; word by word -0.245, 0.005, 0.857. Never negative (aside: ln x is at most x - 1), which settles the honest model, lesson 13's counts and section 2's questions. Slogan. Wrong: "no test can be below the floor". Stepper.
5. **The two directions**: 0.625 against 0.5 bits by hand; one bell for two hills: covering (18.9% in the valley) or picking one. Wrong: "KL is a distance". Stepper.
6. **Perplexity**: e to the loss; 2.83, 3, 5.25; the grown model 19.1 beside 2,000, 222, 38.7. Wrong: "19 words at every place". Bars.
7. **Bits per byte**: the same model has perplexity 19.1, 365.3 or 5.0; GPT-2 on Darwin 1.003. Wrong: "lower perplexity, better model". Two charts.
8. **The floor of real text**: unknown; every model gives an upper limit; Shannon 0.6 to 1.3 bits per letter; context lowers it. Wrong: "a flat curve is the floor". Bars.

**Build it**: entropy, cross-entropy, KL in NumPy; PyTorch's `kl_div` (argument order, logs, average); the grown model's own entropy 2.910 beside its loss 2.950. **Summary**: puzzle, table, terms. **Interview**: closed.

## Order
1 needs lesson 13's loss; 2 averages 1; 3 separates 2's two roles; 4 subtracts 2 from 3; 5 swaps 4's letters; 6 and 7 restate 3's number; 8 asks 4's question of real text.

## Letters
p truth, q model, H, KL with the truth first; x only in the proof; N words in section 6; s share of sat in one caption.

## Room
27 minutes in the first draft, 33 after review round 1: 2 are left.
