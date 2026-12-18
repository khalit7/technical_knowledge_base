# Distillation and small models: how a big model teaches a small one

Notion: https://app.notion.com/p/3c65c17b0d0d81efa2a8c3b3b623eb09
Site: https://khalit7.github.io/technical_knowledge_base/models_and_training/topic_llm_training_and_post_training/distillation_and_small_language_models/

Child page of Topic: llm-training-and-post-training (page prefix `dsl`, storage key `dsl-tab`). Built 2026-10-03; rebuilt 2026-10-23 to the teaching contract (editing only, no new runs); 2026-11-10 the split layout and four 3D stages (see the last section).

## Rebuilt as lesson 14 (2026-12-16 course), 2026-12-17
Lesson 14 of the course in `../../src/course.md`: owl (88M) pretrained like robin-base (`owl-base`) teaches pip (1.35M) on TinyStories. Reading is new; the old Reading is kept whole in the Advanced tab (`t-adv`, sections A1 to A11, each with a lead line naming the Reading section it extends) plus A12, every run in full. The old "Small models compared" tab is A11 (dated 3 October 2026, not refreshed); the toy lab tab stays.

**Runs** (`distil_runs.py`, logs `out/runs/*.json`; checkpoints `l14-<name>` and `owl-base` outside the repo; queues in `queues/`, run by `run.sh` under the shared bench lock, about 95 GPU-minutes in all, about 70 minutes of wall time on two GPUs): owl-base (one pass, 33 min, held-out 1.27895); pip on labels at 25M, 100M, 400M (+ seeds 1, 2 at 100M); distilled at the same budgets and seeds; sample (one draw from owl per position); T 2, 4; α 0.5, 0.1; top-8; teachers lesson 4's `owl_3e16` and robin-base; sequence-level on 25M tokens of owl-base's stories (`gen`, 126,976 stories, 8 min). `probe.py` (`out/probe.json`): owl-base's and two pips' statistics over all validation positions and the worked position, chosen by a rule stated on the page. `make_data.py` writes `parts/22_js_ds_0data.js` and `out/prose.json`; every number in the Reading prose is a `[[key]]` filled by `build.sh` from it (`DRAFT=1 sh build.sh` shows unknown keys as ??).

**Findings**: distillation 1.972 against labels 2.030 at 100M (7.7% of the gap; seeds fully separated, spread 0.015 and 0.008; worth about 2.0x the label tokens); one draw from owl 2.037 (no better than labels); top-8 2.029 (gain lost); T 2 and 4 worse than labels (2.143, 2.469); α 0.5 1.983, α 0.1 2.023; owl's stories 2.406 against real text 2.360 at 25M; gain 0.111, 0.058, 0.036 nats at 25M, 100M, 400M; three teachers (1.609 to 1.279) taught equally (1.972 to 1.975).

**Fixes to the old text**: the Ternary Bonsai advice aligned with lesson 13 (a ready ternary model can be a good trade; rounding your own checkpoint that far is not; A1 and section 7's wrong-idea box); the Llama 3.2 arithmetic (830K = 370K + 460K; the card's 833K also counts the SpinQuant and QLoRA versions; 830K + 86K = 916K, the old "916K cumulative" against 833K + 86K = 919K explained in A7); "almost every capable model under 10B" softened as unsourced. The Minitron pruning stage moved into Reading section 7.

