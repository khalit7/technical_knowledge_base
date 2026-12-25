# Compaction, notes and skills: source

`bash build.sh` writes `../index.html` from `parts/` and `build_lesson.py`, which fills the `@@slots@@` from `runs/*.json` and `reading_time.json` and writes `window.CM` for the figures. Kind: **lesson** (lesson 7 of the agents course). Plan: `lesson_plan.md`; terms: `terms.json`; visuals: `viz_ideas.md`.

- **Reading**: `20_read_a` (start, 1), `b` (2), `c` (3 to 6), `d` (7 to 9), `e` (summary, terms). Ids and classes `cm-*`; figures `51_js_cm_figs.js`.
- **Advanced**: `30_tab_adv_a` (A1 to A5, ours); `31_tab_adv_old_*`, `04_cm_adv_css` and their scripts (B1 to B5): sections B4, B5, B7 and B8 of `context_engineering` and its Compaction tab, taken over with the lab (`hc-*`, `hcp-*`), the scatter of the memory layers and the old address `rs8`. Only references to other sections were reworded.
- **Runs** (`runs/`): Qwen3.5-4B, revision 851bf6e8, thinking off, temperature 0.7, vLLM, one RTX 5090. `long.py` (one base run, then the ways that go on from its kept states), `rules.py` (RULES.md in the standing text), `count.py` (`out_test.json`, `out_practice.json`), `example.py` (`example.json`, the shown tries), `first_summaries_unchanged.json` (47 first summaries, judged by hand). Plan, and what changed after practice: `plan_before_the_runs.md`. The full records are in the scratch folder that `long.py` names. Commands of the model ran only in the world's sandbox.
- **Checks**: `check_numbers.py`, `check_page.mjs <shots folder>`.

## Things to know about the numbers
- The ways share their beginnings, except `notes`, which needs its own (another tool, another standing text). `nothing` is the base try scored at 8,000 tokens.
- The limit of 30 calls holds for the whole try. Ways that read files again pay for it there.
- **One standard for sections 5 and 6: a gap counts only if a second batch from the same beginnings shows it.** Only `nothing` and `compact` have one (`plan_control.md`, `check_again.py`, `out_again.json`; seeds 31 to 35): 93 and 91 against 108 and 106. `early` has one batch, so "cannot tell".
- `drop`, `notes` and `fresh` against `nothing`, and RULES.md inside against named: the range contains 0. The text says "cannot tell"; never read it as "no effect".
- The shown try with notes is run 4 of `refund-doubles`, the others are run 1.

## Built as lesson 7 (2026-12-25)
- **Ledger**: 123 units of the older page (compaction, memory files and skills, notes, memory layers, Compaction tab), all matched here.
- **Left for other lessons**: claude_code sections 5, 6 and 9 (lesson 15); other_coding_harnesses section 5; personal_agents section 5; the LangGraph store (lesson 14).
- **Length**: `reading_time.json`.

## Review, round 1 (2026-12-25)
`review/coldread_v1.md`, `expert_v1.md`, `fixlist_v1.md`. The control was run (rule written before it) and confirmed compaction against nothing done. New: the set-up box before section 1 with the table of what each number counts; tokens read as the one measure of the page, tokens computed moved to A1 with their fault; the statistics of sections 5 and 6 in one closed box; what happens to an opened skill; corrected statements on CompAct-Bench, HarnessTax and the cost of instruction files (checked in the papers).

## Review, round 2 (2026-12-25)
`review/coldread_v2.md`, `fixlist_v2.md`. The rule by which a gap counts now stands in section 5's main line, before the table, and is the only yardstick of sections 5, 6 and the summary; the 2 and the 20 tries are in the closed box. Compaction is said to be better than doing nothing, not better than the other ways. The set-up box holds four numbers, the rest is where it is used. New count, no new run (`runs/after_false.py`, `out_after_false.json`): after the 25 first summaries that report a change never made, 6 tries say that it is missing (judged by hand, one reader), 22 change files later, 9 are solved (5 without compaction).

## Review, round 3 (2026-12-25)
`review/coldread_v3.md`, `fixlist_v3.md`. Section 6 after the Claude Code table: finding, warning, rule, each number with its setting; the price in a closed box. HarnessTax, B.3.7: 64% is the 64,800 setting without the stopped runs, 77% the usual setting, both on 13 tasks. Of the 130 tries that needed room, 88 (fresh start) and 65 (compaction) ended at 30 calls.
