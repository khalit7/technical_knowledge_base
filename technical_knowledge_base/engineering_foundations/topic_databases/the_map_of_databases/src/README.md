# Source of Databases: the map

Lesson 18 of the databases course (new page, 2026-12-23), read last. The plan is `lesson_plan.md`; the course's world is `../../src/world/`. No measurement of its own: every number comes from a lesson.

- **Build**: `bash build.sh` writes `../index.html`. It runs `mk_lessons.py` (reads the lessons' built pages: titles, minutes, closing sentences, section numbers; writes `lessons.json`; stops if a wording of `quoted.json` no longer stands in its section) and `page_text.py` (`<<10#rv-lock>>` becomes a link with today's section number; the table of all lessons; the Interview tab). A lesson without an id in `pages.json` is named without a link and gets its link at the first build after the id exists.
- **When a lesson changes**: build, run `check_numbers.py`, and correct what it prints here.
- **Interview**: `interview.json` (question, lesson, sentences) and `interview.py`. All sentences are copied from the lessons' own answers; `check_numbers.py` compares them.
- **Database atlas**: `atlas/` (its own README) and `parts/33_*`, moved from the course's front page. Version, owner and licence of all rows were read again on 2026-12-23: `atlas/recheck.json`.
- **Figure**: `parts/23_js_md_figs.js`, the way of one charge in nine steps. The decision drawing is HTML (`#md-flow` in `parts/20_read_c.html`).
- **The SQL of the symptom table** was run on PostgreSQL 18.7 (template `pg_small`, one session waiting for another).
- **Reading time**: `reading_time.txt` (230 words a minute, `html_utils/audit_pages.mjs`, a little added for the tables).
- **Checks**: `check_numbers.py`; `node check_stages.mjs [folder]`; `terms.json` (term_order.py); `ledger.json` (ledger.py: the parts of the old front page that this page takes over); in `atlas/`: `test_atlas.mjs`, `recompute.py`, `check_versions.py`.

Own runs (`runs/`): `summary_table.py` (wish 3: the summary table by day and model has 1,253 rows in 8 pages; the blocker query and the slot query of section 5) and `parquet_events.py` (wish 7: 12 million events of 32 bytes in one Parquet file, 15.2 bytes each). Each takes an empty folder outside the repository; delete it afterwards. Wish 7's other numbers are lesson 8's (92 bytes of pages, 254 bytes written) and sums shown on the page.

## Review as lesson 18, the last of the course (2026-12-23)
Raw reports in `review/`. Four rounds. The hard wish (20,000 events a second) could not be decided by the page's own method at first; it is now worked out step by step. The answer contradicted the page's own rule for a second store (82% against 85% in lesson 17's test); the rule is now stated (5 in 100, a rule of thumb) and followed. The Database atlas moved here from the front page with all its sources; the move repaired source links in 300 cells.
