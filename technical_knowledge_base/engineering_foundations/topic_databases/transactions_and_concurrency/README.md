# Transactions and isolation

Notion: https://app.notion.com/p/3ef5c17b0d0d8155aa64ddeb09da144e (child of Topic: databases)
Site: https://khalit7.github.io/technical_knowledge_base/engineering_foundations/topic_databases/transactions_and_concurrency/

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Lesson 9 of the databases course, the first of Part 3 "Many users at once", rebuilt in place on 2026-12-23 from "Transactions and concurrency: ACID, MVCC, isolation anomalies, locks". Two requests spend the same 90 credits and 60 are left: the transaction, ACID, the lost update, three repairs, snapshots and isolation levels, write skew, the retry loop, which level when; every run on PostgreSQL 18.7. Tabs: Reading, Advanced (the page's former Reading as A1 to A11: eight anomalies on PostgreSQL 16.2 and MySQL 9.7.2, SSI, MVCC, VACUUM, locks, deadlocks, optimistic concurrency, the retry benchmark, long and distributed transactions), Isolation lab (every recorded run of October 2026, step by step), Further reading. No child pages, databases or video.
