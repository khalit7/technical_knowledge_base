# Plans and workflows: source

`bash build.sh` writes `../index.html` from `parts/` and `build_lesson.py`, which fills the `@@slots@@` from `runs/out.json`, `runs/examples/`, `run/fixed_path.py`, `core.json`, `text_slots.json` and `reading_time.json`. Kind: **lesson** (lesson 8 of the agents course), built on a copy of the former topic page "Topic: agentic-frameworks". Plan: `lesson_plan.md`; terms: `terms.json`; visuals: `viz_ideas.md`.

- **Reading**: `20_read_a` (start, 1), `b` (2), `c` (3), `d` (4 to 6), `e` (7, 8, summary). Ids and classes `pw-*`; figures `51_js_pw_figs.js`.
- **Advanced**: `30_tab_adv_a` (A1 to A5, ours); `31_tab_adv_old` (the older page's Reading tab, whole, with its ids `rd-*`; figures `22` to `28`). `21_js_rd_common.js` draws figures of its kind in both tabs.
- **Labs**, from the older page (the gateway section and the simulator of `34_tab_ops` moved to `../gateways_and_routing`, tab Gateway lab, on 26 December 2026; their addresses `ops-s-gw` and `ops-s-sim` lead to a line that says so; `33_js_d_sim` went, `33_js_c_gw` keeps the picture and two values): `32_tab_orch`, `33_tab_same`, `34_tab_ops` with `31_js_*`, `32_js_*`, `33_js_*`; their data and recordings in `orch/`, `same/`, `ops/`, `read/`. Each tab begins with a line that names the lessons its subject belongs to.
- **Printed and run**: `run/fixed_path.py`; `run/test_fixed_path.py <record>` replays a recorded run through the printed code and compares every message.
- **Runs** (`runs/`): `plan_before_the_runs.md`, `run8.py` (set-ups `plain`, `path1`, `path2`, `todo1`, `todo2`, `right`, `wrong`), `planted.py` (the 24 plans), `choose.py`, `hold.sh`, `serve_l8.sh`, `standin.py` (a stand-in for the server), `analyse8.py` (`out.json`), `read_count.py` (`read_out.json`), `examples/` (the records quoted on the page). All records: `~/kb_data/agents/l8/records` on the machine that ran them. `run8.py` extends the world's hook class and changes no file of the world.
- **Checks**: `check_numbers.py`, `check_page.mjs <shots folder>`, `check_stages.mjs` (the older stages and labs).

## Built as lesson 8 (2026-12-25)
- **Moved**: the older page's Reading tab to Advanced under one heading, each section with a line that names its lesson; its old menu became a list of links. Only wording that pointed to "this root", "the sibling topic", "child pages" or a tab was changed. Its Further reading stands below ours.
- **Ledger**: the 764 units of the older page: core 520, depth 91, fat 53, owned by other pages 100 (25 by lesson 18 since 26 December 2026); none lost. Two units (the tab list, a file pointer) became fat.
- **Older notes on building that page**: `read/README_older_page.md`.

## Repairs after the first review (25 December 2026, evening)
Reports and the list of repairs: `review/`. Main changes: section 2 says what the loop wins by (`runs/first_change.py` plays the 230 recorded tries again in the sandbox and scores them after the first change: 71 solved at once, 37 only by a later change, 29 of those with a command in between; found by looking, not planned); section 5 has the counts by changed file; section 6 gives the answer first; section 8 adds a check for lost files (`run/missing.js`, tried by `run/test_missing.mjs` with made-up answers).
