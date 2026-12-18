# Lesson 11 source: RL fine-tuning in practice: GRPO with a checkable reward

`bash build.sh` concatenates `parts/` into `../index.html`. It first runs `make_data.py`, which writes
`parts/22_js_rf_0data.js` (window.RFD, everything the figures draw) and `out/prose.json` (every number the prose
quotes, from `prose.py` and the sentences in `prose_text.py`) from `out/` and the world; the build then fills each
`@@KEY@@` in the parts from `out/prose.json` and stops if one is missing (`RF_DRAFT=1` fills missing keys with a
visible marker, for layout checks only). The world (robin, its checkpoints, `grpo.py`, `evaluate.py`) is `../../src/world`.

## Data scripts
- `rl_runs.py`: every run on robin. `grpo` is the world's `grpo.py` loop copied with checkpoints, a few logged extras
  and a partial-credit reward option; `long` (400 steps) reproduces robin-grpo bit for bit over its first 200 steps
  (`repro` writes `out/repro_check.json`: logged rows and weights equal). `step_one` regenerates robin-grpo's first
  batch (`out/step_one.json`); `rft` (rejection sampling with GRPO's prompts and seeds) and `dpo2` (two more online DPO
  rounds) spend the same number of answers; `eval` measures a checkpoint (all three, story-words loss through lesson
  8's `plain_normalised.py`, length, endings, repeated 3-grams, uses of the words, KL per answer from its reference);
  `quick` scores saved steps. `all 1`, `all 2`, `all 3` are the queue. The answers each evaluation sampled are kept
  outside the repo (`$LLMT_DATA/data/l11/answers_*.json`).
- `run.sh`: runs a stage under the bench lock (`sh run.sh 1|2|3|guest`). GPU time used: stage 1 about 45 minutes,
  stage 2 about 30, the guest about 22, stage 3 about 8.
- `guest_grpo.py`: the guest, Qwen2.5-0.5B-Instruct (Apache-2.0, pinned revision) trained by GRPO on GSM8K (MIT,
  pinned revision) with RL lesson 8's checker (`out/guest.json`). `GUEST_SMOKE=1` runs a tiny CPU smoke test.
- `check_audit.py`: what the word check accepts and refuses on the gold stories, the impossible requests, the page's
  irregular-form example by rule, and the gold stories' uses of the words (`out/check_audit.json`), CPU.
- `extras.py`: prompt-bootstrap standard errors and paired differences, the worked group by rule, p^G + (1 - p)^G,
  section 8's example answers by rule (`out/extras.json`), CPU.
- `check_lesson.mjs`: this page's own checks (figures drawn, no NaN or draft markers, the stepper, prose against
  data) and a screenshot of every section: `node src/check_lesson.mjs <dir outside the repo> [width] [scheme]`.
- `terms.json` (for `html_utils/term_order.py`), `ledger.json`, `lesson_plan.md`, `viz_ideas.md`.

## Rebuilt as lesson 11 (2026-12-16 course)
A new page. Its RL knowledge from the old Alignment page (PPO, GRPO and RLVR in brief, the lineage and corrections:
units 84 to 89, 93, 94, 128 to 139, 142, 144 to 146, 210, 211 of lesson 10's ledger, handed over in its
`units_handoff.md`) sits in Advanced A6; the mechanics stay owned by RL lesson 8 and are linked.

