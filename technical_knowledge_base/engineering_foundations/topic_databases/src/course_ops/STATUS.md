# Databases course: status

Works in the worktree ~/tech_knowledge_base_topic2 (branch topic2). Another session owns inference, SWE, LLM architecture and evaluation in ~/tech_knowledge_base: never edit those pages. Work folder: ~/kb_data/db/review_work. Method and tools: the ML fundamentals course's and the Math course's (`course_ops/STATUS.md` in each). Engines: ~/kb_data/db/env (micromamba, conda-forge; no Docker): PostgreSQL 18.7 with pgvector and contrib, Redis 8.12.2, DuckDB 2.0.1, RocksDB, SQLite. PgBouncer is not packaged: build it from source for lesson 11.

| Step | State | Notes |
|---|---|---|
| Course plan (src/course.md) | APPROVED 2026-12-23 | |
| Inventories | done 2026-12-23 | inv/inv_a.md, inv_b.md, inv_c.md; decisions.txt binds every lesson |
| Running world (src/world/) | done 2026-12-23 | key numbers recomputed by the lead; check_world.py 308 checks; templates in ~/kb_data/db/world |
| Lesson 0 (root) | PUBLISHED 2026-12-23 (27 min + 6) | |
| Lesson 1 | PUBLISHED 2026-12-23 (30 min + 8), "SQL: filter, join, group" | folder sql_and_data_modelling; its Advanced loses A4 to A11 when lessons 2 and 3 publish (wiring_todo.txt) |
| Lesson 2 | PUBLISHED 2026-12-23 (33 min + 13), sql_windows_and_writes | id 43f5c17b0d0d81459c1be7dd9b464d7e |
| Lesson 3 | round 3: 4 or 5 except sections 8 and 9 (3); corrections | l3/fix_r3.txt; publish with l3/publish.py <pages>; Notion id 43f5c17b0d0d81d6bdbeffc38487a3a8 |
| Lesson 4 | PUBLISHED 2026-12-23 | six rounds, plus a reading of section 6 after the last correction |
| Lesson 5 | corrections after round 1; the puzzle is not sound (expert E1) | l5/fix_r1.txt |
| Lesson 6 | first draft | brief_l6.txt |
| Lesson 7 | corrections after round 1 (all 4 or 5; expert: 8 errors in conclusions) | l7/polish.txt; then expert check, then publish; Notion id 43f5c17b0d0d81f78d2ae4e3593ad6d3; publish script still to write (after lesson 4 is live) |
| Lesson 9 | PUBLISHED 2026-12-23 (33 min + 4), "Transactions and isolation" | folder transactions_and_concurrency; its deadlocks, vacuum and MVCC details move to lesson 10 later |
| Lesson 10 | first draft | brief_l10.txt; new folder row_versions_locks_and_vacuum |