**Checks**: `checkpage.sh` fail=0; `term_order.py` 0 problems (`terms.json`); `ledger.py check` 0 problems; `check_stages.mjs` and `check_page.mjs` updated for the new tabs (the AI buddy's index fetch is ignored under file://); `verify_layout.mjs`: Reading 9 splits, Advanced 7; the toy tab's visual outside a split is as before.

**Length**: Reading 25 min plus 8 closed before; now Reading 34 min plus 3 closed, Advanced 30 min plus 8 closed (`html_utils/audit_pages.mjs`, 230 words a minute). Reading is longer because it now teaches from zero with its own runs; nothing from the old page was dropped (moved to Advanced).

**Ledger**: 273 units: core 24, depth 234 (171 old core units moved to Advanced became depth), fat 14, owned 1; problems 0.

**Old checks and parts**: the old `20_read_*`, `02_css.html` and `31_tab_small.html` became `30_tab_adv_a` to `_f` (the global CSS lives at the top of `30_tab_adv_a`).

## Review round 1 (2026-12-17)
Reports in `review/2026-12-17_*_v1.md`. Fixed: section 3's cost explanation (FLOPs predict about 20x, measured 6.0x because pip leaves the GPU mostly idle: about 32 TFLOP/s for pip's step against 122 for owl's forward, computed from the logs in `make_data.py`); the top-8 verdict, now measured by the new `top8.py` (`out/top8.json`, every validation position: owl's top 8 hold 92.2% on average, 7.3% of next tokens fall outside, top-8 pip is 1.07 nats worse there and slightly better inside, net 0.056, the whole gain); section 1's training-batch figures (last full 100-step means 1.981 and 2.039; lower from step 100), the seed verdict (1 in 20 in the observed direction, Welch t 10.7); the tokens worth in sections 1, 6 and the summary given as ranges from two methods (fit L = 1.846 + A D^-0.741 gives 35M and 166M; log-token lines give 40M and 197M) with the shrinking gap closed reconciled with the steady multiple, and "Why it fades" rewritten; section 4 (T^2 in one main-line sentence, logit matching left to the aside, sampling division defined, Minitron's tau, T > 1 with alpha < 1 stated as not run); section 7 (Minitron's activation-based scoring, width over depth as an empirical result, Table 11's random-start comparison, grouped-query attention and SwiGLU in the formula note, recipe table cut to five rows); smaller glosses (end-of-text token, AIME, generation cost, the worked context's marker). Reading now 35 min plus 3 closed (was 34); Advanced unchanged.

## Review round 2 (2026-12-17)
Reports in `review/2026-12-17_*_v2.md`. Section 6: the three budgets in one table (labels, distilled, gain, gap closed, worth in label tokens) with one sentence under it; the two estimation methods, the fitted curve and the mid-run leads moved into one closed aside (the "multiple held" rests on two budgets). Section 7, the expert's two errors: the summary line now says Minitron healed in about 100B tokens (94B) while Llama 3.2 still trained on up to 9T; Minitron's Table 11 now includes the pruned start trained on labels alone (24.6, also at chance), so the gain needs both the cut and the teacher; Nemotron-4 15B introduced; h and m named; teacher correction glossed (2408.11796: about 100B tokens of the distillation data). Section 3: the worked position read with the new `wow.py` (`out/wow.json`: after ' said, "Wow' the comma follows 82% of 5,642 cases in the first 100M training tokens); 20x FLOPs split into 23 from the weights and 20 with attention; "on average" for the 1.07 nats; Gemma 3's sampling clause marked untested. Section 4: p_T and q_T defined, distillation's own T and alpha, the label-mixing result given a labelled reading. Opening: the six sizes from lesson 0, the 4,096-token vocabulary, bytes = weights x bits (lesson 13), owl-base at 5.5 tokens per weight. Summary: on-policy points to the aside. Section 6's loss figure now has a legend and an x range that shows the 25M point. Reading 35 min plus 4 closed.

## Review round 3 (2026-12-17)
Reports in `review/2026-12-17_*_v3.md`.

- Section 3 gains the equal-compute verdict: label-400M reached 1.912 in 121.8 s and 3.9e15 FLOPs; kd-100M reached 1.972 in 183.3 s and 2.0e16 FLOPs (5.1x the FLOPs, 1.5x the time) and still lost, before owl-base's 2.7e17. One sentence says when distillation pays (a teacher few times the student, as Gemma 2's 7B for 2B at about 2.2x a step, an equal-token ablation; scarce text; outputs made once and reused; the best model at a fixed serving size). The summary and section 1 point to it. The FLOPs are `make_data.py` keys `fl_400`, `fl_kd`, `fl_owl`, `fl_ratio`, `wall_ratio` (the expert's v3 formulas: 2N plus attention per token forward, 3x for training); `owl_fwd_x` (22) and `fit_A` are new keys too.
- Wording fixed: owl is the second largest size (heron the largest); the cost is "pip's own step plus owl's forward"; the worked position quotes the training text's comma rate after `said, "Wow` (82%, 5,642 cases, `wow.py`) against both pips; "4,160 output rows, 4,096 tokens"; the 6,103 batches of 16,384 tokens; the figure caption and the "first 100 steps" text agree; the 1-in-20 split and Welch's t explained in a clause; validation positions given; "Advanced" now names the tab; Gemma 2's unnamed three benchmarks said as such.
- Section 6: the token multiple "held, and grew from 25M to 100M (no reading at 400M)"; the fit aside gives A and says three points fix three parameters exactly; Gemma 2's ablation is across student sizes.
- Section 7: MMLU gain needs both cut and teacher, HellaSwag mostly the cut (46.2, 50.9, 51.0), "what the paper calls equal compute", chance 25; width's lead appeared after some retraining; a sentence on what the recipe table shows; the ternary model names dropped.
- To keep the main line at round 2's length (35 min), the top-8 accounting, the Minitron figure's shape notes and the Nemotron-4 cut-or-teacher test moved into closed asides, and s3's Llama 3.2 logit-cost sentence (still in section 7) was dropped. Reading 35 min plus 6 closed; Advanced unchanged.

## Review round 4 (2026-12-17)
Reports in `review/2026-12-17_*_v4.md`.

- Section 3: the cost is now a two-sentence verdict (about 20 label steps of compute, 6.0 of time on pip, since pip's matrices run the GPU at a quarter of owl's rate and owl's 19.2-fold work costs 5 times pip's time; at equal compute labels won, 1.912 against 1.972 at 5.1x the FLOPs and 1.5x the time). The arithmetic moved into one closed aside, "Why 20, not 23? (and why the totals sit above 6ND)". It covers the forward count 2N + 4 L 256 d, attention adding 19% to pip's forward and 5% to owl's (22.8 to 20.2, or 21.4 with causal halving), the totals against 6ND (3.2e15 to 3.9e15, 2.6e17 to 2.7e17), and what is not counted. New `make_data.py` keys: `attn_pip`, `attn_owl`, `flop_ratio_1`, `flop_ratio_w1`, `flop_ratio_c`, `owl_work_x`, `owl_time_x`, `time_pred`, `fl_400_6nd`, `fl_owl_6nd`, `fl_pip_x`, `fl_owl_x` (they match the expert's v4.py). "Reused outputs" now notes that enough of each distribution must be kept (Gemma 3: 256 sampled tokens).
- Section 6: "worth in label tokens" is defined in the main line; the multiple "did not shrink" (1.4 to 1.6x at 25M, 1.7 to 2x at 100M); each 4x of label tokens buys 2.8 times fewer nats at 100M than at 25M (`fit_4b` = 4^b). The summary and So far follow.
- Section 7: what a hidden-width cut removes; one sentence on Minitron's 94B against Llama 3.2's 9T (different goals; the card does not say how much was healing).
- Smaller fixes:
  - s1 names the schedule.
  - s2 gives the 4,160 rows' make-up (lesson 1's wording), separates owl's loss from its entropy, and says "tokens drawn from owl's distribution".
  - s3: KL 0.753 is set against the 0.751 gap; the caption reads "as they are, before any softening"; "presumably".
  - s4: the vocabulary size is V.
  - s5 defines reverse KL and says why generating is slow.
  - Gemma 2's scores are given in %.
  - The opening names heron as the sixth size.
- Shorter main line (7,994 words against 8,076): the s2 sample-run and tempting-box text, the s1 seed verdict, the s3 KL box, the s5 tempting box, s6's teachers paragraph, the s7 recipe, the quantization note and So far, and the summary's "You can now" were tightened. Reading 35 min plus 7 closed; Advanced unchanged.

## Review round 5 (2026-12-17)
Reports in `review/2026-12-17_*_v5.md`.

- Section 3:
  - The main line has one counting-rule sentence: pip's step plus one owl forward is 1 + 2N_owl/(6N_pip) = 23 label steps by weights, about 20 with attention (the aside), and 6.0x the time.
  - The expert's wording fix: "Even with a fifth of the distilled run's FLOPs, labels won" (3.88e15 / 1.96e16 = 0.198).
  - "Presumably" is replaced by a measurement. The new `wow_owl.py` (`out/wow_owl.json`, CPU, the same method as the expert's v5_wow.py) finds 288 validation occurrences of ` said, "Wow`: owl averages 85.1% on the comma against 83.0% in the data, and where owl gives the comma 30 to 60% (37 positions) the comma came next 27% of the time.
- Section 6:
  - The fitted curve is given in the main line.
  - The 100M gain is about a third (31%) of the 0.184 nats more label text could buy (new keys `reach_100M`, `reach_share`).
  - One sentence ranks the three measures.
- Section 7:
  - The scoring is average activation size on 1,024 samples, with the smallest cut.
  - The cut has one name, "embedding channel", in the text and the figure steps.
  - The pruned model's outcome: 60.5 MMLU for the width-pruned 4.5B against the 8B's 65.3 (2408.11796 Table 1, checked on the paper).
  - The expert's 94B against 9T wording.
  - The ternary sentence is cut.
- Section 2:
  - Calibration is defined per token; owl is "slightly underconfident (over-spread)".
  - The caption explains the 64 extra rows.
- Section 5: the sample run (2.037, real text) and the stories run are reconciled as a context mismatch, with KL 1.108 against 1.075 at 25M and 20% of stories cut off (`gen_cut`); "isolated the mechanism" is dropped.
- Smaller:
  - The 1-in-20 split is given as a probability (0.05, one-sided).
  - Temperature sampling is defined in s4, since no earlier lesson shows it.
  - "Centred logits" gets a gloss.
  - Gemma 2's scores are "average of three benchmarks, out of 100".
- Reading 36 min plus 7 closed (was 35: the fixes add about 210 words to the main line); Advanced unchanged.

## Final polish (2026-12-17)
Reports in `review/2026-12-17_*_v6.md` (the last round).

- Section 6: the main line shows the arithmetic: on labels, 25M to 100M tokens bought 0.330 nats and 100M to 400M only 0.118 (2.8 times fewer). New keys: `lab_buy_1`, `lab_buy_2`, `lab_buy_x`. "Did not shrink" is kept, and the rise is called within one seed's noise. The reader is told to keep the token multiple. The 31%-of-the-floor reading moved into the aside with E.
- Section 3:
  - The KL is lower on average, not everywhere: 0.78 against 0.75 at the worked position.
  - The distilled pip is closer at 61% of 32,768 positions. The new `perpos.py` (`out/perpos.json`, CPU, the expert's method) gives the key `pp_share`.
  - The expert's fix: "the other 288 occurrences". The worked position is the 289th, the one with less than 256 tokens of context (checked).
  - Minitron is introduced as NVIDIA's models of section 7.
- Section 2: why calibration makes loss equal entropy, with q for the single probability.
- Section 1:
  - The seed test is 6 choose 3 = 20, one-sided.
  - Welch's t is 10.7 from the unrounded losses; the rounded losses give 11.0 (key `welch_t_r`).
  - 0.042 and 0.008 match the unrounded values (0.0423 and 0.0075).
- Smaller:
  - MMLU is 5-shot.
  - DeepSeek-R1 is glossed.
  - Lesson 0 does name the six bird sizes, so the intro is unchanged.
- To stay within the length: section 6's two closing sentences merged, a duplicate "Width won" sentence was cut, and "Still broken" was tightened. The main line is 8,203 words (was 8,204). Reading 36 min plus 7 closed; Advanced unchanged.

## Build and checks
`python3 recompute.py` (writes `parts/20_js_data.js` and `inputs/recompute.txt`; rerun only when inputs change), then `sh build.sh` (runs `make_data.py`, writes `../index.html`). The header's reading time is written by hand in `reading_time.txt` from `node html_utils/audit_pages.mjs` (230 words a minute); `rtime.py` was removed. Checks from the repo root: `sh html_utils/checkpage.sh <page folder>`, `node <page folder>/src/check_page.mjs` (every control in light 920 px and dark 390 px with reduced motion, card screenshots in `.shots/`, then a normal-motion pass: a Reading stage plays once in view, the two tab replays never do), `node <page folder>/src/check_stages.mjs [shots dir]` (the four stages: autoplay, step lists, last steps, off-screen and reduced-motion stillness, splits, and the step lists' static numbers against the data), `python3 html_utils/ledger.py check <page folder>`.

Data scripts (outputs committed in `inputs/`; big inputs and checkpoints never):
- `real_logits.py`: `HF_HUB_OFFLINE=1 uv run --no-project --with torch --with transformers python real_logits.py` (needs Qwen/Qwen2.5-0.5B-Instruct and openai-community/gpt2 in the Hugging Face cache) writes `inputs/real_logits.json`.
- `aa_small.py`: first `curl -sL -A "Mozilla/5.0" https://artificialanalysis.ai/models/qwen3-8b-instruct-reasoning -o <scratch>/aa.html`, then `python3 aa_small.py <scratch>/aa.html` writes `inputs/aa_small.json`.
- `toy/`: the toy experiment. `world.py` (task: routes in a fixed 32-node graph; exact data policy), `train.py` (teacher, then seven student methods x three seeds, about 40 minutes on CPU), `mk_toy.py` (writes `inputs/toy.json`). Curves in `toy/runs/*.json`; checkpoints not committed.
- `inputs/source_extracts.txt`: quotes behind every constant typed into `recompute.py`, with URLs. `ledger.json` is the knowledge ledger of the 2026-10-23 rebuild.

## Tabs and parts
| Tab | Parts |
|---|---|
| Reading `t-read` | `20_read_a` (nav; the idea in one screen: core sentence, hero, you need, new terms, levers in a closed block, the three flavours), `20_read_b` (soft targets, forward or reverse KL), `20_read_c` (whose text, toy summary, the teacher as reward model, distil or RL), `20_read_d` (prune then distil, what makes a good small model), `20_read_e` (practical notes, whose terms), `20_read_z`. JS: `21_js_pf.js` (page helpers PF), `21_js_rd_common.js` (template), `22_js_hero.js`, `23_js_pred.js` (predict then reveal), `24_js_toyg.js` (the 2D toy graph, for the Toy tab), `25_js_s3.js` (renderer v2, template), `25_js_ts.js`, `26_js_rl.js`, `27_js_bd.js`, scenes `28_js_sc_dk.js`, `28_js_sc_fl.js`, `28_js_kl.js`, `28_js_sc_pr.js` |
| Distil a toy student `t-toy` | `30_tab_toy.html`, `30_js_toy.js` |
| Small models compared `t-small` | `31_tab_small.html`, `31_js_small.js` |
| Further reading `t-more` | `39_tab_more.html` |

## The 2026-10-23 rebuild: what changed and why
- **Top**: the core idea in one sentence (two choices, whose text and how much of the teacher's opinion per token, plus where the student starts), a new hero figure (`22_js_hero.js`): one real position of the toy under the three signals (the teacher sampled J but put 58% on E; the logit target keeps all four continuations; the student's own Q gets 6.18 nats of reverse KL in a state off-policy training never visits), "You need" and new terms. The four-levers cards became one sentence plus a closed comparison table; Ternary Bonsai's numbers are owned by Quantization and Precision and only summarised there.
- **New visual for a mechanism that had none**: pruning (`27_js_pr.js`), Llama 3.1 8B against Llama-3.1-Minitron-4B-Width and -Depth drawn to scale from the shapes in arXiv 2408.11796, with derived parameter counts (8.03B, 4.51B, 4.54B; formula on the card) and a prediction prompt (width won, Table 1).
- **New "What makes a good small model" section** in place of "The small tier in 2026": the three moves of the recipe (overtrain, distil or prune, run the big models' post-training), a recipe table for eight models, the MoE-on-device point (Gemma 4 26B A4B), links to Pretraining and Local and On-Device Inference. The per-lab cards (volatile, dated) are kept in a closed block.
- **No autoplay**: `21_js_common.js` (which started each animation when it scrolled into view) was replaced by the template `21_js_rd_common.js` plus `21_js_pf.js` (the page's PF helpers, unchanged); the KL and whose-text animations no longer start on a mode switch. `99_js_tabs.js` is the template with key `dsl-tab`.
- **Into closed blocks (depth)**: Hinton's ensemble and MNIST results and small-student temperatures, the per-paper ratio arithmetic and what does not reproduce, R1's distillation data, Thinking Machines' distil-back test, the corrections, the toy's limits and the controlled study's secondary findings, cross-tokenizer OPD, when distillation does not pay, the September 2026 accusations, the per-model cards, and in the toy tab its scope list.
- **Prediction prompts** before the temperature slider, the KL animation, the whose-text stepper and the pruning toggle.
- **Deleted as fat** (14 ledger units): the old header provenance line, tab and section navigation text, pointers, instructions replaced by prediction prompts, wind-ups, a restated toy-limits sentence.
- The old "In one screen" flavours table is kept (it is the comparison in one screen); the Toy and Small models tabs stay as tabs (a seven-method lab used across the page, and a chart across all small models).

## Length judgement
| | Before (2026-10-23 audit) | After |
|---|---|---|
| Reading, core | 6,227 words, 27 min | 4,722 words, 20.5 min |
| Reading, closed details | 0 | 1,726 words, 7.5 min |
| Distil a toy student | 4.8 min | 4.0 min core, 0.8 closed |
| Small models compared | 2.3 min | 2.3 min |
| Further reading | 2.8 min | 2.8 min |
| Visuals drawn in Reading | 4 | 8 (hero 3 panels, pruning added) |

Why about 20 minutes is right: the page teaches six mechanisms (soft targets and temperature, the KL direction, off- against on-policy, the teacher as an implicit reward, distil against RL, pruning then healing) plus what makes a good small model, each with its picture and its numbers; about a quarter of the core words are captions, counters and prediction prompts of the visuals. What made it long before (per-paper arithmetic, per-model cards, news, corrections, secondary findings) is now closed and optional.

## Knowledge ledger (`ledger.json`; `python3 html_utils/ledger.py check`: problems 0)
263 units: core 185, depth 63, fat 14, owned 1 (Ternary Bonsai 2 27B's date and figures, owned by `quantization_and_precision`). 257 drafted by `ledger.py init`; 6 added by hand for script-drawn visuals and new units (hero, pruning shapes and result, recipe table, the 187x derivation, the on-device link). Fat units carry a `note`. Keys for the automatic pass were picked by a script as the first distinctive span of each unit found in the new page, then the weak ones (a bare year or model name) were replaced by hand.

## Departures from the page-kind shape
- Two tabs kept: the toy lab compares seven methods over three seeds and is referenced from four Reading sections; the small-models chart answers "across all small models". Neither explains a single mechanism.
- No interview block (the old page had none).

2026-10-26 (final follow-up sweep): Whose text adds NeoHorse-1's coarsened reverse KL (student's top-K candidates plus a remainder bin) as a published on-policy variant.

## 2026-11-10: the split layout and four 3D stages (renderer v2)
The 2026-11-06 rollout (briefs `rebuild-page.md` and the layout-rollout brief (retired; in git history)). Templates copied unchanged: `02_split.html` (added to `build.sh` after `02_css.html`), `25_js_s3.js`, `21_js_rd_common.js`, `99_js_tabs.js` (key `dsl-tab`). `build.sh` already wrote the em-dash test as `ED=$(printf ...)`.

| Tab | Section | Layout | Visual | Step list |
|---|---|---|---|---|
| Reading | The idea | split | hero, 2D static (three panels) | no |
| Reading | The three flavours | full width | table | no |
| Reading | Soft targets | split | **3D** `stg-dk` (Fig. 1) | yes, 5 |
| Reading | Forward or reverse KL | split | **3D** `stg-kl` (Fig. 2) | yes, 5 |
| Reading | Whose text | split | **3D** `stg-fl` (Fig. 3) | yes, 5 |
| Reading | Divergence first | split | toy results table with bars, 2D | no |
| Reading | The teacher is a reward model | full width | none | no |
| Reading | Distil or RL? | split | R1 Table 16 / Qwen3 Table 21 bars, 2D | no |
| Reading | Prune, then distil | split | **3D** `stg-pr` (Fig. 4) | yes, 5 |
| Reading | Token budgets | split | log-axis bars, 2D | no |
| Reading | What makes a good small model | full width | table | no |
| Reading | Practical notes | full width | tokenization table | no |
| Distil a toy student | all | full width | reader-driven lab; the checkpoint replay is a widget (`auto:false`) | no |
| Small models compared | all | full width | reader-driven chart; the quarter replay is a widget (`auto:false`) | no |

**Stages and their data.** `stg-dk`: `DS.logits` (real Qwen2.5-0.5B-Instruct logits, `real_logits.py`), the same log-sum-exp as before; steps T = 1, hard label, T = 2, T = 4; the chips switch prompt and replay, the slider takes any T. `stg-kl`: the same exact-KL gradient descent as the 2026-10-23 widget, computed in the scene; each fit's 40 steps play inside one step (the long-replay rule); the sliders rerun and replay. `stg-fl`: `DS.toy.anim` (the toy's teacher route, a student route from checkpoint "sft, seed 1, step 300", the teacher's distributions and per-position reverse KL). `stg-pr`: the Minitron shapes and the derived parameter counts. The scenes write their numbers into the step lists from the data; the static HTML carries the defaults, and `check_stages.mjs` fails if the two differ.

**Removed**: `22_js_dk.js` (2D bars; its "tokens shown" slider went with it), `23_js_kl.js` (41 frames, one step each; its Forward / Reverse / Both switch is unnecessary now that both rows are drawn), `24_js_fl.js`'s stepper (its SFT / logit KD / on-policy switch became steps 2 to 5; the per-position counters went), `27_js_pr.js` (toggle). The predict-then-reveal code moved to `23_js_pred.js`, the 2D toy graph to `24_js_toyg.js`.

**Kept 2D**: the hero (three short distributions side by side), the toy results table, the R1 and Qwen3 grouped bars, the token budgets (a log axis) and the tables.

**Length**: Reading core 5,050 words (22.0 min) before, 5,561 (24.2 min) after; closed 1,749 (7.6 min) unchanged; other tabs unchanged. The growth is the step lists: the old cards wrote their step captions by script (invisible to the audit); they are now static text on the left, and no per-step caption repeats them.

**Ledger**: 272 units, core 194, depth 63, fat 14, owned 1, problems 0 (5 units added for the stages' numbers; 10 Further-reading keys that contained a reading time re-keyed to their description words).

## 2026-11-19: 3D stages judged against "When 3D earns its place"
- Fig. 2 (forward or reverse KL): 3D stage `stg-kl` redrawn flat as `dsl-kl-card` (`28_js_kl.js`, RD.anim with the same 5 steps, sliders and numbers; each fit plays its 40 gradient steps within its step): teacher, forward-KL and reverse-KL students as stacked bar rows on one token axis, the valley shaded. Why: rows in depth hid heights behind each other; flat rows compare the three distributions directly.
- Fig. 3 (route graph, 3D, kept: bar heights are per-state reverse KL): the last step was busy; there the graph edges fade to .12, the nodes off both routes to .1, the teacher route to .18, and the camera frames the student route, the teacher plate and the totals (audit kind 5).
- `src/check_stages.mjs` still names the removed stage ids; the converted figures are checked by `html_utils/checkpage.sh` and `verify_layout.mjs` until it is updated.

2026-12-18 (course wiring pass): pip's held-out split: 30% of its stories also occur in the training split (lesson 7).
