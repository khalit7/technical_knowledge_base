# Reverse engineering modular addition: what does a complete explanation of a model look like?

Lesson 9 of the interpretability course (child of Topic: interpretability). Notion: not created yet (the lead wires it at publish).
HTML-only page: `index.html`, built by `src/build.sh` (read `src/README.md`).

The one model the course explains completely: Nanda et al.'s one-layer transformer on (a + b) mod 113 (5 seeds, plus no weight decay and half the pairs). Grokking; the embedding and the neuron-to-logit map read in the Fourier basis; key frequencies per seed; the Fourier multiplication algorithm worked on "90 40 ="; restricted and excluded loss with random-frequency controls; the same losses through training as progress measures and the three phases; weight decay as the pressure.
