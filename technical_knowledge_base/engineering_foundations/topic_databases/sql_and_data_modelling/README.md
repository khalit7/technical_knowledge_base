# SQL: filter, join, group

Notion: https://app.notion.com/p/3ef5c17b0d0d813980dcd474e19f6c3f (child of Topic: databases)
Site: https://khalit7.github.io/technical_knowledge_base/engineering_foundations/topic_databases/sql_and_data_modelling/

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Lesson 1 of the databases course since 2026-12-23: the Reading tab teaches filtering, NULL, joins, grouping, fan-out and the order of evaluation on the course's five small tables, each query with its answer from PostgreSQL 18.7 and a live box. The former page ("SQL and data modelling: queries, joins, schema design, normalisation, migrations") has been shared out since lessons 2 and 3 were published (2026-12-23): its sections 1 to 3 are the Advanced tab here (A1 to A3); the N+1 half of section 12 is with lesson 6, "Fixing a slow query"; sections 4 to 6 and the rest of 12 are with "SQL: windows, steps and safe writes", sections 7 to 11 and "ALTER TABLE, measured" with "Data modelling".

The Advanced tab: the query pipeline hero and an annotated schema; evaluation order and three-valued logic; joins as a grid of pairs (semi, anti, the NOT IN NULL trap, fan-out on real data); GROUP BY against OVER on the same rows, FILTER and ROLLUP; a short review checklist. Every example runs in the page's SQLite beside its PostgreSQL 18.7 result. Tabs: Reading (30 min, plus 8 in closed asides), Exercises lab (13 graded exercises, numbers 1 to 12 and 25 of the old 28), Advanced (15 min, plus 5), Further reading. No child pages, databases or video.
