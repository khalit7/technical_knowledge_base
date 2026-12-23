# The query planner

Notion: https://app.notion.com/p/3ef5c17b0d0d817f9e15f445b079e9c8 (child of Topic: databases, https://app.notion.com/p/3cd5c17b0d0d815d8841ec845f5f3324)
Site: https://khalit7.github.io/technical_knowledge_base/engineering_foundations/topic_databases/query_planning_and_performance/

Lesson 5 of the databases course (rebuilt 2026-12-23; before that "Query planning and performance: EXPLAIN, statistics, slow queries, tuning"). Reading: why the tokens that the assistant wrote for users in New York and Los Angeles take 2,441,049 page visits, or 167,375 after CREATE STATISTICS and ANALYZE: the query plan, cost, statistics, the independence assumption, the three joins, reading EXPLAIN ANALYZE. Advanced: the earlier page, A1 to A6, connection pooling and learned optimizers; its A7 to A11 (workflow, fixes, settings, prepared statements, regressions) moved to lesson 6, "Fixing a slow query". The description below is of the whole earlier page. Plan reading lab: eight plans from PostgreSQL 18.7 on the course's tables.

The Advanced tab, as described when it was the page: HTML-only page, built 2026-10-04, rebuilt 2026-10-24 to the teaching contract; 2026-11-06: split layout, three 3D stages and step lists. `index.html` is the whole page; source in `src/` (see `src/README.md`).

- **Reading** (46 minutes, plus 10 in closed details): the idea in one screen with a 3D hero (the slow title search, predicted and run); what a planner does; the cost model with a 3D stage of the three access paths and the calculator inline (formulas reproduce 150 of 150 EXPLAIN figures); statistics (pg_stats, sample size, staleness, extended statistics); why estimates fail (independence, joins, patterns, parameters; Leis et al. 2015); the three join algorithms measured, and join ordering (dynamic programming against GEQO); reading EXPLAIN, with a real plan as a 3D tree, estimated against actual rows at every node; the slow-query workflow (pg_stat_statements, auto_explain, a replayed workload); fixes ranked with N+1, batching, offset against keyset pagination and connections measured; settings (work_mem spills and parallel workers measured, random_page_cost corrected, JIT); prepared statements and a measured generic-plan regression; plan regressions and pinning (pg_hint_plan measured); production setup; learned optimizers (Neo, Bao, Balsa, QORL corrected) in a closed block.
- **Plan reading lab**: eight real EXPLAIN (ANALYZE, BUFFERS) plans to diagnose, with answers.
- **Further reading**.

Measured on PostgreSQL 16.2 with the root's chat dataset plus one 4M-row billing table.
