# Lesson 7, The write-ahead log: plan

Question: what survives when the power goes? Puzzle: 1,000 commits answered, the server killed, the table's file holds 9 pages of zeros; after the restart all 1,000 rows are there and none of the 500 uncommitted ones.
Running instance: lesson 2's charge (message 8, Karim, 32 credits, 90 to 58). It changes three pages (charges, its primary key index, credits), makes four records (72 + 64 + 72 + 40 = 248 bytes) and is followed through every section with one drawing: memory, log and files side by side.

| # | Core idea | Worked instance | Evidence (lesson7/l7.json) |
|---|---|---|---|
| 1 | The dirty page | 16 bytes of new numbers on 3 pages of 8,192 | arithmetic |
| 2 | The write-ahead log | the four records with their positions; pages carry 72, 136, 208 | charge, rule, yourself |
| 3 | Commit | flushed up to -104, -104, -104, then 248; 1, 27, 360 pages: one flush each | charge, one_flush, puzzle |
| 4 | Recovery | three pages, one already written back: again, again, skip; then the puzzle | charge, puzzle |
| 5 | The checkpoint | 20,000 changes with 0, 3, 19 checkpoints: pages written against log to replay | checkpoints |
| 6 | The full-page image | first change of a page 7,160 bytes, the next 112; the log totals of section 5 | image, checkpoints |
| 7 | Group commit | 1, 4, 16, 32 clients: 1.0, 2.0, 7.9, 15.7 commits per flush | group |
| 8 | Asynchronous commit | 1,000 of 1,000; 413 to 656 of 30,000 lost, always the last, never half | asynchronous |

Why full_page_writes is off in the charge run: with images on, recovery lays the image down and compares nothing (xlogutils.c, BLK_RESTORED), so the comparison of positions could not be seen. Said in section 4, paid back in section 6.
Said on the page: a kill is not a power cut (fsync off loses nothing here; torn pages do not happen here).
Tempting wrong ideas: the table's file is the database; recovery undoes the unfinished; "invalid record length" is damage; asynchronous commit is the same risk as fsync = off.
Advanced: old sections 3 and 4 of "Storage engines and indexes", durability of "Transactions", the log part of "Running Postgres", with their 16.2 numbers named as such and the 18.7 ones beside them; the 25,936 bytes explained (the visibility map's page and a hint).
Next: lesson 8 (wider) or lesson 9.
