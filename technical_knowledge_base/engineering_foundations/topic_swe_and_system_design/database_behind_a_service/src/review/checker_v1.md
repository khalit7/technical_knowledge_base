# Checker v1, lesson 2 (explain-back answers against the lesson)

## Per section

**Opening: correct, complete enough.** The 50 charged, balance 5, one statement charging exactly 10, and the six ideas all match. Skipped: the setup details (container layout, repeats). Added: nothing the lesson does not say.

**1 Tables, keys and SQL: correct.** The four statements, the JOIN in one round trip, parameters stopping injection, and constraints checked on every write all match. Skipped: bigserial, the foreign-key worked failure (error 23503), the five tables themselves, the AT SCALE idempotency box. Nothing added.

**2 Indexes: correct on the numbers.** "6 rows, 8 pages, 0.006 ms" against "600,000 rows, 10,032 pages, 13.9 ms", 3,851 down to 65 reads a second, about three levels, 18 MB, and the "only queries matching its order" caveat all match. Skipped: the 2,320x figure, the build time (108 ms), the insert cost (0.38 s against 0.33 s), the "ten times larger table reads one more page" point, and the throughput argument itself (the reader replaced it with "Postgres became the busiest part"). Nothing added.

**3 Transactions: correct and complete.** 100 credits taken against 0, the all-or-nothing definition, the boundary rule, the third refund transaction, and "atomicity is about failures" all match. Skipped: the Python block, the 404. Nothing added.

**4 Isolation and the lost update: correct but incomplete.** All numbers match (50 charged, 182 of 200 lost, 953 retries). Skipped: the A/B step-through, the 40001 error, the 20-retry cap and the 2 to 6 requests that gave up (409). Most important, the explanation never says why the single UPDATE is exact, and the lesson does not say it either in this section (see below). Nothing added.

**5 Connection pools: correct.** 7.54 ms against 0.023 ms, 31x slower, 2% of throughput, 500 reads a second, the pool rule, the 100 ms limit giving 503s, and about 4 messages a second when holding through the reply all match. One overstatement: "the line grew without end". The lesson says it grew for as long as the load lasted (15 s). Skipped: the percentage table, the "make it 200" box, PgBouncer.

**6 Migrations: correct.** Metadata-only against rewrite, CREATE INDEX against CONCURRENTLY, the lock queue behind a 4 s transaction (3.5 s stall), lock_timeout capping stalls at 0.5 s, and expand then contract all match. Skipped: the rewrite's backlog (26, 6, 51 s), the retry timeline (8.5 s, 9.0 s), the batch-backfill rule, and the 251 reads over 100 ms even with the timeout. Nothing added.

**Summary: correct.** One detail the reader noticed is real: "re-checks the condition" appears only in the summary table.

## Where the lesson itself is probably unclear (the reader's reports hold up against the text)

1. **Section 4, Fix 2 (the most serious).** The lesson says "Postgres runs the two updates one after the other; B's finds the condition false". It never says that an UPDATE waits for the row lock and then re-checks its WHERE on the newly committed row. The only statement of this is the end summary. The definition of read committed ("every statement sees the rows as last committed when that statement started") seems to contradict the fix. The reader's suggested two-sentence addition is right.
2. **Opening setup: 50 connections against a pool of 10.** The text says the lab copy uses a pool of 10, then says "50 spends released on 50 connections opened beforehand", and section 4 says "each has its own connection from the pool". It is truly ambiguous whether the 50 went through the pool.
3. **Section 2, the throughput argument** ("2 ÷ 65 a second ≈ 31 ms of core time to each read ... three processes"). The direction (core time available per read, against needed) and the link to 13.9 ms are not stated. The "8 pages" for the index is also not reconciled with "about three pages".
4. **Section 5, why the wait grows before the pool is full** (30 ms p99 wait at 90% load), deferred to lesson 5 with no hint now.
5. **Section 3, "write-ahead log"** is cited as lesson 0's, but is likely absent from the lesson 0 summary.
6. **Section 6, "due"** is undefined in the figure description, and the 26 to 51 s backlog is admitted as unexplained.
7. **Smaller points:** "the app's five tables" follows a list of four (the fifth is not named until later); fetchval and fetch are unexplained; 409 is never introduced; created_at is not listed as a column.
