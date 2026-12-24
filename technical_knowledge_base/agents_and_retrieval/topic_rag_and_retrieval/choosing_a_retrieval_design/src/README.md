# Source of "Choosing a retrieval design"

- `build.sh`: assembles `../index.html`. It runs `mk_rows.py` first, which reads the lessons' result files and writes the rows of section 4's tables (`rows.json`) and Fig. 3's data (`parts/50_dz_data.js`). When a lesson's numbers change, build again and run `check_numbers.py`.
- `lessons.json`: lesson number to Notion id, for the `[[L5#anchor|text]]` links. `reading_time.json`: the times in the header.
- `runs/`: the two runs made for this page: the old start against the last set-up, and the recommended start and words with the reranker, both with the four-line prompt. `PLAN.md` (written before any answer), `final.py`, `final2.py` and `gpu.sh <script>` (the runs; raw answers stay outside the repo), `count.py` (counts them, and counts the lessons' saved answers once more in one way), `out.json`.
- `check_numbers.py`: every number typed by hand on the Reading tab, formatted from the result files. `check_page.mjs <shots>`: the Reading tab and every tab in a browser. `check_stages.mjs <shots>`: the 3D stages and animations of the two older tabs.
- `map/`: the Tool map's scripts and inputs (moved with it from the topic's root; its `README.md`), plus `since.py` (which tools have a newer release) and `make_since.py` (the closed table).
- `parts/30_tab_adv_*`, `parts/34_*`, `parts/24` to `27`: taken over whole from the root. `mk_ledger.py`, `ledger.json`, `review/root_units.json`: which units of the root's ledger they carry.
- `lesson_plan.md`, `viz_ideas.md`, `terms.json`: plan, figures, terms.