- Reading time: a new page, so no before; after, the Reading tab is 39 minutes (41 after review round 1; plus 2 in closed asides), the
  Advanced tab 11 (`reading_time.txt`, from `html_utils/audit_pages.mjs` word counts at lesson 8's rate).
- Ledger (`ledger.json`, 47 units): 26 carried from lesson 10 (all depth, in A6), 21 new (15 core, 6 depth); no fat
  units; `ledger.py check` 0 problems.
- Moved to Advanced: GRPO's loss in full with the ratio, the clip and the choices variants make (A1); the two KL
  estimates on robin (A2); every run and the seed noise (A3); the guest's settings (A4); partial credit (A5); RL in
  published recipes with the old page's history and corrections, and the models-in-memory table (A6).

## Review round 1 (2026-12-17)
Reports in `review/2026-12-17_{checker,coldread,expert}_v1.md`; sections 1 and 5 scored 3, no explanation was wrong.
Every number below was re-derived before use (the expert's `guest_decomp.py` agrees with the new sentence's sums).

- Section 1: a self-contained "Why this works" paragraph (the policy gradient in two sentences, the mean as the
  group's own baseline with advantages summing to zero, division by the spread, every token sharing its answer's
  weight). The wrong "easy requests move little" sentence is replaced by the rare outcome getting the large weight:
  1 pass in 16 and 15 in 16 both move 7.50 in all (+3.75 or −3.75 for the rare answer, 0.25 for each other), 8 in 16
  moves 15.49 (`extras.py`, `rare`). k defined at first use; the code caption names `seqs`, `plen`, `m` and says in
  one sentence what PPO's clip limits and why it never acts here. Step 1's 1.13 s is labelled the fastest (1.71 s
  average). R1-Zero's β = 0.001 now carries its reference reset every 400 steps (sections 1 and 5).
- Sections 2 and 4: all-fail groups add only the anchor's pull everywhere (section 4's box and section 3's teaching
  panel text agreed with section 1's aside); ± explained at its first use; the 22 impossible requests could be
  filtered and would change little; only groups of 4 and 16 were compared.
- Section 3: the guest's rise decomposed from the log (pass rate among uncut answers 0.353 to 0.479; fewer cut-offs
  alone give 0.329, about a third of 0.270 to 0.446); cut-off blocks quoted as 24%, 7%, then 5% to 11%, which agrees
  with A4. "Final box", greedy, temperature and AIME defined; the length and endings drift marked as not tested;
  "256-token limit" is now robin's 256-position context, prompt included.
- Section 5: two KL estimates named (k3 per token on training answers; lesson 10's per-answer log-ratio on fresh
  answers); "of which" replaced; the loose "how much likelier" replaced by the log-ratio.
- Section 6: DeepSeek-V3 pretraining is 2,664,000 H800 GPU-hours (Table 1), so R1's post-training is 5.5% of it;
  the guest's 57% writing share explained by its heavier training pass; step 350's 0.968 is within noise.
- Section 7: RFT ran at 1/30 of lesson 8's SFT rate and was still improving at ten times it, so "GRPO did most"
  holds at the rates tried and the 0.110 gap is an upper bound (main line and "How sure is this?"); the 0.886 run is
  lesson 0's extra test, not its RL stage.
- Section 8: the RL stage's forgetting printed unrounded (1.4358 to 1.4414, 0.0056).
- Reading time 41 min (was 39), plus 2 in closed asides; Advanced 11. All checks pass as before (checkpage fail 0,
  term_order 0, ledger 0, check_lesson fail 0 at 1400 light and 390 dark; verify_layout only the known kb_index fetch
  errors of a page not yet in `pages.json`).

## Review round 2 (2026-12-17)
Reports in `review/2026-12-17_{checker,coldread,expert}_v2.md` (cold read: sections 3 and 5 at 3, section 2 at 5,
the rest 4; checker: nothing wrong; expert: two errors, `r2_baseline.py`).

