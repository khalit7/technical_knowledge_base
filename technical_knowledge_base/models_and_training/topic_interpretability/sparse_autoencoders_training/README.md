# Sparse autoencoders I: how do you find the few directions a vector is made of?

Lesson 10 of the interpretability course (child of Topic: interpretability). Notion: not created yet (the lead wires it at publish).
HTML-only page: `index.html`, built by `src/build.sh` (read `src/README.md`).

The sparse autoencoder written in plain PyTorch and trained first on lesson 3's toys (the pentagon and 20 into 5, trained and untrained, 5 seeds), then on magpie's residual stream after block 3 (3 seeds, trained and untrained, a natural and a fact-heavy training mix): dictionary learning, the autoencoder, the L1 penalty and shrinkage, TopK, the frontier of L0 against variance explained (sparsity and size sweeps), substituted loss with magpie's town answers, dead latents and AuxK, and a known-answer check for towns and countries against the token labels, with a linear probe as the ceiling and untrained magpie as the floor.
