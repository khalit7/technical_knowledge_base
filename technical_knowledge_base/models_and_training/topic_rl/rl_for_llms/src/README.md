# RL for LLMs: RLHF, GRPO, RLVR: page source

Notion: https://app.notion.com/p/3c65c17b0d0d818c9bcff7177325fe56, a child of Topic: rl. `sh build.sh` writes `../index.html`, the whole page. The Notion page has no child pages, databases or video; its only non-text block is an old interactive embed (`<embed ...>Interactive: RL for LLMs: RLHF, GRPO, RLVR</embed>`), which the new HTML replaces.

## Shape

`.claude/skills/explainer-page/page-kinds/topic-child.md`, rebuilt on 24 October 2026 to `teaching/teaching-contract.md` (see "The 2026-10-24 rebuild" below). Reading tab in the subject's own order: the idea in one screen (core sentence, hero, you need, new terms, comparison table); 1 the token MDP; 2 PPO for RLHF; 3 GRPO and RLOO; 4 one real response, three updates; 5 RLVR and verifiers; 6 R1; 7 GRPO's fixes (Dr. GRPO, DAPO, entropy, CISPO, GSPO); 8 off-policy corrections and the measured mismatch; 9 pass@1 against pass@k; 10 reward hacking specific to LLM RL; 11 agents; 12 infrastructure; 13 which when; 14 depth (mistakes, checklist, the unverified RLCD box), all closed. Tabs: Reading, Real rollouts (the per-answer dataset view), Further reading.

Departure: the page's "real data" is generated for it. No public dataset gives per-token log-probabilities under several numerical set-ups with verifier verdicts and reward-model scores on the same responses, so `rollouts/` samples 160 responses from Qwen2.5-0.5B-Instruct on ten GSM8K test problems and records all of it. A 0.5B model and grade-school maths keep it small enough to run on a laptop; the page says where that limits what the numbers show (magnitudes of KL and mismatch, response lengths).

## What is reused, linked, or new

- Reused from `../../src/for_children/reading_full/` (section 18 and helpers): the step-animation controller (`22_js_rd_common.js`, now `parts/22_js_common.js` with per-tab rendering), the GRPO group widget (`29_js_rd_llm.js`, now `parts/25_js_group.js`, with real groups and lengths added as presets and the advantage spread computed by `tokenWeights`), section 18's text (InstructGPT, DeepSeekMath and R1 numbers and corrections), and `groupAdv` from its engine.
- Not reused: reading_full's PPO clipped-against-unclipped widget and its policy-gradient baseline widget. Both teach the generic mechanism, which belongs to Policy gradients and actor-critic; this page's rare-token toy (section 7) is the LLM-specific successor of the PPO widget (same idea: repeated steps on one sample, clip on and off) extended to clip-higher and CISPO.
- Linked, not rebuilt: "Same batch, three algorithms" and the KL leash (training topic, Axes 3 and 4); PPO against GRPO, six methods trained live, "Then and now" (DeepSeekMath page); a tiny R1-Zero (R1 page); the RLHF pipeline (InstructGPT page); DPO family and RLVR lineage (Alignment); case gallery and over-optimisation curves (Reward Hacking); sandboxes (DSec page); the root's Method atlas and Milestones tabs.
- New: the before/after animation on a real response (PPO-RLHF with a real reward model and Monte Carlo values against GRPO with a verifier, and Dr. GRPO); the rare-token toy; the synchronous/asynchronous timeline on real lengths; pass@k crossing; k3 on real tokens; the verifier comparison, mismatch histograms and reward-model scatter on real data; the hero (2026-10-24).
- No longer linked as existing (2026-10-24): "the KL leash animated on the training topic's Axis 4" (gone); the leash is now linked to Reward Hacking section 2, the RL loop figures to Alignment sections 4 and 7, the general clip and GAE to Policy gradients and actor-critic sections 9 and 6.

## Files

