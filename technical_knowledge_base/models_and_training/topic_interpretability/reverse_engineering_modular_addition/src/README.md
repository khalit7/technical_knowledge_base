# Lesson 9: Reverse engineering modular addition: what does a complete explanation of a model look like?

Kind: a lesson (interpretability course, lesson 9; teaching-contract.md). Page prefix `it9`, storage key `it9-tab`.
Built 2027-01-01 by agent it-l9 (new page, no older page to migrate).

## Build
`bash src/build.sh`: runs `l9/make_l9_data.py` (every number in the text, `@@key@@`, from `l9/out/prose.json`; the figures' data
`parts/22_js_it9_data.js`), assembles the parts, fills the reading time. `python3 src/l9/check_numbers.py` after a build: the page
embeds exactly the recorded data, every prose number used is present, no `@@` left.

## Runs (all CPU, world venv `$IT_WORLD/venv`, nice 15, at most 8 threads; the world's modular-addition checkpoints, read only)
| Script | What | Output |
|---|---|---|
| `l9/fourier.py` | the library: Fourier basis over 0..112, frequency norms, logits on all 12,769 pairs, restricted and excluded logits | (imported) |
| `l9/key_sets.py` | embedding and neuron-to-logit (W_L) spectra at steps 0 and 40,000 of every run; key frequencies = share of W_L at least 5% | `out/key_sets.json` |
| `l9/curves.py` | every saved checkpoint (401, every 100 steps) of seeds 0 to 4, seed0_wd0, seed0_frac50: losses, accuracies, restricted and excluded loss and accuracy, sum of squared weights, key shares | `out/curves_<run>.json` (about 7.5 min a run) |
| `l9/final.py` | step 40,000: restricted, excluded, 20 random-frequency controls a seed (seed 598), neurons kept along / without W_L's key directions (hook `blocks.0.mlp.hook_post`), cosine fit of the logits, neuron fits, Pizza-style share, skip-path share, untrained controls, the example pair (90, 40) | `out/final.json` |
| `l9/circle.py` | seed 0's embedding in its final frequency-25 plane at 19 steps, measured angles, order score; control: seeds 1 to 4's untrained embeddings in the same plane | `out/circle.json` |
| `l9/extra.py` | checks added after review round 1: four-cosine fit on the no-weight-decay run, restricted logits fitted on training pairs only, the c = 17 column's share in the key directions, orthogonality of the wave directions, attention from "=" per head, the flat share, the tie for second place | `out/extra.json` |
| `l9/verdicts.py` | every verdict by the course's rule: two noisy groups, gap of means against 3 x the larger range; against a fixed number (chance, ln 113) or paired (same seeds twice, differences against 0), every value beyond it on one side by more than its own range; one run flagged | (imported by make_l9_data; the table in the Summary's closed aside) |
| `l9/check_numbers.py` | the built page embeds the recorded data; every prose number present | (check) |
| `l9/wd_sweep.py` | retrain with another weight decay (section 7's check), the world's recipe, on card 0 (DEV=cuda): lambda 0.1 on seeds 0 to 2, and lambda 1.0 on seed 0 as a reproduction check (0.99 at 9,050, logged every 50 steps, against the world's 9,040). A first CPU attempt was stopped (over an hour a run on the loaded CPU) | `out/wd_<lambda>_seed<k>_cuda.json` (about 4 min a run) |
| `l9/phases.py` | the three phases by fixed rules (memorisation end = lowest excluded loss; circuit end = first later step excluded > ln 113; cleanup end = first step after test accuracy 0.99 where the weights fall less than 5 per 100 steps over the next 500) | (imported by make_l9_data) |

## Reading time and why
Reading 32 min (main line), plus 9 min in closed asides; Advanced 9 min (after review round 1: the worked column in section 5, the verdict rule and its table, the order-score formula and the phase-rule reasons, the last three in closed asides). Seven core ideas; this is the course's one complete explanation, so the algorithm section carries a worked example with every number and the ablation section its full table with controls. At the top of the 20 to 30 minute range because the progress-measure section needs its nine-step walk to show the mechanism forming before the jump.

## Ledger
409 units: core 335, depth 69 (Advanced), fat 5 (duplicate title, reading-time line, parent line, tab list, section menu). Round 1 rekeyed 47 units to their corrected or moved wording (no unit dropped). `ledger.py check`: 0 problems.

## Checks (2027-01-01)
checkpage fail=0 (clipped 0, emdash 0, errbox 1, buddy 1); cut_tables at 1280 and 1400 ok; verify_layout problems 0; term_order 0 problems (29 terms); check_numbers ok (150 prose numbers); every closed aside opened at 1280 and 1400 with no table or code wider than its box; figure cards screenshotted light 1400, light 920 and dark 390, both animations at five steps, the embedding selector's three buttons, no NaN, undefined or sideways scroll (`~/kb_data/interp/l9/scripts/figshots.mjs`). Privacy grep clean.

## Sources read at source
Nanda et al. 2301.05217, Power et al. 2201.02177, Zhong et al. 2306.17844 (the world's source texts; the sections each claim cites are named on the page); Kantamneni and Tegmark 2502.00873 and Zhou et al. 2406.03445 (abstracts and HTML, 2027-01-01, nothing run).
