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
| Lesson 3 | PUBLISHED 2026-12-23 (35 min + 13) | id 43f5c17b0d0d81d6bdbeffc38487a3a8; wiring pass next (wiring_todo.txt) |
| Lesson 4 | PUBLISHED 2026-12-23 | six rounds, plus a reading of section 6 after the last correction |
| Lesson 5 | PUBLISHED 2026-12-23 (31 min + 6), "The query planner" | folder query_planning_and_performance; old A7 to A11 leave when lesson 6 is out (l6/wiring.txt) |
| Lesson 6 | PUBLISHED 2026-12-23 (32 min + 6) | id 43f5c17b0d0d81cf901ecac2353f4905; next: the wiring of l6/wiring.txt (lesson 1 loses N+1, lesson 5 its old A7 to A11) |
| Lesson 7 | PUBLISHED 2026-12-23 (32 min + 6) | id 43f5c17b0d0d81f78d2ae4e3593ad6d3 |
| Lesson 8 | PUBLISHED 2026-12-23 (31 min + 7), "LSM-trees"; part 2 complete | brief_l8.txt; new folder lsm_trees; Notion 43f5c17b0d0d81ccac97cc5c3afb42f1 |
| Lesson 9 | PUBLISHED 2026-12-23 (33 min + 4), "Transactions and isolation" | folder transactions_and_concurrency; its deadlocks, vacuum and MVCC details move to lesson 10 later |
| Lesson 10 | PUBLISHED 2026-12-23 (34 min + 6) | id 43f5c17b0d0d81ea8622e240fdb78ac6; next: wiring of l10/wiring.txt (lesson 9 loses A5, A6, A7, A10; lesson 4 its HOT part) |
| Lesson 11 | PUBLISHED 2026-12-23 (33 min + 6), "Running Postgres"; part 3 has its lessons 9 to 11 | p11.txt, brief_l11.txt; PgBouncer 1.26.2 in ~/kb_data/db/pgbouncer |
| Lesson 12 | PUBLISHED 2026-12-23 (34 min + 4), "Caching" | l12/wiring.txt; rebuild in folder caching |
| Lesson 13 | PUBLISHED 2026-12-23 (34 min + 6), "Scaling a database" | p13.txt, brief_l13.txt; folder scaling_a_database |
| Lesson 14 | PUBLISHED 2026-12-23 (31 min + 6), "Analytics: column stores" | p14.txt; folder analytics_columnar_and_lakehouse |
| Lesson 15 | PUBLISHED 2026-12-23 (32 min + 4), "Warehouses and the lakehouse" | takes the lakehouse parts out of lesson 14's Advanced |
| Lesson 16 | PUBLISHED 2026-12-23 (31 min + 6), "NoSQL: start from the question" | p16.txt; folder nosql_in_practice |
| Lesson 17 | PUBLISHED 2026-12-23 (29 min + 4), "Search in a database: words and vectors" | p17.txt; folder search_and_vector_databases; the retrieval course owns BM25 and the vector index algorithms |
| Lesson 18 | PUBLISHED 2026-12-23 (27 min + 3), "Databases: the map" | the map, choosing table, atlas |
