# Source of SQL: windows, steps and safe writes

Lesson 2 of the databases course (new page, 2026-12-23). The plan is `lesson_plan.md`; the course's world is `../../src/world/`.

- **Queries**: `lesson/queries.py` runs every query of the lesson, the Python programs `lesson/retry.py`, `lesson/reconnect.py` (through a small relay in `queries.py` that drops the server's answer to the first COMMIT) and `lesson/inject.py`, the read-only role and its limits, `charge()` on a connection without autocommit, a silent first connection and the tests with two sessions on PostgreSQL 18.7 (the course's `dbw.py`, port 55402; the argument is an empty folder; the server is removed at the end) and writes `lesson/pg.json`.
- **Build**: `bash build.sh` writes `../index.html`. `lesson/expand.py` turns `<!--sql:ID-->`, `<!--rows:ID-->`, `<!--frag:NAME-->`, `<!--table:NAME:columns-->`, `<!--py:NAME-->` and `<!--role:KEYS-->` in the parts into queries and recorded answers, and writes `window.SWQ` for the live boxes.
- **Figures**: `parts/23_js_sw_figs.js` (sw-f0 to sw-f9), from the course's small tables and `pg.json`.
- **Advanced and the exercises** come from the older page "SQL and data modelling" (now lesson 1): its sections 4, 5, 6 and 12 (without N+1), with their old ids and numbers, and its exercises 13 to 24 and 26 to 28. Their data with the recorded results was copied from there into `inputs/` on 2026-12-23, so this page does not depend on lesson 1's folder; `gen_js.py` writes `parts/32_js_data.js` from it. Their results: PostgreSQL 18.7, 2026-12-23. The other scripts in `parts/` for them (28 to 63) are unchanged copies, except the numbers and the storage key in `40_js_ex.js` and the height of the heading in `55_js_chk.js`.
- **Checks**: `lesson/check_numbers.py` (numbers in the text against `pg.json`), `check_lesson.mjs` (steppers, the switch, the injection inputs, all live boxes, the Advanced boxes, the exercises), `terms.json` (term_order.py), `ledger.json` (ledger.py; ids up to 457 are the older page's).
- The query of section 9 was written by us with typical mistakes; no model produced it, and the page says so.

## Review as lesson 2 of the databases course (2026-12-23)
Three rounds, raw reports in `review/`; the last round scored every section 4 or 5, the expert found no errors, and the final polish was checked by the expert.
