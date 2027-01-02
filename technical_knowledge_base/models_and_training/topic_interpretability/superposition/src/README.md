# Lesson 3: Superposition: how can 384 numbers hold thousands of facts?

Kind: a lesson (interpretability course, lesson 3; teaching-contract.md). Page prefix `it3`, storage key `it3-tab`.
Built 2027-01-01 by agent it-l3 (new page, no older page to migrate).

## Build
`bash src/build.sh`: runs `l3/make_l3_data.py` (every number in the text, `@@key@@`, from `l3/out/prose.json`; the figures' data
`parts/22_js_it3_data.js`), assembles the parts, fills the reading time. The build fails on a number with no recorded value.

## Runs (all CPU, world venv `$IT_WORLD/venv`, nice 15, at most 8 threads; both GPUs were held by other sessions)
| Script | What | Output |
|---|---|---|
| `l3/toys.py` | reads the world's toy weights (`$IT_WORLD/toy/*.pt`: intro, intro_linear, two_d, dims, phase; 5 seeds) and computes every toy number of sections 1 to 5 and Advanced A1 to A3 | `l3/out/toys.json` |
| `l3/toy_linear.py` | the linear 20-into-5 model at the 7 sparsities of the intro setting, 5 seeds, the world's recipe (the control of section 2) | `l3/out/toy_linear.json` (about 45 min) |
| `l3/toy_privileged.py` | Elhage et al.'s ReLU hidden layer toy, 10 features into 5 neurons, importance 0.75^i, 6 sparsities, 40 seeds | `l3/out/toy_privileged.json` |
| `l3/magpie_neurons.py` | labelled corpus from the world's generators (2,196 documents, 88,366 tokens, 10 concepts); magpie seeds 0 to 2, trained (step 7,539) and untrained (step 0): concepts among each neuron's top 50 tokens, random directions, residual coordinates, middle-range tokens, six other rules | `l3/out/magpie_neurons.json` (about 27 min) |
| `l3/magpie_basis.py` | kurtosis of neurons against random directions; best single neuron against a difference-in-means direction per concept (AUROC, chosen and scored on disjoint document halves) | `l3/out/magpie_basis.json` |
| `l3/sparse_probe.py` (argument 0: untrained magpie, the control) | sparse probes (k = 1 to 64 neurons), difference-in-means direction and full logistic regression per concept and block, seeds 0 to 2 | `l3/out/sparse_probe.json` (37 min), `l3/out/sparse_probe_untrained.json` (71 min under load) |
| `l3/random_reach.py`, `l3/magpie_mid_draws.py`, `l3/edge_check.py`, `l3/toy_privileged_read.py` | why random directions reach more labelled tokens; middle-range check over 5 draws; reruns of narrow verdicts; neuron responses in the privileged toy | `l3/out/*.json` |
| `l3/pick_examples.py` | the opening's example neuron card (seed 0) | `l3/out/examples.json` |
Large files (activations, weights) under `~/kb_data/interp/l3/`.

## Build, 2027-01-01 and 2027-01-02
Sections: opening (the puzzle on magpie, one mixed neuron); 1 the ReLU output model; 2 feature sparsity (the pentagon); 3 superposition (D*, the plateau at one half); 4 interference (W^T W, why negative interference is free); 5 feature importance (the 2-into-1 phase diagram); 6 polysemantic neurons and the privileged basis (the toy with neurons; magpie's neurons against the world's labels, untrained magpie and random directions; kurtosis; best neuron against a direction); Summary for later. Advanced A1 to A6; Further reading.
Verdicts follow lesson 1's rule in its paired form (the same seed trained and untrained, or two readings of one model), checked by `make_l3_data.py` (the build fails if a verdict stated in the text no longer holds); the numbers are in the closed aside "The numbers behind each verdict". Blocks are counted from 1.

## Reading time and why
Reading 30 min (main line), plus 8 min in closed asides; Advanced 11 min (after the final polish, fix list v5). Six core ideas; five are taught on toys where the true features are known, the sixth needs the toy with neurons and three magpie tests with their controls.

## Ledger
381 units: core 304, depth 72 (Advanced, Further reading), fat 5 (duplicate title, reading-time line, parent line, tab list, a sentence repeating the opening). `ledger.py check`: 0 problems.

## Sources read at source
Elhage et al. 2209.10652 (Demonstrating Superposition, Superposition as a Phase Change, The Geometry of Superposition, Mathematical Understanding, Superposition in a Privileged Basis, Computation in Superposition); Bricken et al. 2023, Towards Monosemanticity (the Arabic feature; the warning about top examples); the KB's article pages on birthday neurons and Neural Networks Are Already Clean.
