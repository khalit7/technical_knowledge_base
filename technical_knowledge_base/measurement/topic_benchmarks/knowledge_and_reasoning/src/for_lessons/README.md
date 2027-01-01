# Parts of the old page, kept for lessons 4, 5, 17 and 19

Until 1 January 2027 this page was "Knowledge and reasoning benchmarks: MMLU family, GPQA, HLE, ARC-AGI". `old_page/` is its complete source, unchanged (only `build.sh` now writes `old_page/old_page.html`, a file to look at, not to commit). Each lesson takes its files and its ledger from here; when the last one has done so, the folder can go. Data and scores are of October 2026: read them again before use.

| lesson | text (`old_page/parts/`) | drawings and data | ledger |
|---|---|---|---|
| 4, wrong keys, HLE | `20_read_c` (HLE, tools on and off), `20_read_d` (Fix the key, six physics benchmarks), the defect map `rd-map-card` in `20_read_b` | `32_js_key`, `36_js_sc_key`, the tools part of `22_js_read`, `PHYS` in `23_js_rd_hero`, the three MMLU questions with a wrong key (`K.picks`) in `31_js_grade`; `inputs/redux_all.json`, `redux_seq.json`, `mmlu_test_sizes.json`; `fetch_redux.py`, `tables.py`; excerpts `hle_*`, `futurehouse_hle`, `mmlu_redux_*` | `ledger_lesson4.json` (79 units) |
| 5, ARC-AGI | `20_read_f` | `33_js_arc`, `37_js_sc_arc`, the ARC-AGI-3 part of `22_js_read`; `inputs/arc_tasks.json`; `fetch_arc.py`; excerpts `arc_*`, `mvakde_67_cents` | `ledger_lesson5.json` (90 units) |
| 17, honesty | first section of `20_read_e` (SimpleQA) | the slider in `22_js_read`, the three-way grader in `31_js_grade`; excerpts `simpleqa_*` | `ledger_lesson17.json` (22 units) |
| 19, map | `20_read_g`, "What to use now" | the hero in `23_js_rd_hero` | `ledger_lesson19.json` (2 units) |

Shared: `11_js_data` (all data as one object), `21_js_common`, `25_js_s3` (the 3D stage), `recompute.py` (54 checks; run it inside `old_page/`, its path to `src/data/same.json` counts from the old place), `check_ui.mjs`, `check_stages.mjs`, `shots.mjs`, `39_tab_more` (old reading list), `viz_ideas.md`, `README.md` (how the old page was made).
Questions of GPQA and Humanity's Last Exam that two excerpts held (`gpqa_*`, `futurehouse_hle`) were taken out, with the text after them; open the sources for the rest.
The keys in the four ledgers are words of the old page: set new ones when the units stand on the new page. `split_ledger.py` made the split (run once).
The stage "Four graders" stayed on lesson 3 (Advanced, A1), because the topic root links to `#stg-gr`. Old anchors for the moved parts are kept at the end of lesson 3's Advanced tab.
