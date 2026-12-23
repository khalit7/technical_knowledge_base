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
| Lesson 3 | corrections after round 1 | l3/fix_r1.txt; new folder data_modelling; sections 4 and 9 at 3, nine expert errors |
| Lesson 4 | corrections after round 4 | l4/fix_r4.txt; only section 6 at 3; publish with retitle.py 4 <pages> --skip=<drafts> |
| Lesson 5 | first draft | brief_l5.txt; folder query_planning_and_performance |
| Lesson 6 | brief ready | brief_l6.txt; start after lesson 5's draft |
| Lesson 7 | first draft | brief_l7.txt; new folder write_ahead_log |
| Lesson 9 | PUBLISHED 2026-12-23 (33 min + 4), "Transactions and isolation" | folder transactions_and_concurrency; its deadlocks, vacuum and MVCC details move to lesson 10 later |
