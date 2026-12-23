# Lesson 14, Analytics: column stores: plan (2026-12-23)

**Question:** why can another database answer a total over 10 million messages from 15 MB, when PostgreSQL reads 1.29 GB? **Slogan:** "Read only the columns you need."
**Before:** lessons 4 (pages, scan, index-only scan) and 5 (a plan's steps hand rows up). **Next:** lesson 15, Warehouses and the lakehouse. Opens Part 5, Other shapes of data.
**Puzzle:** tokens per sender: 1,294,901,248 bytes against 14,960,275, without an index. Where did the rest go?

| # | Heading | Worked instance (eight messages) | The same thing in the real run |
|---|---|---|---|
| 1 | OLTP and OLAP | chat 1: 28 of 56 values; tokens per sender: 16 of 56 | 42 values or fewer for half of the chats; 20 million |
| 2 | The column store | the file in two orders; one row back and one new row: 7 places | 1,294.9 to 145.6 MB |
| 3 | Compression by column | sender: 79 to 22 bytes; sorted, two runs | 105.6 to 1.3 MB; sorted, 5,388 bytes; every column in one table |
| - | The puzzle solved | | 1,294.9 - 1,149.3 - 130.9 + 0.3 = 15.0 MB |
| 4 | Skipping blocks | two blocks of four, 3 March opens one | 1 September: 1 of 82 row groups in order of time, 82 of 82 shuffled |
| 5 | Vectorised execution | 8 calls or 2; 47 + 30 = 77 | 10,000,000 or 4,883 calls (counted) |
| 6 | Parquet | | the real footer; two logged reads; four questions in one table |
| 7 | DuckDB | a pandas table of three rows | the puzzle; tokens per model |
| - | Which one, when? | message 8, counted late | by id 32,768 against 2,483,347 bytes; first steps in PostgreSQL; nightly export |

**Traps to defuse in the text:** bytes are not time (87 times against 19 times); threads must be equal on both sides; the body column's compression is a product of our generator; statistics help only when the rows are in order; over HTTP the puzzle transfers 33 to 77 MB, because DuckDB joins two pieces into one request; the end of the file is read as a blind 262,144 bytes, not as the footer's 77,754.
**Which run is canonical:** one thread (20 of 20 runs read the same bytes). With more threads DuckDB sometimes joins two pieces in one longer read: said in an aside.
**Asides (closed):** why 11 bits; why reply_to grew; how the bytes were counted; why not an index; why the footer is last; the sum behind 145.6 MB; could body and id be smaller; 200 or 16,000 bytes of log; can joined requests be switched off. (Do the parts add up, and a covering index for the total: Advanced, A5 and A1.)
**Figures:** grid with two questions (1); the file in two orders, 6 steps (2); dictionary and runs, percent left (3); three bars (puzzle); ranges of 82 row groups (4); calls (5); file map (6). All 2D.
**Advanced:** the old Reading whole, A1 to A12, ids kept. A8 to A10 and A12 wait there for lesson 15. **Lab:** unchanged, with a line saying that its data are the earlier generator's.
