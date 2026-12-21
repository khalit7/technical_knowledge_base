# Lesson 2: expert review v5 (round 5, changes only)

My scripts: ../expert_l2/r5pages.{py,sh,out}, r5pages2.out (postgres:17.6 pinned, schema and seed, port 55519, run under the docker lock; the container and its volume were removed).

## Errors
1. **S1 says the app has "five tables" (also the figure title and the "So far" line).**
   - schema.sql creates six: the sixth is outbox, with its index outbox_unpublished.
   - The caption is right that outbox stays empty: config.py sets OUTBOX to "0" by default.
   - Fix: "the app's five tables in use (schema.sql also creates outbox, for lesson 8, which stays empty unless OUTBOX=1)".
2. **The summary says "rewrites and plain index builds block".**
   - A plain CREATE INDEX takes a SHARE lock: writes wait, reads continue (PG 17 docs, CREATE INDEX and 13.3.1).
   - S6's own table agrees: the slowest read waited 8.48 ms.
   - Fix: "rewrites block reads and writes; plain index builds block writes".

## Doubtful but defensible
- **409 means two different things.**
  - In S1 (idempotency) it comes from the app (main.py:223): "still in progress".
  - In S4 (serializable) it comes from the lab copy (lab_app.py:125): "gave up" after 20 serialization failures, with nothing charged.
  - The app itself never runs at serializable.
  - Fix: say "the lab copy's handler" in S4.
- **S1: "a 402 or 404 rolls its key back".**
  - A 404 is raised by the owner check (main.py:219), before the key is written, so there is nothing to roll back.
  - Fix: "a 402 rolls it back (a 404 comes before the key is written)".
  - The rest of the idempotency text matches the code and Postgres's ON CONFLICT waiting.

## Checked, correct
- **The 8 pages.** "4 of messages_conversation (three levels and one more page the backward walk reads)" is confirmed by my run (relcache warm, the page's exact read).
  - Index pages: DESC 4, ASC 3, for conversations 1, 25,000 and 100,000, before and after VACUUM.
  - EXPLAIN: 8 buffer hits against 7. This matches l2_pages.json.
- **B-tree depth:** 3 levels (bt_metap level 2), at 600,000 rows (l2_plan.json) and at 6,000,000 (l2_migrate.json).
- **S2's main line** is now only the index, EXPLAIN, depth, the app's read and costs. Prepared statements and generic plans appear only in the aside, as the terms table says.
- **S4's UPDATE inside the first transaction** matches main.py:217-232: three round trips to COMMIT, and the model call after it.
- **S4, the race is not the event loop's:** right.
- **Flexcoin:**
  - 896 BTC and "all coins in the hot wallet" are in the notice of March 3 2014.
  - "thousands of simultaneous requests" and "before balances were updated" are in its "Update (March 4 2014)".
- **S6:**
  - lock_timeout "caps each stall": right.
  - The causes of a failed CONCURRENTLY build match the CREATE INDEX docs.
  - The shared-buffers wording is right.
  - "behind a long transaction" is used the same way throughout.
- **S5:** the reworded closed loop and "why so few was not measured" are fine.
