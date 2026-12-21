# src: The database behind a service (lesson 2 of the SWE and system design course)

Build: `bash src/build.sh` (runs `code/l2_page.py`, which reads `runs/l2_*.json` and writes `out/l2.json` and `parts/22_js_dbs_data.js`; then concatenates `parts/` into `../index.html`, filling `@TOKEN@`s from `out/l2.json` and the reading time from `reading_time.txt`). Checks: `sh html_utils/checkpage.sh <page>`, `python3 html_utils/term_order.py <page>` (terms in `terms.json`), `python3 html_utils/ledger.py check <page>`, `node html_utils/verify_layout.mjs <page> <shots dir>`, and this page's own `node src/check_figs.mjs <page>/index.html <shots dir outside the repo>` (every control in every tab at 390 dark, 920 and 1400 light; the lost-update stepper autoplays, has one list item per step, stays still under reduced motion; every migration mode drawn; a screenshot of every figure).

## Rebuilt as lesson 2 (2026-12-16 course), written 2026-12-20

New page. Takes over section 5 of `../building_a_backend_api/` (the data layer: pools, transactions, round trips), whose material is either taught again here from zero and measured, or kept in the Advanced tab (A3 to A6).

- Reading: 47 min, plus 10 in closed asides; Advanced 11 min; Further reading 2 min (audit_pages, after the final polish; 46 + 10 after round 5; 46 + 9 after round 4, 46 + 8 after round 3, 44 + 8 after round 2, 43 + 6 after round 1, 39 + 5 before it).

- Sections: opening (the puzzle: 50 spends at a balance of 10, written read-check-write, charged all 50); 1 Tables, keys and SQL; 2 Indexes; 3 Transactions; 4 Isolation and the lost update; 5 Connection pools; 6 Migrations; summary for later.
- Ledger (`ledger.json`, hand-built: the 28 units of the old page's section 5 and 17 units new here): core 22, depth 16, owned 4 (connection costs and isolation levels stay with the Databases pages, cursors with Service APIs, every ALTER measured with SQL and data modelling), fat 3 (the old Capacity page's 11,570 miscount note, "the captures were not rerun", "the demo uses SQLite in memory": all about the old demo, not knowledge).
- Moved to Advanced: the full plans; every repeat of every run; pools across many copies (SQLAlchemy's 5 + 10, 20 pods to 300, a deploy to 600, PgBouncer; the old 231.5 calls/s arithmetic, 2,315 against 0.5); N+1 queries (21 round trips; 1.42 against 0.22 ms; the 0.056/0.5/2/8 ms presets and 43.41 ms); async drivers; the stuck idempotency claim and check-then-insert; run details.
- No At scale box in section 5: no dated, sourced pool-exhaustion number was found (the Fly.io write-up is undated). Flexcoin and Poloniex (section 4) are told from PCWorld, 2014-03-05, a secondary source; the operators' own notices are gone. Sources for all three boxes: `inputs/at_scale_sources.md`.

## Numbers and where they come from

- Course world (`../../src/world/`): the app v3, its schema and seed, the core stack's pinning; `numbers.json` keys quoted: `request.split_total_p50_ms` (0.44), `request.split_db_p50_ms` (0.092), `request.send_total_p50_ms` (2.53 s).
- This page's runs, `lab/l2_runs.py` (imports the world's harness; docker lock owner swe-l2; three repeats, each on a fresh stack; raw migration samples kept outside the repo). The stack is the world's `base.yaml` plus `lab/l2.yaml`, which adds `lab/lab_app.py` (the lab copy of the app, in the app's own image, on core 13) for handlers the app does not have:
  - `tx`: atomicity (100 sends to a missing conversation, with and without a transaction) and the four spend handlers on the last 10 credits (50 at once) and on a busy row (200 at once from 1,000) (`runs/l2_tx.json`).
  - `index`: EXPLAIN (ANALYZE, BUFFERS) on five conversations, the app's read one at a time and with 8 closed-loop users, insert cost, with and without `messages_conversation`, and one rebuild (`runs/l2_index.json`).
  - `pool`: connect cost (300 connects), pool against a new connection per read, capacity of a pool of 10 with 20 ms reads, open-loop load at 50 to 110% with and without a 100 ms acquire limit (`runs/l2_pool.json`).
  - `hold`: messages at 6 a second for 20 s, borrowing twice against holding through the model call (`runs/l2_hold.json`).
  - `migrate`: messages enlarged to ten times the seed; seven schema changes under 200 reads and 50 writes a second (`runs/l2_migrate.json`, with 100 ms bins of the slowest read and write).
