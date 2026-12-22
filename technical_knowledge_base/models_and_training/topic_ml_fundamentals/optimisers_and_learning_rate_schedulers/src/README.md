Lesson 9 of the ML fundamentals course (course plan: `../../src/course.md`).

## Rebuilt as lesson 9 (2026-12-16 course)
- **Why** (written 2026-12-22): the old Reading was a reference for someone who already trains models. The lesson starts from lesson 7's network, which plain steps almost never train in four passes and Adam always does, and builds each tool from that failure. Plan: `lesson_plan.md`.
- **Reading time**: 35 min core and 5 closed now (30 and 4 before review round 1; 34 and 14 before the course). Advanced about 35 and 14 closed.
- **Moved**: the old Reading whole to the Advanced tab with its ids (`parts/30_tab_adv_a` to `_e`): the idea is A0, old sections 1 to 9 are A1 to A9. A link to any id opens its tab (`99_js_tabs.js`). The Optimiser race keeps its tab and id.
- **Corrected in the old text**: the shapes in the Muon and SOAP example (a table of 2,048 x 7,168), Wen et al. to their October 2026 version (ten optimisers, gains of 1.3 to 1.4 at 0.1B), saddle points now sourced to Lee et al. 2016, L2 against decoupled decay for plain SGD, Muon in `torch.optim` and in DeepSeek-V4, RAdam's wording.
- **New files**: `compute.py` (every number of the lesson: `out/*.json`, `parts/22_js_op_data.js`; 8 starts on each of 4 inboxes per cell), `build_it.py` (the printed code), `page_text.py`, `terms.json`, `parts/03_op_css.html`, `parts/20_read_a` to `_d` and `_z`, `parts/23_js_op_figs.js`, `check_numbers.py`, `check_lesson.mjs`.
- **Luck is part of the puzzle**: of 224 four-pass runs with plain steps from PyTorch's start, 2 learned (one at step size 1, one at 3); at step size 1, 20 of 32 after ten passes and 26 after twenty.
- **Step sizes are chosen on validation messages** (a fifth of the training customers), so the best one in a table is not always the lowest point of the held-out curve.
- **Ledger**: units re-keyed where the corrections touched them, 20 added for the lesson: 373 units, core 254, depth 96, fat 23, problems 0.
- **Review round 1** (newcomer and expert, 2026-12-22; new runs: `compute.py round1`, also `hand` and `batch`): the loss and its curvatures in section 1; momentum on the same two weights (87 steps instead of 231), which settles the clash with Math lesson 10; Adam on some tables only; the pace of the tables later in the run; one rule for pair counts (completed in round 4); four further inboxes; the noise column measured from PyTorch's start (it was He's); where Muon's two patterns and the ½ come from.
- **Review round 2** (2026-12-22): section 8 shows first why a weak pattern counts (two units, three steps), then the arithmetic; Muon run in the puzzle's network (that comparison was not fair and is replaced, see round 3). Section 2 uses the sum only, as Math lesson 10 and PyTorch do. Corrected: Adam's equal pace does last (the first measurement counted weights without a slope, which only move by what is left in *m*).
- **Review round 3** (2026-12-22): Muon compared after an equal search (`compute.py muon`: Muon with AdamW against AdamW with two step sizes, 21 pairs each, chosen on inboxes 0 to 3, judged on 4 to 11): 0.287 against 0.292 from PyTorch's start (43 of 64 pairs, 6 of 8 inboxes), 0.294 against 0.296 from He's (38 of 64, a tie). Most of the earlier gain was the second step size. Section 8 has a table for the two strengths; warmup has one verdict; the pace of the tables, training some tables only, and what we looked for behind warmup are in Advanced, A2.
- **Review round 4** (2026-12-22): section 8 in a new order (what Adam loses, how Muon keeps it, only then the three steps, then what is open), and its figure shows the two patterns above the three rules. "Clear" now means at least 22 of 32 pairs and the same direction on every inbox (runs on one inbox are not independent), so Muon's result from PyTorch's start is "probably a small gain" (six of eight inboxes).
- **Review round 5 and polish** (2026-12-22): section 8 shows where the split comes from and states both conditions of the singular value decomposition (right angles between the lists, along the rows and down the columns); its end gives the answer first. Section 6's rule for Adam in small steps.
- **Rounds 5 and 6** (2026-12-22): passed (section 8 at 4, section 6 at 4, the summary at 5); last wording: what weight decay can do, why a weak pattern is lifted, whose gain the 1.3 to 1.4 is.
- **Open: why warmup helps.** The first version said that full first steps make the messages alike. Followed to the end, runs that learn collapse early too, and failed runs collapse for good only later (table in Advanced, A2). The benefit itself is real: 11 to 24 of 32, and 15 to 21 on four further inboxes.
- **Checks** (repository root): `python3 html_utils/term_order.py <page>`; `CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=3 ~/kb_data/mlf/venv/bin/python -B <page>/src/check_numbers.py`; `node <page>/src/check_lesson.mjs [shots]`; `check_stages.mjs` and `checks/check_controls.mjs` (the older figures, now on Advanced); `node html_utils/verify_layout.mjs <page folder> <out>` (its two kinds of finding here are not faults: the race is a full-width tool, and the buddy cannot fetch its index from a file).

