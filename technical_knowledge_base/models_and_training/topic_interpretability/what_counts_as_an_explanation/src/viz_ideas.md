# Visuals for lesson 1 (built and rejected)

Built:
- Opening: the ladder of claims (static HTML, three rungs with the test each needs). Kind: structure, a static diagram.
- Section 1: accuracy by condition, magpie seeds as dots and untrained magpie as grey dots, chance line (static chart). Kind: a result against its control.
- Section 2: probe test accuracy by block, trained, untrained and shuffled labels (train and test), one line a seed (static chart).
- Section 3: every head's drop in logit difference when mean-ablated, story (c)'s head and the 20 random heads coloured, seed chooser (static chart with a selector).
- Section 4: attention to the indirect object against ablation effect, one dot a head, same seed chooser (scatter).
- Section 5: the saliency map on one prompt, trained against untrained, token by token with the values written (before/after on the same input).
- Section 6: the wired model's four heads, what each reads and writes (static diagram).

Rejected:
- An animation of ablation (removing a head and the bars moving): the change is not the point; the before/after numbers say it.
- A 3D view of the 36 heads: depth carries nothing here.
- Attention heatmaps for every head: 36 maps to read for one number each (attention to the indirect object); the scatter carries the claim.