- `code/l2_tail.py`: from the raw migrate samples (outside the repo), the backlog after the table rewrite (`runs/l2_migrate_tail.json`).
- `plan`: which plan the app's prepared read gets without the index, and the B-tree's depth (`runs/l2_plan.json`).
- Calculated: `code/l2_page.py` (medians of the repeats, ratios, the prose sentences that quote several numbers).

## Review round 1 (2026-12-20 to 21)

Reports in `review/` (cold read, checker, expert; scores: summary 5, opening and sections 1 to 5 at 4, section 6 at 3). Applied:
- Section 2: the app's 31.7 ms read without the index is a generic plan (asyncpg prepares every statement; after 5 executions Postgres switched to Index Scan Backward using messages_pkey with conversation_id as a filter, 599,994 rows thrown away, 28.5 ms; prepared runs 11.3 ms for the first 5, 28.5 ms after), not the parallel scan EXPLAIN shows on literals; new plan run (`lab/l2_runs.py plan`, LIMIT $3 as the app sends it) confirmed the expert's check. The 65 reads a second is two cores over about 31 ms of serial work per read. One sentence on EXPLAIN EXECUTE and auto_explain. "One more level at 10x" was wrong: pageinspect shows 3 levels at 600,000 and at 6,000,000; the 8 pages explained. Ratio now "about 2,000".
- Migrate rerun in full (2026-12-20 23:53 to 2026-12-21 00:05), no other container before or after any repeat (recorded in the run file): the rewrite 8.6 s (8.1 to 10.4; was 9.7), slowest read 10.0 s (was 30.9), CREATE INDEX 1.2 s (was 2.2), the lock queue 3.6 s and 506 ms unchanged. The long, variable backlog after the rewrite is the change's own (repeat 2 again passed 60 s with nothing else running); its cause is not measured (the shared_buffers explanation is stated as a hypothesis; the page counters include the clean-up VACUUM).
- Section 4: why one UPDATE is exact at read committed (row lock, wait, re-check of WHERE), why the CHECK did not catch the puzzle, the race window about three round trips, 409 explained; round trips per handler corrected (four, not two).
- Opening: the outcome said plainly (50 answered as charged, 5 credits taken, 45 given away); how the 50 spends met the pool of 10.
- Section 6: "due" defined; ACCESS SHARE in a clause; deploy and small batches in a clause; the backlog moved to a closed aside.
- Smaller: one user's 100 messages and 200 spends (not users); the 503 comes after the full 100 ms wait; fetchval and fetch, the fifth table, created_at, the write-ahead log, the holding rule, why the wait jumps near capacity, PgBouncer's transaction pooling in clauses; max_connections 200 in the course's Postgres; Poloniex 12.3% of its users' bitcoins (PCWorld re-read); Stripe's copy as the post describes it (Hadoop and Scalding over snapshots, a fleet of processes); the primary-key point marked as inference; OWASP cited as A05:2025 (top10.owasp.org, read 2026-12-20).
- Declined: none.

## Review round 2 (2026-12-21)

Scores: section 3 at 5; opening, 1, 4, 5, 6 at 4; section 2 at 3. Reports in `review/` (`*_v2.md`, paths scrubbed).

