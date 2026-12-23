# Lesson 0 (Topic: databases, the course root): the plan

Written before the HTML, 2026-12-23. Course plan: `course.md` (row 0); world: `world/README.md`, stage 1 and 2. Numbers: `lesson0/l0.json` (`lesson0/l0_runs.py`).

## Opening
First page of the subject, no prerequisites but Python. Puzzle: the chat product keeps eight messages in chats.json, the program has about fifteen lines, and it works. Then the product has users: what breaks first?
Core ideas (10): the data file; full scan; atomic write; lost update; database; table, row, column, key; query and SQL; index; transaction; the kinds of databases.

## Sections (question; instance; statement; wrong idea; check)
1. **The data file**: Karim's "Thank you!" added by read all, change, write all. Why all of it: the closing bracket, and a longer value in the middle moves the rest. A sensible start.
2. **Full scan**: two of eight messages wanted, all eight read. 1,223, 1,555,146 and 157,513,898 bytes. Wrong idea: keep the list in memory.
3. **Atomic write**: killed at half: 778,662 bytes, 5,010 messages, the file no longer opens. Rename repairs this one failure; price: all bytes again.
4. **Lost update**: read, read, write, write: 9 messages, not 10, both programs report success. Lock: 10, one at a time.
5. **Three repairs** in one table: failure, repair, what is left to you, the promise. Slogan.
6. **Database**: a program that owns the files. Before and after drawing. Price.
7. **Table, row, column, key**: message 7, chat 4, user 2. A message for chat 99 is refused.
8. **Query and SQL**: WHERE, then the count per chat, live. What, not how.
9. **Index**: chat 500,025 among 10 million messages: 158,069 pages or 12. Wrong idea: a database is fast by itself.
10. **Transaction**: the kill again (9 messages: Emma's committed one is there, Karim's is not), the two writers again (10). Wrong idea: a database makes every collision safe (credits, lesson 9).
11. From Python: sqlite3 at once, psycopg against the server; parameters.
12. When a file is still right; SQLite as the middle way.
13. **The kinds of databases**: four rows, one line each.
Then summary, interview, the course map, the ten earlier pages (closed).

## Not in the main line
fsync, page cache, isolation levels, write-ahead log by mechanism, B-tree, normalisation, NULL (lessons 1, 3, 4, 7, 9).

## Advanced tab
The old Reading tab, whole, with its ids; sections 1 to 8 are A1 to A8. The other tabs unchanged after it.
