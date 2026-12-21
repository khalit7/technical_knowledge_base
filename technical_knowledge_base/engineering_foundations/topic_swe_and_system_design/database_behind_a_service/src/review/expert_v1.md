# Lesson 2 (database_behind_a_service): expert review v1

Scripts: ~/kb_data/swe/review_work/expert_l2/ (recompute.py; plancheck.py, run on a seeded postgres:17.6 under the docker lock, removed after).

## Errors
1. **S2, the plan.** The page says "Parallel Seq Scan on messages (3 processes)", "each scan ran as three processes in parallel", and that the runs "did not split where the rest goes". That plan holds only for EXPLAIN on literals. The app's read is an asyncpg prepared statement. After 5 executions Postgres switches it to a generic plan: `Index Scan Backward using messages_pkey`, Filter conversation_id = $1, Rows Removed 599,994, serial, 28.8 ms. Timed through asyncpg: 12 ms for the first 5 executions, then 28.1 ms. That matches the run's own split (Server-Timing db 30.2 to 31.2 ms, net+framework 0.8 to 0.9 ms). Fix: the app's 31.7 ms is a serial walk of the primary key under a generic plan, which is also what limits it to 65/s.
2. **S2: "finding it in a table ten times larger reads one more"**. bt_metap gives level 2 (three levels) at 600k rows (2,336 pages) and still level 2 at 6M (43,756 pages, and after REINDEX). Fix: "the same three levels; a fourth comes at roughly a hundred times more".
3. **S3: "100 users paid"**. atomicity(9) sends all 100 messages for one user. Fix: "100 messages were charged and never stored".
4. **S4: "200 users were charged"**. All 200 spends hit one row (uid 8). Fix: "200 spends were charged".
5. **S5: "an immediate 503"**. The 503 comes after the full 100 ms wait (acquire(timeout=0.1)). Fix: "a 503 after 100 ms".

## Overlapping repeats
- **Migrate repeat 3 (23:06:14 to 23:09:47) differs.** The run first found port 55432 taken ("port still in use", 23:04:43). Its DDL timings are out of line:
  - ADD COLUMN: 143 ms, against 7 to 9 ms in the other repeats;
  - rewrite: 16.7 s, against 8.2 and 9.7 s;
  - CREATE INDEX: 3.3 s, against 1.1 and 2.2 s;
  - 310 reads timed out.

  Its pre-change reads were normal; the cause is not established.

  Quoted from this repeat: "(8.2 to 16.7)", "(1.1 to 3.3)", "51 s", "310 reads", and "2,189 of 3,153" (the median is repeat 3). A2 calls it only "the noisiest". Rerun repeat 3, or flag it.
- **Index repeat 1 overlapped lesson 1's light stream phase.** It is within 1 to 8% of the others: no material difference.
- **tx overlapped lesson 1's smoke run.** The counts are unaffected and the medians stand.

## Doubtful but defensible
- "2,320 times": 0.006 ms is rounded, so say "about 2,000".
- "max_connections (100 by default)" and "80 in all, under Postgres's 100": the course's Postgres runs with 200 (stacks/base.yaml). Say so.
- The 786 MiB table outgrows shared_buffers (256 MB): a likely part of the slow backlog.
- "within one round trip of each other": the naive window is BEGIN, SELECT, UPDATE, COMMIT, about three round trips.
- Poloniex "12.3% of its funds": CoinDesk says 12.3% of its bitcoins; the owner's post (bitcointalk topic 499580) returned 403. Flexcoin's primary statement was on flexcoin.com; the archive was unreachable, so PCWorld (2014-03-05, quotes confirmed) stays the source. The $600,000 is a press conversion.
- Stripe 2017-02-02: the copy ran as an offline Hadoop/Scalding job over snapshots plus "a fleet of processes". "Never as one long locked change" is a gloss, and the post names no database. "The uniqueness Stripe promises is the database's primary key" is an inference. The 24 hours applies to API v1 (published.json).
- OWASP A03:2021 has been superseded by the 2025 list (Injection A05:2025, from memory).

## Checked and correct
- **Recomputed from the JSON medians:** every table value and A2 row, plus the S4, S5 and S6 prose numbers and the lock events (5.5 to 9.0 s).
- **Arithmetic:** 10/0.02, 10/2.53, 2/65 s, 300x0.002, 42+21x0.067, 231.5x0.002.
- **Against the files:** A1 (repeat 2); the lesson 0 numbers; the stub timings; the digests and core caps; pg_hba; the schema and the SQL against v3 db.py; Stripe's 255 characters and 24 h (published.json).
- **Sources re-read:** Discord (2017-01-13); the Stripe four steps.
- **From memory, not re-read:** the PG 17 lock, isolation and SQLSTATE facts; scram_iterations 4096; asyncpg acquire(timeout); SQLAlchemy 5+10.
- **Not run separately:** the S1 and S3 code blocks, which the runs exercise.
