Source of the page "ML fundamentals: the map" (lesson 15, read last; Notion id `43e5c17b0d0d8141a41dd514ecd8e047`). Build: `bash src/build.sh`.

**Parts**: `10_header`, `20_read_a` (start, 1), `20_read_b` (2), `20_read_c` (3 to 5), `20_read_z` (6, 7, close, interview, exercise), `23_js_mm_figs.js` (the graph and the path), `39_tab_more`. Prefix of ids and classes: `mm-`.

**Facts from the lessons live in one place.** `mk_lessons.py` reads every lesson's built page and `pages.json` and writes `lessons.json`: id, title, minutes, closing sentence, section numbers, and the numbers this page quotes (`quoted.json`), each checked against its section. `page_text.py` turns `<<10#rg-wd>>` into a link with the right section number; `course_rows.py` writes the table of section 1 (puzzle and answer lines are in it) and, from `data/defaults.json`, the table of section 7.

**When a lesson changes**: `python3 -B src/mk_lessons.py` (it names every quoted number that is gone), `bash src/build.sh`, `python3 -B src/check_numbers.py`; then read the lesson's row in `course_rows.py` again.

**From the root (2026-12-22)**, whole and with every id:
- Advanced: `30_tab_adv_a..c.html`, `22_js_rd_engine.js`, `24`, `25`, `26`, `28`, `src/read/`. Changed: the opening lines, links to the two tabs that moved to lesson 11, the lessons' cards (titles, and times filled in at build), the lesson 13 title.
- Defaults across models: `33_*`, `src/defaults/` (`rows.py` holds every value with its source, `mk_defaults.py` writes the data into `33_js_defaults_a.js`, `recompute.py` derives what is derived, `check_defaults.mjs` drives the tab). Added on 2026-12-22: Trinity Large, GLM-5, Gemma 4 31B, DeepSeek-V4-Flash, Kimi K3, Qwen3.8-Flash-Next, each read at its report, config or model code that day (configs in `defaults/inputs/cfg_*`, quotes in `defaults/inputs/extracts.txt`). A value taken from the model a report says it follows is marked "inherited"; a config's `initializer_range` and `attention_dropout` are never taken as training settings. The captions of the comparer and the plots were read again against the 27 rows.

**Checks**: `check_numbers.py`; `check_stages.mjs [shots dir]` (from the repo root); `defaults/recompute.py`, `defaults/check_defaults.mjs`; `read/recompute.py` (needs torch), `read/check_engine.mjs`. Ledger: `root_units.py`, `make_ledger.py`.

**Review (2026-12-22)**, four rounds, a new newcomer each time and one expert; raw reports in `review/`. Round 1: section 5 at 3, eight errors. Round 2: sections 5 and 7 at 3, two errors. Round 3: section 7 at 3, two small errors in section 5. Round 4: every section at 4 or 5, no error. The final polish (step D of section 5 as measure, see, do) was checked by the expert: one sentence of section 7 corrected.
