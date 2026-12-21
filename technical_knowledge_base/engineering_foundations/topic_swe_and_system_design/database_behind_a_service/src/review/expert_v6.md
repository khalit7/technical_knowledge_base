# Lesson 2: expert review v6 (round 6, changes only)

My checks: ../expert_l2/r6walk.{sh,sql,out} (postgres:17.6 pinned, seeded, no host port, under the docker lock; removed after).

## Errors
1. **S2 aside: "a conversation's messages are spread through the whole table, and it has fewer of them than any limit, so the walk never stops early".**
   - seed.sql inserts ORDER BY c, k: each conversation's 6 ids sit together in one page (my run: conv 1 at (0,1)-(0,6)). The plan-reading aside is right.
   - "fewer than any limit" is too strong: the limit is 20 (clamped 1..100 in main.py).
   - The walk reads every row for **every** conversation, not only conversation 1, because 6 < 20 and the Limit never fills. Forced generic: conv 1, 50,000, 100,000 each removed 599,994 rows; with LIMIT 5, conv 100,000 stopped at once.
   - Fix: "a conversation has only 6 messages, fewer than the 20 asked for, so the walk never fills the limit: it reads all 600,000 rows whichever conversation it is".
2. **S1 prints the read path with "ORDER BY m.id DESC LIMIT 20"; S2's aside says $3.**
   - The app sends LIMIT $3 (db.py RECENT), value 20 by default (main.py). Fix: print LIMIT $3 in S1, "$3 the limit, 20"; the aside depends on it.
3. **S4: "(BEGIN, SELECT, UPDATE, COMMIT).Serializable needed".** There is no space after the full stop in the built index.html.

## Doubtful but defensible
- **S5, the pool of 10 against the wiki rule.**
  - The wiki's formula, ((cores x 2) + effective spindles), counts *active* connections. Its effective spindle count is "zero if the active data set is fully cached". So the lab's 2 cores give **4**, not 5.
  - Nothing on the page measures why 10. It is the app's default (config.py POOL=10, also asyncpg's default max_size). The stated reason, that a borrowed connection is mostly not using a Postgres core, is plausible but not measured.
  - Say: "10 is the app's default; a borrowed connection is active in Postgres only part of the time".
- **"a login whose password check is deliberately slow".** In SCRAM the 4,096 PBKDF2 rounds are done by the client; the server checks with a few HMACs over its stored keys. The aside says this correctly. The main line suggests that Postgres does the slow part.
- **S4, the 409s.**
  - "none of them should have been charged" sits a paragraph after "every one of them should be charged".
  - Fix: "they were refused, so charging them nothing was right".
- **The 50 at 10 ending at 5.**
  - The page gives no reason. Each write sets "what it read minus 1", so the balance falls by one only when a request reads a value an earlier one committed.
  - With 10 connections, about 10 requests read the same balance at once, so 50 / 10 gives about 5 steps: 10 - 5 = 5.
  - Repeats gave 6, 3, 5 (l2_tx.json): the overlap is irregular, and a late commit can write back a higher value. 45 updates were lost, not 50.
- **Migration tools.**
  - Neither Alembic nor Flyway sets lock_timeout by default. Postgres's default is 0 (wait forever); you set it in the migration or in Alembic's env.py.
  - Flyway's flyway.postgresql.transactional.lock defaults to true, and Redgate says to set it to false for CREATE INDEX CONCURRENTLY. Alembic's default env.py runs migrations in a transaction, where CONCURRENTLY cannot run (it needs autocommit_block).
- **S6 "Five seconds into each 16 s run, one change starts."**
  - In the two queue runs the transaction opens at 5.0 s and the ALTER at 5.5 s (event logs, all repeats). The trap paragraph is right; add that to the setup.

## Checked, correct
- **S5.** 7.54, 0.023, 8.14, 11.8 ms and 95.8 a second match l2_pool.json; scram_iterations 4,096 is the PG 17 default.
- **S6.** The lock-timeout margin moved to the sources line (1.70 to 2.90 ms) matches the events.
- **S4.** 409 from lab_app.py:125; gave up 6, 6, 2; 953 retries the median; the serializable clause is right.
- S1's six tables and outbox; S2's 8 pages; the summary's lock wording; the deadlock and unique-index definitions; the cut Stripe box.