- Section 2: the main line keeps the index result and one sentence (EXPLAIN with the values typed in may not show the prepared statement's plan; check with `EXPLAIN EXECUTE` or `auto_explain`); the rest moved into one closed aside, "Why was the app's read slower than EXPLAIN said?": `messages_pkey`, prepared statement and generic plan, the walk, the core-time arithmetic (2 / 65 a second = 30.8 ms; 8 x 30.8 / 2 = 123 ms against a p50 of 122).
- The expert's two errors fixed: the app sends three parameters (`LIMIT $3`, `chatapp/db.py`), so the generic plan knows neither the conversation nor the limit; for a non-constant LIMIT Postgres assumes 10% of the rows are wanted (`preprocess_limit` in Postgres 17's `planner.c`, quoted), hence Limit rows=1 and a cost a sixth of the walk's. The plan run was extended and rerun (`lab/l2_runs.py plan`, 2026-12-21 00:13 to 00:15): forced generic with `LIMIT 20` written in still runs the parallel scan (median 16.7 ms); with `LIMIT $3`, the backward walk (28.6 ms). Both plans in A1. The earlier run is kept outside the repo.
- Numbers now from the median repeat: the generic plan's time (median of three, was the middle repeat), the migration table's "reads over 100 ms" (the median repeat with its own total), the A1 plan.
- Opening: why the balance is 5 (median of 3, 5 and 6; interleaving varies); "driver" defined; idempotency defined, idempotency_keys no longer "told in lesson 0".
- Section 4: a concrete write-skew example in a sentence; the round trips made consistent (four sent, three in the window); Flexcoin reworded to PCWorld's own words ("worth around $600,000", hot wallet), which the expert said PCWorld lacked; it does say hot wallet.
- Section 5: why the run is open loop; the 7.54 vs 11.8 ms gap said not split; PgBouncer's session default, transaction mode, `statement_cache_size=0` or `max_prepared_statements` (1.21, 2023-10-16; on by default since 1.24, 2025-01-10; PgBouncer docs and changelog); "after at most that wait" now "after that wait".
- Section 6: "metadata only", `ACCESS SHARE` and `ACCESS EXCLUSIVE` defined before the table; the backlog aside in plain sentences; the 786 MiB copy now "larger than the old one's 786 MiB"; the container check softened (before and after each repeat only); the retry got its lock 2 to 3 ms inside its 500 ms; "at most half a second" now "about the half second of one try" (506 ms); why plain CREATE INDEX remains and the invalid index a failed CONCURRENTLY build leaves.
- Terms table: driver, prepared statement, generic plan, ACCESS SHARE, ACCESS EXCLUSIVE, metadata only. `terms.json`: 39 terms.

## Review round 3 (2026-12-21)

Scores: section 3 and the summary at 5; opening, 1, 4 at 4; sections 2, 5, 6 at 3. Reports in `review/` (`*_v3.md`, paths scrubbed).

