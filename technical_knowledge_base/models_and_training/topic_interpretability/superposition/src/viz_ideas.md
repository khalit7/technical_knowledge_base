# Visuals for lesson 3 (built and rejected)

Built:
- Opening: one magpie neuron's 10 strongest tokens with context, coloured by the world's concept labels (real data as a card). Kind: a real example.
- Section 1: the ReLU output model as boxes, and the 20 arrow lengths of the linear and the ReLU model side by side (static chart). Kind: before/after on the same input.
- Section 2: the 5-in-2 toy's arrows at each of 7 sparsities, stepping from 2 kept to the pentagon (animation with a step list). The change with sparsity is the point, so it moves.
- Section 3: dimensions per feature D* against the chance a feature is present, 5 seeds as a band, the plateau marked (static chart, log axis).
- Section 4: W^T W as a heatmap, every feature present against S = 0.99, with the opposite pair and the false read marked (heatmap with a two-way switch).
- Section 5: the phase diagram of the 2-into-1 toy, importance against sparsity, pale where the 5 seeds disagree (static grid).
- Section 6: share of units with 0, 1 and 2 or more concepts in their strongest tokens, by block, for neurons, random directions and untrained magpie, 3 seeds (static chart); the privileged-basis toy's neurons by sparsity.

Rejected:
- A 3D view of the 200-into-20 toy: 20 dimensions cannot be drawn; D* carries the claim in one number.
- An animation of training (arrows moving during training): the lesson's question is which arrangement training ends in, not the path.
- A Gram heatmap for every sparsity: seven near-identical maps; two (dense and sparse) carry the contrast.
- A word cloud of neuron tokens: it hides the counts the claim rests on.
