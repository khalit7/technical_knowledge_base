# Lesson 2: expert review v4 (round 4, changes only, plus the reader's question)

Scripts in ../expert_l2/: r4check.*, r4pages.* (postgres:17.6 pinned, schema + seed, port 55499, docker lock, removed with volumes); flex/flexcoin_20140305.html.

## Errors
1. **S2: "3 for the index's levels (below), 2 table pages holding those 6 messages, and 3 for looking the conversation up".**
   - Every conversation's 6 messages sit on one heap page. seed.sql inserts them ORDER BY c, k;
   - pg_statio around one run gives, for every conversation tried: messages_conversation 4, messages heap 1, conversations_pkey 2, conversations heap 1.
   - Fix: "4 pages of the index (its three levels and one more page the backward walk reads), 1 table page holding all 6 messages, and 3 for the conversation lookup (2 levels of conversations_pkey and its table page)".
2. **S4 At scale: "Flexcoin's own notice (2014-03-03) said an attacker sent 'thousands of simultaneous requests' ... 'before balances were updated'".**
   - Those two quotes are in the notice's "Update (March 4 2014)", not in the first notice.
   - The first notice says "On March 2nd 2014 Flexcoin was attacked and robbed of all coins in the hot wallet. The attacker made off with 896 BTC".
   - Fix: date the cause to the 2014-03-04 update (sentence and sources line); also '896 bitcoins (...) "all coins in the hot wallet"' reads badly: "896 bitcoins, all the coins in its hot wallet".

## Reader's question: S4 "This is how the app is written"
The statement is the app's (db.py:45, RETURNING balance). main.py:217-232 runs it inside the first transaction:
- before the UPDATE: the owner SELECT, then the idempotency INSERT ... ON CONFLICT if a key was sent;
- after the UPDATE: the message INSERT, an outbox INSERT only if OUTBOX=1 (off by default), and the history SELECT LIMIT 10;
- then COMMIT.

So the credits row's lock is held from the UPDATE until COMMIT, through about three more round trips. The model call comes after the commit, so the lock is not held through it.

Correctness is unchanged (B's UPDATE waits for A's COMMIT, then re-checks). The cost is not the measured one. The 281 ms run (lab_app.py spend_once "atomic") is the bare UPDATE in autocommit, which holds the lock for one statement. In the app the lock is held about as long as FOR UPDATE's (several round trips).

Suggested wording: "...the app's statement; in the app it runs inside the first transaction, so the row stays locked until that commits; the times below are for the statement alone."

## Doubtful but defensible
- **Idempotency.** The code matches: db.py:68 inserts with ON CONFLICT DO NOTHING RETURNING 1, and main.py:221-224 replays the stored answer or returns 409. Three precisions:
  - While the first request's first transaction is still uncommitted, the retry's INSERT waits; it does not get a 409.
  - The 409 comes after that commit, while the reply is not yet stored (during the model call).
  - After a 402 or 404 the key is rolled back, and after a model failure it is deleted, so a retry then runs afresh rather than "getting the first answer back".
- **S6 aside: "fetch its pages from disk".** May be the OS page cache: "from outside shared buffers".

## Checked, correct
- **S3 block.** Run verbatim at balance 0: 402, balance 0, 0 messages. It matches l2_s3check.json: UPDATE 0, 1 message stored free without the check, 402 and nothing stored with it. The clause about UPDATE 0 is right.
- **S4 write skew.** 100 + 100, two withdrawals of 150, ends at -100. "Locking both rows while reading the sum" is right (PG 17 13.2.3 and 13.3.2).
- **S2 aside.** 4,517.90 against 14,142.15 (l2_plan.json, every repeat); PREPARE rule fairly paraphrased.
- **S5.**
  - "Reads sent per second" matches each point's rate: 246, 394, 444, 468, 493, 542.
  - Connect + SELECT 1 + close: 8.14 ms (8.136, 8.105, 8.242).
  - seq_new: 11.8 ms (11.84, 11.79, 11.78). 11.8 - 8.14 = 3.7.
  - The lab copy's DSN is pg:5432 (l2.yaml).
- **S6.**
  - Events: long transaction begins 5.000, ALTER 5.502, commit 9.003, ddl_s 3.50 in all three repeats.