- Section 3's code block now checks the UPDATE (`RETURNING balance`; nothing back means 402 and no INSERT), with a clause that an UPDATE matching no row is not an error. Confirmed by `lab/l2_runs.py s3check` (one run, 2026-12-21 03:13, docker lock, no other containers): the old block at balance 0 gave `UPDATE 0` and stored the message; the fixed one answered 402 and stored nothing (`runs/l2_s3check.json`).
- Section 4's write skew: a two-account example; neither locking the row each writes nor a conditional UPDATE sees it; serializable or locking both rows while reading the sum does. A plain SELECT does not wait on FOR UPDATE. Why the broken handler was slower than the row lock: said not measured. Flexcoin's own notice (2014-03-03, Internet Archive copy, fetched and quoted in `inputs/at_scale_sources.md`) cited beside PCWorld.
- Section 2: the main line gives the cause in one sentence; tools moved into the aside, which now says why Postgres switches (PREPARE docs; generic estimate 4,518 against 14,142, from the plan run) and drops "a sixth of the way"; closed-loop users described as waiting for their own answer; the 8 pages split as 3 + 2 + 3 (asserted against every plan's Buffers lines in `code/l2_page.py`); why `conversation_id + 0` defeats the index.
- Section 5: "Reads sent per second"; Part 1 split with the measured 8.14 ms connect-query-close, 3.7 ms unsplit, Docker's network for the lab copy; why the pool is 10 on two cores.
- Section 6: the lock-queue timeline from the run (5.0, 5.5, 9.0 s); the rewrite aside in plain sentences, not-measured said plainly, VACUUM and shared buffers in a clause each; UUID named; REINDEX INDEX CONCURRENTLY.
- Opening and section 1: the connection sentence split; "one statement to the database that checks and subtracts"; the lowercase fragment; the idempotency path (client-made key, ON CONFLICT DO NOTHING, stored answer or 409, from the world app's `db.py` and `main.py`); the two history queries told apart; `fetchval` returns None.

## Review round 4 (2026-12-21)

Scores: section 3 and the summary at 5; opening, 1, 4, 5, 6 at 4; section 2 at 3 for the fourth round, so its approach changed. Reports in `review/` (`*_v4.md`, paths scrubbed).

- Section 2: the main line is the index, EXPLAIN before and after, the B-tree depth, the app's read with and without the index and one plain sentence pointing to the aside, then the index's costs. Everything about prepared statements, generic plans, the LIMIT parameter, plan costs, core time, EXPLAIN EXECUTE and auto_explain is in the one closed aside. The ratio's caveat is gone.
- The 8 pages (expert error): 4 of `messages_conversation`, 1 messages table page, 2 of `conversations_pkey`, 1 conversations table page. Confirmed by `lab/l2_runs.py pages` (one run, 2026-12-21 03:27, docker lock, no other containers; pg_statio deltas for conversations 1, 25,000 and 100,000, and every conversation's messages on one table page); `code/l2_page.py` asserts the split sums to the plan's Buffers. The split is in the plan-reading aside.
- Section 4: the app runs its conditional UPDATE inside its first transaction (world `main.py`), so the row stays locked until that commit; the times are the bare statement's. Why the race is not the event loop's. Flexcoin quotes dated right: the loss and "hot wallet" from the 2014-03-03 notice, the cause from its 2014-03-04 update (checked in the archived page).
- Section 1: idempotency precisions from the world app (the retry waits, then 409 until the reply is stored; after a 402 or 404 or a model failure the key is gone and a retry runs afresh); ON CONFLICT DO NOTHING in a clause; what the separate credits table buys.
- Section 5: closed-loop wording; why 96 reads a second was not measured.
- Section 6: one name, "behind a long transaction"; "from outside the shared buffers"; what lock_timeout does and does not do; why a CONCURRENTLY build can fail (deadlock, duplicate in a unique index; CREATE INDEX docs).
- Terms table: prepared statement and generic plan marked as in section 2's aside.

## Review round 5 (2026-12-21)

Scores: section 3 and the summary at 5; opening, 1, 2, 4, 6 at 4; section 5 at 3. Section 2's new approach kept. Reports in `review/` (`*_v5.md`, paths scrubbed).

- Measurement bookkeeping out of the main line: section 5 Part 1 now gives the claim (about 7.5 ms to open: TCP handshake, a deliberately slow password check, a new process; 0.023 ms on an open connection) and the throughput cut; the connect timings, Docker's port forwarding and network, scram-sha-256 and the unsplit 3.7 ms moved into a new aside. The sizing rule stated (about twice the cores plus the disks, the PostgreSQL wiki's rule of thumb, as Running Postgres in production section 7 cites it). Section 4's "not measured" moved into the costs aside; the 409s under serializable are the lab copy's handler's, refused and charged nothing. Section 6's 1.70 to 2.90 ms margin moved to the sources line.
- Expert errors: "five tables in use", with outbox named once (schema.sql, lesson 8, empty unless OUTBOX=1; config.py default "0"), figure title and caption agreeing; the summary says rewrites block reads and writes, a plain index build blocks writes only, and is fine on a quiet table.
- The idempotency At scale box cut to Stripe's facts, the primary key and a pointer to lesson 7 (not this lesson's fix), so the expert's 404 point no longer applies.
- Smaller: credits' own table explained in section 1 and paid off at Fix 1; why EXPLAIN runs on literals; where pages live; 3 levels against 8 pages; EXPLAIN on the plan the app runs (interview box, summary); serializable's detection in a clause; a smaller pool is not the fix; deadlock and unique index defined; migration tools named (the lab runs plain SQL); "(being rebuilt)" removed; "test client" and "variant chosen per request" in a clause.

## Final polish (2026-12-21, after review round 6)

Round 6 scores: section 3 at 5; opening, 1, 4, 5, 6 at 4; section 2 at 3. Reports in `review/` (`*_v6.md`, paths scrubbed).

- Section 2, the lead's final decision: two main-line sentences after the app's read result (prepared statement, glossed in a clause so the term is defined at first use; generic plan; EXPLAIN EXECUTE or auto_explain), the rest in the aside, order unchanged.
- Expert errors: the aside now says a conversation's 6 messages are fewer than the 20 asked for, so the walk never fills the limit and reads all 600,000 rows whichever conversation (seed.sql stores each conversation's messages together); section 1 prints the read path with `LIMIT $3` ("$3 the limit, 20 unless the request asks for another, 1 to 100", from the world app's `db.py` and `main.py`); the missing space after "COMMIT)." fixed.
- Section 5: the PostgreSQL wiki's rule counts active connections and drops the disks when cached, so about 4 for two cores (wiki read 2026-12-21); 10 is the app's default (`config.py`), larger because a borrowed connection is active only part of the time (not measured). The slow password hash is the client's.
- Section 4: why the balance ends at 5 (each spend writes what it read minus 1, about 10 at a time; 45 of 50 lost, median of 46, 43, 45); the 409s "refused, so charging them nothing was right"; an UPDATE takes the row's lock.
- Section 6: lock-queue times in the setup; "catalog" and `SHARE` in a clause; a migration tool does not set `lock_timeout` (default 0) and CONCURRENTLY needs Alembic's `autocommit_block` or Flyway's `postgresql.transactional.lock=false` (Alembic runtime docs, Redgate's Flyway docs, read 2026-12-21).
- Kept: "Lesson 0 ... told in words what goes wrong": lesson 0 does describe the race (two messages both read a balance of 1).
