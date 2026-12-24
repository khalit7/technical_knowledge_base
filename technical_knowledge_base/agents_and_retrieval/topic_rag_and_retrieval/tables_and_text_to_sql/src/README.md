# Text-to-SQL: source

`bash build.sh` writes `../index.html` from `parts/` and `build_data.py` (the figures' data, the prompt of section 3, the reading time). Lesson 18 of the RAG course. Plan: `lesson_plan.md`; terms: `terms.json`; visuals: `viz_ideas.md`; old units: `ledger.json` (all stay on the GraphRAG page too).

- **Reading**: `20_read_a` (start, 1, 2), `b` (3, 4), `c` (5, 6), `d` (7, 8), `g` (9, summary). Ids and classes `tq-*`, CSS `03_tq_css.html`, figures `51_tq_figs.js`. **Advanced**: `30_tab_adv` (A1 to A5; A5, the table in A3 and the 6.5% in A1 came from lesson 17's page on 2026-12-24, with its data in `graphrag_and_structured_retrieval/src/data`).
- **Runs** (`runs/`, plan and dated additions in `PLAN.md`): `fetch_years.py`, `make_db.py` (the database, `out/wren.sql`), `wren_questions.py` (40 questions with reference queries), `wren_ask.py`, `bird_told.py`, `bird_tables.py`, `named_tables.py`, `bird_again.py`, `spider_again.py`, `table_text.py`, `cancer.py`, `extra.py`, `frontier.py` (Claude); `common.py` holds prompts, scoring and ranges, `gpu.sh` the server; `count.py` writes `out/results.json`; `hand_cases.py` prints the cases read by hand, `hand.json` holds the labels. The answers and databases are not in the repo.
- **Data**: BIRD development databases (dev.zip of bird-bench.github.io); corrected questions "Arcwise-Plat" from github.com/uiuc-kang-lab/text_to_sql_benchmarks (CC BY-SA 4.0); Spider databases (CC BY-SA 4.0); SciFact's marks; years from Europe PMC.
- **Checks**: `check_numbers.py` (the text against the runs), `check_page.mjs <shots folder>`.

## 2026-12-24, first build
- **Not planned, and said so on the page or here**: rows written out before counting (section 7), the whole database of the first table (section 4), reading Claude's 12 disagreements, all 339 lines for Claude.
- **Against expectation**: writing the rows out first does not help wren; the column descriptions add nothing we can tell; example values alone did at least as well on our own 40 questions as values with the note (35 and 33).
- **The story's repair** uses the prompt with the note; section 2's query comes from the prompt without it.
- **The hand labels** (40 + 12 BIRD cases, 64 cancer claims) are by one reader, an AI model; the page says so.
- **One study** (2831620) was not found and has no year.
- **Reading time**: about 5,000 words in the main line at 230 a minute, 22 minutes, plus 8 in closed boxes (after round 3).
- **verify_layout** reports the fetch of `kb_index.json` from a `file:` address as an error; it is the loader's, not the page's.

## Review

### 2026-12-24, round 1 (cold read passed: every section 4 or 5; checker; expert)
- **The note** for our tables is shown in section 3 and carried through 5 and 6; on our 40 questions we cannot tell whether it helps (33 against 35), so wren goes without it.
- **Section 4**: what is embedded; 23 of the 26 right answers without a needed table came from its name in the tables shown.
- **Section 5**: safety for SQLite (ATTACH, PRAGMA, one statement for each connection) and for servers; right answers after each round.
- **Section 6**: a table of the 40 cases; agreement counted among the queries that ran (7 of 42); the alarms moved to a closed box; case 726 is now "open".
- **Sources**: 207 of 498 corrected; the 16 systems were scored on 100 other questions; Spider 2.0's figures belong to different methods.
- No new model runs; `count.py` counts more from the saved answers.

### 2026-12-24, round 2 (cold read: only section 4 failed, 3; expert: three MUSTs)
- **Section 4** asks one question, how many tables; the prompts' make-up stands before the table; one comparison for "database first" (218 against 195, +5, 1 to 8), with its limit. 225 against 217 and the 26 answers are in the closed box.
- **Section 5**: the safety rule in plain words; ATTACH and PRAGMA, explained, in the closed box; one statement on a new connection for servers too.
- **Section 3**: our 19 and 35 of 40 in the main line; one sentence of advice on notes; "our own note" and "BIRD's notes" kept apart.
- **Section 6**: what is compared; the 169 are not all silent errors.
- New counts from saved answers only (`count.py`); the 33 is checked by a second program.

### 2026-12-24, round 3 (cold read: no section under 4; expert: no error; checker: no core step wrong)
- **Section 3**: "BIRD's hint" (one for each question) and "our note" (one for all) are different names now; our note's text and its 33 against 35 are in a closed box.
- **Section 4**: adding the tables that a found one names, and those that name it, would complete 95 of the 116 (`runs/named_tables.py`).
- **Section 5**: what goes back, how often, and what after the last failure; the box says what each of the two locks covers (tried again on two files).
- **Section 6**: how the 26 were found; when COUNT(*) is right. **Section 8**: the programmer plans the split.
