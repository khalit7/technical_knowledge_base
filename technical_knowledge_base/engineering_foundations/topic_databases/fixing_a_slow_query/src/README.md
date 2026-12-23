# Source of Fixing a slow query

## Built as lesson 6 (2026-12-23)
A new page. The plan is `lesson_plan.md`; the course's world is `../../src/world/`.

- **Data**: `lesson6/measure.py` (the world's server plus pg_stat_statements on port 55406, a fresh copy of the big template, about two minutes, copy deleted at the end) writes `lesson6/l6.json`. Parts: `cases`, `more` (the join that spills in section 8, the sort at more settings, build times, the index on a day, what an ordinary role may do), `round2` (another large account, the export fetched by a program, the time spent in files), `polish` (how the pages of the screens divide, 28 to 32 MB), `hour` (the recorded hour, replayed three times before the repairs and once after each), `exercise`, `view` (the commands of the page, run as printed). The hour: 20,000 start screens, 400 of them by user 778, one report, one sorted export, one export in 500 screens; seed 6; the counts are our choice.
- **Canonical run**: calls and pages are the same in every replay; times are those of the replay with the middle total. After a new run the times in the text and in `51_js_fq_figs.js` (the spill, 245 and 151 ms) must follow: `lesson6/check_numbers.py` says which.
- **A trap in the recorder**: psycopg sends a small whole number as SMALLINT and a larger one as INTEGER, and pg_stat_statements then lists the same statement twice. The recorder always sends INTEGER.
- **Build**: `bash build.sh` runs `lesson6/build_data.py`, which writes `parts/50_js_fq_data.js` and fills the marks `@@OUT`, `@@PLAN`, `@@HOUR`, `@@LOOP`, `@@T@@` (reading time, `lesson6/time.txt`).
- **Figures**: `parts/51_js_fq_figs.js`.
- **Advanced**: A1, A2, A4, A5, A6 and A7 come from "Query planning and performance" (now lesson 5; its sections 7 to 11 and "What professionals set up"), A3 from section 12 of "SQL and data modelling"; ids and old numbers are kept. Measured on PostgreSQL 16.2: `inputs/`, scripts in `lab/` (records of how it was measured; `qpcommon.py` and `pgc.py` expect the older pages' data). `build_data.py` writes `parts/22_js_data.js` from them. `21z_js_adv_on.js` to `49_js_adv_off.js` attach these figures to the Advanced tab.
- **Checks**: `python3 lesson6/check_numbers.py`, `node check_page.mjs`, and from the repository's root `term_order.py`, `ledger.py check`, `checkpage.sh`, `verify_layout.mjs`.
- **Length** (audit, 230 words a minute): Reading 32 + 6 min; Advanced 25 + 1.

## Review as lesson 6 of the databases course (2026-12-23)
Four rounds, each with a new newcomer model and one expert who repeated the measurements on a server of its own; the reports are in `review/`. Section 8 (spilling to disk) stood at 3 in rounds 2 and 3, because nothing led from the example with two parts to the real plan with eight; in round 4 every section scored 4 or 5 (its long closed aside 3). The expert checked the final polish; its one correction is in.
