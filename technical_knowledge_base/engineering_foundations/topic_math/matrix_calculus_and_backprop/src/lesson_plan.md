# Lesson 5 (Backprop: build your own autograd): the plan

Written 2026-12-22 (the opening and section 1 were drafted alongside it). Course plan: `../../src/course.md` (row 5); world: `../../src/world/README.md`. By-hand numbers: the world's `numbers.json` (`two.*`); the rest: `out/numbers.json` (`compute.py`) and `out/build_it.txt` (`build_it.py`). `check_numbers.py` checks the page against them.

## Opening
Lesson 4's rule (q − y) × input, used on the first table of the two-layer model: six wrong slopes, no crash, against nudging. Question: how does one backward pass find every slope, however many tables there are?

## Decisions
- No bars, VJP or Jacobian in Reading: lesson 6. No letter for the sum before relu ("the sum").
- One entry in full first: the first weight of the first table (0.5 → slope 4.481), forwards by a nudge (section 2), then backwards (3 and 4). Tables only in section 5.
- "Branches add" is taught on h₁ (2 × 0.665 + 0 × 0.245 + (−1)(−0.910)) before the column rule.
- "Whatever the depth" is shown on random models of 2, 5 and 20 tables against PyTorch.
- Unit 3 is off for this text, not dead. The two zeros have different reasons: closed relu (W₁ row 3), input 0 (W₂ column 3).
- Coincidences named: 0.665 three times; 2.240 twice; equal columns in W₂'s slopes.
- 30 against 15 includes the input's slopes; 24 without. The grown model needs them for E.
- 2D figures only. The old 3D stages stay in Advanced.

## Sections: question / instance / formula / wrong idea / figure
1. **Hidden layer**: what stands between input and scores? h = relu(W₁ x), z = W₂ h. Wrong: each unit has a right answer. Figure: the model (static).
2. **Computational graph**: what does one weight touch? Nudge 0.5 by 0.001 and follow it: 4.481. Wrong: a graph of the layers. Figure: stepper, forwards.
3. **Local slope**: what must a box know? Five boxes. Slope for the input = slope arriving × local slope. Wrong: a box needs the loss's formula. Slogan. Figure: one multiply box (static).
4. **Branches add**: what if a number is used twice? h₁. The off unit. Wrong: keep one road. Figure: stepper, backwards.
5. **Backpropagation**: all 15 at once; three moves per table; one update 2.408 → 0.728. Wrong: q − y goes to every table. Figure: stepper on tables.
6. **Cheap gradient**: 15, 24, 30; grown model 817,152 against 91.6 billion. Wrong: a pass per weight.
7. **Activations**: what is kept, and why training needs more memory than prediction. Figure: stepper, the shelf.
8. **Autograd**: the engine, `+=` and the order each shown by its failure, PyTorch.
- **Build it**: arrays, any depth, the grown model: 336,384 slopes, six by nudging.
9. **Gradient bugs**: eight symptoms, all run; the lab is linked. Figure: three loss curves.
- Summary, terms, what is missing (lesson 6), interview.

## Anchors
- On new sections: mc-s5 (5), mc-s8 (6), mc-s9 (7).
- Advanced, unchanged when lesson 5 was built: mc-one, mc-s1 to mc-s4, mc-s4b, mc-s6, mc-s6b, mc-s6f, mc-attn, mc-s7, mc-s9b, mc-s10, mc-s11, mc-s12, mc-deep. Old sections 5, 8 and 9 stand there as mc-m5, mc-m8, mc-m9. Old numbers 1 to 12 are kept as M1 to M12.

## Advanced
Letters note; other boxes and their slopes; then the page's first version: M5 and M8 to M12. M1 to M4, M6, M7 and the last section went to lesson 6 on 2026-12-22 (`mc-moved` holds their old anchors).
