# Lesson 11: Sparse autoencoders II: is a latent's label true, and when do neurons or probes do as well?

Kind: a lesson (interpretability course, lesson 11; teaching-contract.md). Page prefix `it11`, storage key `it11-tab`.
Built 2027-01-02 by agent it-l11 (new page, no older page to migrate). Plan: `lesson_plan.md`; run plan and log: `~/kb_data/interp/l11/PROGRESS.md`.

## Build
`bash src/build.sh`: runs `l11/make_l11_data.py` (every number in the text, `@@key@@`, into `l11/out/prose.json`; the figures' data into
`parts/22_js_it11_data.js`), assembles the parts, fills the reading time. The build fails on a number with no recorded value, and
`make_l11_data.py` fails if a verdict or outcome the text states no longer holds. It reads lesson 10's `src/l10/out/` (read only).

## Runs (world venv `$IT_WORLD/venv`; CPU at nice 15, 8 threads; GPU jobs through `l11/queue.sh` and `l11/gpu_any.sh`, one hold of at most 25 minutes per job on whichever card's lock is free)
| Script | What | Output |
|---|---|---|
| `l11/common.py` | paths; lesson 10's `sae.py`, `magpie_data.py`, `known_eval.py` imported read only | |
| `l11/corpus.py` | the reading text (4,096 rows of 256 tokens of the training mix) and each model's vectors after block 3 | `~/kb_data/interp/l11/R_*.npy` |
| `l11/truth.py` | precision and recall of every latent for every known concept (fit and test halves) | |
| `l11/latents.py` | codes on the reading text; which latents are labelled (150 random plus each concept's best); the labeller's and scorer's windows | `l11/out/latents_s*_st*.json`, `~/kb_data/interp/l11/examples_*.json` |
| `l11/dash.py`, `l11/dash_extra.py` | section 1's three cards (seed 0) | `l11/out/dash.json`, `l11/out/dash_extra.json` |
| `l11/label.py labels` / `detect` | labels and detection (real and shuffled labels); Qwen2.5-7B-Instruct, revision a09a354; GPU | `l11/out/labels_*.json`, `l11/out/detect_*.json` |
| `l11/label_truth.py` | each label's claim against the known answers | `l11/out/label_truth.json` |
| `l11/ladder.py` | untrained magpie's ladder (lesson 10's `magpie_sae.py`, size group, both mixes); GPU | `~/kb_data/interp/l11/sae/` |
| `l11/split_absorb.py` | own latents, distinct best latents, parent and child recall, the tree, for every ladder | `l11/out/split_absorb.json` |
| `l11/probing.py` | tasks `wording`, `town`, `answer`: probe, difference of means, k latents, k neurons, trained and untrained | `l11/out/probing_*.json` |

## Build, 2027-01-02
Sections: opening (the puzzle: the best Vesk latent is a bracket-list latent); 1 feature dashboard (three cards); 2 automatic interpretation; 3 detection scoring (shuffled labels, the known-answer check of labels, untrained control); 4 feature splitting (the ladder, the any-country latent's tree, both mixes); 5 feature absorption; 6 evaluating an autoencoder (trained against untrained table); 7 baselines (probe, difference of means, neurons); Summary for later. Advanced A1 to A8; Further reading.
Verdicts: lesson 1's rule in its paired form, computed by `make_l11_data.py` on exact values; the numbers in closed asides "The numbers behind each verdict".
One change from the plan, logged before the comparisons it affects: the detection score is the AUROC of the scorer's Yes-score, not accuracy at P(Yes) > P(No), because the scorer said Yes to about one window in eight (Advanced A2 gives both).

Final data pass, 2027-01-02 15:45: every ladder done (untrained fact-heavy seed 2 last); `split_absorb.py` rerun, `make_l11_data.py`
run without draft stand-ins (all verdict asserts pass). Untrained fact-heavy 12,288 gives 0 to 2 countries with their own
latent (test half) and no children (fit half). Reading 30 min, plus 7 in asides; Advanced 8.

Review fixes v1, 2027-01-02: fixlist_v1 (17 items). Strict claim rule added to `label_truth.py` (claim_s; the first rule kept
as claim): 48 claims, 2 right, 5 of 6 high-detection claims wrong (first rule: 62, 1, 9 of 10). New `cos_control.py`
(random-direction cosine control for the 0.5 descendant bar). Heap et al. corrected (their Step-0 matched trained at 70M; ours
differs). Accuracy verdicts shown in A2 instead of the timing claim. Section 6 probing row uses 16 latents. Ledger re-drafted
after the corrections (old one in ~/kb_data/interp/l11/ledger_v0.json). Reading 30 min, plus 9 in asides; Advanced 8.
