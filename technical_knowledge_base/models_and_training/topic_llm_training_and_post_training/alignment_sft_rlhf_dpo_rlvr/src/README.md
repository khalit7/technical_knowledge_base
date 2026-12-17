# Source of "Preference tuning: reward models and the DPO family" (lesson 10; formerly "Alignment: SFT, RLHF, DPO Family, RLVR")

Child page of Topic: llm-training-and-post-training (storage key `align-tab`). Built 3 October 2026; rebuilt 23 October 2026 to the teaching contract (`.claude/skills/explainer-page/teaching/teaching-contract.md`), editing only, no new runs.

## Build and checks
`python3 recompute.py` (writes `parts/20_js_data.js` and `inputs/derived.json`), then `sh build.sh` (writes `../index.html`; `fill.py` writes the SFT sample statistics into the prose as static text). The header's reading time is written by hand from `html_utils/audit_pages.mjs`. Checks: `sh html_utils/checkpage.sh <page folder>`, `node src/check_stages.mjs` (the five 3D stages and the 2D push animation: autoplay on view, one step-list item per step, mode switches replay, nothing moves off screen or under reduced motion, splits two columns at 1400 px, and every number in the step lists recomputed in JavaScript from the page's data), `node src/check_pair.mjs` (the pair toy's JS against `recompute.py`, the loss-mask rules, every loss of the pair stage, the static figures, the tree), `python3 html_utils/ledger.py check <page folder>`.

Data: `mk_lengths.py` (network; `uv run --no-project --with tokenizers python mk_lengths.py`) samples the Tulu 3 SFT mixture and tokenizes the example conversation; outputs in `inputs/`. `inputs/research_*.md` are the verified source notes.

## Parts
| Tab | Parts |
|---|---|
| Reading `t-read` | `20_read_a` (styles, nav, core idea, hero, you need, new terms, the stage table), `_b` (1 SFT, 2 batching), `_c` (3 reward models, 4 RL), `_d` (5 DPO family), `_e` (6 online or offline, 7 RLVR, 8 recipes), `_z` (foot); JS `21_js_rd_common.js` (skill template, never autoplays), `23_js_mask.js`, `25_js_pair.js`, `26_js_figs.js` (hero, sum or mean, reward model, RL loop twice, online or offline, recipes), `27_js_lfx.js`, `25_js_s3.js` and the 3D stages `31_js_sc_pack.js` to `34_js_sc_pair.js` (2026-11-06; `24_js_pack.js` was removed) |
| Method family tree `t-tree` | `30_tab_tree.html`, `30_js_tree.js` |
| Further reading `t-more` | `39_tab_more.html` |

## What changed on 23 October 2026, and why
- **Top**: the core idea in one sentence; a hero (Tulu 3 8B stage by stage: what each stage rewards, its data, what it learns from, models in memory, the resulting behaviour); "You need"; ten new terms; the stage table kept as the one-screen comparison.
- **Visuals inline, one per core mechanism** (before: 3 HTML widgets, 0 counted by the audit; after: 10, 7 counted as SVG by the audit):
  kept: loss-mask chips, padding against packing, one pair through eight losses;
  new: hero (static annotated), sum against mean per token drawn to scale (toggle; area is share of the gradient, 50% against 1.7%), reward-model ranking to pairs plus InstructGPT's agreement ceiling, the RL loop with PPO's critic against GRPO's group baseline (toggle), the same loop with the reward model swapped for a verifier (toggle, Tulu 3's RLVR), online against offline evidence to scale (OAIF verdict, Tulu 3 node-hours), five open recipes as stage strips.
