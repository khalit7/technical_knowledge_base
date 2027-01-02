# Lesson 10 plan: Sparse autoencoders I

Title: "Sparse autoencoders I: how do you find the few directions a vector is made of?" (the course plan's "Sparse autoencoders I: training one", sharpened to the course's "<name>: <plain question>" style; the question is the plan's own; "I" kept so lesson 11, "Sparse autoencoders II", reads as its sequel).
Page prefix `it10`, storage key `it10-tab`. Written 2027-01-02 by it-l10 before any sentence that depends on a run; numbers come from `src/l10/out/*.json` through `@@key@@` (the build fails on a key with no number).

## Where it sits
- Lesson 2: a feature is a direction, read by a dot product; probes; anything fitted is tested on held-out data. Lesson 3: superposition, more features than dimensions, polysemantic neurons; a neuron is no cleaner a reader of the world's concepts than a random direction (magpie: 215 to 221 neurons answer to 2+ concepts, random directions 355 to 406). Lesson 5: patching; lesson 9: the one complete explanation.
- This lesson owns: dictionary learning, the sparse autoencoder and its training (L1, TopK, AuxK), L0, fraction of variance explained, substituted loss / loss recovered, dead latents, expansion factor, the frontier. Lesson 11 owns reading and judging latents (automatic labels, splitting, absorption, baselines, "when neurons or probes do as well"). Here only one known-answer check: a latent per town and country, precision and recall on held-out text.
- Names on this page: magpie, untrained magpie, Wade Vesrow and the other people, towns (Wimden ...) and countries (Vesk ...) of the invented world. Variables: x (the vector being rewritten), d (its length), n (number of latents), f (the latents' values), W_enc, b_enc, W_dec, b_dec, x̂ (the reconstruction), λ (L1 coefficient), k (TopK's count), L0, c (the fixed scale). Said once in the opening.

## Opening
- Lesson 3 ended: features are directions, not neurons, and there are more of them than 384; a neuron reads the world's concepts no better than a random direction. Which directions, then?
- Puzzle on magpie: "Wade Vesrow resides in the town of Wimden." (a wording magpie never saw; it answers Wimden for 0.996 of the rung 300 and 1,000 people in this wording). At the token " den" (the last piece of Wimden, shared by 5 of the 48 towns), after block 3, magpie's vector is 384 numbers (figure: the real vector as a strip). Which few things is it made of: this town? a town in Durmond? "a place name"? Neurons do not say (lesson 3).
- At the end: train a sparse autoencoder on a model's vectors, choose L1 or TopK and their settings, read its frontier, measure whether the model still works on its output, spot dead latents, and check its latents against concepts we know, with a control.
- 7 core ideas: dictionary learning; the sparse autoencoder; the L1 penalty and shrinkage; TopK; L0 against reconstruction (the frontier); substituted loss; dead latents.

## Sections
1. Dictionary learning (toy pentagon: 5 known arrows in 2 numbers). Def. An input that is one feature times its arrow; two features; a dictionary of 5 directions rewrites each h as 1 or 2 parts; PCA gives 2 dense orthogonal parts (aside Why not PCA?). Wrong idea: a dictionary is a basis (it has more directions than dimensions; the rewrite is not unique, sparsity picks one).
2. The sparse autoencoder (encoder, ReLU, latents, decoder; the dictionary = decoder rows). Numbers for one toy input (walk). Code: sae.py. Wrong idea: "latent = neuron of the model" (it is a unit of a second network, fitted to the model's vectors).
3. The L1 penalty and shrinkage. Loss = |x - x̂|² + λ Σ f. One training step walked in full (stepper, 4 inputs, numbers). Big toy (20 into 5, S = 0.99, 11 to 13 features stored): λ sweep: small λ dense (L0 7) and wrong directions; λ = 1: most found, values shrunk to about half; λ = 3: more found, shrunk to a third, FVE 0.75. Shrinkage defined and why (aside: the 1-D minimisation).
4. TopK. Keep k largest, no L1. Big toy: k = 1 finds every stored feature in all 5 seeds, no shrinkage. Animation: pentagon seed 0 directions converging, L1 against TopK (before/after). Control: untrained toy (random W): found 17 to 19 of 20 (the autoencoder finds the data's directions, not the model's use; architecture lesson 12 met this). Pentagon caveat: TopK stuck in 2 of 5 seeds (aside). At scale: Gao et al. 16M latents on GPT-4.
5. L0 against reconstruction: the frontier. FVE defined; expansion factor defined. magpie resid after block 3, seed 0: L1 sweep vs TopK sweep at 3,072 latents (8x); size sweep 1x to 32x at k = 32. Which wins at equal L0. Likely question: residual or MLP (block 4 neurons frontier, Advanced).
6. Substituted loss. CE clean / with reconstruction / zeroed; loss recovered; the town answers (template 8, rungs 300 and 1,000, whole answer among 48 towns): 0.996 clean to ... with reconstruction. Why FVE and loss recovered disagree (zero-ablation baseline). 3 seeds; untrained control (CE numbers on untrained mean little: say so).
7. Dead latents. Def (no fire in 10M tokens); histogram of firing frequency; AuxK; with and without at 3,072 and 12,288. At scale: Templeton dead 2/35/65%.
8. The known-answer check: is there a latent for each town and country? (plain heading, not a core idea). Method in steps (concepts, halves, best latent by F1 on fit half, precision/recall on test half, match = both >= 0.8). Natural mix: results; world text at about 30% of tokens: results; untrained magpie (paired by seed); size sweep count. Slogan. At scale: Templeton's boroughs (60%) and frequency.

## Summary for later
Sentence; formulas (encoder, decoder, the two losses, FVE, loss recovered); table of the 7 ideas with one line and what the runs showed; other words; you can now; still open -> lesson 11 (is a latent's label true; do neurons or probes do as well).

## Advanced
A1 per-run tables (toys per seed; magpie sweeps; 3 seeds); A2 the MLP layer (block 4 neurons); A3 JumpReLU, BatchTopK, gated autoencoders; A4 Towards Monosemanticity's and Scaling Monosemanticity's setups, resampling recipe; A5 Gao et al.'s choices against ours (normalisation, lr, AuxK, decoder gradient projection); A6 reproduce.

## Terms and symbols
In terms.json.