- `parts/`: `01_head.html` (Topic: rl's CSS), `02_css.html` (animation CSS, unscoped, plus this page's), `10_header.html`, `20_read_a/b/c.html` (a: top and sections 1 to 3 with the Reading tab's scoped style; b: 4 to 8; c: 9 to 14, closes the tab), `21_js_engine.js` (pure functions), `21_js_rd_common.js` (the skill template, unchanged: `RD.anim` plays once in view), `02_split.html` and `25_js_s3.js` (templates), `40_js_sc_hero.js`, `41_js_sc_ppo.js`, `42_js_sc_inf.js` (the 3D scenes), `22_js_common.js` (this page's helpers: `RD.onRender`/`RD.onResize` with a tab id, number formats, `RD.t` with a 10.5 px floor), `23_js_data.js` (generated), `24_js_one.js` (section 4), `25_js_group.js`, `26_js_clip.js`, `27_js_small.js` (k3, overlong, pass@k, worked-example numbers, checklist), `28_js_async.js`, `30_tab_roll.html` and `30_js_roll.js` (Real rollouts tab, plus the reward-model scatter now in section 10), `31_js_ver.js` (section 5's verifier table and cases), `32_js_mis.js` (section 8's mismatch card), `39_tab_more.html`, `99_js_tabs.js` (the skill template, storage key `rl4llm-tab`).
- `rollouts/`: `dl.py` (model downloads), `rollouts.py` (sampling and log-probabilities; `rollouts_lib.py` holds the verifiers), `rollouts_rp.py` (the stray repetition-penalty variant), `rm_score.py`, `mc_values.py` (Monte Carlo prefix values), `mk_data.py` (writes `parts/23_js_data.js` and `inputs/rollouts_extract.json`). Run with `uv run --with torch --with transformers --with accelerate`, 2 CPU threads plus Apple MPS; about 40 minutes in all. The full `rollouts.json` (every token's log-probabilities, several MB) is not committed.
- `recompute.py` then `node check_engine.mjs`: every closed-form number and toy, recomputed in Python and compared with the page's engine.
- `check_page.mjs` (from the repo root): every control in light 920 and dark 390, reduced motion, text checked for NaN/undefined, then a normal-motion pass that scrolls every animation into view and fails if any moved by itself; element screenshots in `../.shots/`.
- `ledger.json`: the knowledge ledger (`python3 html_utils/ledger.py check <page>`).
- `inputs/`: `recompute.json`, `rollouts_extract.json`, `ver_notes.json` (notes on the real verifier disagreements).

## The 2026-11-06 pass: split layout, 3D stages (renderer v2), explained and autoplaying animations
- **Split layout** (`parts/02_split.html`, template, unchanged, after `02_css.html` in `build.sh`; `build.sh` also writes `data-to` for `#t-tab/id` links). Split: the idea (Fig. 1 stage), 2 up to GAE (Fig. 2 stage), 3 twice (group widget; formula beside the k3 chart), 4 (before/after animation), 5 (three checkers beside the agreement table), 7 twice (DAPO beside the overlong slider; entropy and CISPO beside the rare-token toy), 8 twice (mismatch histogram; TIS beside the sequence-ratio chart), 9 (pass@k), 10 (reward-model scatter), 12 twice (Fig. 3 stage; sync/async timelines). Full width: why RL and the comparison table, 1, the rest of 2 (clip, pain points), RLOO and gains, the verifier table, 6, Dr. GRPO, GSPO, the production paragraphs of 8, 11, 13, 14. Real rollouts stays full width (a dataset table, no prose to pair).
- **Three 3D stages** (`parts/25_js_s3.js`, template v2, unchanged; scenes `40` to `42`), each on the page's own data (`LLD`, `LLE`):
  - Fig. 1 hero (`40_js_sc_hero.js`): GSM8K problem 3's real group of 16 (lengths 141 to 355), verifier scores (6 of 16), the group mean as a glass sheet (0.375, std 0.484), GRPO advantages (+1.291, −0.775) as rising and sinking bars, then the camera on answer 7 with PPO's per-token credit from the measured critic (VinePPO values; tokens 48 to 73) against GRPO's flat sheet, and the update flowing back into the policy. Replaces the 2D hero (`23_js_hero.js`, deleted); its caption numbers are in the step list.
  - Fig. 2 (`41_js_sc_ppo.js`, section 2): the four models as glass plates (policy and critic trained, reference and reward model frozen) around answer 7: its real reward-model score 8.46, the running sum of the per-token KL term (−0.86), the critic's measured values (4.00 to about 8.7), GAE's advantages with λ = 1 (+3.6 early, −0.8 late) and the two updates. Replaces the old "The loop" paragraph.
  - Fig. 3 (`42_js_sc_inf.js`, section 12): engine and trainer GPU pools with their weights as glass plates, 16 real answers (problem 0, 228 to 478 tokens) decoded one token a tick, the idle slots of a synchronous step (32%), scoring (2 of 16), training, the weight sync, and the asynchronous alternative (121 of 160 stale, at most 2 versions, from the page's timeline model).
- **2D animations explained on the left** (`ol.sx`, `RD.anim` with `list`): the group widget (5 steps), the before/after animation (two lists, PPO and GRPO/Dr. GRPO, swapped on the mode toggle), the rare-token toy as 4 stretches of its 16 updates (`RD.stretch`, copied from Policy gradients and actor-critic into `22_js_common.js`). The per-step captions were removed; each card keeps a one-line readout (`.rd-ro`) of the numbers for the reader's choice. The rare-token chart draws every run faintly from the first frame.
- **Long replay turned widget**: the 40-frame sync/async timeline is now a static before/after of both schedules on one time axis (no autoplay, no step list), explained by the paragraph on its left.
- **Kept 2D**: k3 scatter, overlong penalty, pass@k curves, mismatch histograms, sequence-ratio strip, reward-model scatter, timelines (all curves, scatters, log axes or timelines, which read best flat); the group and before/after widgets (bar charts over tokens with many controls; the hero already shows a group in 3D).
- **Motion**: `21_js_rd_common.js` and `99_js_tabs.js` are the templates (key `rl4llm-tab`); everything plays once at least half in view, pauses off screen, stops on any control or at its last step, never moves under reduced motion. SVG labels raised to 11 px minimum (`RD.t` default 12).
- **Checks**: `check_stages.mjs` (new, from Model-based RL and planning's): every stage and 2D animation autoplays in view at 1400 light, 920 light and 390 dark, steps to its end in every mode with one list item per step, nothing moves under reduced motion, the split is two columns at 1400. `check_page.mjs`: the never-autoplay assertion inverted (every animation plays in view); ids updated. Last run: `check_stages.mjs` problems 0; `check_page.mjs` 322 actions, 0 problems; `check_engine.mjs` PASS (42); `checkpage.sh` fail=0, emdash 0, errbox 1, clipped 0.

Length: Reading core 44.2 min before (10,163 words), 50.5 after (11,604); closed details 11.2, unchanged; Real rollouts 1.8 and Further reading 4.2, unchanged. The growth is the seven step lists (40 items, about 1,600 words, including the hidden GRPO list of section 4), which carry the numbers each step draws so the visuals can be read without playing; the old hero caption, the four live captions and section 4's summary were cut against them. Visuals inline (audit, SVG only): 12 before, 14 after, plus 3 stages on canvas. Ledger: 427 units, core 273, depth 135, fat 18, owned 1, problems 0; three units re-keyed (40, 50, 259) to the new wording.

## The 2026-10-24 rebuild: what changed and why

- **Top**: the core idea in one sentence; a new static hero drawn from real data (`23_js_hero.js`): one wrong 242-token answer, the verifier's 0 at its end, and the per-token credit under PPO (measured critic, GAE with λ = 1, KL left out), GRPO (−0.775 on every token) and Dr. GRPO (−0.375); "You need" (Policy gradients and actor-critic sections 4, 6, 9; Alignment sections 4 and 7); new terms; the comparison table. The "what this page owns" box became one links sentence.
- **Order and inline visuals**: the before/after animation moved from section 5 to 4, right after the two methods it compares; RLVR became section 5. The Verifier gallery tab became section 5's three-checker comparison (agreement table inline, the eight real disagreements in a closed block, the documented failures merged into the verifier table); the Rollout mismatch tab became section 8's histogram with TIS and MIS sliders and the sequence-ratio chart; the reward-model scatter moved from Real rollouts to section 10, beside the claim it measures. Concrete numbers now come before the formula in section 3 (worked group, group widget, then the objective).
- **Ownership** (OWNERS.md): the general clip and GAE are taught on Policy gradients and actor-critic and linked (sections 9 and 6); only the LLM-specific use stays (shaped reward, telescoping with γ = λ = 1, the clip's effect on rare tokens). The leash is linked to Reward Hacking section 2 (the old "KL leash animated on the training topic's Axis 4" no longer exists). Absorbed from Alignment section 4: MiniMax's own phrase for CISPO, "clips importance sampling weights rather than token updates". Entropy collapse got its own subsection with the clip asymmetry as its mechanism and the rare-token toy as its visual.
- **No autoplay**: `21_js_rd_common.js` and `99_js_tabs.js` are the skill templates; the four mode toggles no longer start playback.
- **Closed depth**: InstructGPT's lineage, results and corrections; the clip on the worked example, published settings and the std convention; the real verifier disagreements; router drift and the low-precision recipes in detail; the rest of the pass@k evidence; agentic recipe details (SWE-2's numbers, multi-objective, Mercor); environments and the ScaleRL recipe; mistakes, the checklist and the unverified RLCD box.
- **Deleted as fat** (18 ledger units): navigation, the old tab bar and reading-time line, wind-ups, pointers to the removed tabs, and four mistakes that restated a section (length normalisation, pass@1 as capability, trusting the verifier).
- **Fixed**: the uniform-group count printed before scripts ran said 3 of 10; the data says 4 of 10 (the script already printed 4). Reward Hacking's section names had changed ("Verbosity...", "Read the chain of thought...") and are now cited by number.
- **Images**: none. This is a mechanism page; every figure is a diagram or a chart of the page's own data, and no photo or paper figure would teach more than they do.

## Length judgement
| | Before (2026-10-23 audit) | After (2026-10-24) |
|---|---|---|
| Reading, core (230 words a minute, `html_utils/audit_pages.mjs`) | 45.5 min | 41.7 min |
| Reading, closed details | 1.9 min | 11.2 min |
| Other tabs, core | Real rollouts 2.4 + Verifier gallery 5.3 + Rollout mismatch 1.5 = 9.2 min | Real rollouts 1.8 min |
| Core total, excluding Further reading | 54.7 min | 43.5 min |
| Visuals drawn in Reading | 8 | 12 |

Why about 42 minutes is right: the page owns a whole family of algorithms (PPO for RLHF, GRPO, RLOO, Dr. GRPO, DAPO, CISPO, GSPO), verifiable rewards, the engine/trainer mismatch with its corrections and low-precision rollouts, entropy collapse and pass@k, each with its numbers and a picture, and it absorbed two tabs (the verifier comparison and the mismatch measurement) into the sections that explain them. About an eighth of the core words are captions and counters of the visuals. What made it long and is not needed on first read (provenance, published settings, per-case verifier disagreements, the second-tier evidence on pass@k, agentic and infrastructure recipe detail, mistakes, the checklist) is now closed, which is why the closed time grew.

## Knowledge ledger (`ledger.json`, `python3 html_utils/ledger.py check`: problems 0)
419 units: core 265, depth 135, fat 18, owned 1 (the RLVR lineage, AlphaCode to Olmo 3 RL-Zero, carried by Alignment section 7). 405 were drafted from the old page by `ledger.py init` (run on the committed page); 14 were added by hand for script-rendered numbers (hero, verifier agreement, mismatch statistics, rare-token toy, pass@k toy, reward-model scatter, async timeline, the per-answer table), the absorbed CISPO unit and the owned lineage unit. Keys were matched against the rebuilt page's static text; fat units carry a `note`.

## Checks

Last build, 24 October 2026: `checkpage.sh` fail=0, emdash 0, errbox 1, clipped 0, 3 tabs, 254 KB; `check_page.mjs` 590 actions, 0 problems (both themes, 920 and 390 px, reduced motion; no autoplay under normal motion); `check_engine.mjs` PASS (42 checks against `recompute.py`); `ledger.py check` problems 0.

2026-10-24 (topic close of Topic: rl): Further reading quotes the root as "17 min, plus 2" and siblings and neighbours as their headers; Fault tolerance at scale and the DSec paper page quoted as their headers; ledger keys that quoted old times re-keyed.

2026-10-26 (final follow-up sweep): section 9's Sharpening Tax sentence corrected against the paper page: tax positive in 36 of 42 pairs, base ahead at pass@128 in 26 (clearly 18); PTGS within noise and beaten by a fixed temperature of 0.5 (ledger unit 206 re-keyed).

## Rebuilt as lesson 8 (2026-12-16 course)

**What changed and why.** The course rebuild (teach from zero, one running world) made this page lesson 8: how everything lessons 0 to 7 built trains a language model. The new Reading tab (`parts/20_read_a.html` to `20_read_e.html`, figures `41_js_l8_figs.js`, data `40_js_l8_0data.js` from `make_l8_data.py`) opens on the course's LLM bridge (lesson 0's route written as tokens, one reward at the end) and a real GSM8K answer, then teaches seven core ideas, each a heading with a definition box, a worked example, a "Tempting, but wrong", an optional check and a "So far ... Next" recap:

1. The token MDP: an answer is an episode (stepper on the bridge; the real 202-token answer; why every token's return is the score).
2. The reward model (Bradley-Terry by hand on the real reward model's scores: answer 7, wrong, 8.46 above answer 1, right, 7.10; DPO in an aside).
3. RLHF with PPO (per-token KL penalty and the score at the end, worked on the bridge with a trained route and on real answer 7; the four networks).
4. GRPO (the world's group of 4 by hand, a NumPy step shown with its output, self-inclusion against RLOO, uniform groups; 20-run training on the bridge).
5. RLVR (the page's real checker code; three checkers pass 37, 43 or 66 of 160 answers).
6. DeepSeek-R1 (R1-Zero and R1's four stages, numbers from the R1 paper page).
7. Reward hacking (a lenient bridge checker: reward 0.985 while true success stalls at 0.674; the guards).

Then the summary (formulas, a comparison table, the seven ideas, new terms) and the "Still broken" pointer to lesson 9, The whole field (not yet in pages.json, so named in text only).

**The old Reading tab is kept whole as Advanced** (`31_tab_adv_a.html` to `_c.html`, `id="t-adv"`): sections renumbered A1 to A14, internal references updated, an intro line (its symbols: G for the lesson's K, q and o for x and y) and a one-line "Extends section N" or "Beyond the lesson" under each heading. `RD.ctx` defaults the older scripts to `t-adv`; the lesson's figures pass `'t-read'`. `30_tab_roll` became `35_tab_roll` (tab order). Further reading gained "For this lesson" (Silver lecture 7, Sutton and Barto ch. 13, InstructGPT, DeepSeekMath, R1, Tülu 3, Lambert's book); its resource total now counts that block and parses "1h 30m" (it read only the hours before).

**Numbers.** Every number is from the course world (`src/world`), `l8_numbers.py` (bridge: toy success, group step, 20 seeded GRPO runs with K = 8 and step size 1, the lenient-checker runs, the KL route; real: problem 3's group, the reward model's AUC and Bradley-Terry numbers, checker counts), `grpo_step.py` (pasted into section 4 by the build), the page's rollouts, or a cited source. `check_l8.py` finds each prose number in the built Reading tab and checks the shown code equals the script.

**Reading time.** Before: Reading 53 min core plus 13 in closed blocks (one long reference page). After: the lesson 39 min plus 3 in its asides and checks; the Advanced tab 54 min, 67 with its closed blocks. The lesson is shorter than the old page because the method zoo (Dr. GRPO, DAPO, CISPO, GSPO), off-policy corrections, pass@k, agentic RL and infrastructure are beyond a first lesson and stay in Advanced.

**Ledger** (`ledger.py check`: problems 0): 459 units: core 23, depth 416, fat 18, owned 2. The old page's 278 core units became depth (they live on, whole, in Advanced; keys updated where "section N" became "AN"); 20 new core units carry the lesson's definitions and worked numbers. All 18 fat units were re-read and stay fat.

**Checks** (2026-12-16): `checkpage.sh` fail=0; `term_order.py` 0 problems (`src/terms.json`, 34 terms); `check_l8.py` ok (the bridge's and the real answers' numbers in the prose, the NumPy code against `grpo_step.py`, section 5's checker against `rollouts/rollouts_lib.py`); `check_page.mjs` 0 problems (steps the lesson's two steppers, screenshots its ten figures, then the Advanced tab's animations; every animation plays in view); `check_stages.mjs` 0 problems (it opens the Advanced tab first); `verify_layout.mjs`: lesson 8 splits and 2 step lists, Advanced 14 splits, 3 stages and 7 step lists; its only reported "problems" are the buddy's `kb_index.json` fetch over `file://`, which every page shows locally (`check_page.mjs` and `check_stages.mjs` ignore it); `check_times.py` 0 stale quotes on this page; screenshots at 1400 light and 390 dark read.

**Quoted elsewhere.** Ten pages still quote this page's old "53 min" (topic_llm_landscape, topic_llm_training_and_post_training and three of its children, and five RL lessons); `python3 html_utils/check_times.py --fix` updates them when those pages are next touched.

## Review round 1 (2026-12-16)

Fixes from the cold read, the checker and the expert (`src/review/2026-12-16_*_v1.md`):
- Section 3: "its greedy route" (not the most probable one); the clip stated by cases. New "What the critic buys" paragraph, with the exact prefix values V on the greedy route (computed in `l8_numbers.py` with the same per-token rewards) and the advantages G − V drawn in the figure. "On a real answer" names its stand-ins once and moves the details to an aside (early tokens +3.6, tokens after the 97th −0.3 to −0.9). KL defined in a clause, with an aside on why it is never negative. Asides on β and a clause on λ.
- Section 4: U and END's zero gradient tied to the advantages summing to 0; RLOO and the spread's bias moved to asides; the summary table calls the division a rescaling.
- Section 5: Tülu 3 named and popularised RLVR (ReFT came earlier); "thinking block" glossed.
- Section 6: base model size (671B, 37B active); settings and the batch arithmetic (512 answers per step, 8,192 per rollout, 650 rollouts) in an aside; "judge" defined; the AlphaZero link called an analogy; 2.788M hours are DeepSeek-V3's whole training (2.664M pretraining); "smaller models".
- Section 7: step 100 "close, within noise" with the standard errors in an aside; the stall tied to all-paid groups (82 to 85% late in the lenient run, `l8_numbers.py`). Gao et al. 2023 everywhere.
- Opening and section 1: the bridge introduced; RL "usually" starts from SFT; credit assignment defined; the DPO aside links lesson 7's box.
- Advanced: A7's DAPO L_max is 20,480 (soft zone 16,384 to 20,480; the slider, the drawing, the engine and `recompute.py` follow); A3's QORL figures marked as the article's (its −0.02 is the duplicate penalty; −0.18 comes from an unrounded speedup).

## Review round 2 (2026-12-16)

Reports in `review/2026-12-16_*_v2.md`. Changes:
- Section 2: −1.37 is from the unrounded scores (7.097, 8.463).
- Section 3: "What the critic measures": V(empty) = 0.05 explained (the trained policy succeeds 16.5% of the time and pays 0.11 in expected penalties, `kl_route` in `l8_numbers.json`); Â at λ = 1 as outcome against expectation, the moves' near-equal credit as a shared surprise, END lower because V is already high, GAE with λ < 1 as what would separate moves; the c4 wall step named; answer 7's jump tied to its misreading by the 97th token; the critic from there 8.2 to 8.7; InstructGPT named, the critic-from-reward-model choice explained as a matching shape (the paper gives no reason).
- Section 4: "a random guesser"; +1.155 / 4 = +0.289 shown.
- Section 5: RLVR named by Tülu 3 (PPO, a KL penalty, α = 10); GRPO from DeepSeekMath (with a reward model), GRPO with a checker from R1; a checker is exact for what it checks.
- Section 6: the length cap and its raise at step 8,200 in the main line; rollout redefined; mixture of experts and H800 glossed; R1's 79.8% AIME; 650 rollouts marked derived; the authors' reason distillation wins (Appendix F.1); the fresh fine-tune's restart has no stated reason.
- Section 7: "true" success defined as the strict checker's verdict. Summary table: RLHF answers per prompt "not fixed by the method"; GRPO 1 network if the KL term is dropped.
- Advanced: A6's 2.788M hours are V3's whole training; A3's −0.02 explained. Links to the root's Taxonomy, Method atlas and Milestones tabs now go to lesson 9, the whole field.
- `check_l8.py` checks the new numbers. Reading 43 min plus 5; Advanced 55, 68 with its closed blocks.

## Review round 3 (2026-12-16)

Reports in `review/2026-12-16_*_v3.md`; the expert found no errors. Changes:
- Section 1: an answer cut off by the 10-token cap is scored where it stops. "You need" claims only what lessons 0, 1 and 7 teach.
- Section 3: β defined as the penalty's weight in the main line; "On a real answer" gives the late returns (7.82 to 7.83 against the critic's 8.2 to 8.7) and says why those tokens go down; "Four models in memory" is now a three-item list (the networks, the ratio ρ as lesson 5's r_t, the clip in one line).
- Section 4: the −p terms cancel for every token, stated before use (D and L −0.144); the k3 estimator named (A3) and DeepSeekMath's reason for the KL in the loss quoted.
- Section 5: "a reward of 10" (α is the step size).
- Section 6: the four stages as a numbered list naming each starting model; 600,000 accepted plus 200,000 non-reasoning samples make the 800,000; lesson 6's own name for the loop (expert iteration, or rejection-sampling fine-tuning).
- Section 7: answer 7's early tokens up, later ones a little down; the guards paired with the proxies (KL for a reward model; a stricter or audited checker for a checker bug; the bridge's runs had no KL term). Done late: this was round 2's item 8.
- Summary table: RLVR networks per algorithm.
- `check_l8.py` checks the late returns. Reading 44 min plus 5; Advanced 55, 68 with its closed blocks.

## Review round 4 (2026-12-16)

Reports in `review/2026-12-16_*_v4.md`; scores: section 5 at 5, intro, 1, 2, 6, 7 and the summary at 4, sections 3 and 4 at 3. Changes (restructured and moved, little added):
- Section 1: the trained route policy is a table, one row of five probabilities per sequence of tokens written so far, all starting at the toy's (the root of sections 3 and 4 at 3).
- Section 2: the reward model's training data (26 million curated preference pairs, people and language models together, from its model card); "correct" means the strict checker's verdict; the 85% pooled over all correct-wrong pairs across problems (37 correct, 123 wrong) against problem 3's 30 of 60 same-prompt pairs; the sources line says what the AUC is. DPO aside: why β log(π / π_ref) can stand in for a score (the KL-regularised optimum, a per-prompt constant that cancels).
- Section 3: main line cut to the per-token reward, the critic and the advantage, the bridge result in two sentences, the four networks, and the ratio and clip as lesson 5's (one bullet). The bridge's penalties, returns and exact values moved to a closed aside; answer 7's numbers and the stand-ins to another, with one main-line sentence of the result. Late returns corrected to 7.82 to 7.89 (the expert's error: 7.82 to 7.84 up to token 225, up to 7.89 on the closing tokens; checked by `check_l8.py` over every token). Figure title: "credit measured against what was expected".
- Section 4: the per-prefix table stated before the step; the first-token step updates one row, so "U and END ... their logits in this row do not move" is true. The std division puts every group on one scale (its bias stays in the aside). DAPO's dynamic sampling (Yu et al. 2025; A7) for all-equal groups. "Sorted out across many answers" shown: pushes from winners and losers cancel on average (R's +1.732 − 0.577).
- Section 6: R1-Zero 77.9% against R1 79.8%: the stages bought readability and generality; the released weights descend from the base through stages 3 and 4, R1-Zero supplied stage 1's data. Reflective words: five to seven times as frequent as at step 200, per training step, while answers grew 28 times.
- Section 7: "82 to 85%" was already on the page; "would learn to mention many numbers" marked as not run.
- Summary: RLOO marked "(aside, section 4)" in the formulas and the table; "compute RLOO by hand" dropped from "You can now".
- `check_l8.py` checks the new numbers (late returns over every token, 6 correct times 10 wrong). Checks: `checkpage.sh` fail=0; `check_l8.py` ok; `ledger.py check` problems 0 (one key renamed to the moved text); `term_order.py` 0 problems (the ratio's definition phrase updated; the DPO aside no longer says "KL" before section 3 defines it); `check_engine.mjs` PASS 42; `check_page.mjs` 350 actions, 0 problems; `check_stages.mjs` 0 problems. Reading 43 min plus 8 in asides and checks (`audit_pages.mjs`; section 3's worked numbers moved into asides); Advanced 55, 68 with its closed blocks.

## Review round 5 (2026-12-16)

Reports in `review/2026-12-16_{coldread,expert}_v5.md` (section 3 at 3, the rest 4 or 5; the expert found no errors). Small, in-place changes:
- Opening: the 4.4% toy "(section 1 builds it)". Section 1: cell names as lesson 0's (column a to d, then row 1 to 4 from the top); the table's point made concrete (raise R as the first token without changing the probabilities after "R"); why a known transition is not searched in training (151,936 branches per token, hundreds deep; best-of-N at answer time, lesson 6).
- Section 2: 80%, 225 of 281, over all ten problems' same-prompt pairs (expert); DPO aside: π_ref e^(r/β) / Z is the exact maximiser of the KL-penalised objective (Rafailov et al. 2023, Eq. 4).
- Section 3: main line names the critic's ideal (the exact value under run 0 after 60 steps, penalties included; 0.05 because its routes succeed 16.5% of the time, `l8_numbers.json` kl_route) and why answer 7's later tokens go down (critic 8.2 to 8.7 against 7.8 delivered); the KL penalty held fixed within one PPO update, so each update sees a fixed reward; β tuned against the reward's scale.
- Section 4: k3 = q − 1 − log q, q = π_ref / π_θ (DeepSeekMath Eq. 4); why 1/|y_i| matters (long wrong answers lose less per token; Dr. GRPO, A7); real runs take several steps per batch, where the clip binds.
- Section 6: expert iteration defined in a clause; the 200,000 non-reasoning samples (writing, factual questions, translation) reused from DeepSeek-V3's SFT data (R1 §2.3.3). The reference reset every 400 steps was already stated, with its source, in the settings aside.
- Section 7: hacking needs no intent.
- `check_l8.py` checks 225 of 281 and the 0.05. Checks: `checkpage.sh` fail=0; `check_l8.py` ok; `ledger.py` problems 0; `term_order.py` 0 problems; `check_engine.mjs` PASS 42; `check_page.mjs` 350 actions, 0 problems; `check_stages.mjs` 0 problems. Reading 45 min plus 9 in asides and checks.

## Review round 6 (final polish, 2026-12-16)

Reports in `review/2026-12-16_{coldread,expert}_v6.md`: sections 1, 5, 7 and the summary at 5; the opening, 2, 4 and 6 at 4; section 3 at 3; the expert found no errors. **The six-round cap is reached with section 3 still at 3**; its remaining LOST ATs go to Khalid's reading. Changes:
- Section 3: the bridge example stands on its own in the main line: "a partly trained route policy (section 4 shows how it was trained)", β = 0.1, the value before the first token as 0.165 success minus about 0.11 expected penalties, about 0.05 (`l8_numbers.json` kl_route: 0.1653, 0.1139, 0.0514), the first token's return 1 − 0.55 = 0.45 and advantage 0.40; the critic spreads credit almost evenly here; answer 7's 7.8 is its score 8.46 minus the penalties still to come.
- Section 2: why the same-prompt 80% is the cleaner number (scores have no fixed zero, so cross-prompt pairs mix offsets; the pooled 85% is rough); the strict checker as the page's working definition of correct, not ground truth; the DPO aside names the Kullback-Leibler divergence with a clause and points to section 3.
- Section 4: why k3 replaces the plain log-ratio (never negative, lower variance as a one-sample KL estimate; Schulman 2020); the DAPO clause shortened; "many real runs take several gradient steps per batch, R1-Zero 16 per rollout; DeepSeekMath took one" (expert, A3).
- Section 1: "not searched in the standard training recipes (some research runs do use tree search in training)" (expert).
- `check_l8.py` recomputes 225 of 281 from `inputs/rollouts_extract.json` and checks the 0.05 arithmetic. Checks: `checkpage.sh` fail=0; `check_l8.py` ok; `ledger.py` problems 0; `term_order.py` 0 problems; `check_engine.mjs` PASS 42; `check_page.mjs` 350 actions, 0 problems; `check_stages.mjs` 0 problems. Reading 45 min plus 9 in asides and checks.
