# Training with a harness: source

`bash build.sh` writes `../index.html` from `parts/` and `build_lesson.py`, which fills the `@@slots@@` from `runs/` and writes `50_js_tg_data.js`. Kind: **lesson** (lesson 20 of the agents course). Plan: `lesson_plan.md` (with the proposal for a small training, not run); terms: `terms.json`; visuals: `viz_ideas.md`; length: `reading_time.json`.

## Built as lesson 20 (2026-12-25)
- **Reading**: `20_read_a` (start, 1, 2), `b` (3 to 5), `c` (6 to 8, summary). Ids and classes `tg-*`; figures `51_js_tg_figs.js`.
- **Advanced**: `30_tab_adv_a` (A1 to A4, ours); `30_tab_adv_z_old` (the older page's whole Reading tab, ids `rs0` to `rs9` kept; CSS scoped to `#t-adv`). Its scripts and the tabs `t-scaf` and `t-env` are unchanged. Corrected in it: the front page's section numbers; four harnesses at 61.9% in FrontierHarness; notes marked "December 2026" on HarnessDev, RRSI and Polar.
- **Counts** (`runs/`): `plan_before_the_runs.md` (written first), `count.py`, `graders.py` (every final state judged three times in the world's sandbox), `groups.py` and `extra.py` (added after the plan, no model; the "ways with one token more" in `out_groups.json` were made before the numbers were known and are not on the page). They read the environment variable `WORLD` (default `../../src/world`) and the records of lesson 0 in `~/kb_data`. `ids.py` belongs to points 5 and 6 of the plan (run on 25 December 2026 on card 1: every recorded prompt again with its seed, no tool carried out; `show_ids.py` writes `out_ids.json`; the raw answers with prompts stay in `~/kb_data/agents/l20/runs`).
- **Checks**: `check_numbers.py`, `check_page.mjs <shots folder>` (the lesson); `check.py`, `check_controls.mjs`, `check_stages.mjs` (the older page, now in Advanced).
- **Wording to keep**: nothing was trained here; the "clean" rules were fixed before the count; 906 of the 3,982 replies behind the 17 are new replies to the recorded texts, not the recorded ones; Polar's table is no test of transfer; Le and others (2609.04518) and the NeurIPS poster are one team's work, and it does not say that most of what was learnt belongs to a harness; the starting value 67.4 of Surge AI is a public report.

### Review, round 1 (`review/2026-12-25_coldread_v1.md`, `..._expert_v1.md`)
- **Section 5**: what training does with one try, in four steps; the term "likelihood", used again in section 6. The division by the spread (GRPO) is in the aside.
- **Section 6**: says that the 3,982 replies are new ones and which token gets the wrong push.
- **Section 4**: one table names the tests (the model's copy, the judge's copy, the hidden test); sections 3 and 7 use these names.
- **Section 7**: both visible judges pay for doing nothing (34 and 28 of 46); what a visible test is still worth (`runs/expert_checks.py`, `out_expert.json`).
- **Section 8**: rewritten on three direct measurements; 2609.04518 and 2610.29458 opened on 25 December 2026. Orchard (A2) is at second hand.

### Review, round 2 (`review/2026-12-25_coldread_v2.md`)
- **Section 5**: the chain starts from section 2's loss: the recorded text is run through the model again, and the loss is multiplied by the try's number. Checked against our GRPO lesson and DeepSeekMath, section 4.1 (at the first change the ratio of new to old likelihood is 1). The likelihood from the moment of drawing is in the aside.
- **Section 6**: the reply shown is now one-day-week, run 1 (same text and tokens as closing-time, run 3): its group is mixed (1, 0, 1, 1, 1), so its number is +0.2; closing-time was solved five times and would get no push.
- **Sections 4 and 7**: the postcard's 46th test followed through the steps; why 34 and 28 (`runs/expert_checks2.py`, `out_expert2.json`).

# The older page: Harnesses for training and evaluation

Notion: https://app.notion.com/p/3f15c17b0d0d815ea579d6c80065aa36 (child of Topic: AI agents). A new page: no old Notion text; the floor is the parent's Reading sections 7 and 8 and its Harness atlas sections "The harness changes the score", "Harnesses for training" and "Self-improving harnesses", which this page links rather than repeats.

## Build
`sh build.sh` writes `../index.html` from `parts/` (01_head, 02_split (the split layout, skill template), 10_header, 20_read_a..i and z = Reading, 21_js_rd_common.js = the skill template (autoplays once in view since 2026-11-06), 25_js_s3.js = the 3D renderer (skill template, unchanged), 40 to 43_js_sc_*.js = the four 3D scenes, 31 and 32 tab HTML and JS, 33_js_traj.js and 34_js_self.js = scripts of the two former tabs whose content now sits in Reading sections 4, 6 and 7, 35_js_read.js = the Reading tab's scripts (after 34 because they reuse its simulator), 36_js_rd_flow.js = the hero and section 8 diagrams, 39 Further reading, 99_js_tabs.js = the skill template, storage key `htrain-tab`). `parts/30_js_data.js` (window.HT) is inserted after link expansion so its text is never rewritten; since 2026-10-24 build.sh also writes every bound number (`<span data-ht>`) into the static text, so the prose reads without scripts and the ledger can find it.

Pipeline (scratch paths are arguments, never stored):
1. `code/gym/`: the environment and harnesses. `tasks.py` (8 bugs, 10 tasks), `hidden/hidden_tests.py` (20 checks), `verify.py` (hidden checks in a fresh `python:3.13-slim` container, `--network none`, workspace read-only; fail-to-pass and pass-to-pass computed by running the checks on each buggy repository: `meta.json` from `selftest.py`), `env.py` (per-rollout container), `harnesses.py` (bash, tools, plain), `rollout_local.py` (our loop, mlx_lm.server), `rollout_sdk.py` (Claude Agent SDK, our prompt and tools as an in-process MCP server, built-in tools off), `rollout_cc.py` (claude -p), `drive_*.sh`.
2. `python3 redact.py RAW_RUN_DIR code/gym` writes `recordings/*.jsonl` (schema "htrain/1", rules in its docstring) and `inputs/redaction.json`.
3. `python3 mask.py RAW_RUN_DIR inputs/mask.json <labels>` (run with the MLX env's Python, which has transformers 5.18.0 and the Qwen3-4B-Instruct-2507-4bit tokenizer in the Hugging Face cache): loss-mask classes per token, checked against the server's counts.
4. `python3 extract.py` builds `parts/30_js_data.js` and `inputs/stats.json`.
5. `python3 check.py` re-derives the data and the quoted facts and scans for private strings and em-dashes.

## Recordings (6 October 2026)
- Local model: mlx-community/Qwen3-4B-Instruct-2507-4bit (snapshot 50d4277) on mlx_lm.server 0.32.0 / mlx 0.32.3, Apple M1 Pro 16 GB, temperature 0.7, top-p 0.8, max 768 tokens per reply, 16 calls max; 4 rollouts per task and harness (bash, tools, plain).
- Claude Haiku 4.5 (claude-haiku-4-5-20251001) on the subscription: harnesses bash, tools, plain through claude-agent-sdk 0.2.163 (bundled Claude Code 2.1.286), and Claude Code 2.1.290 itself (`claude -p --tools Read,Edit,Write,Bash,Grep,Glob --permission-mode acceptEdits --allowedTools "Bash(python3:*)" ...`, `--setting-sources project --strict-mcp-config`, `--append-system-prompt "Never use the em-dash character."`); 3 rollouts per task and harness. Our harness prompts also ask for no em-dashes (both models). Remaining em-dashes in model text were replaced with ", " (count in `inputs/redaction.json`).
- Rollouts that failed for infrastructure reasons (the shared local server died) were rerun and are not in the data.
- Claude Code rollouts run commands on the host (its own Bash) in the workspace; every other rollout runs commands in its container. The verifier always runs in a fresh container.
- Timing of containers: `inputs/timing.json`.

## Sources
Paper facts come from this knowledge base's paper pages (`inputs/papers.json`, read 2026-10-06 from their "How much to believe" sections and corrections); framework facts from each project's README/docs, GitHub releases and PyPI on 2026-10-06 (`inputs/frameworks.json`); GRPO, Dr. GRPO, DAPO, RLOO, Search-R1, DeepSWE, Polar, LEGO-RL, verl, SkyRL, SWE-Gym, SWE-smith, Nebius datasets, OpenAI fine-tuning format and spec, transformers v5.18.0, TRL, LLaMA-Factory: links inline on the page, read 2026-10-06.

## Departures from the method
- Four data tabs rather than one: each holds a different kind of evidence (an experiment, an environment, a data pipeline, a literature comparison plus simulator).
- The search animation is a labelled simulation (no model); its start rate is the local model's measured overall rate.
- Page size is over 300 KB because every rollout's summary and the first rollout of each cell are embedded; all rollouts are in `recordings/`.

## The 2026-10-24 rebuild to the teaching contract
- **Top**: the core sentence (the harness is also the ruler and the gym), a static hero (`36_js_rd_flow.js`: one episode, task, policy, harness, sandbox, verifier, reward, drawn at the measured width as one row or a snake, the harness highlighted) with four cards for its uses (ruler, gym, dataset, search), the setup in one paragraph, the findings box, "You need" and new terms.
- **Tabs folded into Reading**: Rollout to dataset (format viewer and SFT funnel inline in section 6, redaction counts and every group's advantages in closed blocks in sections 6 and 4) and Self-improvement (the simulator sliders in a closed block under the section 7 animation, the full paper and environment comparisons in a closed block). Both explained one mechanism each. Scaffold experiment (a dataset view used by sections 1, 3, 4) and Environment lab (an explorer used by sections 2 and 3) stay.
- **New visual**: section 8's fleet diagram, the hero's six parts as services with their published sizes (DSec, DeepSWE; 64 problems x 8 rollouts = 512 containers per step, derived).
- **Owned elsewhere, now linked**: the GRPO worked arithmetic (+1.73 / -0.58, the 1, 1, 1, 0 drill, Dr. GRPO's numbers) is RL for LLMs' (sections 3 and 7); reward hacking in general is Reward Hacking's (the three published agent cases stay here in a closed block because the owner does not carry two of them).
- **Stale pointers fixed** (ids checked in pages.json): RL for LLMs section 8 (no Rollout mismatch tab), section 5 and its Real rollouts tab (no Verifier gallery), section 3 (group widget), section 12 (sync and async); Context engineering section 4 (no Compaction lab); Building a harness section 1 (no "Tool call, token by token" tab); Personal agents section 8 (Hermes trajectories).
- **No autoplay**: `21_js_rd_common.js` and `99_js_tabs.js` are the skill templates; `check_controls.mjs` steps every control at 390 dark and 920 light and confirms nothing plays by itself under normal and reduced motion.
- **Moved to closed blocks**: the docker command and published task sources, the reward-hacking cases, the verl, SkyRL and Polar quotes, public trajectory sets, the frameworks table, mistakes (a checklist) and interview rehearsal.
- **Measurement artefacts trimmed**: the group selector's option labels (counted as words) were shortened; the token view shows the end of the rollout inline (the template's insertion) and the whole rollout in a closed block.
- **No photo**: the page is about software mechanisms; no physical object or canonical figure would teach more than the diagrams.

## Length judgement
| | Before (audit 2026-10-23) | After (2026-10-24) |
|---|---|---|
| Reading, core (230 words a minute, `html_utils/audit_pages.mjs`) | 40 min | 30 min |
| Reading, closed details | 3 min | 16 min |
| Other tabs, core (excluding Further reading) | 20.5 min (four tabs) | 9.7 min (two tabs) |
| Visuals drawn in Reading (svg) | 3 | 5 (hero, environment stepper, groups stepper, search chart, fleet diagram), plus HTML bar charts, the token view, the format viewer and the funnel |

Why 30 minutes is right: the page teaches five mechanisms on its own evidence (scaffold sensitivity, the environment and verifier, rewards and flat groups, loss masks and token-in token-out, the winner's curse in harness search) plus how they look at scale; about a sixth of the core words are tables and captions drawn from the 240 recordings. What made it long (restated GRPO arithmetic, reward-hacking cases, quotes, mistakes, interview answers, full comparison tables) is now linked or closed.

## Knowledge ledger (`ledger.json`; `python3 html_utils/ledger.py check`: problems 0)
350 units: core 247, depth 71, fat 22, owned 10 (all RL for LLMs: the GRPO arithmetic and the baseline). 332 drafted by `ledger.py init`; 18 added by hand for script-rendered visuals and tables and for the new hero, core sentence and fleet diagram.

## Update pass 2026-10-26 (update-kb)
Core 30.3 to 32.6 min (header 33; the closed-details figure, 16, was left as computed before: the audit now reads 24.5 because it counts widget tables in closed blocks). Integrated: harness rankings change across models (arXiv 2610.32483, owned by Other coding harnesses) and state that cannot be re-observed, with the ARC-AGI-3 gap decomposition (arXiv 2610.26632), in section 1; "Can the weights absorb the harness?" (arXiv 2610.27157, the scaffold separation result) as point 5 of section 6; the ARC-AGI-3 self-revision study (arXiv 2610.30499) in section 7. The scaffold paper links to its KB paper page; its figures follow that page's corrections (43.6% is the 85-call tree, which has no student; best student 35.8%; LoRA rank 16 to 64 +1.8, full fine-tuning +2.2; the 4B student's lead is within noise; the theorem covers logarithmic chains of thought only).

**Contract pass 2026-10-26** (after the routine audit): item 5 of the trajectories section ("Can the weights absorb the harness?") no longer retells the Scaffolds paper (theorem, complexity classes, five numbers): it states the result with its scope in two sentences and links the paper page, which owns the method, numbers and evidence (OWNERS.md, Reference). Ledger: unit 355 and two new units are `owned:whats_new/papers/scaffold_computational_separations`. Header 32 min, plus 24 in closed details (measured 7,360 and 5,624 words at 230 a minute; the old "plus 16" was stale before the run).

2026-10-26 (final follow-up sweep): section 4's EnvHarness band corrected against the paper page's Table 8 check (0.4 to 0.6 is SWE-bench's acceptance rule only; ALFWorld asks for +0.2; the rest is designer judgement); section 7 adds the prior searches SoL-Pi cites (Meta-Harness, Recursive Harness Self-Improvement, Wang et al. 2026's held-out overfitting).

## 2026-10-26 absorb
The DSec answer-key case (ioctl around AppArmor) is owned by Reward Hacking section 4; the depth bullet keeps one sentence plus a link (ledger 106, 107 owned there).

## The 2026-11-06 pass: split layout, 3D stages (renderer v2), explained and autoplaying animations
- **Templates**: `02_split.html` (after `01_head.html` in `build.sh`), `25_js_s3.js` (v2, unchanged), `21_js_rd_common.js` and `99_js_tabs.js` (key `htrain-tab`) copied from the skill.
- **Four 3D stages**, one scene file each, every one with an `ol.sx` step list (one item per step) on the left:
  - Fig. 1 (`40_js_sc_hero.js`, 6 steps, replaces the static hero SVG, its four use cards and the section 2 environment stepper): the recorded rollout sdk-haiku_bash_T01_r1 (Haiku 4.5, bash only, T01). Reset (task copied into a fresh container), calls 1 to 5 and 6 to 8 (actions and observations flowing model, harness, container; the trajectory stack growing one slab per event; tokens read per call from the recording), stop (17 events, 25,604 input tokens), the verifier (20 check tiles from `res`, visible low and held-out tall; camera close), then the four uses fed from the trajectory. The real commands are in the step text.
  - Fig. 2 (`41_js_sc_scaf.js`, 5 steps, replaces the HTML success bars): all 240 rollouts as blocks on one plate per model and harness (height and colour = hidden pass, visible only, fail); camera on 4B bash, then 4B file tools, then Haiku; Haiku's input tokens per rollout as glass columns with flows. Section 1's "What moved" paragraphs became its steps (their `data-ht` numbers kept).
  - Fig. 3 (`42_js_sc_grp.js`, 5 steps, replaces the 2D group stepper): the 70 groups as a bar field (flat groups grey), pass/fail then partial; then the chosen group large in front: rewards, the mean as a glass plane, signed advantages on a plinth (GRPO, Dr. GRPO or RLOO), tokens streaming into the policy plate. The group chooser and the reward and normaliser chips stay (now `s3chips`) and move the stage to step 3; a choice stops autoplay. The "No disagreement, no signal" numbers moved into steps 1 and 2.
  - Fig. 4 (`43_js_sc_ds.js`, 5 steps, replaces the HTML funnel): 120 rollouts per model (rows tasks, columns harness and repeat) through filter A, filter B, one per distinct fix and the cap of 3; kept trajectories stream into a dataset stack. The model chips are a mode toggle (restart and replay).
- **2D, explained**: Fig. 5 (the harness search) is `RD.anim` with four explained stretches (start, round 1, rounds 2 to 10, the guarded rule) instead of eleven frames and a before/after toggle; its caption carousel was removed (the step list carries it) and both rules share the greedy run's axis. The numbers in its steps are the page's own seeded simulation, checked by `check_stages.mjs`. The simulator sliders stay a closed widget below it.
- **Kept 2D, and why**: search curves (lines over rounds), the fleet diagram (flat structure), the token view and format viewer (text), every table, the Scaffold experiment bars and grid, the Environment lab.
- **Split layout**: Reading top (Fig. 1), 1 (the experiment box and Fig. 2 steps), 4 (lead, chooser, Fig. 3 steps), 5 (token view on the right), 6 twice (format viewer; Fig. 4), 7 (Fig. 5, `s3stick`), 8 (fleet diagram). Full width: 2 and 3 (tables), the setup, findings, You need and terms, every table, closed block and Depth. Scaffold experiment tab: the design notes beside the success bars; Environment lab: the verifier widget's choices beside its result. Further reading unchanged.
- **Checks**: `check_stages.mjs` (adapted from Building a harness): every stage and Fig. 5 play when scrolled into view at 1400, 920 and 390 px, step to the end with one list item per step (Fig. 4 in both models), flows stop off screen, nothing moves under reduced motion, splits are two columns at 1400 in all three tabs, Fig. 5's step numbers equal the simulation; mid-step screenshots to the folder given. `check_controls.mjs`: the never-autoplay assertion is inverted (every animation plays in view; nothing moves under reduced motion), and it clears the remembered tab first. `check.py`: the login-name scan is case-sensitive, and the numbers written in the Fig. 1, 3 and 4 step lists are re-derived from the data. The Scaffold experiment tab now rounds half to even like `extract.py` (it printed 53% where the prose says 52% for 0.525).
- **Length**: Reading core 32.5 min (7,468 words) before, 35.8 (8,223) after; closed details 24.4 min, unchanged; Scaffold experiment 5.6, Environment lab 4.1, Further reading 2.9, unchanged. Header now 36 plus 24. The growth is the five step lists (25 items) that now explain each figure step by step, including the real commands of the hero rollout; the hero caption and cards, the "What moved" paragraphs, the funnel caption and the search caption were cut against them. Ledger: 13 units re-keyed to the new wording, two headings ("What moved, for ...") relabelled fat; 358 units, core 250, depth 69, fat 24, owned 15, problems 0.
