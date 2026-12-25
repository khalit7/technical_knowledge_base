# Errors and checking: source

`bash build.sh` writes `../index.html` from `parts/` and `build_lesson.py`, which fills the `@@slots@@` from `runs/out.json`, `runs/examples.json`, `run/checked_work.py` and `reading_time.json`. Kind: **lesson** (lesson 5 of the agents course). Plan: `lesson_plan.md`; terms: `terms.json`; visuals: `viz_ideas.md`.

- **Reading**: `20_read_a` (start, 1, 2), `b` (3, 4), `c` (5, 6), `d` (7, 8, summary). Ids and classes `ec-*`; figures `51_js_ec_figs.js`.
- **Advanced**: `30_tab_adv_a` (A1 to A3, ours), `31_tab_adv_old` (A4 published results; A5: section 7 of `building_a_harness` and the verifier paragraph of its section 8, taken over whole with the chart; `60`, `61`).
- **Printed and run**: `run/checked_work.py`; `run/try_checked_work.py` runs it with recorded tries in the model's place.
- **Runs** (`runs/`): Qwen3.5-4B, revision 851bf6e8, vLLM 0.35.0, one RTX 5090, seeds 11 to 15. `plan_before_the_runs.md` (with its dated additions), `check_runs.py` (one beginning, several endings; uses the world's finch, sandbox and tests unchanged), `choose.py`, `analyse.py` (`out.json`), `examples.py` (`examples.json`: texts cut from the records word for word), `agree.py` (this scoring against the world's: 230 of 230 the same). They ran in a scratch folder, where the full records are; paths inside point there.
- **Checks**: `check_numbers.py`, `check_page.mjs <shots folder>`.

## Things to know about the numbers
- All endings start from the same first "done", so they are compared on the same works. The plain tries here solved 88 of 230, lesson 0's 108, with the same program and scoring: other seeds.
- The project's tests rarely fail at "done", because the model has run them itself. So the ending `all` (the 46 tests of the finished project) was added after 58 tries had been seen. It is a part of the scoring, the hidden test is not shown.
- The failing test is often missing in finch's copy, and the message names it without showing it. A message with the test's text may do better; not measured.
- The second look helped, against the expectation and against Huang and others (2023): other tasks, model and wording.
- "Done and wrong" falls after a second look mostly because 45 reviews hit a limit; the count of solved tries is the fair one.

## Built as lesson 5 (2026-12-25)
- **Ledger**: 14 units of the older page (sections 7 and 8), all found on this page.
- **Left for other lessons**: the stop runs and limits of section 8 (lesson 2), what a good error message says (lesson 3), refused edits (lesson 4), checking without tests in personal agents (lesson 19).
- **Length**: `reading_time.json`.

## Review
### 2026-12-25, round 1 (expert; no newcomer yet)
- **Section 4** no longer sells 88 to 95 as the worth of a check: the ten tasks whose test we had taken out and the other 36 stand side by side (`runs/verify2.py`, `out2.json`; six of the seven repairs are in the ten). The number cannot fall, and the page says so. Section 3 says that we took the tests out and added this version later.
- **Sections 1, 3 and 7** agree: a model often does not see its own mistake; a second look repaired 12 and spoiled 1.
- **Section 1, A1**: the gap to lesson 0 is not explained; chance alone gives it about once in 100 times.
- **Section 2**: the refusals that were followed by another call, with the stuck reviews; "a sentence helps" is gone; the 31 and 80% belong to one model of 0.5B.
- **Section 6**: wrong "done"s fell from 77 of 158 to 55 of 143, with the caution. **"finch"** only for model and program together.
- Counted again: a failing test missing from the model's copy in 22 of 24 tries (at least one of those named; 20 are the tries that only the 46 tests catch), searched for in vain in 11 (read by hand).
### 2026-12-25, round 2 (newcomer and checker: `review/2026-12-25_coldread_v2.md`, `review/2026-12-25_checker_v2.md`)
- **Section 3** opens with one table: the model's copy, the program's copy, the hidden test, the call limit (30 calls), the limit on tries (3 messages). These names are used in sections 3 to 8 and in the figures. Its worked example says what the model really read: its own test file, where the test is missing; the message named `percent_of`.
- **Section 4**: the table of two groups and one conclusion; the worth of the check, the later messages and starting again are asides.
- **Section 2** keeps one stuck review; the counts of all reviews are in section 7 and A3.
- **Section 1**: 88 solved = 81 right "done"s and 7 stopped by a limit; the gap to lesson 0 in plain words. **Sections 6 and 7**: why 99 against 88 is "cannot tell" once and a gain once. **Section 8**: the bundle rule before the card; a task that asks for changed tests.
### 2026-12-25, round 3 (newcomer, checker and expert: `review/2026-12-25_*_v3.md`)
- All sections at 4 or 5; the expert confirms the lesson. Section 4 opens with how the two limits relate; the printed code says that all rounds shared the 30 calls and that the last message is not read. "No test missing" for the 36 tasks, "at least 11" searches.
- Section 2: 20 of 158 reviews, and what the 31 and 80% are shares of. Section 7: 19 of the 20 stuck reviews are among the 45; a review is not ranked above the tests. Section 8: the 90 cents.
