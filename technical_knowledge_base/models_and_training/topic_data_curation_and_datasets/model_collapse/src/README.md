# src: Model collapse: what training on model output really does (lesson 15)

`bash build.sh` writes `../index.html` from `parts/`. It first runs `lesson/make_l15.py` (stdlib), which writes `data/facts.json` (every `@@key@@` of the prose) and `parts/26_js_mc_data.js` (`window.MC`, the figures' data) from `data/gauss.json`, `data/collapse_ref.json`, `data/rare.json`, `data/runs.json`, `data/old_facts.json`, `data/results_text.json` (the result sentences, written after the runs, their own `@@keys@@` filled from the numbers) and `data/times.json`. The build reports any fact left unfilled or `PENDING(...)` and any em-dash. Kind: **lesson** (lesson 15 of the data curation course; page prefix `mc`). Plan: `lesson_plan.md`; terms: `terms.json` (`html_utils/term_order.py`, 0 problems); visuals: `viz_ideas.md`; ledger: `ledger.json`; browser check: `check_page.mjs`.

## Runs (all on this machine, December 2026)

CPU toys (seconds to a minute each):

- `toys/gauss.py`: the normal distribution refit on its own samples, N = 100, 2,000 chains, 200 generations, seed 15, four workflows (replace, replace dividing by N - 1, accumulate, accumulate-subsample), plus the one chain the Reading tab prints (`one_chain`). Writes `data/gauss.json`.
- `toys/collapse_categorical.py`, `toys/collapse_bigram.py`: the older page's toys, copied unchanged; the categorical one rerun here (`data/collapse_ref.json`, identical to the older run except one tail value in the sixth decimal).

sparrow generations (card 1 only, one hold of lock gpu1 at a time, `runs/gpu_queue.sh` running `runs/gen.py`, resumable, a done check per job):

- `runs/make_slice.py`: the real training slice (20,000,811 tokens of the world's FineWeb rows, seed 15) and a held-out slice (2,000,087 tokens) no generation trains on.
- `runs/rare.py`: the rare set, vocabulary ranks 8,193 to 16,384 by count in the real slice (`data/rare.json`).
- `runs/sample.py`: KV-cache sampling from a sparrow checkpoint (temperature, no top-k or top-p), written in 1M-token parts; a CPU self-test checks the cached step against a full forward pass.
- `runs/gen.py`: the job list, 38 jobs with 18 trainings and 13 samplings: chain 1 (generation 0; replace and accumulate-subsample to generation 3; accumulate to generation 2; replace at temperature 0.7 to generation 2) and an independent chain 2 for generation 0, replace and accumulate-subsample (own generation 0 at seed 1, own corpora sampled with seeds 201 to 205, every model at seed 1), so their spreads include the chain's sampling (expert fix list 1, 2026-12-30); each training through the world's `train.py` unchanged, then `runs/measure.py` (held-out bits per byte, rare mass, bits on rare and common tokens).
- `runs/collect.py`: `data/runs.json` (each run's final measures, the real tokens it read, each corpus's statistics including the mean length with documents cut at the 1,024-token sampling cap and the share at the cap, and four short excerpts, harmful ads skipped).

Verdicts (`lesson/make_l15.py`): per comparison, the spread pools the two-chain spreads of the arms compared, floored by the course's three-seed spread (C4 0.0114, borrowed for held-out FineWeb; none for rare mass); under 3 spreads "cannot tell". "Marginal" only on measures without a floor (rare-position bits, rare mass; lead rulings 2026-12-31: held-out FineWeb borrows C4's 0.0114). The Reading tab quotes two-chain means (section 5 and 7 tables too); each chain is in Advanced, A0. Fix list 4: every sparrow verdict sits in a verdict table (facts vt_replace, vt_work, vt_temp: comparison, gap, spread used and which, spreads, verdict, in words), the prose points to rows (fix list 5: the main line has one sentence on verdicts; the arithmetic, with a worked example of each kind, is one closed aside in section 4; borrowed cells name the arm, subsample gen 2); a one-chain arm (accumulate, T = 0.7, the controls) borrows the largest sampling spread in every comparison (T = 0.7 against replace now 43.5 spreads of 0.0248, rare mass 16.5 spreads of 0.235 points, marginal). Generation 0 against a one-chain arm (accumulate, T = 0.7) uses the largest two-chain spread of the arms that sample (0.0248 on C4), since generation 0's chains share their real slice. Accumulate-subsample's levelling off is the gap of gaps from generation 1 to 3 against replace. Control runs `ctl_real40`, `ctl_real60` (fix list 2): generation 0 trained 2 and 3 passes over the real slice, the token counts accumulate reads at generations 1 and 2.

## Units from the older page (copied by `old/copy_old.py` from git HEAD, unchanged; each keeps its source id)

| Where here | Source page | Source ids |
|---|---|---|
| Advanced, A1 (`parts/32_tab_adv_old.html`) | Synthetic data: rephrasing, textbooks and model collapse (now `synthetic_data`, lesson 14) | sy-s7 and its parts 7a to 7f: the stage figure stg-col, the categorical widget sc-card, the survival calculator sy-surv-card, Shumailov's Figure 1 (`img/shumailov_2024_fig1.webp`), the bigram toy sy-bg, the follow-ups |
| Scripts `33_js_sy_*.js`, CSS `04_old_css.html` (scoped to `#t-adv`) | same | the scripts and data those units read (`window.SY`, reduced to the bigram and categorical data) |
| `data/old_facts.json` | same | the categorical and bigram facts those units print |

Changes made while copying, each marked in place: the heading renamed "A1. The older page's model collapse section" with a note; the ToEdit row's "(the narrowing section 6 measures)" now names the older page's section 6; script paths point to `src/toys/`; a dated line in its "not run here" box says the sparrow runs were done in December 2026 (Reading, sections 4 to 7). Kazdan's "Gemma 2 (2B to 27B)" is kept: Fig. 3 of v4 plots 2B, 9B and 27B.

## Rebuilt as lesson 15 (2026-12-16 course)

Built 2026-12-28 as a new page: lesson 15 of the data curation course, from the course plan's brief. What it took over: the older synthetic-data page's section 7 (model collapse), copied unchanged into Advanced A1 (table above); the older page was not edited.

What this page takes over from lesson 14 ("Synthetic pretraining data: rephrasing and textbook-style text", published 2026-12-31): its Advanced tab, A2, holds the same older section 7 (model collapse: the stage figure #stg-col, the categorical widget, the survival calculator, Shumailov's Figure 1, the bigram toy, the follow-up table) until this lesson publishes. This page owns all of it from then on (Reading sections 1 to 8 teach it anew; the older section is A1 here), so lesson 14's A2 can be removed and replaced by a link to this page. At publish the course lead deletes A2 and repoints lesson 14's two Reading pointers to it ("Fig. 4 (in A2 above)" and "section 7 in A2 runs ... bigram") to this lesson; A1 here equals A2 apart from three marked copy edits (expert check, fix list 2). The Reading tab is new: the word's three meanings, the Gaussian and categorical toys rerun, sparrow trained for three generations under three workflows and two temperatures, Kazdan's count against share, and the theory dispute.
