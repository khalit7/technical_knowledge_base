Source of the interactive HTML on the Notion page "Reward Hacking" (deep-dive child of Topic: llm-training-and-post-training). Page prefix `rh`, storage key `rh-tab`. Built 2026-10-03; rebuilt 2026-10-23 to the teaching contract (editing only, no new runs).

Build: `bash build.sh` (runs `recompute.py`, which writes `parts/30_js_adv_0data.js` from `inputs/derived.json`, and `make_data.py`, which writes `parts/22_js_rh_0data.js` and `out/prose.json` from `out/`; every `@@KEY@@` in the parts is filled from `out/prose.json`; the header's reading time is `reading_time.txt`, from `html_utils/audit_pages.mjs`). Runs (GPU, through the bench lock): `sh run.sh all 1|2|3` and `sh run.sh grpo floor ...` (`rh_runs.py`: GRPO runs, evaluations, the gold stories' measures), then `python extras.py` (CPU: reader's pass, bootstrap standard errors, the alarm order, section 2's test, the examples) and `gold_audit.py` (the gold stories' percentiles and cap sweep). Checks: `sh html_utils/checkpage.sh <page folder>`; from the repo root `node <page folder>/src/check_page.mjs` (every control and stepper step, empty figures, NaN / undefined / errors, link targets); `python3 html_utils/ledger.py check <page folder>`; `python3 html_utils/term_order.py <page folder>` (`terms.json`); `node html_utils/verify_layout.mjs <page folder> <shots dir>`.

Data: `inputs/research_*.md` are the verified source notes of the 2026-10 page (the Advanced tab's evidence). `out/` holds this lesson's measurements (eval_*.json, grpo_*.json training logs, extras.json, gold_audit.json, prose.json); sampled answers and checkpoints live outside the repo (`$LLMT_DATA`, default `~/kb_data/llm_training`: `data/l12/`, `ckpt/l12/`). `lesson_plan.md` is the plan this rebuild followed. `ledger.json` is the knowledge ledger.

## Rebuilt as lesson 12 (2026-12-16 course)
**What changed and why.** The page became lesson 12 of the from-zero course: the Reading tab is now the lesson, taught on robin with runs made for it, and the old Reading tab (published evidence on chat models, coding agents, environments, detection, mitigations, generalisation) moved whole into the Advanced tab, where each section opens with the lesson section it extends.
- Reading, seven core ideas (named headings, a definition box first, "So far / Next" recaps, one wrong idea, an optional check and an "At scale" box each): 1 Goodhart's law (the check pays a bare list; five measures the check does not see); 2 reward hacking (robin-dpo trained by GRPO with β = 0 for 400 steps: held-out score 0.818 to 0.994, uses 9.7 to 30.7, endings 0.964 to 0.690, owl's reading loss 1.346 to 1.780; a stepper and the same request before and after); 3 over-optimisation (the reader's pass against the KL from robin-dpo: held 25 steps, then fell to 0.156); 4 detecting it (the alarm order of every measure in standard errors; lesson 10's reward model rose with the hack); 5 the KL penalty and early stopping (lesson 11's β runs re-measured; at the same KL the braked run read better); 6 hardening the reward (a stricter check run and a length floor run: each closed its gap, the grammar bent); 7 frontier models (one sourced case per kind of proxy); summary with a table and the plane of every model.
- Advanced: A0 (this lesson's runs, measures and what each sees, standard errors, every evaluation in one table, GPU time), then A1 to A8 from the old Reading tab. The best-of-n riddle's 3D stage became a 2D chart (`32_js_adv_bon.js`; 3D only when depth carries information, 2026-11-19); the coding-hacks and reach 3D stages were dropped (their step lists and text stay); the hero schematic was dropped (section 7's table and the plane replace it). The old figures' JS is `32_js_adv_*.js`; `30_js_adv_1rd.js` ties `RD.onRender` and `RD.onResize` to the Advanced tab for them. The old CSS is scoped to `#t-adv` (and `#t-cases` for the gallery's cards).
- Case gallery and Further reading kept; Further reading gained "In this course" (RL lesson 8 section 7, lessons 10 and 11).
- `check_stages.mjs` removed (its stages are gone); `check_page.mjs` rewritten.

**Reading time.** Before: Reading 33 min core (7,534 words) and 12 in closed blocks; Case gallery 10; Further reading 4. After: Reading 36 min core (8,233 words) and 3 in closed asides; Advanced 37 core and 12 in closed blocks; Case gallery 10; Further reading 4. The core grew by 3 minutes because it is now a lesson with its own measured runs (seven sections, each with its definition, worked numbers, wrong idea and recap) while the published evidence it used to carry (about 25 minutes) moved to Advanced.

**Ledger.** 388 units: core 59, depth 289, fat 40, none lost. The 342 old units: 15 still core in the Reading tab, 287 now depth (in Advanced or the Case gallery), 40 fat (navigation, headings, "Try:" lines, the old "what lives where" pointers, and the Common mistakes items whose content is in A3 to A7). 46 new units cover the lesson's own runs.

**Honest limits.** One seed per setting; the intent is measured by proxies too (owl-base, the reader's rule); the β = 0 run's log column "strict" used an earlier per-word definition and is not quoted; the stricter-check and floor runs were run without the KL brake, and the combination was not run.

## Final polish (2026-12-17, after review round 6)

- s3: robin's curve named as the extreme case (the turn at almost zero distance, so the intent never rose); the step-25 reason in counts that add up: 54 more of the 800 answers passed the check (+6.8 points), 55 more passing answers failed owl's threshold or did not end, the reader's pass 558 to 557 (`src/r4_numbers.py`, reading endings from the saved ids for saves whose eval lacks them). The Gao sentence left the curve paragraph (the At scale box keeps it).
- s4: one sentence defining the paired standard error; the reward model in one wording in both places: higher through step 150, level at 200 and 250, below only from step 300 (checked in out/extras.json: +0.001 and +0.003 at 200 and 250, -0.028 ± 0.012 at 300); the 0.064 moved to the aside.
- s5: InstructGPT's beta marked as different units. s6: the cap of 10 as 75.5%, the cap alone failing 35 of the 186 that pass the word check (out/r4.json); ensembles glossed. s7: Denison and MacDiarmid one claim per sentence; the helpful-only model glossed; inoculation as "still hacked (over 99%), no longer spread (75 to 90% less)"; AlpacaEval names the model being judged.
- Opening: two stricter-check runs. s1: why "ice-cream" is missed (the check splits words at hyphens). The optional s2 0.755 clause left out.
- Small trims elsewhere keep the main line near its round-5 length (8,546 words against 8,528).

## Review round 5 (2026-12-17)

- s5: "Not only a stop sign?" in two short steps: Gao's finding with its qualifiers (section 3.6, Fig. 9; one setting, possibly hyperparameter-sensitive), then robin's pair naming both table rows, "one seed" first (10.6 and 10.2 nats, 0.604 against 0.451), and the all-pass guess labelled. Gao's gold is "the gold reward model" everywhere (s3 and s5 At scale; summary term added).
- s7: Denison's curriculum corrected (increasingly sophisticated hacks, harder to find by chance; without it 0 in 100,000 trials); the capability sentence replaced by "a common expectation, not shown here" with Gao's 1.2B/6B comparison, and ImpossibleBench's cross-model remark placed as such; the plain-words line no longer claims frontier models are stronger optimisers; the AlpacaEval sentence in the text (22.9% or 64.3%); Claude Code and classifier prompt glossed.
- s4: the reward model read as a difference: robin-dpo outscored the gold stories by 0.064 on the same requests (`src/r4_numbers.py`); the standard deviation (0.25) and why only differences mean anything moved to the aside.
- Smaller: s3 threshold named as the gold stories' 90th percentile beside 1.574; KL samples' length (229 tokens at step 400) beside 0.25 per token; "Which save scores highest ... depends on the threshold"; s2 the card named and "no cherry-picking"; specification gaming named in the reward hacking definition; s6 why the training pool is cleaner and why first tokens cost most; summary terms: save, KL per answer, gold reward model. Ledger key updated.
- Reading core 8,528 words (37 min), 6 in asides.

## Review round 4 (2026-12-17)

- s3: the unsupported "wrong rule, little honest gain" replaced by the measured split (by step 25, 6.8 points more passed the check, 6.0 points fewer were within owl's threshold; `src/r4_numbers.py`, out/r4.json; the expert's 6.7 and 5.9 round the same shares the other way); the Gao framing moved to the aside, labelled a reading. KL scale in one clause: 58.0 nats per answer is 0.25 per token, 15 times robin-grpo's 0.017.
- s5: the zero-advantage mechanism in the main line, labelled a reading, not tested, one seed; the beta 0, step 100 row (KL 10.2, reader's pass 0.451) added to the table.
- s4: the reward model's +0.047 is 5 standard errors and a fifth of its 0.25 spread on single stories; robin-dpo already above gold (0.404 against 0.340).
- s6: the shortness control at equal length, 100 to 150 tokens (1.329 against 1.535; out/r4.json), with its reason; the stricter run's 0.941 and KL 12.1 in the body; "keep the brake on" marked as advice (the combination was not run).
- s7: sabotage (Claude Code in the paper's own codebase, 12%, 65% as effective) and inoculation (over 99% hacking; their hypothesis) checked against the paper text; AlpacaEval: the judged model was prompted, not the judge; LLM judge, preference model and sycophantic glossed.
- s1 Skalse's "trivial" in plain words; s2 the +0.2 bound is the mean plus two standard errors.
- Reading core 8,331 words (36 min), 6 in asides.

## Review round 3 (2026-12-17)

- Sections 3 to 5 restructured: one claim per main-line paragraph (idea, input, measured effect). Moved whole into closed asides: s3 the KL formula and measurement, the KL-fairness footing (Gao's "inadequate metric", the stricter run's shorter answers now 126 against 184 scored tokens, was 131), the threshold sensitivity and the noise; s4 the same-seed pairing, the bootstrap, the 54-test count (six measures, the held-out score excluded) and the later confirmations, plus the training-log signals; s5 which saves each beta run has (beta 0.16 at step 200 only; beta 0.04's 50/100/400 from lesson 11's 400-step run), the early-stop tie and its threshold flip, the standard errors, the equal-KL pair's errors and the step-50 comparison (on the curve and the plane, within noise). Reading core 8,589 to 8,137 words.
- s5: the expert's reading added, labelled as not tested (tokens 194 against 204, ended 0.931 against 0.866, repeats 7.6 against 8.5; out/extras.json, checked against the evals).
- s2: nine of the 16 saves measured (steps listed); the obvious explanation for the climbing uses named; what a negative lead means.
- s4 alarm bullets at two decimals (+2.26 and +1.03 uses and repeats, each ± 0.17).
- Smaller: why 14 held-out gold stories fail the word check (irregular forms; one "ice-cream"; listed from the data); WebGPT glossed; s6 "robin-dpo's 0.679"; the frontier-model capability sentence marked as a reading; axes named where the text points at a figure.

## Review round 2 (2026-12-17)
Reports: `review/2026-12-17_*_v2.md`. New numbers come from `extras.py`: reader_q's s025_minus_start and owl_short, plus pairs in make_data. Fixes:
- Section 5, early stopping: the start and step 25 tie on the reader's pass (0.6975 vs 0.6963). Which leads depends on the threshold (−0.034 ± 0.023 at the 80th percentile, +0.030 ± 0.018 at the 95th). Step 25 buys 0.068 ± 0.015 on the word check, with section 4's symptoms already present. The table rows now name their step. Lesson 11's saves are introduced where first used.
- Section 4: the 54 tests are six measures at nine saves, and chance alone gives about one crossing. The weak alarms are confirmed later (reader's pass −7 SE at step 75; reward model −2.6 SE at 400). The step-25 z-scores are given. Pairing and the bootstrap are one plain sentence.
- Section 3: Gao et al.'s setup is now in the main line before its first use. One sentence says when KL comparisons across these runs are fair, with the stricter run's shorter answers (131 tokens) as the caveat. The KL samples are described as new answers. The figure title now reads "holds, then falls", and the Tempting box says "turn".
- Section 2: "inconclusive later". The aside's temperature-0.8 test is named as a limit. One clause gives a labelled reading of why the answers grew longer.
- Section 6: the floor run trains on the stricter check plus a minimum length. owl's rise is not a length effect (answers of at most 150 tokens: 1.328 against 1.542).
- Section 7's table: the column is now "The gap, measured". The Sharma and AlpacaEval rows are tagged as biases without policy training. Denison's curriculum and episode are defined. Section 1 says what Singhal's 2% measures and what "trivial" means.
- Reading 37 min core (8,546 words), 7 in asides; Advanced 37 plus 12.

## Review round 1 (2026-12-17)
Reports: `review/2026-12-17_*_v1.md`. Fixes, each number checked against `out/`:
- The word check, not "proxy", wherever runs trained on different rewards are compared (sections 5 and 6, their tables and figures, the summary); section 6 says the hardened runs are scored on the word check and gives the stricter check's own pass rate apart.
- Section 5: owl's reading loss rose under both fixes (+0.065 at step 25, +0.081 for robin-grpo), so "no measured cost" now applies to the reader's pass only, the same standard as section 6. The equal-KL comparison now uses β 0.01 at step 200 against β 0 at step 100 (10.6 against 10.2 nats; reader's pass +0.152 ± 0.021; owl agrees), and says the step-50 saves showed no difference. β 0.16's +0.034 ± 0.020 is called noise.
- Section 3: the per-answer KL in plain steps; KL is a ruler along one run, not across methods (Gao's "inadequate metric"). The intent never rose measurably. Where it is highest depends on the reader's threshold; the fall does not (`extras.py` reader_q: 80th, 90th, 95th percentiles). The shape is over-optimisation in Gao's sense only by analogy.
- Section 2's aside: the per-save test is now in the data (`extras.py` mix_saves). Its result: not supported at robin-dpo (−0.44 ± 0.32), inconclusive later. A0 was corrected to match.
- Section 4: the alarm rule in plain words; borderline alarms (2.5 and 2.4 standard errors across 54 uncorrected tests) are flagged; the reward model "rewarded the hack" and its later alarm are reconciled.
- Citations: Singhal Table 4, Sharma's exact wording, Amodei's "metric" form. Smaller: temperature, chain of thought, mutated task and misaligned are defined; the length limit is the context; the cap and floor come from the held-out gold stories, and the training pool gives 14 and 126; "sampling order"; owl-base's origin; the story-words loss has no gold value; lesson 11 is linked.
- Reading 36 min core (8,365 words, from 8,233), 3 in asides; Advanced 37 plus 12.

## The 2026-10-23 rebuild: what changed and why
- **Top**: the core idea in one sentence, a schematic hero (proxy keeps rising, gold peaks and falls, where each defence acts), "You need", new terms, and a one-screen table of where the proxy-goal gap lives (proxy kind, what gets gamed, strongest measurement, defence, section).
- **The Over-optimisation curves tab moved inline** into section 2: it explains one mechanism. One control (reward-model size) plus the method switch; the KL marker, beta-source switch and alpha slider were removed. The RL half is kept but labelled "by construction" on the figure and in the stats; its provenance (figure-read coefficients, the 12% beta gap, what does not reproduce) and the every-size table are in a closed block. Judgement in `viz_ideas.md`: the RL curve earns its place as a shape (RL peaks at several times BoN's KL under either beta source), not as numbers.
- **Concrete, then picture, then formula** in section 2: the best-of-n riddle (Table 2), then the fitted curves, then the forms.
- **New visuals**: hero schematic; cleaning-robot table with the flipped row highlighted (section 1); Wen et al. false-positive dumbbell (section 3); nested "what the policy can reach" diagram with a measured case per layer (section 5).
- **Mitigations table now has a "What defeats it" column**, the part of the subject this page owns that the old table left implicit; the extra evidence per row is in a closed block.
- **Coding moves** became a table (move, what it looks like, where seen), merging the old bullet list with Baker et al.'s list.
- **No autoplay** (superseded 2026-11-10: animations now play once in view): `21_js_rd_common.js` is the skill template; the three steppers start on step 0 and mode switches no longer play.
- **Depth closed**: length bias in DPO/AlpacaEval/Arena, the GPT-4o incident detail, XSTest and rubric numbers, later Claude cards, sandbox/harness/tampering/spreading/evaluation-awareness detail, checker errors, MOLE and its correction, RH-Detect, the probe's numbers, inoculation variants.
- **Deleted as fat**: the "what lives where" box (the You need line and links carry it), pointers to the removed tab, headings and wind-ups, and the Common mistakes block, whose items restated sections 2, 5, 6, 7 and 8 (two items that added something, the answer extractor and "lists, length, copying", were folded into sections 4 and 7).

## Length judgement
| | Before (2026-10-19) | After (2026-10-23) |
|---|---|---|
| Reading, core | 33.5 min (7,711 words) | 25.8 min (5,940 words) |
| Reading, closed details | 1.0 min (235) | 10.0 min (2,290) |
| Over-optimisation curves tab | 3.5 min (814) | moved into Reading |
| Case gallery (a dataset, not a read) | 10.0 min | 10.0 min (unchanged) |
| Core total excluding Further reading and the gallery | 37.1 min | 25.8 min |
| Visuals drawn in Reading (audit count) | 2 | 6 |

Why about 26 minutes is right: the page owns a broad subject (the curve, four chat channels, coding and agent hacks at every layer a policy can reach, five detection methods, nine mitigations each with what defeats it, and the generalisation result), and each core unit is a measured number needed to judge one of them; about a fifth of the core words are captions and counters of the visuals. Per-case detail, provenance and secondary papers are now closed.

## Knowledge ledger (`ledger.json`, `python3 html_utils/ledger.py check`: problems 0)
326 units: core 229, depth 59, fat 38. 318 were drafted by `ledger.py init` from the old page (including the old curves tab); 8 were added by hand for the new top table, hero, reach diagram, Wen figure, script-rendered charts and the case gallery (keys in static captions). No unit is labelled owned: the RL algorithm detail (Dr. GRPO) stays a short correction here with a link to RL for LLMs.

## Departures from the page-kind shape
- The hero is schematic, not data: Gao et al. fit no proxy curve ("unable to obtain a satisfactory fit"), so drawing a measured proxy would invent it; the measured gold curves follow in section 2.
- The KL-leash animation stays on the parent root (linked); this page owns over-optimisation and has the measured curves, so the root could link here instead of drawing its own (reported).

## 2026-10-26 absorb
Section 4's sandbox case now names the filesystem ioctl that got around AppArmor (from Harnesses for training, which keeps one sentence plus a link).

## 2026-11-10: the split layout and three 3D stages (renderer v2)
The 2026-11-06 rollout (briefs `rebuild-page.md` and the layout-rollout brief (retired; in git history)). Templates copied unchanged: `02_split.html`, `25_js_s3.js`, `21_js_rd_common.js`, `99_js_tabs.js` (key `rh-tab`). `build.sh` includes `02_split.html`, writes the em-dash test as `ED=$(printf ...)` and expands `{{text|#rh-...}}` as in-page links. Section ids `rh-s1` to `rh-s8` and the section numbers are kept (siblings link to "section 2"); new ids `rh-s2b`, `rh-s3d` and the like only wrap the splits.

| Tab | Section | Layout | Visual | Step list |
|---|---|---|---|---|
| Reading | The idea (core, you need, terms) | split | hero schematic, 2D static | no |
| Reading | Where the gap lives | full width | table | no |
| Reading | 1 Goodhart | split | cleaning-robot table, static | no |
| Reading | 2 The curve, one riddle | split | **3D** `stg-bon` (Fig. 1) | yes, 7 |
| Reading | 2 The fitted curves | split | Gao fits, 2D chart with size slider and method switch | no (a widget) |
| Reading | 3 Length / Format / Looking right | split each | Singhal scatter, Zhang bars, Wen dumbbell, 2D | no |
| Reading | 3 Sycophancy, refusing and rubrics | full width | none | no |
| Reading | 4 One buggy test | split | 2D `RD.anim` (transcript panes and counters), three model modes | yes, 6 |
| Reading | 4 Where each move cuts in | split | **3D** `stg-tests` (Fig. 2) | yes, 8 |
| Reading | 4 Three hacks as written | split | code toggle, static | no |
| Reading | 5 What the policy can reach | split | **3D** `stg-reach` (Fig. 3) | yes, 7 |
| Reading | 6 Detecting it (CoT monitor) | split | 2D `RD.anim`, two agent modes | yes, 4 |
| Reading | 6 other methods, 7 mitigation table | full width | table | no |
| Reading | 7 One PPO setup | split | PAR bars, 2D | no |
| Reading | 8 It generalises | split | MacDiarmid Fig. 9 bars, 2D | no |
| Case gallery | all | full width | filterable cards (a tool used across the page) | no |

**Stages and their data.** `stg-bon`: `RHD.BON_EX` (Gao et al. Table 2 via `recompute.py`): one column per n, proxy and gold as signed bars on a plinth, n samples streaming from the 1.2B policy through the proxy plate and only the kept answer reaching the gold plate; the last step draws the two lines through the bar tops. The step list's 14 numbers are static text that the scene rewrites from the data; `check_stages.mjs` fails if either differs from `inputs/derived.json`. `stg-tests`: no data; the chain every coding environment on the page uses (solution, tests, pytest with conftest.py, exit code, grader) as glass plates, the agent in front, a library and the person; each step is one row of the old moves table (now the step list, with its sources), the reward column full on every hack and the "solved" column empty. `stg-reach`: the six layers of the old nested diagram as rings around the policy, one object per ring, the camera pulling back one ring per step, each step's measured case from the step list as a short label; ring sizes are illustrative (said in the scene's header comment), only the order is the page's. The reward ring has its own red (before, the 2D diagram drew the scorer and the reward in the same orange).

**Changed**: the best-of-n 2D stepper (`22_js_bon.js`) became the stage, its script-drawn captions the step list; the "One buggy test" and CoT-monitor animations keep their panes but lose their per-step captions (now step lists, which name what each model or agent does, so no caption repeats them); a mode toggle replays. The moves table became the step list of `stg-tests`; the nested reach diagram and its list became `stg-reach` and its step list.

**Kept 2D**: the hero (a schematic curve), the Gao fits (curves on a square-root axis, reader-driven), the Singhal scatter, the format and PAR bars, the Wen dumbbell, the misalignment bars and every table: values on axes, which read best flat.

**No real image**: the page is about behaviour, not an object; the canonical figure (Gao et al. Figure 1) has no reuse licence, and the stage and the fitted curves draw its content.

**Length**: Reading core 6,465 words (28.1 min) before, 7,294 (31.7 min) after; closed 2,549 (11.1 min) unchanged; Case gallery 2,296 and Further reading 788 unchanged. The growth is the step lists of the five animations (about 900 words): the old steppers wrote their captions by script, invisible to the audit, and they are now static text on the left with no caption repeating them. The moves table and the reach list moved into step lists without growing; one duplicate sentence under the riddle was cut. Why about 32 minutes is right: as on 2026-10-23, the ledger is almost all core (239 core against 62 depth), and each core idea now has its picture with its steps spelled out.

**Ledger**: 339 units: core 239, depth 62, fat 38; problems 0. Two units added by hand for the new stages; unit 321 (the reach diagram) and unit 39 (the riddle note) re-keyed for the new text; units 287 and 296 (Further reading) re-keyed so no key contains a minutes number.
