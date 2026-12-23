# Databases: course plan

Approved by Khalid on 2026-12-23. Level: from zero, for an AI engineer who has used a little SQL but never studied databases or run one in production. Goals: build it, know the internals, judge and debug, answer interview questions. Evidence: real engines on the CPU, without Docker and without a GPU. Old pages are reused, restructured, retitled or split; nothing true is lost (ledger). Each lesson publishes after at most six review rounds and a final polish; his own reading decides reworks.

**Spine:** a database is a promise about shared data (it finds it fast, keeps it after a crash, and keeps people out of each other's way), and every part of it exists because a plain file breaks that promise somewhere.
**World:** the data of one chat product ([world/README.md](world/README.md)), the same kind of app as in the system design course. It starts as a few users, chats and eight messages that can be checked by hand, and grows to 100,000 users, 1 million chats and 10 million messages in a real PostgreSQL.

| # | Page (folder) | The question it answers | World stage | Slogan | Path |
|---|---|---|---|---|---|
| **Part 1** | **Asking and shaping** | How do you store facts so that any question can be asked later? | | | |
| 0 | Topic: databases (root, rebuilt) | Why not just keep it in a file? | chats.json with eight messages: slow to search, half-written after a crash, one of two writers lost | "A file keeps bytes; a database keeps promises." | core |
| 1 | SQL: filter, join, group (sql_and_data_modelling, rebuilt; retitled) | How do you ask a table a question? | the small tables, by hand and live in the page | "Say what you want, not how to get it." | core |
| 2 | SQL: windows, steps and safe writes (new: sql_windows_and_writes) | How do you ask harder questions, and check SQL that an LLM wrote? | tokens per user per day, the previous message, a retry that must not charge twice | "Name the steps; then check each one." | core |
| 3 | Data modelling (new: data_modelling) | Which tables should exist, and how do you change them later? | one wide table that contradicts itself, taken apart; a column added while the app runs | "One fact, one place." | core |
| **Part 2** | **Inside one database** | How does it find one row among millions, and survive a crash? | | | |
| 4 | Pages and B-tree indexes (storage_engines_and_indexes, rebuilt; retitled) | How do you find one row among 10 million? | the messages of one chat: pages read without and with an index | "Read a few pages, not all of them." | core |
| 5 | The query planner (query_planning_and_performance, rebuilt; retitled) | How does the database choose a way to run your query? | EXPLAIN on the 10 million; one wrong estimate | "It guesses how many rows, then takes the cheapest way." | core |
| 6 | Fixing a slow query (new: fixing_a_slow_query) | It is slow: what do you do first? | five slow queries of the product, each found, explained, fixed, checked | "Find it, explain it, change one thing, measure again." | core |
| 7 | The write-ahead log (new: write_ahead_log) | What survives when the power goes? | a server killed in the middle of writes, then its recovery | "Write down the change before you make it." | core |
| 8 | LSM-trees (new: lsm_trees) | What if you mostly write? | the message log in RocksDB beside PostgreSQL | "Write now, sort later." | wider |
| **Part 3** | **Many users at once** | What happens when requests meet, and who keeps it running? | | | |
| 9 | Transactions and isolation (transactions_and_concurrency, rebuilt; retitled) | What goes wrong when two requests meet? | two requests spend the same credits | "All of it or none of it, as if you were alone." | core |
| 10 | Row versions, locks and vacuum (new: row_versions_locks_and_vacuum) | How does the database keep them apart? | the credits row, version by version; a deadlock; a table that swells | "Do not overwrite: write a new version, clean up later." | core |
| 11 | Running Postgres (running_postgres_in_production, rebuilt; retitled) | What must you know before you are on call? | a backup restored, a standby promoted, a pool that runs out, a lock queue | "A backup you have not restored is a hope." | core |
| **Part 4** | **More load, more machines** | What do you do when one server is not enough? | | | |
| 12 | Caching (caching, rebuilt; retitled) | When is a copy worth it, and when is it wrong? | the chat list in Redis | "A cache is a copy that can be wrong." | core |
| 13 | Scaling a database (scaling_a_database, rebuilt) | One server is full: what next? | replicas, partitions, then shards by user | "Climb one step at a time; the shard key is the door that locks." | core |
| **Part 5** | **Other shapes of data** | What if rows in a table are the wrong shape? | | | |
| 14 | Analytics: column stores (analytics_columnar_and_lakehouse, rebuilt; retitled) | Why is DuckDB so much faster at totals? | tokens per model over the 10 million messages | "Read only the columns you need." | core |
| 15 | Warehouses and the lakehouse (new: warehouses_and_the_lakehouse) | How does a folder of files behave like a table? | the same messages as Parquet files under a table format | "Files that never change, and one pointer that moves." | wider |
| 16 | NoSQL: start from the question (nosql_in_practice, rebuilt; retitled) | When is Postgres the wrong choice? | the latest 50 messages of a chat, stored four ways | "Start from the question, then choose the layout." | core |
| 17 | Search in a database: words and vectors (search_and_vector_databases, rebuilt; retitled) | How do full-text and vector search work inside a database? | find the message about the refund, in other words | "Words for what it says, vectors for what it means, and WHERE for who may see it." | core |
| 18 | Databases: the map (new: the_map_of_databases, read last) | Which database for this problem? | everything side by side; the atlas of the old front page | "Start with one PostgreSQL; add a second store for a reason you can count." | core |

19 lessons: 17 core, 2 wider (8 and 15). No core lesson needs a wider one.

## What every lesson does
- The header names its part and place, with the strip of the five parts under it. The first lesson of a part opens with what the part is for; the last closes with the part's recap and one skippable combined problem.
- Opens with a puzzle on the chat product; one core idea per section, a heading by its standard name, defined first; the small tables by hand before the 10 million; code he can run with its real output; "In a real system" boxes tie it to an AI engineer's work (LLM products included); interview questions, closed; a summary for later.
- SQL runs live in the page wherever the old engine allows it, beside PostgreSQL's own result.
- Reading at most 35 minutes. Old dense material goes to the Advanced tab, whole, with its ids.

## Evidence
- One PostgreSQL throughout: 18.7. Other engines at the version installed (Redis 8.12, DuckDB 2.0, RocksDB 11, SQLite 3.55). Old measurements from other versions are run again, or stay in Advanced with their version named.
- **Counts before clocks.** Another job shares this computer. A claim rests on something that does not change with load: pages read, rows visited, bytes written, versions kept. A time is a median of repeats, marked "rough", with what else limits it (cached or not), and never decides a claim that a count can decide.
- A failure is shown by making it happen (a killed server, two open sessions), never only told.

## Boundaries
- **System design** (topic_swe_and_system_design, another session's; never edit): lesson 2 there is a service's first database; this course goes deeper and restates nothing beyond a clause. Queues in Postgres, idempotency across services, replication lag and consistency models, consensus, load testing and percentiles stay there. Lessons 9, 11 and 13 link.
- **RAG and retrieval** owns the vector index algorithms (HNSW, IVF, quantisation), chunking, rerankers; lesson 17 teaches what search inside a database needs, in a clause each, and links.
- **Operating systems** owns fsync, the page cache and file systems; lessons 4 and 7 use them in a clause.
- **Hardware** owns the latency of memory and disks. **Inference** owns the KV cache and prefix caching: lesson 12 links and keeps semantic caching. **Data curation** owns dataset pipelines: lesson 15 links.
- **Math and ML fundamentals**: ranking metrics (recall@k) are linked from lesson 17.

## Prerequisites (pages.json)
Lesson 0: none. Lessons 1 to 7: the lesson before. 8: lesson 7. 9: lesson 7. 10: lesson 9. 11: lesson 10. 12: lesson 9. 13: lessons 11 and 12. 14: lesson 5. 15: lesson 14. 16: lessons 7 and 9. 17: lesson 5. 18: lessons 13, 14, 16 and 17.

## Order of work
World and inventories first; then lesson 0; lessons 1, 4 and 9 open their parts; the rest as their prerequisites pass. Up to seven agents at a time, no more than three measuring at once.
