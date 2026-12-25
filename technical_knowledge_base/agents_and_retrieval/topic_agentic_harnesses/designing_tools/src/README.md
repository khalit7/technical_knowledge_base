# Designing tools: source

`bash build.sh` writes `../index.html` from `parts/` and `build_lesson.py`, which fills the `@@slots@@` from `runs/*.json` and `reading_time.json`. Kind: **lesson** (lesson 3 of the agents course). Plan: `lesson_plan.md`; terms: `terms.json`; visuals: `viz_ideas.md`.

- **Reading**: `20_read_a` (start, 1), `b1` (2), `b2` (3), `b3` (4), `c` (5), `d1` (6), `d2` (7), `e` (8, summary). Ids and classes `dt-*`; figures `51_js_dt_figs.js`. Sentences that depend on the test counts: `runs/words.json`.
- **Advanced**: `30_tab_adv_a` (A1 to A5, ours); `32_tab_adv_old`, `04_dt_adv_css`, `60` to `62` (A6, A7): section 5 of `building_a_harness` and section 2 of the topic's front page, taken over with both charts. Only references to other pages and sections were reworded.
- **Runs** (`runs/`): Qwen3.5-4B, revision 851bf6e8, thinking off, temperature 0.7, vLLM 0.35.0, one RTX 5090, 16 tries side by side. `tools3.py` (the set-ups), `hands3.py` (the tools, run only inside the world's sandbox), `run3.py`, `batch.sh`, `count3.py` (`out_practice.json`, `out_test.json`), `choose.py` (`chosen.json`), `sizes.py` (`sizes.json`), `examples.py` (`examples.json`, the quoted tries). The first test set-up (`list_a`) and the practice runs ran on card 1 (`batch.sh`), the others on card 0 (`serve0_l3.sh`, `batch0b.sh`; `shell` alone in an earlier hold), a card of the same type; so seconds are not compared. They ran in a scratch folder, where the full records are; paths inside point there. The plan written before the first run: `plan_before_the_runs.md`.
- **Baseline on the test tasks**: `plain` in `out_test.json`, the plain finch run in this batch (seeds 6 to 10, spread over the same holds as `part` and `full`: `batch0b.sh`). `world` is the course's own first run (`loop_small`, seeds 1 to 5). Settings and code version of the two are identical (compared). Plan changed on the way: at first `world` was the baseline; changed after `list_a` and `shell` were counted and before `plain`, `part` and `full` were, because plain batches were seen to differ. `out_test.json` has the differences against each and against both.
- **Checks**: `check_numbers.py`, `check_page.mjs <shots folder>`.

## Things to know about the numbers
- In `out_test.json`, every difference in solved tasks is under 10 points with a range that contains 0. The text says "cannot tell" each time; never read it as "no effect".
- `full` was picked because it lay furthest from plain on the practice tasks (the worst there); on the test tasks it solved the most. Neither is a finding.
- The helpful errors were not run on the test tasks; section 4 has practice numbers only and says so.
- An "error" is a refusal of the program or a tool; a command that ends with an exit code other than 0 is not counted.

## Built as lesson 3 (2026-12-25)
- **Ledger**: 41 units of the older sections (building_a_harness section 5; the front page's section 2 without 71 to 73): core 18, depth 19, fat 4 (two headings, one question, one list of links).
- **Left for other lessons**: units 71 to 73 of the front page (edit formats: lesson 4); the Loop lab's step 4 and the 491 KB file (stay with the front page's labs); claude_code section 2 (lesson 15); harnesses_for_training section 1 (cited here, stays there).
- **Length**: see `reading_time.json`; eight sections, one question each.

## Review, round 1 (2026-12-25)
A cold read, a checker and an expert read version 1: `review/`. What changed:
- Section 1 says once how a comparison is read (difference, range, the measure of the three plain batches 108, 103 and 88, what follows); the later sections use it. The change of the baseline is said in Reading.
- Section 4: the helpful error solved fewer practice tries and finch does not keep it; the advice is narrower and rests on arXiv 2609.35381, read in full.
- Section 8: one rule for keeping a change; by it finch keeps none of the four. Outside numbers cut to three, each with its condition; SWE-agent's shell row is in Table 1.
- **Fresh run**: `full` against `plain`, runs 11 to 15, both at the same time on one server (12 tries side by side each), two holds. Question, number and reading were written before it: `runs/plan_fresh.md`. `run_fresh.py`, `batch_fresh.sh`, `count_fresh.py`, `out_fresh.json`.
- Limit of the fresh run: lesson 2 had already used the seeds 11 to 15 for the plain finch (limit 60; cut at 30 calls 94 of 230). `overlap_fresh.py`, `out_overlap.json`: how many plain runs are word for word the same. The plan's "new seeds" holds only for `full`.
- The third plain batch (88) is lesson 5's: `../../errors_and_checking/src/runs/out.json`.

## Review, round 2 (2026-12-25)
`review/coldread_v2.md`, `expert_v2.md`. Statistics left the main line: one sentence (9 points or less: cannot tell; tokens: 15%) carries every comparison; how it is read stands in one closed box in section 1, ranges only there and in Advanced. The figure of section 8 shows the band of 9 points instead of the ranges. `spread.py`, `out_spread.json`: how far batches of the unchanged finch lie apart (records of the course's first run, lessons 3 and 5).

## Review, round 3 (2026-12-25)
`review/coldread_v3.md`: every section 4 or 5. Section 8 answers its question first and says why fewer wrong turns alone do not keep `list_files`; the change of the baseline moved into the closed box of section 1 (no verdict on keeping a change depends on it), the repeated tries to A5. `journal_tokens.py`: why 20,000 characters are 16,300 tokens. `check_page.mjs` now also looks at every `pre` at five widths.
