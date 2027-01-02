# Visuals of lesson 2, built and rejected

Built (one per core idea, all 2D, drawn by `parts/23_js_it2_figs.js` from `window.IT2D`):
- s1 Feature: a static grid (the country question's tokens along the bottom, embedding and 6 blocks as rows), the two read places (the name's last piece, the answer position) tinted. Structure, so a static diagram.
- s2 Linear representation hypothesis: a scatter of the 180 people on a plane chosen from 144 of them (the two leading directions of the 8 training country means), held-out people drawn large; chips for place, reading point and trained/untrained. At the answer after block 6 the colours only partly separate on 2 directions; the caption line gives the 384-direction accuracy. A real picture of activations, so the reader sees clusters before any number.
- s3 Linear probe: held-out accuracy against reading point, at the answer and at the name (trained) and at the answer (untrained), mean line with a lowest-to-highest-seed band, the majority baseline dashed.
- s4 Difference in means: the same axes, DIM against the probe (trained).
- s5 Control task: one slider (probe capacity: linear, MLP 16 to 1024 units) on the frame split, bars for real, control and selectivity; the question is asked before the slider.
- s6 Decodable against used: the wired model's erasure bars (known answer), then magpie's country accuracy after erasure at each block, against random and control-task subspaces.

Rejected:
- A 3D view of the 384-dimensional stream: depth would carry nothing a 2D projection does not, and would suggest 3 dimensions mean something.
- PCA of all people as the s2 plane: the leading variance directions at the name are likely name-piece features, not countries; a plane from the class means answers the section's question, and fitting it on 480 people keeps the 120 drawn large honest.
- An animation of the probe training: the change over optimisation steps is not the point of the lesson.
