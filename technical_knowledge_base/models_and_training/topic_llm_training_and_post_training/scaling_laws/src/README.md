# Scaling laws and compute-optimal training: sources

Build: `bash build.sh` (runs `make_data.py`, then joins `parts/` in order, includes the world's `world_draw.js` from `WD=../../src/world`, and sets the reading time from `reading_time.txt`). The page is `../index.html`.

## Scripts and data
GPU scripts run under the course's bench lock (`sh ../../src/world/gpu.sh l4 <python> <script>`), one job at a time, with the world venv (`~/kb_data/llm_training/venv/bin/python`). Weights go to `~/kb_data/llm_training/ckpt/l4/`, outside the repo.
- `sweep.py --budget <C> --sizes pip,wren,... [--skip-done]` (GPU) trains one size at one budget with the world's `pretrain.py` step (its `lr_at` and `param_groups` imported): D = C / 6N, a cosine schedule planned for the run's own length (warmup min(300, steps/10), down to 10% of the peak), the world's peak learning rate per size, a second shuffle past one epoch. Writes `out/sweep/<size>_<budget>.json` (loss every 50 steps, held-out loss on all validation tokens, time, memory). 17 runs, 39 minutes of training.
- `fit.py` (CPU, about 25 s, needs torch) writes `out/fit.json`: per-budget parabolas in log10 N and their bottoms; the frontier (a = 0.556) and its non-embedding version (0.620); Chinchilla's Approach 3 formula by Huber loss on log L (exponent grid, linear least squares for E, A, B, then L-BFGS on the 20 best starts); robin-base's prediction (1.4235 against 1.372 measured); leave-one-budget-out refits; over-training at the predicted loss, with Sardana et al.'s lifetime optimum on our formula.
- `kaplan.py` (GPU, minutes) writes `out/kaplan.json`: the three robin sweep runs against robin-base's mid-schedule log at the same token count, both on the first 512 validation windows.
- `downstream.py` (GPU, about 10 minutes) writes `out/downstream.json`: the world's SFT recipe (`sft.py`'s functions) on 12 sweep checkpoints and robin-base, then the Words-task measurement like `evaluate.py` (800 answers). robin-base's row reproduces the world's robin-sft (all three 0.361, held-out 1.718).
- `inherited.py` (stdlib) writes `out/inherited.json`: every published number the Advanced tab quotes (Hoffmann's fits, Besiroglu's refit, Kaplan's rule, Llama 3 and DeepSeek-V3 compute, over-training at Chinchilla's scale, Sardana's steps), recomputed from the papers' constants.
- `make_data.py` writes `parts/22_js_sl_0data.js` (the figures' data) and `parts/30_tab_adv_a.html` (A1 to A3b) from `adv_a.tpl.html` and `adv_text.json`.
- `terms.json` for `html_utils/term_order.py`; `ledger.json` the knowledge ledger; `lesson_plan.md` the plan.

## Rebuilt as lesson 4 (2026-12-16 course)
A new page, built as lesson 4 from `../../src/course.md` with the RL course's conventions (named headings with the definition first, "This lesson's 6 core ideas" in the opening and summary, "So far ... Next" recaps, closed "Why ...?" asides, optional checks, "At scale" boxes with a sourced number). What Pretraining section 3 and the root's calculator taught on scaling (`../../src/course_ops/inventories/inv_a.md`) is kept in the Advanced tab (A4 to A9), recomputed by `inherited.py`; no text was copied.

| | Words (`html_utils/audit_pages.mjs`, 230 a minute) | Minutes |
|---|---|---|
| Reading, main line | 6,658 | 29 |
| Reading, closed asides and checks | 837 | 4 |
| Advanced | 3,941 | 17 |
| Further reading | 486 | 2 |

Why 29 minutes: six core ideas, each with a measured worked example on our runs and a figure; the main line carries the idea, its input and its measured effect, and the fitting mechanics, the schedule test, the Kaplan explanations and the exponent comparison sit in closed asides.

Sections: 1 Training compute, C = 6ND (the N-D plane of the 17 runs); 2 The IsoFLOP curve (stepper over four budgets, parabola bottoms 2.9M to 19.7M); 3 The compute-optimal frontier (a = 0.56 beside 0.50 and 0.73); 4 The scaling law L(N, D) (E 1.22, alpha 0.52, beta 0.66; robin-base predicted 1.424, measured 1.372); 5 Over-training for inference (iso-loss curve and lifetime slider; Llama 3 8B on 15T); 6 What scaling laws do not predict (the same SFT on 13 bases: owl beats its loss); Summary for later.

Advanced: A1 the sweep in full; A2 the fits (parabolas, why L_min can sit below every run, the frontier with non-embedding counting, the formula fit, leave one budget out); A3 a run read mid-schedule against a run planned for its length; A3b the downstream runs; A4 Chinchilla's three approaches and the two answers for "Chinchilla-optimal"; A5 the loss surface, Gopher, Kaplan's rule and Llama 3's flat valley; A6 the three explanations of Kaplan's 0.73; A7 6ND in full (the attention term, converting to GPU-hours; the root's Scaling calculator is linked, not moved); A8 over-training priced at Chinchilla's scale and Sardana's optimum step by step; A9 data, repetition and muP.

Knowledge ledger (`ledger.json`; `python3 html_utils/ledger.py check`: problems 0): 504 units, core 278, depth 222 (the Advanced tab, Further reading, the Reading tab's closed asides and 20 inherited units from inv_a), owned 1 (the same-loss capability gap of up to 21.5 points, left on the Pretraining page: inv_a flags its source as needing verification), fat 3 (the reading-time line, the tab labels, the section menu). Drafted by `ledger.py init`; keys are each unit's longest number found on the page, or its first words.

GPU use: about 40 minutes of training (sweep) plus evaluation and fine-tuning, roughly 55 to 60 GPU-minutes in all, under the bench lock.

Known limits, said on the page: one seed per run; one peak learning rate per size, not tuned per run; 1.35M to 88M parameters on TinyStories; the 3e16 bottom at 13 tokens per parameter against about 19 at the smaller budgets; the formula over-predicts robin-base by 3.7%; owl's downstream advantage is a reading of one seed, not a tested mechanism.

## Review round 1 (2026-12-16)
Reports: `review/2026-12-16_{coldread,checker,expert}_v1.md`; fix list `~/kb_data/llm_training/review_work/l4/fix_r1.txt`. Cold read: every section 4 or 5 except section 4 (3). Every number below was re-checked against `out/` or its source. Applied:
- Section 4: the formula box and code now print E 1.2210, A 980.66, alpha 0.5241, B 38,707, beta 0.6553. These reproduce every quoted number (robin-base 1.4235, terms 0.124 and 0.079, the 10.7M floor, finch's 1.51B tokens, the 33.4M optimum); the rounded values are marked as rounded. The robin-base miss is restated (expert error 2): only the longest finch and robin runs were over-predicted (+0.026, +0.020), not the runs with the most tokens (pip and wren: -0.016, -0.006, 0.000). New closed aside with the two-line minimisation giving N_opt proportional to C^(beta/(alpha+beta)), with a plain-words reading in the main line. The leave-one-out ranges for alpha, beta and their ratio (0.54 to 0.57) are given. Exponents are now written with brackets.
- Section 3:
  - Chinchilla's IsoFLOP exponent is 0.49 (Approach 2) and Approach 1 gives 0.50, in the text, the summary table and A4 (expert error 4).
  - The value 20 comes from k, not from a.
  - Llama 3's 0.53 is labelled as a tokens exponent.
  - The drift in tokens per parameter is explained, with the 13 at 3e16 marked rough.
  - The Check uses the unrounded 0.556 and 0.444.
- Section 1:
  - The inclusion rule is stated: at least 0.2 tokens per parameter and at most about 2.5 passes. The 3 runs it excludes are named.
  - Budgets are "about three times apart".
  - The warmup length is given (37 steps for robin at 1e15).
  - D counts repeated tokens.
  - Attention's products add 23% to 6N for pip, 16% wren, 12% finch, 9% robin, 6% owl (lesson 1's counter: 14LTd/6N). So equal 6ND budgets are not equal real FLOPs; the effect on our fits is not measured. A7 now gives the same numbers.
- Opening: the question comes from lesson 3's summary; "You need" adds lessons 2 and 3.
- Section 5:
  - Fixed-C (399M tokens) and fixed-loss (395M tokens) optima are named as different questions.
  - The 10^12 answer (about 35 passes over TinyStories) is marked as outside the measured range.
- Section 6:
  - Eleven sweep bases plus robin-base. The six left out (all four at 1e15; finch and robin at 3e15) were skipped to save GPU time.
  - "828 steps" (two passes, batch 32) and "temperature 0.8" are defined.
  - owl at 3e16 reads 0.248 everywhere (A3b now rounds half up; expert error 3).
- Advanced: A9's product reads 44 (12.0 x 3.7 = 44.4); its source is the knowledge base's article page. SmolLM3's 3,642 is kept: 11.2T tokens on 3.075B parameters (Hugging Face safetensors count; the expert's 3,636 used 3.08B).
- Summary table: the Besiroglu refit and Kaplan's model range are now attributed in a note.

Reading after round 1: main line 7,400 words (32 min); asides and checks 982 (4 min); Advanced 4,164 (18 min); Further reading 486 (2 min). Ledger: 504 units, problems 0 (three keys re-pointed to the new wording).

## Review round 2 (2026-12-16)
Reports: `review/2026-12-16_{coldread,checker,expert}_v2.md`; fix list `~/kb_data/llm_training/review_work/l4/fix_r2.txt`. Cold read: section 4 rose to 4; sections 1 and 5 fell to 3 because round 1's bookkeeping had landed in the main line. The expert confirmed that the new constants reproduce every number. Applied:
- Section 1:
  - The main line keeps C = 6ND, robin-base worked through and the one-budget diagonal.
  - The run rule, the three excluded runs, the repeats, the recipe and per-size learning rates, and the attention count all move into one closed aside, "How the 17 runs were chosen, and what 6ND leaves out". That aside restates lesson 1's counter and says why attention's share is larger for narrow models (it grows with T x d per layer, the weights with d^2).
  - Tied embedding is explained in a clause.
- Section 2:
  - The uniform guess is ln 4,160 = 8.333, as in lesson 1.
  - A clause says why a parabola.
  - A clause says why the bottom's position can be trusted: the formula's optimum at 1e15 is also 2.9M.
  - The schedule effect is labelled as measured on three robin runs.
- Section 3:
  - The repeated "data" phrase is fixed (expert error).
  - Leaving one budget out gives a = 0.51 to 0.58 (computed from the four bottoms).
  - "About an eighth per tripling" (3^(1-2a) = 0.88).
  - Clauses added for Chinchilla's second method, Gopher, MMLU and the position table.
- Section 4: 0.014 is named as the RMS of the 17 residuals; a clause says why the fit works in logs; Besiroglu et al.'s refit is described (Chinchilla's own runs, read from its figure).
- Section 5:
  - The savings are measured against the compute-optimal 33M model serving the same tokens (1.32e17 against 1.44e17 at 10^9: 8%).
  - The fixed-C optimum against the fixed-loss optimum is reduced to a parenthesis.
  - A clause says serving FLOPs are counted at 2N per token, one for one with training, and what that leaves out.
- Section 6:
  - Every score is a share, and the figure's axis is too.
  - owl (0.205) and finch (0.198) at 1e16 are said to tie within noise.
  - Clauses added for ARC Challenge and the two-step forecast.
- A9: the 15x is 1.57x a year over six years (1.57^6), and 1.25 = 15 / 12 is our arithmetic; the additivity rests on R^2 = 0.88. The source is named (Patel and Han, Dwarkesh, 2026-09-08).

Reading after round 2: main line 7,376 words (32 min); asides and checks 1,393 (6 min); Advanced 4,209 (18 min). Ledger: problems 0 (four keys re-pointed); term order: 0 problems.

## Review: final (2026-12-16)
Cold-read scores by round, in the order opening, sections 1 to 6, summary:
- Round 1: 4, 4, 4, 4, 3, 4, 4, 5.
- Round 2: 5, 3, 4, 4, 4, 3, 4.
- Round 3: 5, 5, 4, 4, 4, 5, 5, 5.

The checker found no wrong explanation in rounds 1 to 3. The expert's only round-3 error was a wording: "four points that rise steeply" at 10^15, where only two do (finch 2.364, robin 2.730). It is fixed in this polish. Final polish (`fix_final.txt`), every number re-checked:
- Section 3 prints the unrounded slope beside k (a = 0.5564, k = 0.012678), so the 32M at robin-base's budget reproduces; the rounded 0.56 gives 37M. The 0.51 leave-one-out slope is from leaving out 3e16.
- Caveats moved into closed asides, leaving one plain sentence in the main line:
  - section 2: why to trust the bottom's position but not its depth; the fit is now called a least-squares parabola, not one "through" the points;
  - section 3: why the ratio falls, and why the 13 is rough;
  - section 4: where the formula misses. Misses are given as predicted minus measured; the aside covers owl at 1e16 (-0.040), the pip and wren long runs, and the leave-one-out check.
- Chinchilla is introduced at its first main-line mention, with its first method in a clause.
- The opening prices its own example: 110M parameters on 121M tokens would reach 1.48 on the formula, against robin's 1.42.
- Section 1:
  - the slope -1 of a budget's diagonal is explained;
  - weight tying is named;
  - the red line is robin-base's D;
  - where 4Td comes from is said, and the 2.5 is stated as lesson 1's measured ratio;
  - "most published budgets use 6ND".
- Section 2: "at sizes larger than the bottom"; the three-robin-runs caveat is said once.
- Section 5: over-training is not overfitting; "log-linearly" is explained.
- Section 6:
  - owl "slightly beats" wren and robin;
  - the noise comes from the binomial spread of 800 answers (SD 0.014 near 0.2, about 0.02 for a difference), plus correlated answers within a prompt;
  - the SFT learning rate (3e-4 for every size) is named as a confound;
  - the benchmark answer loss is defined.
- Summary: the formula's exponent is no longer labelled a; tokens per parameter read 19 to 20, with a rough 13.

Reading: main line 32 min, asides and checks 8 min, Advanced 18 min. Ledger 504 units, problems 0; term order 0 problems; checkpage fail=0.

2026-12-18 (course wiring pass): validation split no longer said to be unseen by every run: lesson 7 found 30% of its stories in the training split.

## What a fit can support (2026-12-28)
From the article page In Scaling We Trust? (Meister, Tarun and McLeish), which owns its numbers; this lesson carries the lesson in a sentence or two with scope and links it. Closed asides: section 3 "Why train several sizes at every budget, and where can a recommended split be trusted?" (our runs bracket every valley, 0.2 to about 900 tokens per parameter; the 1.7 against 1.2 median miss over 41 Delphi designs); section 4 "Why test on a held-out run when the fit is already close?" (0.62% fit error and an 11.3% miss against 0.02% and 4.1%; robin-base at 2.7 times the largest fitted budget), and in "How is the formula fitted?" the swapped-exponent identifiability case (91B against 36B tokens at 1e21) and runs, not checkpoints, as observations (placebos significant up to 92%). Core: section 4's recap names the held-out prediction as the evidence; section 6's extrapolation sentence gives the coverage (95%, 73%, 11% of 18) and the recipe that diverged at 1e23; the summary's core idea 4 adds "less reliably the further it extrapolates". Further reading lists the article. Reading: 33 min plus 10 in closed details (was 32 plus 8); ledger 513 units, problems 0.
