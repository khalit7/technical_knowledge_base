# Checker v2: lesson 2 against the cold reader's EXPLAIN BACK answers

Verdict: every explanation is correct. No statement is wrong, and nothing is added that the lesson does not say. The omissions are mostly detail; a few matter.

## Per section

**Opening/puzzle.** Correct. Skipped: "the median of three runs"; the 45 replies "given away"; that the 50 spends were released at the same instant on 50 network connections to the lab copy.

**1 Tables, keys, SQL.** Correct. Skipped:
- bigserial ids and why two inserts never collide;
- what the four statements do one by one (RETURNING, ORDER BY ... LIMIT);
- the "Tempting" box (a Python check protects only that code path);
- the seeded row counts.
The explanation puts SQL injection in the main line, but the lesson has it only in a closed aside.

**2 Indexes.** Correct: 6 rows against 600,000, 8 pages against 10,032, 0.006 against 13.9 ms, 3,851 against 65 reads a second, 3 levels at 6 million rows. Skipped:
- why the generic plan is slow (it expects 20 rows soon, the conversation has only 6, so the walk never stops early);
- the 2,000x ratio;
- the index's costs (18 MB, 0.38 s against 0.33 s for 100,000 inserts, a 108 ms build);
- the "Tempting" box (a composite index serves only "this conversation, newest first"; a function on the column defeats it);
- the interview estimate.
Blurred: "the app served 3,851 instead of 65" sets the index against the sequential scan. Without the index, the 65 comes from the generic plan, not the scan the 13.9 ms describes.

**3 Transactions.** Correct (100 against 0, WAL, boundary, refund). Skipped:
- the "Tempting" box (atomicity is not isolation);
- exactly what sits in the first transaction (conversation check, credit, message, history read) and in the second (the reply);
- that the 404 was the right answer.

**4 Isolation.** Correct, including the re-check of WHERE after the other transaction commits. Skipped:
- the measured loss (182 of 200 updates; the broken handler ended at balances of 3, 5 and 6);
- that the UPDATE waits on the row lock of an uncommitted change;
- that CHECK (balance >= 0) cannot catch the bug;
- that 2 to 6 of 200 serializable requests gave up with a 409;
- that the one statement needs one round trip against four;
- the "Tempting" box (it takes only three round trips of overlap, so a double-click is enough);
- the Flexcoin and Poloniex box.
"The one statement was fastest" is true (281 ms), but the gaps are small.

**5 Pools.** Correct (7.54 against 0.023 ms, 31x, 2%, 500 a second, the pool rule, 4 messages a second). Skipped:
- the open-loop table: 493 reads a second saturated, 99.1% and 89.9% answered with the limit, and the p99 explosion at 110%;
- why bursts hurt before the pool is full;
- the two ways out;
- the "Tempting" box (max_connections, PgBouncer).

**6 Migrations.** Correct. Two imprecisions:
- "queue for 3.5 s" is the change's duration; the slowest read was 3.60 s.
- "kept every stall under half a second": the lesson says "at most half a second" but then quotes 506 ms. The lesson is loose here, not the reader.
Skipped: the 689 slow reads; the lock-queue mechanism (ACCESS SHARE held by the long transaction, ALTER waiting, later requests queuing behind the ALTER); the batched backfill and its steps; "the old and new code run at once during a deploy".

## Where the lesson itself is probably unclear

1. **Puzzle: balance 5.** The reader asks why 50 requests end at about 5. Sections 4 and the summary never explain it.
2. **Section 2, generic plan.** The paragraph stacks prepared statements, five runs, messages_pkey and core-time arithmetic. The reader never learns that a primary key creates its own index, or why Postgres switches plans. The reader's suggested fix, a closed aside, is sound.
3. **Section 4, serializable.** The multi-row rule it is for appears only in an aside, in one clause. "About three round trips" against "four" is unreconciled (four counts BEGIN and COMMIT; three counts SELECT, UPDATE and COMMIT).
4. **Section 5, open loop.** The switch to an open loop is justified only by "lesson 5". The 7.54 ms connect against the 11.8 ms per-request cost leaves about 4 ms unexplained. The PgBouncer sentence never says app connections are mostly idle between transactions.
5. **Section 6, table before vocabulary.** "Metadata only" and the lock names come after the table of seven rows. The aside with "6, 54, 7 s" and "(none)" is garbled. The question of why CONCURRENTLY is not the only option, and what a failed concurrent build leaves, is open.
6. **Terms table.** Missing: driver, prepared statement, generic plan, ACCESS EXCLUSIVE and ACCESS SHARE. "Driver" is first used undefined in the setup. "idempotency_keys" is presented as already told in lesson 0.
