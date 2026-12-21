# Checker v4: explain-back answers against the lesson

Overall: every explain-back is correct; no statement contradicts the lesson and no number is wrong. The faults are omissions. Nothing substantive was added.

## Opening
Correct and complete (50 charged, balance 5 with runs of 3, 5, 6; exactly 10 with one statement; lab copy, pool of 10, at most 10 spends in Postgres at once). Skipped: the opening question "Where does the app keep its data" is not answered.

## 1. Tables, keys and SQL
Correct. Skipped: the fifth table, idempotency_keys with PK (user_id, key); bigserial ids; why the join is needed ("only if the conversation belongs to the caller").

## 2. Indexes
Correct: "6 rows and 8 pages instead of 600,000 rows and 10,032 pages", 0.006 against 13.9 ms, 3,851 against 65, 3 levels at 6 million, 18 MB.
Main gaps:
- The app's own read took 0.43 ms with the index and 31.7 ms without, slower than EXPLAIN's 13.9 ms. The explanation never mentions this, nor prepared statements or the generic plan.
- Index scan versus sequential scan as the two ways to find rows; reading the index backwards so ORDER BY id DESC LIMIT costs nothing extra.

## 3. Transactions
Correct (100 credits against 0, write-ahead log, RETURNING check, compensating refund). Skipped: the "Tempting" box that atomicity is not isolation (the puzzle's broken handler ran inside a transaction), which is the bridge to section 4.

## 4. Isolation and the lost update
Correct: read committed, 182 of 200, 281 ms, 953 retries, write skew.
Skipped:
- Why requests interleave ("each await is a round trip ... the event loop runs another"); the explanation only says both read 1.
- Fix 1's behaviour: B's read waits for A's transaction, then reads 0 and answers 402.
- Serializable's other cost: 2 to 6 of 200 still gave up with a 409.
- The check-then-change rule by name; that CHECK (balance >= 0) cannot catch the bug.

## 5. Connection pools
Correct: 7.5 ms against 0.023 ms, 31 times slower, 2% of throughput, 500 a second, p99 51 ms at 90%, about 4 messages a second against 6, 2.53 s.
Skipped: the measured 96 reads a second; the 110% row (p99 2,606 ms; 89.9% answered with the limit); the pool rule being Little's law.

## 6. Migrations
Correct: metadata-only changes take milliseconds; a rewrite blocked about 9 s (lesson: change 8.6 s, slowest read 10.0 s); plain CREATE INDEX blocks writes; lock queue behind a 4 s transaction (slowest read 3.60 s); lock_timeout caps stalls near 0.5 s; expand then contract. The "about 9 s" and "3.5 s" are the lesson's lock times, not its slowest-read times.
Skipped: the table was enlarged to 6,000,000 rows.


## Where the lesson itself is probably unclear
1. Section 2, "At the app": the explanation dropped the 0.43 against 31.7 ms result entirely, so the main line does not make it land. Its reason lives only in the closed aside.
2. Section 4's mechanism: no account of how requests interleave when one piece of Python runs at a time.
3. Section 5 part 1: "8 users waiting on each other would manage 8 ÷ 11.8 ms ... and they got 96". Closed-loop users wait for their own answers, so the wording is loose, and no cause for 96 is given. The explanation dropped it.
4. Section 3's isolation caveat was dropped, so it may be too easy to skim.
5. Section 6's label: the text says "behind a long transaction"; the table says "behind a 4 s transaction".