- **New section 8, how recipes combine the stages** (this page owns it): Tulu 3, Llama 3.1, DeepSeek-R1, Qwen3, Olmo 3 Think; numbers and sources from the parent's `src/data/recipes.json` cells, read only.
- **Common mistakes removed as a section**: each mistake now sits in the section that shows it (TRL's `assistant_only_loss`, sum against mean, boundaries, template, β units, rising margin, "DPO is RLHF without the downsides", "RLAIF means no people", verifier gaming, pass@1 against pass@k).
- **Into closed blocks**: InstructGPT's 16 epochs, NeoHorse-1, padding and cross-document evidence, GRPO fixes in one line each and where each algorithm runs live (RL for LLMs owns the maths), TRL loss types, the pair toy's construction, the packing drawing's simplifications, RLVR lineage and open problems in detail. Corrections boxes stay visible.
- **No autoplay**: the page's old controller played on first view; replaced by the template. The packing mode switch no longer starts playing.
- **Static numbers**: the sample statistics were filled by script (`22_js_fill.js`, removed); `fill.py` now writes them at build time so the ledger, search and readers without JS see them. `rtime.py` removed (header format changed).

## Length judgement
| | Before | After |
|---|---|---|
| Reading, core (230 words a minute) | 5,697 words, 25 min | 5,698 words, 25 min |
| Reading, closed details | 346 words, 2 min | 881 words, 4 min |
| Other tabs | tree 234 + further reading 540 words, 3 min | tree 237 + further reading 540, 3 min |
| Visuals in Reading (audit count of SVG) | 0 | 7 (10 including HTML-drawn widgets) |

Why 25 minutes is right: the brief judged the page thin for a central subject. The core now carries more (a hero, terms, a recipes section, seven new figures and their captions) in the same words, because restatements (the mistakes list, the "what lives where" box, wind-ups) were cut and provenance moved into closed blocks. Every remaining core unit explains a stage: which tokens SFT grades, how batches weight them, what a reward model can know, what RL adds, what DPO derives and its family changes, why online wins, what a verifier changes, how recipes chain them.

## Knowledge ledger (`ledger.json`; `ledger.py check`: problems 0)
216 units: core 184, depth 25, fat 7. 201 drafted by `ledger.py init`; 4 added by hand for script-rendered content (tree nodes, mask captions, packing steps, pair notes); 11 record what the rebuild added (section "added 2026-10-23"). Fat units carry a `note`.

## Proposals not run here
A real before/after of one prompt across stages (OLMo 2 1B base, SFT, DPO and Instruct checkpoints, greedy, a few prompts): about 12 GB of downloads and several minutes of CPU, beyond this rebuild's budget. It would replace the parent's illustrative Axis 1 outputs with real ones.

## 2026-10-26: the loss-family push animation moved here from the DPO paper page
Khalid's decision: the DPO-family animation lives on this page. The DPO paper page's Then-and-now card (the push -dL/dh on one pair against its margin, for unlikelihood, DPO, the SLiC hinge, IPO, cDPO and SimPO, with each loss's outcome on that page's toy after 4,000 steps) now sits inline in section 5, after the pair animation and before the family table: the claim it proves is why DPO never stops pushing while a target (IPO) or a hinge does. Ported to this page's RD.anim stepper (`parts/27_js_lfx.js`, no autoplay, a push or loss view), with a prediction prompt and its answer. Data: `mk_lfx_data.py` copies the six long runs' outcomes from the DPO page's generated `_gen_toy.js` into `parts/26z_js_lfx_data.js` (the DPO page still owns and checks that toy). `check_pair.mjs` now steps both views, checks the counters against the data, and includes the card in the autoplay check. Ledger: 4 units added. Reading 25 to 26 min core.

## 2026-11-10: the split layout and five 3D stages (renderer v2)
The 2026-11-06 rollout (briefs `rebuild-page.md` and the layout-rollout brief (retired; in git history)). Templates copied unchanged: `02_split.html` (added to `build.sh` after `02_css.html`), `25_js_s3.js`, `21_js_rd_common.js`, `99_js_tabs.js` (key `align-tab`). `build.sh` writes the em-dash test as `ED=$(printf ...)`.

| Tab | Section | Layout | Visual | Step list |
|---|---|---|---|---|
| Reading | The idea | split | hero, 2D static | no |
| Reading | (stage table) | full width | table | no |
| Reading | 1 SFT | split | loss-mask widget, 2D (reader toggles, real tokens) | no |
| Reading | 2 Batching | split | **3D** `stg-pack` (31) | yes, 7 |
| Reading | 3 Reward models | split | **3D** `stg-rm` (32) | yes, 5 |
| Reading | 3, the ceiling | split | agreement bars, 2D static | no |
| Reading | 3, RLAIF and CAI | full width | none | no |
| Reading | 4 RL | split | **3D** `stg-rl` (33), PPO and GRPO lists | yes, 5 + 5 |
| Reading | 5 DPO family | split | **3D** `stg-pr` (34), eight losses | yes, 6 |
| Reading | 5, why some stop | split | push against margin, 2D `RD.anim` (27) | yes, 6 |
| Reading | 5, family table | full width | table | no |
| Reading | 6 Online or offline | split | evidence to scale, 2D static | no |
| Reading | 7 RLVR | split | **3D** `stg-rv` (33) | yes, 5 |
| Reading | 8 Recipes | split | stage strips, 2D static | no |
| Method family tree | | full width | reader-driven tree | no |

**Stages and their data.** `stg-pack`: the eight real conversations of `AL_DATA.sft.batch`, padded, packed best-fit decreasing, the plain-mask leak and the boundaries as streams, then height as the gradient weight of one graded token (mean per conversation, then sum); replaces the padding/packing card (`24_js_pack.js`, removed) and the sum-or-mean figure. `stg-rm`: a Bradley-Terry fit of one illustrative ranking of four (six pairs, 200 steps from 0) computed in `recompute.py`; the ranking-to-pairs drawing moved here, the agreement bars stay 2D. `stg-rl`: policy, reference, reward model and critic as glass plates, PPO (illustrative heights) against GRPO (illustrative scores, advantages computed). `stg-pr`: the existing pair toy (`AL_PAIR`, checked against Python) drawn as token columns, reference as glass, the per-token push as streams, training read from the recorded run at every step; the old HTML token bars, loss-curve and training-curve plots were dropped (the push-against-margin card draws the loss shapes; the stage's labels give log p start and end). `stg-rv`: eight illustrative answers to the page's pens question, a verifier scoring 10 or 0 (Tulu 3), GRPO advantages, and a no-spread group. New numbers: `recompute.py` section 3 writes `derived.json["stage"]` (also in `AL_DATA.stage`), `fill.py` writes them into the step lists as static text.

**Kept 2D**: the hero (words per stage; depth would lose them), the loss-mask chips (a reader-driven toggle over real tokens; Post-training data's Fig. 2 already draws a row becoming a masked sequence in 3D), the agreement bars, the online/offline bars and the recipe strips (numbers on an axis), the push-against-margin curves, and the tree tab.

**Recompute note**: `recompute.py` under this machine's Python 3.12 changes last digits of the stored `sft` and `pair` floats (they were made on the Mac); the committed `derived.json` and `20_js_data.js` keep those values and only gained the `stage` block.

**Length**: Reading core 6,116 words (27 min) before, 7,666 (33 min) after; closed 881 (4 min) unchanged. The growth is the step lists: the old cards wrote their step explanations by script (invisible to the audit), and the lfx captions and the pair, packing and RL explanations are now static text on the left; per-step captions that repeated them were removed. The page is the same length to read in practice, now with every step stated beside its visual.

**Ledger**: 227 units, core 195, depth 25, fat 7, problems 0 (7 units added for the stages' numbers; one key re-keyed after "Below, the push" became "The figure draws the push").

## Rebuilt as lesson 10 (2026-12-16 course)

Built 17 December 2026 from the brief for lesson 10 (`explainer-page/orchestration/briefs/lesson.md`). Everything before this section describes the page before the course; its parts and scripts are retired (removed from `src/`; the eight-loss pair toy survives as `pair_toy.py`).

- **Reading time** (`html_utils/audit_pages.mjs`, about 230 words a minute). Before: Reading 7,583 words (33 min) plus 881 in closed details (4 min); Method family tree 237 words; Further reading 558. After: Reading 9,632 words (42 min) plus 813 in closed asides (4 min); Advanced 4,502 words (20 min) plus 777 closed (3 min); tree 256; Further reading 552.
- **Sections**: opening; 1 Preference data; 2 The reward model; 3 DPO; 4 beta and the reference model; 5 Likelihood displacement; 6 The DPO family (with the kept push animation); 7 Online preference tuning; When to use it; Summary. Advanced: A1 the derivation, A2 reward models and who writes the labels, A3 the family table, TRL and the pair toy, A4 the robin runs in detail, A5 online evidence and robin's rounds, A6 material held for lessons 11 and 15.
- **Runs** (`run.sh` takes the bench lock; `SCRIPT=<file> sh run.sh` runs another script; `queue2.py` ran the reward model, the plain-story losses and the extras): `dpo_runs.py` (repro of robin-dpo bit for bit, 2 shuffles, beta 0.01 to 1, no reference, 4 passes, IPO, SimPO, online 3 and 6 rounds, the reward model, the course evaluation plus win rate and KL), `plain_story.py` (lesson 8's plain-story loss), `extras.py` (the opening pair's log-probabilities and head-to-head judging), `pair_stats.py` (CPU), `pair_toy.py` (CPU, stdlib). About 20 GPU-minutes on one RTX 5090. Checkpoints `l10-*` go to the world's checkpoint folder; evaluation texts to the data folder outside the repo.
- **Ledger**: 249 units (229 old, 20 added): core 121, depth 38, owned 76 (lesson 8: most SFT and batching units; RL lesson 8; lesson 0; the NeoHorse-1 page), fat 14; `ledger.py check` problems 0. `units_handoff.md` lists every unit not kept and its destination.
- **Moved to Advanced**: the derivation in full; InstructGPT's reward-model details, the Bradley-Terry fit by hand, RLAIF and Constitutional AI with the old corrections; the family table with defaults and results, TRL's loss types, the eight-loss toy as a table; every run's numbers, settings, the held-out probe and the head-to-head table; the published online evidence; PPO/GRPO, RLVR and the recipes, closed, until lessons 11 and 15 carry them.
- **Checks**: `checkpage.sh` fail=0 (emdash 0, errbox 1, buddy 1, clipped 0); `term_order.py` 0 problems (`terms.json`); `ledger.py check` 0 problems; `verify_layout.mjs` clean apart from the buddy's file:// fetches.

## Review round 1 (2026-12-17)

Reports: `review/2026-12-17_{checker,coldread,expert}_v1.md`. Sections 4 and 6 at 3, the push figure at 2; six errors from the expert. Every number below was rechecked against `out/` or the source.

- **Section 4:** a main-line paragraph on what the reference does in the gradient: its log-probabilities are constants (no gradient); it sets the zero of each pair's margin, so every pair starts at ln 2 and the push β σ(−βh) is under a tenth of its start by h = 3/β; it bounds the gap, not each answer; the closed form π_ref · exp(r/β). The KL paragraph now says per answer (summed over tokens, the policy's own answers at temperature 1.0) against lesson 0's per token. The no-reference paragraph says what the raw gap did, from `out/train_noref.json`: robin-sft already favoured the rejected answers by 2.9 nats in the first ten steps, loss 4.77. Other sentences trimmed.
- **Section 6:** the push-curve figure and its step list moved to Advanced A3 (α, δ defined; one axis named "gap h"; SimPO's different gap stated in its step and on the axis; the toy's "grammatical" defined). The main line keeps a table of what each loss pushes, with odds, 1 − ε sure and KTO's reference point defined in the cells. "The four losses" now names four runs (DPO without the reference, 0.879, added).
- **Errors fixed:** 6,814 pairs (54%) with both answers missing a word (3,578 + 3,236; 33 is the grid's 0-0 cell); section 3's curve described from `out/train_repro.json` (every pair tied at step 0, about 0.63 by step 70, then 0.60 to 0.70); A5 Xu et al. from Table 8 (Code Llama 34B: SFT 15.2%, DPO 0.0%, PPO 22.4%; 16.4% is AlphaCode-41B) and Xiong et al. reworded to what they show; A3 toy: one unit for the gap column (chosen minus rejected log-probability, from the two printed columns), ORPO moved the rejected answer least, the shared parameter stated, KTO's reference point flagged as a simplification; rounding: `src/mk_runs_table.py` writes A4's table from the JSON, half up (0.9175 to 0.918, 6.475 to 6.48; it also moved four last digits, none quoted elsewhere).
- **Wordings:** AI feedback for Tulu 3's DPO pairs (not RLAIF as RL); "can degenerate"; A4's standard error grouped by request (`src/clustered_se.py`, `out/clustered_se.json`: 0.016 robin-dpo, 0.021 robin-sft); section 5's Check says 0.59 is the loss at the average gap; repeats defined as extra occurrences; "one standard error apart" marked as the DPO page's own calculation.
- **Defined before use:** temperature (opening), the schedule (section 3), training accuracy (section 3), PPO (with RL lesson 8's link), nodes, the 379 held-out pairs (section 2); Llama 3's "header" dropped. The summary table keeps only numbers given in a section (win rates and repeats point to A4; four passes' KL 21.9 added to section 5; β = 1's plain-story loss to section 4). A clause in the opening says lesson 8's reading of the 36% ceiling fits these runs but was not isolated.
- Ledger keys updated for five changed phrases; three terms added (`terms.json`); `check_controls.mjs` opens Advanced for the push figure.
- **Reading time:** Reading 9,279 words (40 min) plus 834 in asides (4 min); Advanced 5,468 (24 min) plus 777 closed (3 min).

## Review round 2 (2026-12-17)

Reports: `review/2026-12-17_{checker,coldread,expert}_v2.md`; list `fix_r2`. Sections 4 and 6 at 3; four errors from the expert, one of them a wording from the round-1 list.

- **Section 4:** the gradient paragraph now stands without the aside. The push is defined there as the size of the loss's slope in h, β σ(−βh), with β/2 at h = 0 and under a tenth of that by h = 3/β. The reference sets where each gap starts. The loss bounds neither the gap nor either answer: the push fades, never stops. robin-dpo's median held-out gap, 2.36, is far below 30, so fading set no limit there. The "bounds the gap" wording and the appeal to the aside are gone. The aside now says the closed form holds at the exact optimum and the leash is soft on finite, nearly one-sided pairs (Azar et al. §4.2).
- **No-reference run:** new `src/raw_gaps.py` (CPU, `out/raw_gaps.json`) covers robin-sft's raw gaps on the run's first 320 pairs: SD 117.65 nats, correlation with length difference −0.67, mean −2.92, median −2.08, chosen leads in 48.4%, mean loss 4.776 against 0.85 at the mean gap. Why its answers stopped ending is stated as not measured, and the paragraph's other numbers are cut.
- **Section 6:** rDPO gets its own row with Chowdhury et al.'s loss (the push never stops; cited). KTO's push fades and never stops. SimPO's γ is given in margin units (0.5 nats per token at β = 2). KTO and ORPO each get one plain sentence. TRL names now match the rows (hinge dropped). The "same distance" advice is replaced by the KL range.
- **Section 7:** 8,218 pairs written against 4,224 trained on; every round of the 3-round run wrote a second set; 46% offline; not the same distance moved; plain-story loss 1.436; hedge on the lower check score.
- **Section 5:** Razin's pairs described from the paper; both falling given as a reading; where the probability went labelled as an inference.
- **Smaller fixes:**
  - RFT 0.486 in When to use.
  - A4's 0.03 is now a rule of thumb, about 1.3 standard errors of a difference.
  - The reward-model code shows two lists, with a clause that the whole network is trained.
  - Pair accuracy against the check, and best-of-4 as a reading.
  - The check's accepted forms (verified on `common.words_used`).
  - The grid's column order.
  - The opening's hedge sits next to its claim.
- **Reading time:** Reading 9,566 words (42 min) plus 870 in asides (4 min); Advanced 5,485 (24 min) plus 777 closed (3 min). The main line grew by the clauses the reviews asked for. Section 4 and the trimmed sentences shrank.

## Review round 3 (2026-12-17)

Reports: `review/2026-12-17_{checker,coldread,expert}_v3.md`; list `fix_r3`. Sections 4, 6 and 7 at 3. No wrong explanation; section 4's mechanism was misleading.

- **Section 4, what β changes:**
  - β does not set the step size. In the `out/train_*.json` rows, the gradient norm before clipping to 1 is about 100β (0.93 to 1.18 at β 0.01, about 9 to 10 at 0.1, 81 to 107 at 1), and the first update is the same at every β.
  - What β changes is how unevenly σ(−βh) weights the pairs. New `src/weight_spread.py` (CPU, `out/weight_spread.json`) reproduces the expert's held-out numbers. The weight at the 10th-percentile gap over the 90th's is 1.25, 2.16 and 6.28. The mean weight is 0.968, 0.900 and 0.836 of β/2. The share of the weight from pairs ranked wrong is 38%, 47% and 58%.
  - The reading that uneven weights make batch gradients cancel was tested with new `src/grad_cos.py` (CPU, `out/grad_cos.json`). Mean cosine between 8 batch gradients: 0.035, 0.001 and −0.001 on each run's own final weights. On robin-dpo's weights, β 0.01 against 1 gives 0.016 against 0.015, so the weighting alone did not show it. The page says the cause is open.
  - Removed: "the fading set no limit", "held near" (definition, summary, glossary), "β sets where the loss is satisfied", and the Check aside's flat-loss reason.
- **Noise floor:** robin-dpo's three shuffles give 1.4358, 1.4355 and 1.4360, stated where the plain-story losses first appear.
- **Section 6:**
  - cDPO's reason given.
  - rDPO's L(h) defined, with its floor βε/(1 − 2ε).
  - τ plays β's part.
  - ε named as the label-noise share.
  - Tulu 3's base checkpoint is an early Tulu 3 SFT model (paper §5.4.1, Table 18).
- **Section 7:** why there was a second set (ties of 4.5% to 9%, from round_stats; one sampling left just under 4,224 pairs); the 6-round run needed one in rounds 2 to 6; round 1 at 35% repeats, as offline; why the reference stays robin-sft; matched-KL comparison not tested.
- **Smaller fixes:**
  - Geometric mean for e^6.07.
  - End token and the 256-token limit defined.
  - The 120-nat sentence reworded.
  - RFT's caveat in the same sentence as its number.
  - The aside's one-sided pairs and "degenerate" defined.
  - Razin's pairs (ties ranked by a reward model).
  - Section 2's pairs.
  - The capped-probability reading cut.
  - The grid's rows.
  - "Training request" in the opening caption.
  - The last-token clause and the unembedding gloss.
  - The summary note for best of 4.
- **Reading time:** Reading 9,816 words (43 min) plus 879 in asides (4 min); Advanced 5,485 (24 min) plus 777 closed (3 min).

## Review round 4 (2026-12-17)

Reports: `review/2026-12-17_{checker,coldread,expert}_v4.md`; list `fix_r4`. Sections 4 and 6 at 3; three errors, all in section 4.

- **Section 4, what β changes:**
  - The invariance now comes from AdamW, shown with lesson 1's update η m̂/(√v̂ + ε), not from clipping.
  - New `src/weight_move.py` (CPU, `out/weight_move.json`):
    - The L2 distance of the weights from robin-sft is 0.925, 0.761 and 0.668 at β 0.01, 0.1 and 1, while the KL fell 43-fold. So β mostly changed the direction robin moved.
    - At β 0.01, 23 of 40 logged windows had pre-clip norms above 1 (0.90 to 1.20); every window was clipped from β 0.03 up.
  - The step leans to the pairs ranked wrong (58% of the weight at β 1, 38% at 0.01, `out/weight_spread.json`).
  - Both cosine results are given; the cause is still called open.
  - The definition, the summary and the β = 1 Check no longer state a cause.
  - "Leash" dropped from At scale.
- **Section 6:** the main table keeps DPO, DPO without the reference, IPO and SimPO. The cDPO, rDPO, length-normalised DPO, KTO and ORPO rows moved unchanged to Advanced A3. KTO and ORPO keep their plain sentences, and length-normalised DPO is glossed where Tulu 3 is quoted.
- **Section 5:** both answers falling is now Razin et al.'s similarity account (CHES; filtering the most similar pairs prevented it; abstract checked), not tested on robin.
- **Code hygiene:**
  - The stale `plain_normalised_loss` is removed from every `out/eval_*.json`, from `dpo_runs.py` (the evaluation, its helper and the docstring, which now points to `plain_story.py`'s "as is" other_tokens_loss) and from `lesson_plan.md`'s note.
  - The page's figures were already the "as is" field.
- **Smaller fixes:**
  - The 256-position context, prompt included.
  - The held-out pairing (1 with 2, 3 with 4, from `heldout_pairs()`).
  - The reward model's error term, and why the body's gradient is zero at step one.
  - 0.818 stated before the best-of-4 comparison.
  - Tulu 3's cost kept apart from the online-ahead evidence.
  - 13,259 / 3 and 132 × 32 spelled out.
- **Reading time:** Reading 9,811 words (43 min) plus 866 in asides (4 min); Advanced 5,703 (25 min) plus 777 closed (3 min).

## Review round 5 (2026-12-17)

Reports: `review/2026-12-17_{checker,coldread,expert}_v5.md`; list `fix_r5`. Section 4 fell to 2 after five rounds at 3 or below, so its main line was rebuilt around the objective rather than reworded.

- **Section 4:**
  - The definition, "The objective" paragraph and "The loss has no KL term" paragraph use the expert-checked wording. DPO comes from an objective that charges β per nat of KL; its best policy is π_ref · exp(r/β)/Z, so a smaller β allows a larger move; the sweep held (KL 0.52, 6.07, 22.3).
  - The loss's gradient has no pull-back: the reference shifts each gap by a fixed amount.
  - Azar et al.'s unbounded optimum points to the aside. KL per answer is defined in a clause, and lesson 0's "how strongly it is held near the reference" is reconciled.
  - Every mechanics result moved into one closed aside, "How does a run get there? (optional, partly open)": AdamW's invariance apart from clipping (ε against about 2e-4), the weight distances 0.925 / 0.761 / 0.67 with the 43-fold KL, the uneven sharing (1.25 / 2.16 / 6.28; 38% against 58%), and the cosines, with what was compared stated (8 random batches, every two against each other; robin-dpo's weights with each β's weighting).
  - "β is the price of trusting the judge" became "a smaller β trusts the judge more".
  - The Check, the Tempting box and the recap now follow the objective.
- **Summary:** the core idea, the glossary and the one-sentence idea use the same wording as the definition.
- **Section 7:** Tulu 3 now reads as PPO against offline DPO. The second-set sentence was untangled: in the 3-round run every round drew a second set; in the 6-round run round 1 needed only one (from round_stats).
- **Smaller fixes:**
  - Section 1: the grid's orientation comes before the counts.
  - Section 3: a clause on why DPO measures from a reference.
  - Section 5: the 6.57 against 4.79 log-ratios and the 0.72 against 0.27 all-three shares carry the argument (`out/eval_*.json` kl_t1).
  - Section 6: τ sets IPO's target gap, playing β's part.
- **Reading time:** Reading 9,711 words (42 min) plus 1,210 in asides (5 min); Advanced 5,703 (25 min) plus 777 closed (3 min).

## Final polish (2026-12-17)

Reports: `review/2026-12-17_{checker,coldread,expert}_v6.md`; list `fix_final`. Six rounds, cap reached. Section 4 rose to 3 and the others are at 4 or 5. The expert found one error, in the aside.

- **Aside fix:** the logged gradient norms are single steps logged every tenth step (`dpo_runs.py`), not 10-step averages. Now: 23 of the 40 logged steps just above 1 at β 0.01; every logged step clipped from β 0.03 (lowest 2.69, `out/train_beta0.03.json`). The `weight_move.py` docstring is corrected to match.
- **Section 4, main line:**
  - The objective is stated: maximise E[reward] − β·KL, with best policy π_ref·exp(reward/β)/Z. Section 3 points forward to it.
  - One sentence says why β = 1 stopped at 0.52 nats with no pull-back is not settled on robin.
  - "Nearly one-sided pairs" became "pairs seen once, always the same way round".
  - "About 183 tokens" is the pairs' answers (182.5 and 184.7).
- **Section 4, aside:** the expert's sentence on the push: below a tenth only past βh = 3; median βh 0.07, 0.24 and 0.48, and mean push 0.97, 0.90 and 0.84 of β/2, both from `out/weight_spread.json`.
- **Section 5:** 6.07 = 0.72 × 6.57 + 0.28 × 4.79 (0.7163 × 6.5745 + 0.2837 × 4.7874 = 6.067), and the two temperatures are separated.
- **Section 1:** the counts in one sentence, and the judge agrees with the check by construction.
- **Section 2:** −0.693 next to ln 2 is a coincidence, and the end token is named.
- **Section 6:** ORPO's odds are defined, and KTO's loss points to A3.
- **Length:** the main line is held to its length by trims in sections 1, 3, 4, 5, 6 and 7.
- **Reading time:** Reading 9,709 words (42 min) plus 1,286 in asides (6 min); Advanced 5,703 (25 min) plus 777 closed (3 min).
