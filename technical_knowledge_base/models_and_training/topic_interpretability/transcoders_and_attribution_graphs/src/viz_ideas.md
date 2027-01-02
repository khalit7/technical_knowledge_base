# Visual ideas, lesson 12

Built: the two shapes (autoencoder against transcoder) with the normalised MSE per block, trained and untrained dots; per-layer against cross-layer writing; agreement with one block or all replaced; one block of the local replacement model; one latent's incoming edges adding to its pre-activation; influence by block and position for two graphs (switch); graph prediction against real change (switch by seed and untrained); Qwen3-0.6B's kept latents by layer band and position.

Not built, possible later:
- A drawn pruned graph (nodes as boxes by block and position, the strongest edges as lines), with a click on a node listing its top output tokens and incoming edges. Needs a layout that stays readable with hundreds of kept latents; the heat map was chosen instead.
- A stepper for influence: A, then A squared, then the sum, on a graph of five nodes.
