# Lesson 2: expert review v3 (round 3, changes only, plus section 3's code)

Scripts in ../expert_l2/: recompute_r3.py, margin_r3.py, s3block.py + s3check.sh/.out (postgres:17.6, schema only, port 55499, docker lock, removed after), planner17.c, pgb_changelog.html (fetched 2026-12-21).

## Errors
1. **S3, the code block under "In the app's Python, the transaction is a block".** `await conn.execute("UPDATE credits SET balance = balance - 1 WHERE user_id = $1 AND balance >= 1", uid)` is followed by the INSERT with no check that a row changed.
   - Why it is wrong: at balance 0 the UPDATE matches no row and returns "UPDATE 0" without raising, so the INSERT runs and the message is stored free.
   - Run verbatim at balance 0: `UPDATE 0`, balance 0, 1 message stored. The fixed form: 402, nothing stored.
   - The real app checks (world v3 db.py:45 `RETURNING balance`, None gives 402 at main.py:226), as does lab_app.py:192. Only /lab/send (lab_app.py:136) skips it, harmless there.
   - Fix: `if await conn.fetchval("UPDATE ... AND balance >= 1 RETURNING balance", uid) is None: raise HTTPException(402, "not enough credits")` before the INSERT. Add a clause: an UPDATE matching no row is not an error.
2. **S4: "they share no row, so neither a row lock nor a conditional UPDATE sees the conflict, and serializable does".**
   - Why it is too strong: both requests read both rows to check the sum. If they take the rows' locks while reading (SELECT ... FOR UPDATE on both), they serialize.
   - It contradicts the aside: "needs serializable or a lock on a row both transactions touch".
   - Fix: "neither locking the row each one writes nor a conditional UPDATE sees it; serializable does, or locking both rows when reading the sum" (PG 17 docs 13.2.3, 13.3.2).

## Doubtful but defensible
- **S1: "...(this section's At scale box). one table per kind of thing"** starts a sentence in lower case. Fix: "One table per kind of thing...".
- **S5: "these runs did not split that difference either".** They partly did: connect + SELECT 1 + close from the machine was measured at 8.14 ms (l2_pool.json connect_query_close_ms, medians 8.14, 8.11, 8.24). So about 3.7 ms is unexplained, not 4.3. The lab copy connects over Docker's bridge (pg:5432), not port forwarding.
- **S6: "which must be dropped before trying again".** PG 17 CREATE INDEX docs also allow REINDEX INDEX CONCURRENTLY: "dropped or rebuilt".
- **S2: "11.3 ms"** for the first 5: repeat medians 11.26, 11.35, 11.46 (pooled 11.41); 11.3 or 11.4 both defensible.
- **Flexcoin.** A primary source exists: Flexcoin's own notice, dated March 3 2014 and archived at web.archive.org/web/20140305154222/http://www.flexcoin.com/.
  - It has every quote the page uses ("hot wallet", "896 BTC", "thousands of simultaneous requests", "before balances were updated").
  - Cite it beside PCWorld ($600,000 stays PCWorld's).

## Checked, correct
- **S2 aside (new plan run, l2_plan.json, 2026-12-21).**
  - Three parameters, with LIMIT $3 (db.py:10).
  - Next 25 runs: 27.8 ms (repeat medians 27.84, 27.80, 28.24).
  - Rows removed: 599,994 in every repeat. EXPLAIN EXECUTE: 28.0 ms.
  - Forced generic plan with LIMIT 20: a Parallel Seq Scan (Gather Merge, 2 workers), 16.7 ms by Execution Time (16.74, 18.30, 14.69).
  - LIMIT $3: Index Scan Backward on messages_pkey, 28.6 ms (28.56, 28.58, 28.33).
  - Limit rows=1, cost 4517.90 = 0.72 + (27103.82 - 0.72)/6.
  - The planner.c quote is verbatim (REL_17_STABLE, preprocess_limit, limit_fraction = 0.10).
  - 2/65 s = 30.8 ms. 8 x 30.8 / 2 = 123.2 against p50 122. The 13.9 ms is from l2_index.json.
- **Opening.** The balances 6, 3 and 5 have median 5 (lost updates 46, 43, 45).
- **S4.** BEGIN, SELECT, UPDATE and COMMIT agree with lab_app.py:105-109. The transactions-and-concurrency page measures write skew.
- **S5.**
  - Pool mode default is session (pgbouncer.org config).
  - max_prepared_statements came in 1.21.0 (2023-10-16). The default of 200 came in 1.24.0 (2025-01-10).
  - asyncpg statement_cache_size=0 is correct.
- **S6.**
  - Lock definitions match PG 17 13.3.1.
  - Every "of N" matches its median repeat: 2,113 of 3,060, 689 of 3,153, 252 of 3,060.
  - The lock was granted 497.1, 497.9 and 498.3 ms into the third try, so 1.70 to 2.90 ms was left. Every repeat gave up twice.
  - Slowest read 506 ms (505.6, 506.19, 498.94).
  - 823,844,864 bytes = 785.7 MiB.
  - The 6/54/7 s and containers rewordings are right.
- **Terms table.** New rows agree with the text.
