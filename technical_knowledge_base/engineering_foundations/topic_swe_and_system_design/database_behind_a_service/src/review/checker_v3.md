# Checker v3: lesson 2 against the reader's EXPLAIN BACK answers

## Per section

**Where we are:** Correct, complete. Skips only setup details (seed sizes, median of three for the balance of 5).

**1 Tables, keys, SQL:** Correct. Skipped: the five table names, the worked JOIN, RETURNING (no row on too low a balance), bigserial. Added: "which also prevents SQL injection" (the injection aside is closed, but parameters sent apart are in the main line; a fair inference). Nothing wrong.

**2 Indexes:** Numbers all correct (6 rows and 8 pages against 600,000 and 10,032; 0.006 against 13.9 ms; 0.43 against 31.7 ms; 3,851 against 65; 3 levels at 6 million). Skipped: that the app's read was slower than EXPLAIN reported (half the section's point), the index's costs in numbers (18 MB, 0.38 s against 0.33 s per 100,000 inserts), and the tempting box (a function on the column defeats the index). Added: "usually as a B-tree" (lesson: default kind; harmless).

**3 Transactions:** Correct, complete. Skipped the Python `async with` block and the 404 answer. Nothing added.

**4 Isolation:** Mechanism, three fixes, 182 of 200, 953 retries and the WHERE re-check are correct. Skipped: the two-request walkthrough, why CHECK (balance >= 0) cannot catch it, why one statement is cheaper (one round trip against four), the named rule "check-then-change in one place". The reader's "single statement fastest, lock close behind" matches the table, but never explains why the broken handler (364 ms) is slower than the lock (327 ms); the lesson does not either.

**5 Pools:** Correct (7.54 against 0.023 ms; 96 against 5,203; 500 a second; p99 51.4 and 207 ms; the 100 ms limit; the pool rule; about 4 a second; 10.73 s). Skipped: Part 1's caveat that the limit was not measured, the tempting box (max_connections, PgBouncer, "make it 200"), the link to Little's law, why the wait jumps before the pool is full. "10.73 s at the median" is really the p50 of the last third sent: compressed, not wrong.

**6 Migrations:** Correct (metadata-only against rewrite, 8.6 s, lock queue 3.6 s, lock_timeout, expand then contract). Skipped: ACCESS SHARE held by the long transaction (the cause of the queue), the batched backfill's reason, the invalid index a failed CONCURRENTLY leaves, why plain CREATE INDEX suits a quiet table. Nothing added.

**Summary:** Correct, complete.

## Where the lesson itself is probably unclear

1. **Section 2, "At the app".** The symptom and two tools (EXPLAIN EXECUTE, auto_explain) are in the main line; the cause is only in a closed aside. The reader's stops on "8 pages do not add up" and "8 users waiting on each other" (wrong for a closed loop) come from the same area.
2. **Section 5, load table.** "Reads per second" is the rate sent, but 542 against a 500 maximum reads as served. Part 1's cause (CPU on app core or Postgres) is admitted unmeasured, so its central claim rests on a guess.
3. **Section 6, timeline.** "Five seconds into each run one change starts" does not reconcile with the long transaction (5.0 to 9.0 s), the ALTER at 5.5 s and the try at 8.5 s without paper work. The rewrite aside reads as lab notes ("the review's, not measured here").
4. **Section 4, locking.** "Makes every other request wanting it wait" does not say whether a plain SELECT waits. The 409 requests (neither charged nor served) are left open.
5. **Section 3.** The snippet never checks whether the UPDATE changed a row, so a message looks free at balance 0; it is not said that the real app checks the conversation first.
6. **Section 1.** The idempotency path is half-told (who makes the key, what the retry gets), and one sentence is a lowercase fragment ("one table per kind of thing, like a DataFrame...").
