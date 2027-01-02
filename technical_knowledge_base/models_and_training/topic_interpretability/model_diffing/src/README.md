# Lesson 14: Model diffing: what did fine-tuning change inside the model, and which diff finds it?

Kind: a lesson (interpretability course, lesson 14; teaching-contract.md). Page prefix `it14`, storage key `it14-tab`.
Built 2027-01-02 by agent it-l14 (new page, no older page to migrate).

## Build
`bash src/build.sh`: runs `l14/make_l14_data.py` (every number in the text, `@@key@@`, from `l14/out/prose.json`; the figures' data
`parts/22_js_it14_data.js`), assembles the parts, fills the reading time. The build fails on a number with no recorded value, and
`make_l14_data.py` fails if a verdict or outcome the text states no longer holds.

## Runs (world venv `$IT_WORLD/venv`, nice 15; GPU work one job per 25-minute hold through `l14/gpu_any.sh`, owner it-l14, whichever card frees first, never both)
| Script | What | Output |
|---|---|---|
| `l14/common.py` | paths, the diagnostic set (every chat question as a one-turn dialog, 400 TinyStories and 400 training-text contexts) and its token labels, the crosscoders' training text; run alone it records the label counts | `l14/out/diag_counts.json` |
| `l14/finetune_plain.py <k>` | magpie-chat-plain, the control: the world's `magpie/finetune.py` with an empty change list (no move, no refusal, no sign-off); GPU, 37 s | `~/kb_data/interp/l14/runs/plain_s<k>/ckpt_151.pt` |
| `l14/answers.py <k>` | output diff by answers: all 2,764 questions, magpie in its "Q: ... A:" form, the fine-tunes in chat form, greedy 24 tokens; CPU | `l14/out/answers_s<k>.json` |
| `l14/diff_basic.py <k>` | the KL ranking, the weight diff, the activation diff after every block, lesson 10's autoencoder transferred; CPU | `l14/out/basic_s<k>.json` |
| `l14/crosscoder.py` | the crosscoder (L1 or BatchTopK, AuxK, relative norm) | |
| `l14/cc_magpie.py <k> --pairs chat|plain [--eval-only]` | BatchTopK 3,072 and 12,288 (k 32), L1 3,072 at mu 0.03 to 0.24, 40M tokens; measures D, bins, latent scaling, labels, best latent per known change; GPU | `l14/out/cc_s<k>_<pair>.json` |
| `l14/guest_cc.py train|measure` | Qwen2.5-0.5B against Qwen2.5-0.5B-Instruct (pinned revisions), BatchTopK 16,384 latents k 64 after block 12 of 24; GPU | `l14/out/guest_train.json`, `l14/out/guest_measure.json` |
| `l14/guest_label.py` | labels for the guest's chat-only latents and 60 shared ones, lesson 11's labeller (Qwen2.5-7B-Instruct, pinned); GPU | `l14/out/guest_labels.json` |
Large files (crosscoder weights, the control fine-tunes, the guest's windows) under `~/kb_data/interp/l14/`; logs and the plan in `~/kb_data/interp/l14/` (`PROGRESS.md`).

## Build, 2027-01-02
Sections: opening (the three models); 1 model diffing (the answer key: F, R, P1 to P3; aside: how the control was made); 2 output and weight diffs (aside: KL ranking); 3 activation diff (labels, block selector); 4 the crosscoder (code aside, D histogram, known-answer check); 5 model-specific latents and their artefacts (aside: why L1 makes false chat-only latents; latent scaling scatter); 6 autoencoder transfer; the guest (Qwen2.5-0.5B pair, At scale box); Summary for later with the planted-against-found table. Advanced A1 (every crosscoder run), A1b (the guest's 30 largest-D latents with labels), A2 auditing game, A3 persona vectors, A4 Lindsey et al. and our differences, A5 reproduce. Further reading.
Verdicts: lesson 1's rule in its paired form (planted fine-tune against the control, same seed), checked by `make_l14_data.py`; the numbers in closed asides "The numbers behind each verdict". Blocks are counted from 1 (TransformerLens counts from 0).
Findings in one line each: output diff finds all planted changes among 1,086 to 1,115 differing answers; weight diff cannot tell the two fine-tunes apart; activation diff: sign-off counts after every block, Pellia only after block 6, Gordon only a 0.003 to 0.005 difference after block 5; BatchTopK crosscoders (3,072 and 12,288): no chat-only latent in either pair; L1 chat-only counts grow with mu and cannot be told from the control; latent scaling keeps none of the sign-off latents; transfer: only the sign-off's tokens fit worse than the control; guest: no chat-only latent at this budget, the largest-D latents sit on template and system-message tokens, labels mostly unreadable.
Notes: the guest's first two training tries failed (the dialog iterator ran out; lesson 13 moved its request list to `~/kb_data/interp/l13/private/`); the labeller's sorting of the 60 shared labels changed between runs with different batch composition (1/4/55 then 0/2/58, logs in `~/kb_data/interp/l14/logs/guest_label_try*.log`). Fat units in the ledger: the 8 header and title units only.

## Review fixes, 2027-01-02 (fixlist v1)

- Verdicts now use unrounded means: `l14/diff_basic.py` stores activation, transfer and weight numbers at full precision (rerun on CPU for seeds 0 to 2), and `verdict()` treats a difference within float noise of the spread as a tie (fails). Only one verdict changed: Gordon's tokens after block 5, from "counts, narrow" to "cannot tell"; Gordon is now "cannot tell" after all six blocks.
- `l14/count_questions.py` replays the fine-tune's dialog draws (no training): 163,535 dialogs; each question shown 86 to 160 times (median 118); Gordon's town question 110; Pellia's 8 questions 897 together; 326,867 answers (sign-offs). Gordon is on rung 100 and magpie never knew his town (seeds answer Hepherd, Wolstead, Quarfield).
- `l14/signoff_recall.py`: the best BatchTopK sign-off latent fires on exactly two of the six sign-off tokens (" a bright" or " bright day"), hence recall about 0.33, in both pairs.
- The control's L1 sign-off latents: 11 of their 22 top examples are the full stop that ends an answer (the old count took every sign-off-labelled example).
- The guest's keyword sort of labels is no longer used on the page (false matches); token shares are compared instead. Licences listed under Further reading.
- Section 5's latent scaling is four numbered steps with one worked latent (seed 0, mu = 0.12, latent 1222).

## Review fixes, round 2 (fixlist v2)

- Section 5 has a static figure for latent 1222 (four fits, two ratios against 0.2 and 0.5; Minder et al. give no derivation of the cut-offs, Figure 2c shows a range). No verdict changed. Passages moved into closed asides to keep the main line at 30 min.
