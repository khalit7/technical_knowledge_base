# Fixing a slow query

Site: https://khalit7.github.io/technical_knowledge_base/engineering_foundations/topic_databases/fixing_a_slow_query/ (child of Topic: databases; the Notion page is not created yet)

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Lesson 6 of the databases course: one recorded hour of the chat product on 10 million messages, and the loop "Find it, explain it, change one thing, measure again" on five causes: an index without the order, N+1 queries, a condition the index cannot use, OFFSET, and a dict that spills (with a sort in an aside whose repair is measured, found slower and undone). PostgreSQL 18.7. Tabs: Reading, Advanced (sections 7 to 11 and the setup list of the older page "Query planning and performance", and the N+1 measurement of "SQL and data modelling"), Further reading. No video.
