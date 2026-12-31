# Waiting and deadlock: sources and how it is built

## Built as lesson 13 of the operating systems course (2026-12-31, new page)
`bash build.sh` runs `make_data.py` (older recorded runs, for the Advanced tab), `lesson13/fill.py` (this lesson's runs into the text and into `parts/40_js_wd_data.js`) and assembles `../index.html` with the course's `world_draw.js`.

| Tab | Parts |
|---|---|
| Reading `t-read` | `20_read_a` to `20_read_e`, figures `51_js_wd_figs.js` |
| Advanced `t-adv` | `30_tab_adv_0` (opener, styles), `31_tab_adv_a` to `_e`; JS 22 to 28 |
| Further reading `t-more` | `39_tab_more` |

Runs: `lesson13/run.sh [1 2 3 4 5 6]` (six parts; 4 to 6 were added in round 1 of the review: rare deadlocks, how long the saver waits in 3.13 and 3.12, workers started early, forkserver that freezes, a hang against a slow network or disk; the lab's container on kernel 6.8, Python 3.13.5, PyTorch 2.16.0); what they printed is in `lesson13/out/`. Checks: `python3 lesson13/check_numbers.py` (numbers, listings), `node lesson13/check_lesson.mjs [shots]` (figures, all orders of the scheduler box), `terms.json` with `html_utils/term_order.py`; Advanced: `make_data.py` (numbers), `check_stages.mjs`, `check_controls.mjs`. Plan: `lesson_plan.md`.

Reading time: 32 min of main line, 7 in closed asides (`html_utils/audit_pages.mjs`). Judged right: eight ideas, each with one run; asides hold the lost wake-up as a program, the cure for the dead loader, the time limit's lines, how long the saver waits, how forkserver freezes, the word table, the two condition variables of `queue.Queue`, and gdb.

Ledger: 133 units (91 core, 30 depth, 12 fat): 113 from lesson 12's ledger, 11 from the root's (deadlock half of the simulator), 8 from the root's debug case `fork_lock`, 1 from lesson 12's further reading (2026-12-31). The `note` names the origin.

Advanced, copied and corrected on 2026-12-31 from lesson 12's Advanced tab (ids kept): A1 `rd-s4b`, A2 `rd-s4c`, A3 `rd-s4d`, A4 `rd-s5`, A5 `rd-s6` and `rd-s6b`, A8 `rd-s10`. New from the root: A6 `wda-c` (`deadlock.c`), A7 `wda-fork` (debug case). Corrections: the wait channel's name on Linux 6.x; this PC's wake-up times beside the virtual machine's; links to sections that no longer exist; Python's `logging` frees its own locks after a fork. Their recorded runs and programs: `old_runs/` (Linux 5.10, arm64, October 2026); `old_runs/kept_values.json` holds the one value that lesson 12's `locks.c` measured.
