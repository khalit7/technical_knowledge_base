# Topic: agentic-harnesses, page source

Build: `sh build.sh` assembles `../index.html` from `parts/`. Each tab keeps its own notes: `read/README.md` (Reading and Further reading), `loop/README.md` (Loop lab), `trace/README.md` (Trace and context lab), `atlas/README.md` (Harness atlas). The knowledge ledger is `ledger.json` (`python3 html_utils/ledger.py check <page>` from the repo root).

Checks, from the repo root unless noted:
- `sh html_utils/checkpage.sh technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses`
- `node technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/src/check_stages.mjs [shot folder outside the repo]` (stages, animations, the widget, splits, reduced motion)
- in `src/`: `python3 read/check_read.py`, `python3 loop/check_numbers.py`, `python3 trace/check_prose.py`, `python3 atlas/check_prose.py`, `node atlas/check_ui.mjs <absolute path of index.html> <shot folder>`

## Rebuilt as lesson 0 (2026-12-25, the agents course)
Why: the topic is now taught from zero as a course of 21 lessons and a last page. This page opens it with the question "What does a model need before it can act?" on the course's running world (finch on kiosk, `world/`), and owns the course list. Plan: `lesson_plan.md`.

- **Reading** (`parts/20_read_a.html` to `_c.html`, `29_js_l0.js`, `lesson0/`): eight core ideas, 24 min plus 5 in closed asides after the first review (5,536 and 1,055 words, `html_utils/audit_pages.mjs`; the old Reading tab was 24 plus 3).
- **Advanced** (`parts/30_tab_adv_*.html`): the old Reading tab whole, every id kept, sections named A1 to A8. Changed in it: the ReAct box (it did not beat reasoning alone on HotpotQA, and "every loop descends from it" had no source), a dated note on window sizes, and the cards of the child pages (A8), which the course list and Further reading replace. Its figures now register for `t-adv` (`21_js_rd_common.js` is the tab-aware version).
- **Addresses**: `99_js_tabs.js` opens the tab that holds any `#id`, so `#rd-s4` still lands. `lesson0/old_ids.txt` lists the 150 ids of the page before.
- **Loop lab, Trace and context lab, Harness atlas**: untouched; the course's last page takes them.
- **`lesson0/`**: `count.py` (counts and quotations from the world's records, no model called; writes `out/l0.json`), `loop.py` (the printed loop, run on the recorded replies), `told.py` (what the model is told about the tools, by its own chat template), `make_static.mjs` (run by `build.sh`: exchanges, bars and course list as HTML), `course.json` (when a lesson publishes, add it under "published"), `check_lesson.py`, `check_figs.mjs`.
- **Rounding**: every share is rounded once, from its count: 31 of 230 is 13%, 108 is 47%, and the gain, 77 of 230, is 33 points (range 23 to 44), although 47 minus 13 is 34; so the page gives the counts beside it.
- **Ledger**: 746 units, core 343, depth 245, owned 79, fat 79 (28 new core units; the 128 old Reading core units are depth now; no unit newly fat).
- Checks: `python3 -B src/lesson0/check_lesson.py`, `node src/lesson0/check_figs.mjs <folder>`, `node src/check_stages.mjs`, `python3 src/read/check_read.py`, `python3 html_utils/term_order.py <page>`.

## Review (2026-12-25, lesson 0, round 1)
Reports: `review/2026-12-25_{coldread,checker,expert}_v1.md`. Every number was counted again from the records (`lesson0/count.py`).

Changed:
- **Steps and prompts** (sections 3 and 7): our standing text names the steps and RULES.md; the page now says what the model chose, and that both agents had the same text.
- **What was pasted** (1, 6): kiosk's code without its tests. The aside's best case now includes the cut-off replies: 94 of 230, 41%.
- **The printed loop** carries out all calls of a reply, as finch does, and the page names the two things it lacks.
- **One call**: its price is left out, because it mixed tries that saw the result with tries that did not.
- **Endings** (8): one table, 165 + 47 + 14 + 4 = 230 with 101 + 6 + 1 + 0 = 108 solved. Two cut-off replies ended exactly at 32,768 tokens and count as a full window. The map gives the base in each row.
- **Tests altered unasked**: 2 (april-journal 2, drawer-cents 3), not 17; the others only add tests or were told to change them.
- **Advanced**: ReAct against each baseline; HarnessTax from the December paper (A7), the September figures stay in the atlas.
- **For the newcomer**: the real text about one tool (2), what the 595 tokens are (4), the range told as "work out the gain again" (6), the first sentence of section 8, the 15 files (1), finch as harness plus model throughout.
- **Section 9** is marked as advice and cites its source. Section 7's advice now fits its caveat. Title: "Topic: AI agents".

Answered, not changed: how a call is found when it is slightly wrong (lesson 1), what stops a loop well (2), what happens when the window is full (7), waiting for a person (10 and 14), prices in money (6). Names of coming lessons are explained by their question in the course list.

## Review (2026-12-25, lesson 0, round 2)
Reports: `review/2026-12-25_{coldread,checker,expert}_v2.md`. Every section got a 4 or 5; the expert cleared the page after three sentences.

Changed: the sum behind shares of 1, 2 and 4, and where the reply shows its mistake (8); "nearly the same tools" (7); why drawing our own tasks again says something, each with its five tries, and that cached tokens cost less (6); the 8 tokens of marks at each step, and which parts belong to the harness (4); two labels in the card, and "the model's makers supply this form" instead of an unsourced sentence on training (2); how the replies were judged (1); wrong arguments among what the printed loop lacks (3); an error is no longer called a limit (5); gains, not counts, in the term list. `lesson0/course.json`: nothing is "published" yet.

## 2026-11-06: split layout, 3D stages (renderer v2), explained and autoplaying animations (layout rollout)
Method: `.claude/skills/explainer-page/orchestration/briefs/rebuild-page.md`, after the eight children were done. Copied unchanged from the templates: `parts/02_split.html` (in `build.sh` after `01_head.html`), `parts/25_js_s3.js` (renderer v2), `parts/21_js_rd_common.js`, `parts/05z_errbox.js.html`, `parts/99_js_tabs.js` (key `ah-tab`). `parts/24_js_labanim.js` is the agentic-frameworks root's lab controller (RD.anim plus the tab it redraws in and `data-playing`); the Loop lab's `LP.anim` and the Trace lab's `TRC.anim` now call it, so both labs follow the motion rules.

**Reading tab.**
- *One screen*: the 2D hero (seven boxes drawn at the measured width) became the 3D stage `stg-hero` (`26_js_sc_hero.js`, Fig. 1): the request stack (system prompt, tools, memory files, history), the model, the parsed tool call, the permission gate, the tool inside its sandbox, the result streaming back into the history, the stop rule; flows on each path. A map, not a measurement. Its seven-item step list `sx-hero` carries each step's section and owner page, as the old box labels did. The running example, new terms and the parts table follow full width (`rd-s0b`).
- *1 The loop*: split, the replay card on the right. The loop's 14 frames play in seven explained stretches (the long-replay rule: enter; calls 1 to 6; call 7's error; call 8's two failures; the two edits; the passing run; the end), one item each in `sx-c1`; stepping forward plays a stretch's calls one by one. The one-call mode has its own three-item list `sx-c1b`. The per-step caption is gone (the step lists carry it; the counters show the current call's cache read, write and fresh tokens), and the "What the replay shows" paragraph shrank to two sentences because the lists now hold its numbers.
- *3 Context*: new stage `stg-ctx` (`27_js_sc_ctx.js`, Fig. 2), driven by the page's recordings (`window.TRC`: ctx_none 6,653, ctx_six 13,219, ctx_default 21,140, md_haiku_1 minus std_haiku_1 = 184; `window.AHREAD.cc`: the replayed run's 12 calls): call 1 built slab by slab, then all 12 calls as columns, recoloured by cache read, write and fresh, then morphed into billed units. The caching numbers moved from the paragraph into steps 5 and 6.
- *5 Safety*: new stage `stg-safe` (`28_js_sc_safe.js`, Fig. 3): gate, sandbox, disposable machine, egress proxy with credentials outside, then the lethal trifecta with the way out cut. A map; the four layer cards became its step list (same text and links).
- Sections 2, 4, 6, 7, 8 and Depth stay full width (prose, card grids and tables).

**Loop lab.** The stack animation is a widget (case b: seven stages a call make 50 to 90 frames): no autoplay and no step list, it opens on its last frame with both runs drawn, explained by the notes on its left (which now name the seven stages). Split: the animation (notes left, card right), each of the seven step panels (prose and predictions left; comparison cards, gate table and code right), Beside real Claude Code (notes left; table and calls right), the API section (prose left; the three request shapes right). The scoreboard, the transcript viewer and the interview questions stay full width.

**Trace and context lab.** Splits: Anatomy of a recording (init record right), Trace viewer (events left, controls and chart right), Run to run (strip chart right), Context lab 1 (startup bars right), Context lab 2 (the caching animation right, now four explained steps in `sx-cache`: the outline, call 1, the next three calls, the rest; bars arriving in a step fade in one after another; the per-step caption went into the list), Context lab 3 (formula left; controls and chart right; the validation table below full width as `trc-s8b`). What this is, All runs, Experiments, Depth and Sources stay full width. Chart labels raised from 10 and 10.5 px to 11 px.

**Harness atlas.** The harness tax is now the stage `stg-tax` (`34_js_sc_tax.js`, Fig. 1), driven by `window.ATL.anim` (the Loop lab's s5_haiku and Claude Code's std_haiku_1): one column per call in two rows, five steps (call 1; the small harness's 9 calls, all fresh; Claude Code's 12 calls, almost all cached; tokens read, about 14 times as many; every column morphed into its price, $0.0394 against $0.0414). It replaces the 2D bars and their own Play controller (`33_js_atl_d_anim.js`, removed). Splits: the chooser, edit formats and "The harness changes the score" (notes left; controls and chart right). What this is, the atlas grid, compare two, Depth and Sources stay full width (dataset views and prose).

**Kept 2D, and why.** The replay feed (text events and counters), the Loop lab stack (a widget whose per-call stages are text), the Trace lab's per-call bars, run-to-run dots, startup bars, caching bars and budget curve (positions on a token or dollar axis), the atlas score chart (dots with intervals) and the edit formats (text): each reads best flat.

**Length.** Reading 21.8 core + 2.6 closed before, 24.2 + 2.6 after (230 words a minute, `html_utils/audit_pages.mjs`): the four step lists of Figs. 1 to 3 and the replay (about 700 words) minus the replay paragraph, the layer cards and the caching paragraph they replace; most of the added words are text the old SVG labels and script caption carried, which the audit did not count. Loop lab 26.1 to 26.4 (+ 24.1 closed, unchanged; the widget's notes), Trace and context lab 20.6 to 21.3 (+ 4.0; the caching step list), Harness atlas 29.5 to 30.2 (+ 2.4; the Fig. 1 step list), Further reading 4.6 to 4.9 (fuller time quotes). Header: 24 min, plus 3. Visuals inline in Reading 1 to 3 (the audit counts the three stages; the replay card is a widget it does not count). Child cards and Further reading quote each child's current header (Claude Code 42 + 24, Building a harness 41 + 20, Context engineering 39 + 25, Agent security 31 + 6, Guardrails 40 + 9, Other coding harnesses 30 + 22, Personal agents 32 + 29, Harnesses for training 36 + 24), and every neighbour and paper card its own header.

**Ledger**: 717 units, core 448, depth 116, owned 79, fat 74, volatile 0; 24 keys rewritten where a sentence moved into a step list or a time quote changed (ids 30, 31, 47, 52, 53, 54, 84, 88, 89, 139, 141, 144, 278, 399, 445, 455, 623, 624, 681, 693, 695, 697, 699, 701) and unit 517 re-keyed to the Claude Code page's current wording; `ledger.py check` problems 0.

**Checks (2026-11-06)**: `sh html_utils/checkpage.sh`: tabs 5, emdash 0, errbox 1, clipped 0, fail=0; `node src/check_stages.mjs` (new: four stages, two animations and one widget at 1400 light, 920 light and 390 dark, autoplay, last step, one list item per step, the widget never moves and opens on its last frame, splits two columns at 1400, reduced motion): 132 actions, 0 problems; `python3 read/check_read.py` (now also the replay's stretches and the Fig. 2 numbers; privacy scan includes the login name, case-sensitive): 0 failures; `python3 loop/check_numbers.py` ALL OK; `python3 trace/check_prose.py` ALL OK; `python3 atlas/check_prose.py` (now also the Fig. 1 step list): 133 passed; `node atlas/check_ui.mjs` (now steps the stage; 1400 px added): no errors, no sideways scroll. Literal em-dashes removed from `build.sh`, `read/extract_read.py` and `loop/build_data.py` (written as bytes or `\342\200\224`).

**Pre-existing, not changed**: the Loop lab's step 0 panel shows no code block (`step0.py` has neither a diff nor a full copy in the data).
