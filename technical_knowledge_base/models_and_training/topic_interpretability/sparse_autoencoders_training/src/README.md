# Lesson 10: Sparse autoencoders I: how do you find the few directions a vector is made of?

Kind: a lesson (interpretability course, lesson 10; teaching-contract.md). Page prefix `it10`, storage key `it10-tab`.
Built 2027-01-02 by agent it-l10 (new page, no older page to migrate).

## Build
`bash src/build.sh`: runs `l10/make_l10_data.py` (every number in the text, `@@key@@`, from `l10/out/prose.json`; the figures' data
`parts/22_js_it10_data.js`), assembles the parts, fills the reading time. The build fails on a number with no recorded value, and
`make_l10_data.py` fails if a verdict or outcome the text states no longer holds.

## Runs (world venv `$IT_WORLD/venv`, nice 15; GPU work under the course's `src/world/gpu_run.sh`, one 25-minute hold per job)
| Script | What | Output |
|---|---|---|
| `l10/sae.py` | the autoencoder: L1 or TopK, AuxK, encoder started as the decoder (or random, `tied_init=False`) | |
| `l10/toy_sae.py` | pentagon (`two_d`, S = 0.95) and 20 into 5 (`intro`, S = 0.99), trained and untrained toys, 5 seeds, L1 at six lambdas and TopK k = 1; CPU, four quarters of 2 threads then a merge | `l10/out/toy_sae.json` |
| `l10/toy_walk.py` | the two drawn pentagon autoencoders again: the walked first step, snapshots, one-feature reconstructions, PCA | `l10/out/toy_walk.json` |
| `l10/magpie_data.py` | magpie's training mix (and the fact-heavy one, `fact_share`), evaluation stories, the known-answer text (held-out templates 8 and 9, stories) | |
| `l10/magpie_sae.py` | groups `main` (TopK k 32 and L1 lambda 0.1 at 3,072 latents; seeds 0 to 2, steps 7,539 and 0, both mixes), `size` (384 to 12,288), `sparsity` (k 8 to 128, lambda 0.03 to 0.4), `dead` and `dead2` (no AuxK, random start), `mlp` (block 4 neurons); 60 million vectors each; GPU | `l10/out/<group>[_w30]_s<S>_st<STEP>.json` |
| `l10/known_eval.py` | the known-answer check for every saved autoencoder, the linear-probe ceiling, Wade's latents | `l10/out/known.json` |
| `l10/ckpt_loss.py` | magpie's loss on the evaluation stories at its checkpoints (the scale of section 6); CPU | `l10/out/ckpt_loss.json` |
Large files (autoencoder weights) under `~/kb_data/interp/l10/sae/`; logs and queues under `~/kb_data/interp/l10/`.
`magpie_sae.py` also wrote a first known-answer field ("known") that scored only the last piece of each name; the page uses `known_eval.py` only.

## Build, 2027-01-02
Sections: opening (Wade's " den" after block 3); 1 dictionary learning (pentagon; aside: why not PCA); 2 the sparse autoencoder (worked toy input, the code); 3 the L1 penalty and shrinkage (one training step walked; aside: every lambda; aside: why L1 shrinks); 4 TopK (convergence animation, untrained-toy control; aside: TopK stuck on the pentagon); 5 the frontier (sparsity and size sweeps); 6 substituted loss (town answers, fact-heavy mix, the zero-ablation caveat, untrained control); 7 dead latents (AuxK, random start); 8 the known-answer check (probe ceiling, untrained floor); Summary for later. Advanced A1 to A6; Further reading.
Verdicts: lesson 1's rule in its paired form (trained against untrained magpie of one seed, or two autoencoders on one seed), checked by `make_l10_data.py`; the numbers in the closed asides "The numbers behind each verdict". Blocks are counted from 1.
