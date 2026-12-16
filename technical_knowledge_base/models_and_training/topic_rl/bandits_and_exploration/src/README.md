Source of the interactive HTML on the Notion page "Bandits and exploration" (child of Topic: rl).

Build: `sh build.sh` writes `../index.html` (part order in the comment at the top of build.sh; the reading times replace RT_CORE and RT_DEPTH).
Data: `node make_data.mjs` writes `parts/22_js_bx_0data.js` (the hero, the regret chart's 200-run view and the A/B card, from the page's own engine, about 10 s); `node make_data.mjs --check` confirms the committed part equals a fresh run.
Checks: `python3 recompute.py && node check_engine.mjs` (Python reference against the page's engine; 48,927 values, 0 mismatches); `node src/check_page.mjs [light|dark] [width] [--testbed]` from the page folder drives every control in headless Chrome at 1400 light, 920 light and 390 dark (no arguments), checks that every 3D stage plays by itself once scrolled into view, reaches its last step, has one list item per step and does not move under reduced motion, checks the step lists' numbers against the engine, and screenshots into `../.shots/` (`--testbed` also runs all seven testbed figures); `sh html_utils/checkpage.sh <page folder>`. `recompute_output.txt` is the output of `python3 recompute.py --full` (2,000 testbed tasks in Python).

Old text: none. The Notion page was new, with only a placeholder line.

Shape: `.claude/skills/explainer-page/page-kinds/topic-child.md` (a child page). Reading follows the subject's own order: one-screen table, the trade-off, action-value estimation, the strategies (with the five-strategy before/after animation), regret and the Lai and Robbins bound (live regret chart), contextual bandits and production uses, exploration in full RL (gridworld before/after animation, families of methods, Montezuma's Revenge table), exploration in LLM RL, common mistakes. One standalone tab, the 10-armed testbed, because "across all 2,000 tasks and all parameter settings" is a question of its own (Khalid's root lab rejected it there; it belongs here).

Reused from `../../src/for_children/` (the archived 60-minute root, deleted in commit b93738942; in git history):
- `reading_full/20_read_b.html` section 7 (bandits): its prose (Silver's examples, ε-greedy probabilities and GLIE, optimistic initialisation, UCB, Thompson, deep exploration paragraph) rewritten and extended into sections 1, 3, 6, 7.
- `reading_full/24_js_rd_band.js` and `RDE.banditTable/banditRun`: the four-strategy animation, extended to five strategies (Thompson sampling with its posterior drawn per arm and its draws taken from the same pre-drawn table), UCB's bound whisker, and label de-overlapping; now `parts/24_js_bd.js` and `BX.banditTable/banditRun`.
- `reading_full/22_js_rd_common.js` (animation controller and helpers) copied as `parts/22_js_rd_common.js` (since replaced by `21_js_rd_common.js`, below); the root's `01_head.html`, `05z_errbox.js.html`, `99_js_tabs.js` (storage key changed).
- `estimator_lab/lab_src/viz_ideas.md` row LB-5 (the rejected 10-armed testbed and its text numbers 1.54, 91%, one third): built here as the testbed tab.

Engine (`parts/21_js_bx_engine.js`, mirrored line by line in `recompute.py`): mulberry32 random numbers as in the root; testbed runs use three independent streams per task (true values, reward noise, agent randomness) so methods share tasks and noise; Bernoulli regret runs; the gridworld.

Facts were checked against primary sources (Sutton and Barto 2020 PDF read with pdftotext; Auer et al. 2002; Lattimore and Szepesvári PDF; arXiv texts of the deep-exploration and LLM papers). Unconfirmed, and said so on the page or avoided: the verbatim Lai and Robbins statement (paywalled; the page uses Auer et al.'s restatement), the exact wording of the Nature Go-Explore paper (numbers taken from its arXiv preprint 2004.12919), whether Bing deployed adPredictor's posterior sampling (the paper says "can").

JS-only number (not in recompute.py, because a million Bernoulli pulls with Beta sampling is too slow in pure Python): Thompson's slope on arms 0.6 / 0.5 rising from 3.2 (10^3 to 10^4 pulls) to 4.2 (10^5 to 10^6), 20 runs, against the bound's 4.9. The engine itself is equal to Python on every value checked.

## The 2026-10-24 rebuild to the teaching contract
What changed and why (`.claude/skills/explainer-page/teaching/teaching-contract.md`):
- **Top**: the core idea in one sentence and a static hero (`23_js_hero.js`): three arms after 65 pulls with greedy's, UCB's and Thompson's choices on the same evidence, beside expected regret over 10,000 pulls on the far preset (greedy 650, epsilon-greedy 213, UCB1 170, Thompson 20; 200 runs). Then "You need" (Topic: rl, Dynamic programming for section 6), new terms, and the one-screen table (now with an A/B test row).
- **New visuals inline**: a one-slider weights chart in section 2 (`24_js_wt.js`: 1/n against a constant alpha over 20 rewards); in section 5 a static bandit, contextual bandit, MDP diagram, an illustrative replay-evaluation table, and a before/after of an A/B test (explore-then-commit) against Thompson sampling on the same 20,000 visitors (`27_js_ab.js`, 1,000 runs: 45 against 29 conversions lost; the A/B test ships the worse version with exact probability 2.15%, simulated 1.7%; at 4,000 visitors Thompson has 828 samples of the worse version against 2,000, interval 2.3 against 1.9 points).
- **Grown where the brief asked**: A/B testing was missing. Sourced from Lattimore and Szepesvari section 1.2 and chapter 6 (Theorem 6.1, eqs. 6.4 to 6.7, read from the book PDF) and Johari, Pekelis and Walsh (arXiv 1512.04922) for the peeking mistake.
- **Moved to closed blocks**: Bayes-optimal play and Gittins; the stochastic approximation conditions; gradient bandits (the general case is the policy-gradients sibling's); the finite-time bounds, worst-case and Bayesian regret; the per-paper details of section 6 and the Montezuma's Revenge table. Section 6 is now "in brief": three problems, the gridworld animation, and one table of seven families.
- **Section 7 condensed** to one paragraph: Yue et al., Cui et al. and DAPO are taught on RL for LLMs (ledger units owned there; keys pass@k, Clip-Cov, 0.28 checked on its built page).
- **Nothing moves before the reader acts**: `21_js_rd_common.js` is the skill template (plus this page's number helpers; the old file `22_js_rd_common.js` autoplayed on first view); `99_js_tabs.js` is the template with key `rlband-tab`. The regret chart no longer computes and fills in on scroll: its 200-run view is precomputed; 50 or 500 runs compute only when picked.
- **Mistakes**: "sample averages on a drifting problem" and "evaluating on logs from the old policy" are now carried by the weights card and the replay card; "peeking at an A/B test" added.

## Length judgement
| | Before (2026-10-23 audit) | After (2026-10-24) |
|---|---|---|
| Reading, core (230 words a minute, `html_utils/audit_pages.mjs`) | 26.1 min (5,993 words) | 23.5 min (5,413 words) |
| Reading, closed details | 2.0 min (452) | 8.7 min (2,010) |
| 10-armed testbed tab | 2.4 min | 2.4 min (unchanged) |
| Visuals drawn in Reading | 3 | 9 |

Why about 23 minutes is right: the page owns the whole of exploration, from the k-armed bandit through regret theory, contextual bandits and A/B tests to deep RL exploration. The core lost restatement and per-paper detail (to closed blocks) and gained the A/B section and six visuals with their captions; about 900 core words are captions and counters. Each core unit is needed to understand one strategy, the floor on regret, or where bandits run; what is optional (bounds, proofs, paper numbers, mistakes) is closed. `reading_extra.txt` holds the words drawn by script so the header matches the audit.

## Knowledge ledger (`ledger.json`; `python3 html_utils/ledger.py check`: problems 0)
284 units: core 209, depth 61, owned 3 (rl_for_llms: Yue et al.'s pass@k, Cui et al.'s entropy law and Clip-Cov, DAPO's 0.28), fat 11 (wind-ups, restatements, nav and tab labels, the old "Try" line replaced by a prediction prompt). 272 were drafted by `ledger.py init` from the old page; 12 were added by hand for the new content (section "added 2026-10-24").

## Images
None. This is a mechanism page; no physical object would teach anything here, and the canonical figures (Sutton and Barto 2.2 to 2.6) are reproduced live on the testbed tab rather than embedded.

2026-10-24 (topic close of Topic: rl): Further reading quotes the root as "17 min, plus 2" and siblings and neighbours as their headers; section 2's gradient bandit block links Policy gradients sections 2 and 4; ledger keys that quoted old times re-keyed.

## The 2026-11-06 pass: split layout, 3D stages, explained step lists, autoplay
Khalid's standing rules of 2026-11-06 (`teaching/teaching-contract.md` "Page layout", `visuals/mechanics.md`, `visuals/three-d.md`), with the Attention Is All You Need paper page as the reference.
- **Split layout everywhere a section has a visual** (`parts/02_split.html`, the skill template, unchanged): text left, visual right and sticky from 1100 px. Full width: section 1 (no visual), "You need", new terms and the one-screen table, "Where bandits are used", the families table and its details, sections 7 and Mistakes, and the testbed tab's notes.
- **Three 3D stages** (`parts/25_js_s3.js`, the template, unchanged; one scene per file):
  - `32_js_sc_hr.js`, the hero (replaces the 2D `23_js_hero.js`): the three arms' evidence as piles of pulls (wins green), estimates as bars on a value scale, UCB's bonus as translucent blocks, Thompson's Beta(1 + wins, 1 + losses) posteriors as shapes with their 83 / 17 / 0.7% shares, then the bill as four regret walls over 10,000 pulls. Data: `BXD.hero` (unchanged `make_data.mjs` output).
  - `33_js_sc_bd.js`, section 3 (new): five strategies by five arms as a bar field (height: share of the row's pulls on that arm; a regret block per row), stepping through pulls 0, 5, 30, 100, 300 of seed 3 and animating pull by pull between them. Data: `BX.banditRun` on `BX.banditTable(3)`.
  - `34_js_sc_gx.js`, section 6 (replaces the 2D `26_js_gx.js` animation): the 14 x 7 gridworld with visits per cell as bars (log scale, fixed to the run's final maximum) and the episode's path walking over them, episodes 0, 1, 10, 50, 200, 500 of seed 1, one step list per mode (the chips swap the list and replay). Data: `BX.gxRun`. The 20-seed table moved into this file.
- **Step lists** (`ol.sx`) on the left of each stage, one item per step; the numbers they quote (pull counts, regrets, cells, episodes) are recomputed from the engine by `check_page.mjs` and fail it if they drift. The old caption carousels (script-drawn captions of the two animations) became these lists.
- **The 2D strategies animation became a pull-by-pull explorer** (`24_js_bd.js`, beside UCB and Thompson): it kept its estimates, UCB whiskers, sideways posteriors, regret curves, seeds and counters, but a scrubber and back and forward buttons replace `RD.anim` (300 one-pull steps cannot each have an explained list item; the overview now plays in the 3D stage). It opens on UCB at pull 40.
- **Motion:** `21_js_rd_common.js` and `99_js_tabs.js` are the current templates (storage key `rlband-tab`; this page's number helpers appended). The stages play when at least half in view, pause off screen, stop for good on any control or at the last step, never move under reduced motion. `RD.anim` is no longer used on this page.
- **Kept 2D**: the weights slider (a parameter against bar weights), the regret chart (log axis), the A/B before/after (two curves over visitors), the bandit/contextual/MDP ladder and the replay table (structure and a table), the testbed charts (learning curves). None has spatial structure that depth would show.
- **Predict prompts** moved out of the cards into the left column; the testbed tab is a split (controls and charts right, its notes and reproduction box left).
- `05z_errbox.js.html` ignores the browser's benign "ResizeObserver loop" notice: the template stage's ResizeObserver redraws and resizes its card in the same frame at some widths, which Chrome reports as an error event (seen at 1400 px).

### Length judgement
| | Before (2026-11-06 audit) | After |
|---|---|---|
| Reading, core (230 words a minute) | 23.5 min (5,413 words) | 27.9 min (6,428) |
| Reading, closed details | 8.8 min (2,018) | 8.8 min (2,018) |
| 10-armed testbed tab | 2.8 min (641) | 2.8 min (641) |
| Visuals drawn in Reading | 9 | 9 (3 of them 3D stages) |

The growth is the step lists: about 330 words for the hero, 390 for the strategies stage and 3 x 230 for the gridworld's three modes (a reader follows one mode at a time, so about 26 minutes is what one pass costs). What they say was partly script-drawn caption text before; the rest is the reading of each stage that the rules now require on the page. Nothing was re-condensed beyond removing what the lists duplicated (the hero's caption paragraph, the gridworld caption's per-mode settings).

### Ledger
`python3 html_utils/ledger.py check`: 284 units (core 209, depth 61, owned 3, fat 11), problems 0. No unit changed label; the key "set every Q to 1" now sits in the optimistic step list.

## The 2026-11-06 v2 pass: renderer v2 scenes
`25_js_s3.js` recopied from the template (renderer v2: glass, flows, contact shadows, camera per step); `02_split.html` and `05z_errbox.js.html` were already identical to the templates (the template errbox now carries the ResizeObserver filter).
- `32_js_sc_hr.js`: an agent ball in front; pulls stream from it onto the piles (step 1, dots in proportion to each arm's pulls) and the wins flow back into the estimates; greedy's and UCB's picks are single streams to A and B while the other arms recede; Thompson's posteriors are drawn on glass plates and the agent's pulls go to each arm in proportion to its share of draws; the bill glides in closer on the four walls. Estimate labels moved to the right of the bars (they collided with the value scale). 65 pile cubes without shadows.
- `33_js_sc_bd.js`: each stretch's pulls fall as dots onto the arms they went to (density by the stretch's share); the 30-box field has no shadows; at the bills the other arms recede so the best arm's column and the regret blocks stand out; camera lowered and bounds tightened (less empty card).
- `34_js_sc_gx.js`: the episode's path is a stream of dots walking it over a thin line; step 1 shows the starting Q table as a glass plate (at height 1 for optimistic starts); episode 1 is seen up close on the cells it visited (`view`); the 98-cell field has no shadows; the readout moved above the back of the grid (it overlapped the front bars).
- Step lists: one sentence each where the flows or the plate are new (hero step 1 and 4, strategies step 1, optimistic step 1); the gridworld note says orange dots. All quoted numbers unchanged (`check_page.mjs` recomputes them).
- The pull-by-pull explorer (`24_js_bd.js`) already follows the long-replay rule (a widget: no autoplay, no step list, opens on UCB at pull 40); its live caption explains the current pull and repeats no step list. The testbed tab has no replay.
- Reading, core: 6,485 words (28.2 min, header still 28); closed details unchanged (9). Ledger: problems 0.

## Rebuilt as lesson 1 (2026-12-16 course)

**What changed.** The Reading tab is now lesson 1 of the from-zero course (`../../src/course.md`), taught on the course world's doors stage (one cell, a1, three doors with means 0.4, 1.0 and 0.7, standard deviation 1; canonical numbers in `../../src/world/numbers.json`, `doors`). The opening recaps lesson 0 and asks the lesson's question on run 18's first two payouts; seven named sections follow, each with a definition box, worked numbers from the engine, a "Tempting, but wrong" box, an optional check, a "So far ... Next" recap and a sources line: 1 the multi-armed bandit (q(a), Q(a), N(a)); 2 the incremental update new = old + α (target − old), with α = 1/N and constant α worked on door 1's first five payouts; 3 the dilemma (greedy locking onto door 1 in run 18); 4 ε-greedy (run 7); 5 regret (599.4 and 57.3 worked from counts and gaps; linear regret); 6 optimistic starting values and UCB (run 18 stepped, logarithmic regret; `src/doors.py` in a closed aside); 7 contextual bandits (A/B tests; the bandit, contextual bandit and full RL ladder, moved here from the old section 5). Summary for later: formulas, a table of the four rules, the 7 core ideas with definitions, new terms, what is still broken.

The old Reading tab is the **Advanced** tab (`t-adv`), kept whole and renumbered A1 to A9 (parts `30_tab_adv_b/c/d.html`, its nav `ad-nav`, sections `ad-*`); each section says which lesson section it extends, and its 3D stages and widgets run as before. Only the ladder card moved out (A6 links to lesson section 7).

**Numbers.** `src/lesson_numbers.mjs` computes every number the lesson quotes with the course world engine (`world.js`, seeds `hs(1,1,run)` for noise, `hs(1,2,run)` for choices) and writes `src/lesson_numbers.json` and `parts/26_js_bl_0data.js` (the 2,000-run regret curves); `--check` compares both with a fresh run. `src/check_lesson.mjs` checks that 74 numbers formatted from that file appear on the Reading tab and that the regret examples add up. `src/doors.py` is the whole agent in 30 lines of Python on the world's random numbers; the build runs it and shows code and output. The figures (`parts/26_js_bl_figs.js`) recompute single runs live from the engine.

**Checks.** `bash src/build.sh`; `sh html_utils/checkpage.sh <page>` (fail=0); `python3 html_utils/term_order.py <page>` (23 terms in `src/terms.json`, 0 problems; four definitions are a named heading followed at once by its definition box, noted in the file); `python3 html_utils/ledger.py check <page>` (0 problems); `node src/lesson_numbers.mjs --check`; `node src/check_lesson.mjs`; `node src/check_stages.mjs <shots dir>` (the four Reading steppers: autoplay, list length, every list item, reduced motion; Advanced stages and widgets draw; no NaN or sideways scroll); the old checks still pass: `recompute.py` + `check_engine.mjs` (0 mismatches), `make_data.mjs --check`, `check_page.mjs` (now drives `#t-adv`). Under file:// the shared buddy logs failed `kb_index.json` fetches; they are not the page's.

**Reading time.** Before: Reading 6,123 core words (27 to 28 min) plus 2,018 in closed details (9 min); 10-armed testbed 2.8 min. After (audit_pages, 230 words per minute): Reading 7,166 words, 31 min, plus 3 min of closed asides, checks and code; Advanced 29 min, 38 with its closed blocks; testbed 2.8 min; Further reading 3.6 min. The lesson is a little longer than the old core because it teaches from zero: every term is defined before use, every step of the four steppers is written out in numbers, and the worked examples (door 1's five payouts, regret from counts and gaps, UCB's scores at steps 4, 7, 100 and 1,000) are what make the update and the bonus unambiguous. The research depth (Thompson sampling, gradient bandits, the Lai and Robbins bound, LinUCB and offline evaluation, exploration in deep RL and in LLM training) is not lost: it is the Advanced tab.

**Ledger.** 284 units: core 63, depth 202, fat 16, owned 3. Units of the old Reading tab now live in Advanced and are depth, except the 10 whose key is also in the lesson (core); the old header lines, Further reading's old intro and the old tab descriptions are fat; resource entries re-keyed to the new "For this lesson" block.

**Further reading.** "For this lesson" at the top: Silver's Lecture 9 (with a slide map to the lesson and Advanced sections, and his notation next to the lesson's) and Sutton and Barto chapter 2 (section by section). The other best resources follow; the old "On this page" block lists Advanced and the testbed.

## Review round 1 (2026-12-16)

Reports: `src/review/2026-12-16_coldread_v1.md` (newcomer, FOLLOW 4,4,4,5,4,4,3,4), `_checker_v1.md` (explain-backs all correct), `_expert_v1.md` (one error). One fix list, applied:
- Errors. §6 check rewritten with consistent counts (1, 3, 2, still six openings before step 7); the answer is door 1 (3.59 against 1.58 and 2.50), not door 3 as the fix list suggested, because the list's door 3 answer came from counts 3, 3, 2, which add up to 8 openings, not 6. The UCB aside now says the logarithmic result also holds for Gaussian (sub-Gaussian) payouts with c = 2 (Lattimore and Szepesvári ch. 7).
- §6 main line: the formula box and its glossary now come before the run 18 step list; a "Steps 5 and 6" item (and a figure step) makes the step-7 counts follow; one clause on why optimistic starts with α = 0.1 go linear again; one sentence that ε-greedy is better over short runs and UCB over longer ones, with the numbers.
- §4: step 84 states the counts and the random picks at 28 and 70; "run 18's random picks would send it elsewhere" replaced by what ε-greedy does on run 18 (door 2 from its second step, 924 of 1,000 openings, regret 35.1; new `eps18` in lesson_numbers).
- §2: Q ← (1 − α)Q + αR before the weights; a drifting door as the case for a constant α; the aside points to "the figure's third payout".
- §1 and opening: "1,000 openings of the three doors"; the room's grid is not used; §3 says lock-in comes from every estimate starting at 0, below every door's value.
- §5: regret is an evaluator's measure; "the same goal, in expectation".
- §7: the per-context estimate tied to lesson 0's Q(s, a); LLM box with the reward-model score plus a per-token KL penalty (InstructGPT §3.5), still a bandit; "most deployed" softened here and in A6.
- §1 LLM box: whole answer as one action against lesson 0's one token per action; 0.044 marked as the world's canonical number. §4 box: "RL training such as GRPO".
- A4: GLIE is "a condition"; SARSA also needs Robbins-Monro step sizes (S&B §6.4).
Checks after: checkpage fail=0; term_order 0; ledger 0 (unit 106 re-keyed); lesson_numbers --check equal; check_lesson 86 numbers, 0; check_stages 0 (sx-f6 now 7 steps). Reading 33 min plus 4 in closed asides.

## Review round 2 (2026-12-16)

Reports: `src/review/2026-12-16_coldread_v2.md` (FOLLOW 5,4,5,5,4,5,3,4), `_checker_v2.md`, `_expert_v2.md` (no errors; confirms the round 1 step-7 correction). Applied:
- §1: one sentence on what a run fixes (each step's noise; another rule opening other doors sees other payouts). §6 step list: every payout stated (step 4 door 1 pays 0.32, so Q(1) = 0.96; step 5 door 3 pays 0.11, so Q(3) = 0.53; step 6's 0.47 is door 1's third opening under UCB); steps 4 and 5 sums printed to three decimals so they add up (check_lesson checks those to three decimals).
- §6: "here (these doors, ε = 0.1, c = 2)" on the short-run comparison; optimistic starts end as greedy on constant-α estimates that still switch doors, with linear regret; UCB aside cites Lattimore and Szepesvári ch. 7 and 8.
- Opening: lesson 0 noted that the agent's moves choose its data; exploitation and exploration are now named and defined here.
- Summary: a note under the table on why UCB's door-2 share at 1,000 steps sits below ε-greedy's.
- LLM boxes: §1's 0.044 is the toy policy's value (average score over its answers) from lesson 0's route example; §4 defines GRPO in a clause and says how temperature reshapes the probabilities; §7's KL penalty compares the trained model's token probabilities with the SFT model's.
- §7: the "model that predicts the payout" clause sits after "estimate"; one sentence on exploring with such a model (LinUCB, A6).
Checks: checkpage fail=0; term_order 0; ledger 0; lesson_numbers --check equal; check_lesson 87 numbers, 0; check_stages 0. Reading 34 min plus 4 in closed asides.

## Review round 3 (2026-12-16)

Newcomer read v3 (`src/review/2026-12-16_coldread_v3.md`): every section 4 or 5. Applied:
- §1: each step of a run draws one noise number, given to whichever door is opened; door 1's five listed payouts are what greedy saw at steps 2 to 6. §6 step 6 note reworded: door 1 is opened at step 6 under both rules, so it gets the same luck (0.47); under UCB it is door 1's third opening.
- §6: why optimistic starts with constant α go linear (a constant-α estimate keeps noise for good, large next to the 0.3 gap between doors 2 and 3); c sets the bonus's scale relative to the payouts.
- §1 LLM box: 0.044 is the policy's value, the average over the answers it samples; each answer's own payout is 0 or 1. §7 box: SFT expanded, sentence split.
- Opening "In lesson 0,"; §4 step 84 says the step-70 random pick opened door 1.
Checks: checkpage fail=0; term_order 0; ledger 0; lesson_numbers --check equal; check_lesson 87, 0; check_stages 0. Reading still 34 min plus 4 in closed asides.
