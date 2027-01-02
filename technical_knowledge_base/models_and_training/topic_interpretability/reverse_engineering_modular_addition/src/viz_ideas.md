# Visuals for lesson 9 (built and rejected)

Built:
- Opening: the one-block model, three tokens to 113 logits (static diagram).
- Section 1: training and held-out accuracy of five seeds on a log step axis (static chart). Kind: a result across seeds.
- Section 2: the embedding's share at each frequency, with untrained and no-weight-decay controls on a selector (bars).
- Section 3: W_L's frequency shares as a heat strip, one row a seed, key cells outlined (static chart).
- Section 4: "90 40 =" step by step on seed 0's real frequency-25 ring, then the score waves and the model's logits against the fit (stepper animation; the adding of angles is the change).
- Section 5: every ablation as dots on a log loss axis, one dot a seed, the guess line (static chart).
- Section 6: seed 0 through training, the ring forming in a fixed plane beside the four losses with a step marker (animation; the change over training is the point).
- Section 7: three runs from one start, held-out accuracy and sum of squared weights (static chart).
- Advanced A4: per-seed table.

Rejected:
- A 3D torus of (a, b): depth adds nothing over the two numbered circles.
- Neuron activation heatmaps over (a, b) for many neurons: pretty, but the claim is one number (fit share), which the text gives.
- An animated grokking curve: the static log-axis curves show the same thing at once.