## The page before the course
Source of the interactive HTML on the Notion page "Optimisers and learning-rate schedulers" (child of Topic: ml-fundamentals; storage key `optim-tab`).

Build: `sh build.sh` writes `../index.html` from `parts/` (01 head, 02 css, 02 split, 10 header, `20_read_*.html` a to e, 35 race tab, 39 Further reading, then every JS part in order, 99 tabs last). The header's reading time is measured with `html_utils/audit_pages.mjs` and written into `10_header.html` by hand.

Generated parts: `parts/31_js_race_lr.js` (node checks/tune.mjs), `parts/41_js_mem_data.js` (python3 recompute.py), `parts/45_js_ns_0data.js` (python3 ns_data.py, from `inputs/root_gradient_sv.json`: the 32 singular values of the parent page's real 64 x 176 gradient, extracted from the built root page).

Checks (run from src/):
- `node checks/dump_js.mjs` then `OMP_NUM_THREADS=2 uv run --with torch --with numpy --with lion-pytorch --with schedulefree python checks/torch_ref.py`: every optimiser against PyTorch references (soap_ref.py is soap.py from github.com/nikhilvyas/SOAP with its eigenbasis in float64).
- `OMP_NUM_THREADS=2 uv run --with torch --with numpy --with schedulefree python checks/nqm_check.py`: the noisy-quadratic recursions against 4,000 seeded runs.
- `OMP_NUM_THREADS=2 uv run --with torch --with numpy python checks/sched_check.py`: schedule sparklines against torch.optim.lr_scheduler.
- `node checks/race_facts.mjs`: numbers the text quotes from the race. `python3 recompute.py`, `python3 ns_data.py`: every derived number.
- `node checks/check_controls.mjs`: clicks every control at 390 dark and 920 light, and fails if any step animation has moved before the reader acts.
- `python3 ../../../../../html_utils/ledger.py check <page>` (from the repo root: `python3 html_utils/ledger.py check technical_knowledge_base/models_and_training/topic_ml_fundamentals/optimisers_and_learning_rate_schedulers`).

## The 2026-10-24 rebuild to the teaching contract: what changed and why
- **Top**: the core idea in one sentence, a static hero (gradient, smooth, reshape, schedule, apply, with the state each box keeps; `22_js_rd_hero.js`), "You need", new terms, the dated takeaway. The old "In one screen" table is a closed reference block.
- **The race's results moved inline beside the claims they prove** (`47_js_mini.js`, the race's own engine and tuned rates; replaced on 2026-11-06 by the stages `61_js_sc_mom.js`, `62_js_sc_ad.js`, `65_js_sc_nz.js`): SGD against momentum and Nesterov on the ravine (section 1); the same five optimisers on the axis-aligned and the rotated ravine, a before/after (section 2, the diagonal limit); Adam and Nesterov on the noisy ravine under constant, cosine and WSD, a before/after (section 7). The prose that used to describe these in words became captions. The Optimiser race tab stays: it is the tool the whole page draws on (13 rules, 5 surfaces).
- **Mechanisms that had no visual got one**: Muon's five Newton-Schulz iterations as a stepper on the parent's real gradient (`46_js_ns.js`, replaced on 2026-11-06 by the stage `64_js_sc_ns.js`; this page owns Muon, key 3.4445; the parent's copy should become a link); L2-in-Adam against AdamW as a static derived chart of shrink per step against gradient noise (`48_js_wd.js`; the step animation of both is owned by Regularisation, section 3, and linked); the critical-batch trade-off with one slider (`49_js_batch.js`).
- **New section 6, batch size and the learning rate** (owned here per OWNERS.md and absent before): McCandlish et al.'s equations 2.11 and 2.12, Goyal et al.'s linear rule with gradual warmup, Malladi et al.'s square-root rule with its beta and epsilon rescaling. Verbatim extracts added to `inputs/extracts.txt`.
- **Into closed blocks**: the landscape vocabulary, the AdaGrad/RMSProp/AdaDelta lineage and beta2/epsilon practice, Newton and Shampoo's exponent, the memory counting rules, Muon's records and implementations, Lion's reported gains, the uncorrected-step numbers, the toy's method, cooldown length and final-rate evidence, schedule-free practice, WSM's results, eight more schedule shapes, the real-runs table, the annealing vocabulary (linked to Pretraining, which owns the anneal phase in practice), the mistakes as one checklist.
- **No autoplay**: `21_js_rd_common.js` and `99_js_tabs.js` are the skill templates; the endpoints and race controls no longer start playing on a mode switch.
- Corrections boxes kept visible.

## Length judgement
| | Before (2026-10-23 audit) | After |
|---|---|---|
| Reading, core (230 wpm) | 35.0 min | 28.8 min |
| Reading, closed details | 1.5 min | 13.6 min |
| Optimiser race | 3.7 min | 3.7 min |
| Visuals drawn in Reading | 2 | 9 |
Why about 29 minutes is right: the page teaches nine mechanisms (momentum, adaptive scaling and bias correction, decoupled decay, matrix preconditioning and state memory, orthogonalisation, sign updates, batch scaling, schedule shapes and their optionality, decay-free methods) plus the evidence table; it gained a whole owned section (batch size) and six visuals whose captions carry what prose used to describe, while lineage, provenance, reference tables and the mistakes list moved to closed blocks. Every core ledger unit is needed to understand one of these mechanisms.

## Knowledge ledger (`ledger.json`, problems 0)
347 units: core 230, depth 96, fat 21. 335 drafted by `ledger.py init` from the old page; 12 added by hand (script-rendered tables and the new batch, Muon, decay and sparse-step units). Fat units carry a `note` (navigation, citation fragments, transition sentences, pointers to parent visuals now replaced here).

## Departures
No real-model data beyond configs and one real gradient's singular values: the subject is update rules, so the "real data" is exactness (every rule checked against PyTorch). No photo: a mechanism page with nothing physical to show. The anneal-phase practice (data switch, microanneals) is owned by Pretraining and linked.

- 2026-10-24, topic close: the root card no longer describes the retired update-geometry and schedule widgets (Muon's Newton-Schulz now lives only in section 4 here); times set to headers. Ledger units 13 and 295 re-keyed, 300 to 307 keys without the old times.

2026-10-26 (final follow-up sweep): section 4 adds one line on Kimi K3's Per-Head Muon, linking the Kimi page that owns it.

2026-10-26 (final follow-up sweep, second batch): the "You need" pointer to Calculus and optimisation names its sections 4 (momentum's rate, 0.519 on diag(1, 10)), 10 (noise floor) and 11 (edge of stability).

## 2026-11-10: the split layout and six 3D stages (renderer v2)
The 2026-11-06 rollout (briefs `rebuild-page.md` and the layout-rollout brief (retired; in git history)). Templates copied unchanged: `02_split.html` (after `02_css.html` in `build.sh`), `25_js_s3.js`, `21_js_rd_common.js`, `99_js_tabs.js` (key `optim-tab`). The three inline mini-races (`47_js_mini.js`) and the Newton-Schulz stepper (`46_js_ns.js`) were replaced by stages and deleted; the endpoints animation in `44_js_end.js` became Fig. 6 (the part now only computes `END_RES` and writes the endpoint table). The bias-correction card (40 steps, two modes) and the race (100 frames) are long replays whose outcome is the point, so they are widgets (`auto:false`): no autoplay, no step list, opening on step 12 and on the last frame.

Stages (all data from the page's own engines; none invented):
- `60_js_sc_surf.js`: shared helper; a race surface as a mesh (height log10(1 + loss)) and runs of `OPTE` at `RACE_LR` as balls with trails.
- Fig. 1 `61_js_sc_mom.js`: SGD, momentum, Nesterov on the axis-aligned ravine; momentum's step along the floor against each gradient, close up.
- Fig. 2 `62_js_sc_ad.js`: per-coordinate steps (|g| and |step|/eta as columns per parameter), AdaGrad, RMSProp, Adam on both ravines, Shampoo's accumulated H^(-1/2) as a cross.
- Fig. 3 `63_js_sc_pre.js`: state to scale beside one Kimi K2 expert matrix (shape from `MEM_MODELS`): Adam, Muon, Adafactor, Shampoo's factors, SOAP's eigenbases.
- Fig. 4 `64_js_sc_ns.js`: the 32 real singular values through five Newton-Schulz maps (`NS_SV`), with the scalar map on a plate.
- Fig. 5 `65_js_sc_nz.js`: Adam and Nesterov on the noisy ravine under constant, cosine and WSD, the last 60 positions as a cloud; 20-seed averages computed as `checks/race_facts.mjs` does.
- Fig. 6 `66_js_sc_en.js`: three endpoints under cosine, WSD and schedule-free as rate curtains, then the expected losses (`END_RES`).

| Tab | Section | Layout | Visual | Step list |
|---|---|---|---|---|
| Reading | The idea | split | hero, 2D static | no |
| Reading | 1 Momentum | split | 3D Fig. 1 (replaces mini-race m1) | yes, 5 |
| Reading | 2 Adam and the diagonal limit | split | 3D Fig. 2 (replaces m2) | yes, 6 |
| Reading | 2 Bias correction, warmup | split | 2D widget | no |
| Reading | 2 AdamW | split | 2D static derived chart | no |
| Reading | 3 Beyond the diagonal | split | 3D Fig. 3 (new) | yes, 6 |
| Reading | 3 What the state costs | split | 2D table widget | no |
| Reading | 4 Muon | split | 3D Fig. 4 (replaces the 2D stepper) | yes, 5 |
| Reading | 4 Lion, 5 Evidence | full width | none / table | no |
| Reading | 6 Batch size | split | 2D slider widget | no |
| Reading | 7 Schedules, noise floor | split | 3D Fig. 5 (replaces m3) | yes, 4 |
| Reading | 7 Schedule table | full width | sparklines table | no |
| Reading | 7 Three endpoints | split | 3D Fig. 6 (replaces the 2D animation) | yes, 4 |
| Reading | 7 compare, 8, 9 | full width | none | no |
| Optimiser race | | full width (a tool used across the page) | 2D widget | no |
| Further reading | | unchanged | | |

Kept 2D: the hero (a flow of boxes reads flat), the bias-correction lanes and curve, the decay ratio on a log axis, the memory table, the critical-batch curve and the sparklines (curves and tables), the evidence table, the race (a reader-driven tool on contour maps).

Checks: `node src/check_stages.mjs <shots dir>` (from the repo root): every stage plays on view, steps to its last step with one list item per step, stops off screen, never moves under reduced motion; the widgets never move by themselves; the static step-list numbers equal the scenes' computed values, and several are recomputed independently (race_facts.json, NS_SV, the SOAP counting rule, the endpoint costs). `checks/check_controls.mjs` now checks the widgets stay where they open instead of the old never-autoplay rule.

Length: Reading core 29.1 to 33.3 min (230 wpm), closed 13.6 min (unchanged), race 3.7 min. The growth is the six step lists, which carry what the old captions and legend tables carried plus the mechanism each step shows (momentum's 9.8 times step along the floor, Adam's first step straight across the rotated valley, SOAP's 9.57 values per weight on one matrix); the duplicate provenance captions were cut to one line each. Ledger: 352 units (core 234, depth 96, fat 22), problems 0; five units added for the stages' new facts; one unit (the old endpoints play instructions) became fat; 22 Further-reading keys that contained minutes were re-keyed to the words after the time.
