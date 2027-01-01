# Puzzles nobody has seen: ARC-AGI: sources and how to rebuild

`bash build.sh` writes `../index.html` from `parts/`, the course's world (`../../src/world`), the data script and the printed program.

- **Reading**: `10_header.html`, `20_read_a.html` (opening, 1 to 3), `_b` (4 to 7), `_c` (8 to 11, where it stands, summary, interview); figures and tools in `51_js_px_figs.js`; element prefix `px-`, classes `pr-` as in the other lessons. **Advanced**: `31_tab_adv.html` (prefix `pa-`). **Further reading**: `39_tab_more.html`.
- From the old page (Knowledge and reasoning benchmarks) come the solver, rule A against rule B (now 2D) and the calculator; all 90 of its units on ARC are in `ledger.json`.

## `lesson5/`
- `search.py`: the program printed in section 4; `fill.py` runs it at build time and prints its real output.
- `count.py <ARC-AGI/data> <ARC-AGI-2/data>`: our counts on the public puzzles (commits 3990304 and f3283f7): `out/counts.json`.
- `extract.py <folder>`: ARC Prize's three leaderboard files to `inputs/arcprize_2026-12-21.json`.
- `make_data.py`: writes `parts/40_js_px_data.js` (never edit that file).
- `check_numbers.py`: derived numbers, and the printed program run as printed. `check_lesson.mjs`: figures, steps and tools in a browser.

`inputs/arc_tasks.json`: five public puzzles (Apache 2.0). No semi-private or private puzzle is in this folder.

## First review (2027-01-01)
The four sets are defined once, in section 1, and a new rule is said to protect unpublished puzzles only. Every ARC-AGI-3 score names its program; section 10 splits the rise from 0.51 to 99.95% into a newer model (about 54 points) and the program (about 45). Corrected: 0.51% is a later score by the changed rule, a puzzle with several test inputs counts by share, o3 preview's two prices, what 100% proves (every level won, each game at the yardstick on weighted average), the records in A8.

## Not done
A run of the course's small model on public puzzles was planned; the graphics card was in use and the processor overloaded, so no answer came. The lesson does not depend on it.

## To update when scores change
The table "Where it stands" (`20_read_c.html`), section 10's figure and Advanced A5 and A8: download the three files again, `extract.py`, `build.sh`, `check_numbers.py`. Check whether ARC-AGI-4 has come out (sections 9 and 10).
