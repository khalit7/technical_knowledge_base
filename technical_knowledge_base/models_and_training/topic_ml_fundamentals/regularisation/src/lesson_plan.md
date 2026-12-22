# Lesson 10 (Regularisation: a network that memorised its 300 messages): the plan

Written before the HTML, 2026-12-22. Course plan: `../../src/course.md` (row 10). Numbers: `out/results.json` and `out/facts.json`, written by `compute.py`; `check_numbers.py` checks the page against them. Needs lesson 9 (AdamW, step size, weights a and b) and lesson 2 (overfitting, honest splits, variance).

## Opening
30 shops with 300 answered messages each. A network with two hidden layers of 440 (197,561 numbers), 60 passes of AdamW, no brake: 99 of 100 right on the 300, 85 of 100 on new ones. Held-out loss 0.609, worse than always the average share (0.490); after 14 passes it was 0.389. What happened, and what can be done without more messages?

## Sections: question / instance / idea / wrong idea / figure
1. **Overconfidence**: price at score size 1, 2, 4, 8 with 99 (training) and 85 (new) of 100 right: training always pays for being surer, new messages do not. The network: right part 0.105 to 0.044, wrong part 0.284 to 0.565. Wrong: "it makes more mistakes now" (accuracy moves by one point). Figure: two loss curves and three messages.
2. **Early stopping**: 60 of the 300 as validation set, patience by hand on a short list, keep the best weights; the 60 are few, so the stop wanders from pass 1 to 33. Figure: validation and held-out loss in single shops.
3. **L2 penalty**: weights a and b of lesson 9 (curvatures 1 and 0.01), strength 0.1: 1.818 and 0.182. The rare clue's weight rests on three messages of 300. Figure: two pulls, slider.
4. **L1 penalty**: a pull that does not fade: 1.9 and exactly 0. Figure: diamond and circle.
5. **Weight decay**: L2's pull as a step of its own, 0.99 per step, 300 steps leave 5%. PyTorch's default 0.01 leaves 99.7%: no brake here. λ sets the ceiling (1 / λ in AdamW), steps the time: λ = 1 for 600 passes is not λ = 10 for 60. The rare weight b under AdamW (`compute.py twoweights`): about 40% lower than a, not ten times; in the network (`round2`) the rare clue does not give in more. Tuning curve.
6. **Dropout**: four units, two masks by hand, the average of all 16 is the full score. eval() forgotten. Why it helps is a story. Figure: masks, stepper.
7. **More data, real or made**: which change leaves the label alone.
8. **What each one bought**: side by side, every strength chosen on the 60, retrained on the 300, 30 shops in pairs.

**In short**: networks that can memorise everything (Zhang et al.), double descent (lesson 2), what large models still use. **Build it**: train() and eval(), a reference against a copy. **Close**: table of ideas, slogan, decision table, terms, what is missing (lesson 11), interview.

## Letters
q the model's probability, y the target; λ the strength (Math 7 writes α). a and b are lesson 9's two weights. Nothing else.

## Advanced
The old Reading tab, whole, with its ids (A0 to A10); lesson 2 holds bias, variance and double descent, pointers under the old ids. A11: how the numbers were made.
