# Checker v5: lesson 2 against the reader's explanations

## Section by section

**Where we are.** Correct and complete. It covers the shared rows, 50 charged with the balance ending near 5, the run-to-run variation, exactly 10 with one statement, and the setup. Nothing wrong, nothing invented.

**1. Tables, keys and SQL.** Correct. Not covered: the five tables by name, and the real reason credits sit in their own table.

**2. Indexes.** Correct. The figures match (6 against 600,000 rows; 8 against 10,032 pages; 0.006 against 13.9 ms; 3,851 against 65 reads a second; 18 MB). Skipped: the app's own read (0.43 against 31.7 ms) and why it was slower than EXPLAIN said. The generic-plan story shrinks to "preferably on the plan the app really runs".

**3. Transactions.** Correct and complete (100 against 0, the `async with` block, the UPDATE-0 check, the boundary rule, the refund transaction). Skipped: the write-ahead log. Nothing invented.

**4. Isolation and the lost update.** Correct, with one imprecision. Quote: "transactions, the event loop and threads are not the cause or the cure". The lesson says only that atomicity alone is no cure, and fixes 1 and 3 run inside transactions. Skipped: 182 of 200 lost updates, the 50-at-10 retry counts. The costs (281, 327, 368 ms; 953 retries) are right.

**5. Connection pools.** Correct (31 times slower, 2%, 500 a second, p99 25.6 to 207 ms, the 100 ms limit, 4 against 6 messages a second). Skipped: why the wait rises before the pool is full (random bursts) and the open-loop definition.

**6. Migrations.** Correct. Skipped: why expand-then-contract is needed (old and new code run together in a deploy), why the default is set last, and that 2 attempts gave up before the third got the lock.

**Summary.** Correct.

## Reader errors outside the explain-back answers
- "the broken handler... the slowest": it is not; serializable is slower (368 against 364 ms).

## Where the lesson itself is probably unclear
1. **Five tables against the outbox.** Section 1 says "five tables", and the figure caption says "Not drawn: the outbox table".
2. **Why credits are a separate table.** The sentence leans on section 4's locks and cannot be reconstructed at that point.
3. **Section 1 idempotency box.** It uses insert-waits, rollback and 409 before they are taught. 409 means "still in progress" here and "conflict, try again later" in section 4. It can be mistaken for the fix to the puzzle.
4. **Section 2, 3 levels against 8 pages.** The main line does not reconcile them; the breakdown is in a closed aside. "Id written into the text" seems to contradict section 1's parameter rule, and the reason sits in an aside.
5. **Section 4 costs paragraph.** The broken handler's timing is "not measured". 2 to 6 requests gave up (409) beside "updates lost: 0" and "every one should be charged". Write skew is added in the same paragraph. Dense.
6. **Section 5 Part 1.** The parenthesis with 7.54, 8.14, 11.8 and 3.7 ms, Docker port forwarding against network, and scram-sha-256 with 4,096 rounds buries the simple point.
7. **Section 6.** "Deadlock" and "unique index" are undefined. The 1.70 to 2.90 ms coincidence is hard to parse. The rule and summary say "build indexes CONCURRENTLY" and drop the quiet-table exception.
8. **Summary.** "Rewrites and plain index builds block" overstates (plain CREATE INDEX blocks writes only). "Check with EXPLAIN ANALYZE" conflicts with section 2's aside.
9. **Production notes.** "(being rebuilt)" after lessons 1 and 3 reads like a note to the authors.
10. **Opening setup.** "Test client" and "variant chosen per request" are not explained.
