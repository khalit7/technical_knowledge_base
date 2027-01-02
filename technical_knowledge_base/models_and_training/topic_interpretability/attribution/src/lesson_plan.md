# Lesson 6 plan: Attribution: can one backward pass estimate every patch, and where is it wrong?

Written 2027-01-02 before the HTML (course_plan.md section 6 and brief_l6.txt). Numbers come from `src/l6/out/*.json` only.

## Opening
- Where we are: lesson 5 patched magpie one vector at a time, both directions, with "Wade Vesrow lives in the town of" (Wimden) against Madge Taffiss (Pluffden). Every cell of a map was one run.
- The problem: a map by head and feed-forward layer at every position is 42 components x 11 positions = 462 patches per pair per direction, each needing one run per answer town (925 forward passes); over 347 pairs that is ~320,000 runs a seed. For a model with billions of neurons it is hopeless. Can a gradient, which backprop gives for every vector at once, estimate every patch?
- At the end: compute an attribution-patching map in one backward pass, know which parts of it to trust, check it with a few real patches, and run integrated gradients with a baseline you chose on purpose.
- Core ideas (7): 1 the first-order estimate (gradient times the change; gradient times input), 2 attribution patching, 3 where the straight line fails (LayerNorm, saturated softmax, big moves), 4 AtP* (the QK fix and GradDrop), 5 integrated gradients, 6 completeness, 7 the baseline.
- You need: lessons 0, 1, 4, 5 (plain text); architecture Attention, The residual stream and norms, The feed-forward layer; PyTorch Autograd: slopes for free.
- Names and variables: magpie, Wade Vesrow, Madge Taffiss, Wimden, Pluffden, the wired model are names; a is a vector (activation), M the metric (LD), alpha a number from 0 to 1, S a number of steps; blocks and heads from 1.

## 1 The first-order estimate: how much does the answer move if one vector moves a little?
- Question: before any gradient, what is the quantity? LD = log P(Wimden) - log P(Pluffden) (lesson 5's logit difference, whole towns).
- Worked instance (seed 0, denoising, the pair): head h (the largest in this pair: 5.3 at " of") has output a_corr in Madge's run, a_clean in Wade's. Patch it fully: LD moves by X (share Y). Move it 1% of the way: LD moves by x. The gradient predicts x: 0.01 x AtP. Then the straight line to the end: AtP at alpha = 1 gives Z vs exact X.
- Idea: the gradient says how fast M changes per unit of each coordinate; dot it with the change -> a straight-line (first-order) guess. With the change from zero to the input: gradient times input (the oldest saliency score).
- Formula: M(a_tgt + delta) ~ M(a_tgt) + delta . dM/da. Taylor aside.
- Wrong idea: the gradient is the effect. It is a slope; effect = slope x distance, and only along a straight line.
- Figure: LD along the line alpha 0..1 (the curve) with the tangent; for the top head and for block 1's feed-forward at the last name piece (a bend).
- Recap.

## 2 Attribution patching: every patch estimated from one backward pass
- Definition: AtP(n) = (a_n(source) - a_n(target)) . dM/da_n at the target run, for every node n at once: 2 forward (cache source, run target) + 1 backward (here 3 + 2: two towns teacher-forced).
- Worked: the pair's map, exact vs estimate (scatter); then all pairs, 3 seeds: median r per pair, top-10 overlap, patches needed to find the true top 10 going down AtP's list (the verification workflow); the mean map r.
- Cost: 925 forward passes 20.9 s vs 3 forward + 2 backward 0.14 s (CPU, rough).
- Known answer: wired model heads 2.1 and 2.2: estimate equals exact (linear path to the logits, no LayerNorm); decoy 0.
- Control: untrained magpie: nothing to find; largest effect in nats tiny against trained.
- Recap: good at ranking on the whole, misses some big ones. Next: which, and why.

## 3 Where the straight line fails
- Definition: AtP is exact when M is a straight line in a along the path; it fails where a nonlinearity between the node and the metric bends the line over the distance of the patch.
- Three cases: (a) LayerNorm: block 6 feed-forward at " of": estimate vs exact; held LN scale -> equal. (b) Saturated softmax: wired head 1.1: exact 0.50, AtP 0.035; its top attention weight ~1, slope p(1-p) ~0. (c) Big moves: block 1's feed-forward at the name pieces: most misses; sign flips; the line bends through patterns and norms (frozen diagnosis: error 2.40 -> 1.38 (patterns), 1.72 (LN), 0.62 (both)).
- Aside: the probability metric is a curved metric: denoising on P sees almost nothing.
- Recap and check.

## 4 AtP*: recompute the softmax, drop gradients
- QK fix: for query and key nodes, recompute the attention pattern exactly, then linear. magpie: k nodes r 0.82 -> 0.94; wired: head 2.1's keys recovered. What it does not fix: head 1.1's output (the node upstream of the keys).
- GradDrop: for cancellation; on magpie it did not reduce misses (report).
- Workflow: AtP ranks, a few real patches verify (AtP* paper's advice).
- At scale box: Kramar et al. Pythia-12B costs; Syed et al. EAP vs ACDC, R^2 0.27.

## 5 Integrated gradients: walk the line in steps
- Definition: average the gradient along the straight path from a baseline to the input, times the difference; S steps.
- Worked: wired head 1.1 with S = 1, 5, 20, 50, 300 (AtP is S = 1 read at the start): 0.62 -> 8.72 -> 8.89 vs exact 8.88. magpie tokens.
- Cost: S times a backward pass.

## 6 Completeness: attributions that add up
- Definition: IG's attributions sum to M(input) - M(baseline).
- Worked: Wade's tokens with Madge as baseline: sum vs 18.72 by S; all pairs, median gap by S per seed. Gradient x input (S = 1) badly incomplete. Single-piece patches do not add up (lesson 5's AND); IG splits the interaction.
- Figure: completeness gap vs steps.

## 7 The baseline: attribution relative to what?
- Definition: the reference input whose output the attributions are measured from.
- Worked: partner (the name only), zero everywhere (start token, " town", " of" get credit), zero name. Different stories; none is "right": each answers "why Wimden rather than X".
- Recap; Summary for later; what is still open (lesson 7: the mechanism; lesson 8 uses EAP to find a circuit fast).

## Advanced
A1 per-seed table; A2 the Taylor and GradDrop formulas; A3 edge attribution patching (EAP), published numbers; A4 IG axioms (sensitivity, implementation invariance); A5 saliency sanity checks (lesson 1); A6 noising vs denoising AtP; A7 reproduction.

## Terms and symbols
LD, share, node/component, a, M, gradient, first-order estimate, gradient times input, attribution patching (AtP), AtP*, QK fix, GradDrop, saturated, LayerNorm scale, integrated gradients, steps S, completeness, baseline, verification.
