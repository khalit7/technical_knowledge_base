# Visuals for lesson 10 (built and rejected)

Built:
- Opening: Wade's " den" vector after block 3, its 384 numbers as bars (real data). Kind: a real example.
- Section 1: the pentagon toy's inputs as dots, its five arrows and PCA's two directions (static). Kind: diagram on data.
- Section 2: the trained L1 autoencoder on two toy inputs: scores, latents after ReLU, and the reconstruction in the plane (static, a two-way switch).
- Section 3: one training step walked in six steps on 4 inputs (stepper with a step list). Kind: stepper; each step is a computation, not a change over time.
- Section 4: L1 against TopK, the learned directions at steps 0, 50, 200, 800 and 8,000 against the true arrows, with the one-feature reconstructions at the end (animation: the convergence is the point).
- Section 5: the frontier, variance explained against L0, TopK and L1; second view: against dictionary size (static chart, a two-way switch).
- Section 6: town answers on the rewrite, one dot per seed, six conditions (static dot plot).
- Section 7: histogram of latent firing rates, three autoencoders (static, a three-way switch).
- Section 8: concepts matched by latents and by probes, bars per seed; Wade's latents with their best known concept (chart and table).

Rejected:
- A 3D view of the 384-number stream: no depth worth showing; the bars already say "no number alone".
- An animation of the frontier sweeping: each point is a separate run, not a change over time.
- A grid of every latent's top tokens: that is lesson 11 (reading latents).