- The anchor's measure has one home, section 1 ("The anchor's measure, k"): k = e^q − q − 1, why it averages to the
  KL (e^q averages to 1 over robin's own tokens), never negative, and the two units once (per token in the run's log,
  0.0172; per answer, lesson 10's sum, about 3.5). Sections 3 and 5 now refer back; s5's "What it measures" is one
  sentence. The step list's "(section 4)" now names the anchor and section 4 separately.
- Error fixed (s5): on robin-grpo's answers the log-ratios add, 15.77 = 3.50 + 12.27; the robin-dpo-from-robin-sft
  part there is 12.27, about twice the 6.07 on robin-dpo's own answers (`eval_long-s200.json`). No reason offered.
- Error fixed (s1): the mean keeps the direction because the log-probability gradient averages to zero over robin's
  answers; counting an answer's own reward in the mean shrinks the step by 15/16. "Reduces the noise"; "total
  weight of 7.50 (the sum of the advantages' sizes)"; the spread reweights requests, not answers (A1). One clause each
  on the per-answer length average (Dr. GRPO, A1) and the 10^-5 rate (1/30 of SFT; not tuned).
- s3: the guest paragraph split in three; the arithmetic shown (0.93 × 0.353 ≈ 0.329, 0.059 of the 0.176 rise),
  with its assumption; the held-out score labelled a different measurement; the 53.7% peak is about three standard
  errors in one run; R1-Zero's length cap (32,768 to 65,536 tokens at step 8,200) defined.
- Opening and s2: 13,259 training + 200 held out = 13,459; gold 0.930 held out, 0.950 over either larger set.
  s6: 5.5% of V3's pretraining, 5.3% of all its training (lesson 0's figure); activation checkpointing.
- s8: why a 3.50-nat move forgets almost nothing (a reading, not tested); the example answer goes against the count
  trend and is shown for the forced word. The example cards render correctly at both widths.
- Reading time 42 min (was 41), plus 2 in closed asides; Advanced 11. Checks as before: checkpage fail 0,
  term_order 0, ledger 0, check_lesson fail 0 at 1400 light and 390 dark, verify_layout only the known kb_index
  fetch errors; em-dash and privacy greps clean.

## Review round 3 (2026-12-17)
Reports in `review/2026-12-17_{checker,coldread,expert}_v3.md` (cold read: section 5 at 3, sections 2, 4, 6, 8 at 5,
the rest 4; checker: nothing wrong; expert: three small errors in section 1, all fixed).

- Errors fixed (s1): 1.13 s is writing time and one of the fastest (step 76 wrote in 0.95 s), now quoted beside
  writing's 1.71 s of each 1.88-second step; the k pointer is RL lesson 8 section 4 and A3; 0.0172 is the mean over
  the last 10 steps.
- The reader's change: s1's "Why this works" and k paragraphs cut to their claims; the reasons moved to one closed
  aside "Why do these hold?" (the policy gradient, 15/16 via the other 15's mean, e^q averaging to 1, dividing by 15
  with RL lesson 8's population-std +3.873 for comparison, `extras.py` `rare`). "Dividing by 15 as the code does" now
  sits beside 0.4787. "Passes go up as much as failures go down" became "a request's general ease adds nothing".
- s5: "Where the reference sits" is one sentence (15.77 from robin-sft, 3.50 of it this stage) plus one on choosing
  β by the side measures; the 10.32 / 6.07 / 12.27 bookkeeping moved to an aside, 12.27 explained as a cross term
  and its size labelled likely, not tested (12.8 word uses against 9.7).
- s3: cut-off shares unrounded (23.7%, 7.0%); `make_data.py`'s 10-step means now keep 5 decimals so they round
  as the log does. s4: all-same groups also dilute the step (the loss averages over 256 answers; DAPO's dynamic
  sampling). s2: the figure's first card is named in the text; "test the check on human answers" stated as advice.
  s7: RFT ran at GRPO's rate to match the step size.
- Reading time 41 min (was 42), plus 4 in closed asides; Advanced 11. Checks as before: checkpage fail 0,
  term_order 0, ledger 0, check_lesson fail 0 at 1400 light and 390 dark, verify_layout only the 3 known kb_index
  fetch errors; em-dash and privacy greps clean.

## Review round 4 (2026-12-17)
Reports in `review/2026-12-17_{checker,coldread,expert}_v4.md` (cold read: sections 1 and 3 at 3, sections 2, 4, 8
at 5, the rest 4; checker: nothing wrong; expert: two errors, no figure changed silently by the 5-decimal means).

- Errors fixed: the k paragraph now quotes the measured 3.50 nats per answer (202 tokens, 0.0173 per token, against
  the run's 0.0172; `eval_long-s200.json`, new keys `KL_ANS_*`); the aside's 15/16 holds for the mean-subtracted
  step before dividing by the spread, which is Dr. GRPO's objection (RL lesson 8, A7).
- Section 1 (the reader's change): the main line carries the step, the advantage and the anchor, one claim per
  sentence; one sentence says this is GRPO as DeepSeekMath ran it (REINFORCE with a group-normalised baseline plus a
  per-token charge; the clip idle at one update per batch); "one scale" is now "a spread of 1 (squares sum to 15)";
  k and β are defined before the loss uses them; the 7.50 / 15.49 totals and per-answer averaging (Dr. GRPO) moved
  to the aside; the caption says the listing hides the ratio (grpo.py line 88); R1-Zero's "step" is one update.
- Section 3: every input of the guest arithmetic printed (23.7%, 7.0%, 0.3535, 0.479, 0.930 × 0.3535 ≈ 0.329,
  0.059 of 0.176), `\boxed{}` defined, a one-sentence verdict (no measurable held-out help in 150 steps); the figure
  title now says the held-out score rises fast for 50 steps.
- Section 7: RFT ran with GRPO's optimiser and rate so only the loss differs (the expert's wording); the 0.886 run
  is named. Section 5's aside drops the unused 10.32. Section 6: step 350 reworded; why 32-bit weights and a 16-bit
  writer. Section 8: the example's rule given an antecedent. Section 2: think tags defined; the 22 impossible
  requests are all hyphenated (ice-cream, x-ray; `check_audit.json`).
- Reading time 42 min (41.6, was 41.4: the guest arithmetic outweighs the cuts), plus 4 in closed asides; Advanced
  11. Checks as before, all pass; verify_layout only the 3 known kb_index fetch errors; em-dash and privacy clean.

## Review round 5 (2026-12-17)
Reports in `review/2026-12-17_{checker,coldread,expert}_v5.md` (cold read: sections 1, 3 and 7 at 3; checker: no
wrong number; expert: four errors, all fixed).

- Structural (s1): section 1 teaches only the group advantage and the update; the anchor is one clause pointing to
  section 5. The k paragraph (estimator, why k rather than −q, per token 0.0172 against 3.50 per answer on 202
  tokens) and its "why" line moved to the start of section 5, its one home, with its own closed aside. Section 3
  defines the KL in a clause for its panel. "Group-normalised baseline" is now "a group-mean baseline, scaled by
  the group's spread"; R1-Zero's 8,192 rollouts.
- Errors fixed: the DPO rounds restart at robin-dpo, also the frozen reference (`rl_runs.py dpo2`), not lesson 10's
  3-round run from robin-sft (0.711); "about 51,200 answers written by robin, each run starting from robin-dpo",
  with who wrote each set (question, figure title, So far line, summary table); s1's box says no run isolates any
  one difference and RFT has no anchor charge; s4's box uses the expert's AdamW wording.
- Labels: s3's lengths and endings are training answers at temperature 1.0 (and why sections 6 and 8, held-out at
  0.8, differ); s6's 92.0% and s8's figures are held-out at 0.8. Guest: each pass rate labelled, 0.930 named as the
  share not cut off, training answers 353 to 329 tokens (`guest.json` len10).
- Smaller: step 350's 0.968 is the best of six checkpoints picked after the fact; RFT's 0.846 carries the
  upper-bound caveat everywhere; s8 says how more word uses make passing easier (a reading); s5 says 0.04 was copied
  from DeepSeekMath, not chosen by the side measures. `ledger.json`'s key for unit 1112 follows the new heading.
- Reading time 43 min (was 42: the labels and the fuller section 5 outweigh the section 1 cut), plus 4 in closed
  asides; Advanced 11. All checks pass; verify_layout only the 3 known kb_index fetch errors; em-dash and privacy
  clean.

## Final polish (2026-12-17, after review round 6)
Reports in `review/2026-12-17_{checker,coldread,expert}_v6.md` (cold read: section 3 at 3, the rest 4 or 5;
checker: no wrong statement; expert: three errors, all fixed). Six rounds, the cap.

- Section 1: a measurement key once, early (training answers at temperature 1.0; held-out at 0.8; distances on
  held-out answers at 1.0); the 71.1% first-step rate labelled (training requests at 1.0; lesson 0's robin-dpo 0.757).
- Errors fixed: s4's p^G figures are at the run's first and last 10-step training rewards, 0.786 and 0.909, printed
  to three places (0.021, 0.219, 0.684), and called the chance that all 16 score the same, not robin-dpo's rate;
  s7's DPO rounds moved robin further than GRPO (4.62 against 3.50); s5 says every "nats per answer" sums the plain
  log-ratio on 800 held-out answers at 1.0, while the run's 0.0172 is k on training answers.
- s3 guest: one plain sentence (a third from fewer cut-offs, two thirds from more finished answers right); \boxed{}
  and the 512-token limit introduced with the guest. s4: AdamW clause in plain words. s7: RFT at ten times the rate
  scored higher by +0.030 ± 0.016 (new paired difference in `extras.py`), so the gap is an upper bound; the 0.886
  run named as GRPO from robin-sft.
- Main line held at its round-5 length (9,600 words) by trims in sections 1, 3, 4, 5 and 7. Reading time 43 min,
  plus 4 in closed asides; Advanced 11. All checks pass; verify_layout only the 3 known kb_index fetch errors;
  em-dash and privacy clean.

2026-12-18 (course wiring pass): story-words loss's stories no longer called never trained on (lesson 7: 30% also in pretraining text).
