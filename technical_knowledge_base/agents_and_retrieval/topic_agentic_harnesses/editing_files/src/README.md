# Editing files: source

`bash build.sh` writes `../index.html` from `parts/`, `build_lesson.py` and `lesson_results.py`, which fill the `@@slots@@` from `runs/*.json`, `run/` and `reading_time.json`. Kind: **lesson** (lesson 4 of the agents course). Plan: `lesson_plan.md`; terms: `terms.json`; visuals: `viz_ideas.md`.

- **Reading**: `20_read_a` (start, 1, 2), `b` (3), `c` (4, 5), `d` (6 to 8), `e` (9), `f` (summary). Ids and classes `ed-*`; figures `51_js_ed_figs.js`.
- **Advanced**: `30_tab_adv_a` (A1 to A3, ours); `31_tab_adv_old`, `04_ed_adv_css`, `60` to `66` (A4 to A7): `building_a_harness` section 6 (`hb-s6`), `other_coding_harnesses` section 3 (`rd-3`), the front page's atlas section 4 (`atl-s4`), two interview questions; taken over whole with their figures and data. **Edit format bench**: `32_tab_edit` (`t-edit`), taken over whole.
- **Printed and run**: `run/edit_core.py` (the short core), `run/edit_file.py` (the longer version), `run/try_it.py` (output `runs/try_it_out.txt`, the same from both), run on a copy of kiosk; `run/test_edit_core.py`, 8 tests (the four checks, the two faults that the page names, the six calls with both versions); `run/test_edit_file.py`, 16 tests (Windows line endings, a character that cannot be saved, a failed save, links, file rights, byte-order mark, null byte).
- **Runs** (`runs/`): Qwen3.5-4B, revision 851bf6e8, thinking off, temperature 0.7, vLLM 0.35.0, one RTX 5090. `run_a.py` (four forms, with and without the syntax check, whole runs), `run_b.py` (one repair in longer files), `run_c.py` (three answers to a refusal), `hands4.py` (patch applier and file state, inside the world's sandbox), `analyse_a.py`, `analyse_b.py`, `replay_patch.py`, `replay_exact.py`; without a model: `four_forms.py`, `forgive.py`. They ran in a scratch folder, where the full records are; paths inside point there. The plan written before the runs: `runs/plan_before_the_runs.md`.
- **Checks**: `check_numbers.py`, `check_page.mjs <shots folder>`.

## Things to know about the numbers
- **Run A**: 8 set-ups x 230. The planned comparisons are in `runs/out_a_test.json`; `after.py` (both rounds together, replies after a break) and `silent_sed.py` were looked at afterwards and are called that.
- **Whole file with the check, 104 against 119 without** (range 2 to 12 points): the check spoke in 4 of the 230 tries, so it cannot be the cause; the page says so in section 8. The lead of the whole file over old and new text (119 to 103) is gone in the second round (104 to 102).
- `analyse_a.py` counts "command meant to change, nothing changed" by a pattern that also takes in tests and temporary files: not used on the page (`silent_sed.py` is).
- **Tokens for a change** (section 5): `cost.py`, refused calls included; the middle values of accepted calls alone are in A1.
- **Run C**: 16 refusals only, 5 replies each; the range draws refusals.
- The patch applier was repaired once, after the practice runs and before the test (see the plan).

## Built as lesson 4 (2026-12-25)
- **Ledger**: 112 units: core 86, depth 23, fat 3; all others found on this page.

## Review

### 2026-12-25, round 1 (cold read and expert; copies in `review/`)
- **The tool of section 9** could empty a file and changed Windows line endings: repaired (bytes, second file, one rename), tested, four checks listed before the code. What it does not do is named. finch's own hands have the same two faults (the world is read only).
- **Section 7** works out one real call (weekend-hours, try 12); the discount is the second case in a closed box; 29 different calls, two damaging ones, and aider's matcher run on them (`aider_three.py`).
- **Section 5**: tokens for a change with refused calls (`cost.py`); the patch is "probably worse"; no range in the main line. All statistics stand in one closed box in the summary.
- **Section 6**: only the next reply is counted; why finch keeps answer 2. **Section 4**: a real patch with one empty line too few; the cause of the wrong counts is called untested. **Sections 2 and 5**: the one refused whole-file call is explained.

### 2026-12-25, round 2 (cold read and checker; every part at 4 or 5; copies in `review/`)
- **Section 9**: first a short core with only the four checks, then a table of which call shows which check, a box for what the tool does not do, and the longer version in a closed box with the reason above each added piece. Both tested. finch has only check 3: said before the code.
- **Section 7**: the added lines of the new text are not the harm (`runs/spaces_right.py`: with 8 spaces all six days stay open); the test that failed before is the task's own; the case that nobody notices stands in the main line.
- **Section 5**: tries beside points; 58 accepted patches, 53 changes; 17 refused calls, 16 misfits; the second round had the syntax check on. **Section 4**: the figure marks the slip; dropping the counts is no cure (10 of 80). **Section 6**: how similar lines are found; why finch keeps answer 2. **Section 2**: four characters, not one.
