# Databases course: status

Works in the worktree ~/tech_knowledge_base_topic2 (branch topic2). Another session owns inference, SWE, LLM architecture and evaluation in ~/tech_knowledge_base: never edit those pages. Work folder: ~/kb_data/db/review_work. Method and tools: the ML fundamentals course's and the Math course's (`course_ops/STATUS.md` in each). Engines: ~/kb_data/db/env (micromamba, conda-forge; no Docker): PostgreSQL 18.7 with pgvector and contrib, Redis 8.12.2, DuckDB 2.0.1, RocksDB, SQLite. PgBouncer is not packaged: build it from source for lesson 11.

| Step | State | Notes |
|---|---|---|
| Course plan (src/course.md) | APPROVED 2026-12-23 | |
| Inventories | done 2026-12-23 | inv/inv_a.md, inv_b.md, inv_c.md; decisions.txt binds every lesson |
| Running world (src/world/) | done 2026-12-23 | key numbers recomputed by the lead; check_world.py 308 checks; templates in ~/kb_data/db/world |
| Lesson 0 (root) | PUBLISHED 2026-12-23 (27 min + 6) | |
| Lesson 1 | PUBLISHED 2026-12-23 (30 min + 8), "SQL: filter, join, group" | folder sql_and_data_modelling; its Advanced loses A4 to A11 when lessons 2 and 3 publish (wiring_todo.txt) |
| Lesson 4 | review round 3 | sections 6 and 9 were the weak ones |
| Lesson 2 | corrections after round 1 | l2/fix_r1.txt; new page sql_windows_and_writes |
| Lesson 9 | review round 1 | publish script l9/publish.py <pages> 30 4 |
| Lesson 3 | first draft | new folder data_modelling |
