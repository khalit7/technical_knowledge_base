# Lesson 2: expert review v2 (round 2, changes only)

Check script: <kb_data>/review_work/expert_l2/limitcheck.py, run with dockercheck_r2.sh. postgres:17.6, docker lock, port 55497, removed after.

## Errors
1. **S2: "Planned without the values, it expects to find the 20 rows asked for soon".**
   - The app sends `LIMIT $3` (db.py:10), so the generic plan does not know the 20.
   - For a LIMIT that is not a constant, the planner assumes 10% of the rows (planner.c, preprocess_limit). A01 shows it: Limit rows=1, cost 4517.90 = 27103.82/6. The planner expects to stop after a sixth of the walk.
   - Measured on forced generic plans: with `LIMIT 20` written in, Postgres still picks the Parallel Seq Scan (14.6 ms). With `LIMIT $3`, it walks messages_pkey backward. So the parameterised LIMIT is what causes the slow plan.
   - Fix: it knows neither conversation nor limit, guesses the limit keeps a tenth of ~6 rows, and expects to stop a sixth of the way.
2. **S2: "new values for $1 and $2".** The statement has three parameters. Write "$1, $2 and $3", and say that the app sends the limit as $3.

## Doubtful
- **"28.5 ms" for the EXPLAIN EXECUTE.** It is the middle repeat; the three repeats took 30.2, 28.5 and 29.2 ms.
- **"N of 3,153".** The reads per repeat were 3,250, 3,060 and 3,153, so 2,113 is out of 3,060.
- **"786 MiB copy".** 786 MiB is the size before the rewrite; the uuid adds about 90 MiB. Write "over 786 MiB".
- **"the spread ... is the change's own".** The container check runs only before and after each repeat. Soften the claim.
- **The 8.5 s retry.** It got the lock after about 497 ms, 3 ms inside the timeout.
- **"503 after at most that wait".** acquire(timeout) fails only when the timeout runs out. Drop "at most" (S5 says "the full 100 ms").
- **PgBouncer.** It lends a connection per transaction only in transaction mode; the default is session. asyncpg's prepared statements in that mode need statement_cache_size=0 or PgBouncer 1.21+ with max_prepared_statements.
- **"all of its online funds".** PCWorld does not say it; Flexcoin's own notice ("hot wallet") does. Cite Flexcoin.

## Checked, correct
- **Plan run.**
  - B-tree depth: 3 levels at both 600k and 6M.
  - Prepared statement: 11.3 ms for the first 5 executions, 28.5 ms for the next 25.
  - 2/65 s = 30.8 ms equals the Server-Timing database time of 30.8 ms. Closed-loop p50 122 ms ≈ 8×30.8/2.
  - With the index, the generic plan uses it (0.036 ms, verified).
- **8 pages** = 3 levels + 2 heap + 3 for the conversation lookup (BUFFERS). "About 2,000" holds.
- **Migrate rerun.**
  - Every table and A2 cell.
  - 3.10 and 2.40 ms, 3.60 s, 689, 506 ms.
  - 1,730 reads; 6, 54 and 7 s; 6 failed reads.
  - No foreign containers.
  - The VACUUM caveat matches the code.
- **S4.** The UPDATE re-check (PG 17 §13.2.1), the CHECK point, four round trips (lab_app.py:105-109) and the 409.
- **Opening.** At most 10 spends in Postgres at once (lab_app.py:118).
- **Sources.**
  - Stripe 2017-02-02 quotes.
  - PCWorld 2014-03-05: "cost Poloniex's users 12.3 percent of their bitcoins".
  - OWASP 2025 A05 Injection.
  - max_connections 200 (base.yaml).
