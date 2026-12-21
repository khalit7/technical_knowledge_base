# Checker v6: explanations against the lesson

Verdict: every EXPLAIN BACK is correct on its numbers and mechanisms. I found no wrong statement of fact and nothing added that the lesson does not say. The gaps are skipped steps, plus one overstatement in section 6.

## Opening
Correct and complete. It has 50 charged, the balance at 5 (runs ended 3, 5, 6), 45 free replies, and exactly 10 charged with one statement. Skipped: the setup detail that at most 10 spends reached Postgres at once because of the pool, and the "by the end you will" list.

## 1. Tables, keys and SQL
Correct. Skipped:
- bigserial ids, so two inserts never get the same id.
- The one-round-trip join, and why credits has its own table.
- The 10,000 / 100,000 / 600,000 seeded row counts.
- The two closed asides: injection mechanics, and the foreign-key failure (error 23503).

## 2. Indexes
Correct: 6 vs 600,000 rows, 8 vs 10,032 pages, 0.006 vs 13.9 ms, 0.43 vs 31.7 ms, 3,851 vs 65 reads/s, 3 levels at 600,000 and at 6,000,000, 18 MB.
Skipped:
- Why the app's read (31.7 ms) was slower than EXPLAIN (13.9 ms). The explanation says only "check the plan the app really runs", which is the lesson's conclusion without its reason: prepared statement, then generic plan, then the parameterised limit.
- The backward index scan, so ORDER BY ... DESC LIMIT costs nothing extra.
- The sequential scan's parallel helpers.
- The insert cost numbers (0.38 s vs 0.33 s) and the 108 ms build.
- The "Tempting" box (an expression such as `conversation_id + 0` defeats the index).
- The Discord box (index pages stop fitting in RAM).

## 3. Transactions
Correct: 100 vs 0 credits, autocommit, the block form, the unmatched UPDATE (zero rows, no error), the compensating refund. Skipped:
- The write-ahead log and crash survival.
- The measured missing-check experiment (message stored, nothing charged, with a balance of 0).
- The boundary list (first transaction: conversation check, credit, message, history read; second: reply).
- The "Tempting" box (atomicity is not isolation).

## 4. Isolation and the lost update
Correct, including 182 of 200, the 953 retries and the write-skew remark. Skipped:
- The A/B timeline (both read 1).
- Why CHECK (balance >= 0) cannot catch it.
- Fix timings (364, 327, 281, 368 ms), and 2 to 6 requests answered 409 under serializable.
- The "Tempting" box (not rare, and a pool of 1 only hides it).
- The lock-wait step in Fix 1.

## 5. Connection pools
Correct: 7.54 ms vs 0.023 ms, 31 times slower, 2%, 500/s, the p99 figures, 4 messages/s, 2.53 s. Skipped:
- Why opening costs what it does (TCP, a deliberately slow login, a new process).
- Why waits jump before the pool is full (random bursts).
- The reason for a pool of 10, and the worked 450 × 0.02 = 9 example.
- The 99.1% / 89.9% answered figures.
- max_connections and the several-copies argument.

## 6. Migrations
Mostly correct. One overstatement. The explanation says the ALTER "made every later read and write wait 3.5 s". The lesson says the ALTER's wait was 3.5 s and the slowest read waited 3.60 s, so "every" should be "the slowest". Skipped:
- The weaker lock plain CREATE INDEX takes, and the 1.9 s concurrent build.
- That the lock queue blocks requests that do not conflict with the long transaction.
- The numbers 689 and 252 reads over 100 ms.
- Setting the default after the batched backfill.
- The deploy reason for expand then contract (old and new code run together), and the rename example.

## Summary
Not separately explained. It matches the sections.

## Where the lesson itself is probably unclear
1. **Section 2, the plan gap.** The main line points three times at the app's different plan, and the reason is only in a dense closed aside. Two real inconsistencies sit here.
   - Section 1's join query shows a literal `LIMIT 20`, but the aside says the app sends `$3`, and the bad plan depends on it.
   - The aside says a conversation's messages are "spread through the whole table", but the plan-reading aside says the seed writes them together.
   - The claim that the walk "reads every row" also holds only for conversation 1, whose ids are the oldest.
2. **Opening and section 4, why the balance ends at 5.** Nothing shows how 50 lost updates leave 5 rather than 9, and section 4's two-request story does not scale to it. A reader cannot rebuild the number.
3. **Section 5, the pool of 10.** The rule of thumb (about twice the cores plus disks, roughly 5) does not give 10, yet the sentence offers it as the reason.
4. **Section 4's results paragraph.** It packs two cases, retries, 409s, an unmeasured gap and write skew into one block. The single statement (281 ms) against the lock (327 ms) gap is not explained.
5. **Section 6.**
   - The "5 s into the run" change versus the ALTER asking for its lock at 5.5 s.
   - Which lock plain CREATE INDEX takes, and why it blocks writes, is unexplained.
   - "Catalog" is undefined.
