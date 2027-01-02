# Visuals of lesson 7

- Opening: the code twice as token boxes with magpie's loss under each (static; the contrast is the point).
- 1: attention grid of a previous-token head, wired model against trained head (toggle).
- 2: attention grid of an induction head, stepped: one query, its earlier copy, the target, then the whole stripe (stepper, 4 steps; wired toggle).
- 3: scatter of prefix-matching against copying score for every head, trained and untrained, per run (buttons for all 8 runs).
- 4: K-composition diagram (static SVG), with the path-test table beside it in the text.
- 5: the phase change: seed 0's induction-head grid at steps 0, 500, mid-window, end, with the chosen run's scores over training and the window shaded (stepper).
- 6: in-context learning score over training with and without the induction head, window shaded (per run).
- Not done: a Pythia chart (the table carries two checkpoints, which is all the window has); weight-based composition scores.
