# Lesson 15, Warehouses and the lakehouse: plan

Question: how does a folder of files behave like a table? Puzzle: a job deletes Lucia's 46 messages by rewriting 7 of 428 files; a count in the middle gives 10,193,045. Marked "wider". Prerequisite: lesson 14.
Running instance: files a (1, 2), b (3, 4), c (5, 6), d (7, 8); lists 3, 4, 5; Lucia wrote message 5; file e holds message 6 alone.

| # | Core idea | Worked instance | Evidence (lesson15/l15.json) |
|---|---|---|---|
| 1 | The data warehouse | 1,440 against 10 machine-minutes | by hand |
| 2 | The object store and the data lake | put, get, list, delete; what a folder lacks | puzzle, lost, columns, S3's documentation |
| 3 | The table format | append d, replace c by e, two readers; top file, short list, parts | lake_1, look, table |
| 4 | The snapshot | the five steps of a deletion: list 4, list 6, expire, remove c, remove the old lists | lake_2, expire |
| 5 | Optimistic concurrency | 9 and 10 from list 6 | lake_3, writers |
| 6 | Skipping files | four files, 3 March | prune, partition, chunks, users |
| 7 | Compaction | 1,440 x half the last top file | small, top |

Tempting wrong ideas: another order of the steps saves the folder; deleted means gone; expiring removes the files (or the old top files); partition by user; fresher is free.
Departures from the brief: its idea 6 became two sections; partitioning runs on a stored day column (`day(sent_at)` needs pyiceberg-core, not installed); what a folder lacks is a section of its own.
Next: lesson 16 (NoSQL).
