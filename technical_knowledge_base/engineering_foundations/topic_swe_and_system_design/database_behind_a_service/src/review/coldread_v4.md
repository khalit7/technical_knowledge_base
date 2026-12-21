# Cold read, lesson 2 (text_v4): the learner's view

Reader: an ML engineer who knows only lesson 0's and lesson 1's summaries about backends.

---

## Opening: "Where we are", the puzzle, the setup, "You need"

**1. LOST AT:** None that stops me in the main line. The closest point is "Written as one statement to the database that checks the balance and subtracts in a single step, exactly 10 were charged." I accept it as a promise, but I cannot yet picture how one statement checks and subtracts. Lesson 0 only said "the check and the spend in one statement".

**2. UNEXPLAINED:**
- "UPDATE ... WHERE balance >= 1" (puzzle table). Lesson 0 told me UPDATE exists; I do not yet know WHERE or the "..." notation.
- "every copy of the app" (figure caption). Lesson 1 gave me worker processes, not copies; copies are lesson 6.
- "being rebuilt" after lesson 1's name in "You need": I cannot tell whether the lesson I read is still valid.
- "the red mark" (figure element; I only have the caption).

**3. EXPLAIN BACK:** The app keeps its data in Postgres tables, and every request in flight reaches the same rows. A user's credits are one row. When 50 spends hit a balance of 10 and the handler reads the balance, checks it in Python and writes it back, all 50 are charged and the balance ends at 5 (3, 5 or 6 across runs, because the interleaving changes). Done as one statement, exactly 10 are charged. The runs use a lab copy of the app with the same tables, driver (asyncpg) and pool of 10 connections, so at most 10 spends are in Postgres at once.

**4. QUESTIONS:**
- "Lesson 1 built the app's API: one process whose event loop (the loop that runs one piece of Python at a time ...)". If only one piece of Python runs at a time, how can two requests interleave between a read and a write at all? Section 4 answers this.
- "the balance ended at 5, not 0: only 5 credits were taken for 50 replies". Why 5 and not 9 or 0? What decides how many writes survive? This is only partly answered ("depends on how the 50 requests happen to interleave").
- "at most 10 spends were in Postgres at once and the rest waited their turn". With only 10 at a time, why is the result not close to correct?

**5. MISCONCEPTION:** The bug is caused by asyncio or the event loop, so a threaded or synchronous server would not have it.

**6. FOLLOW:** 4. The setup paragraph is long (cores, stub, seed sizes, lab copy, connections opened beforehand) before I know why each detail matters.

---

## 1. Tables, keys and SQL

**1. LOST AT:** Nothing in the main line. Optional but open (the At scale box): "the handler inserts the pair with ON CONFLICT DO NOTHING, so a retry inserts nothing, finds the key already there, and gets the first request's stored answer back". ON CONFLICT is not explained, and neither is where the "stored answer" lives (no column for it is named), nor how the retry "finds" it.

**2. UNEXPLAINED:**
- The column types in the figure ("their types"). Only bigserial is explained; types like bigint or text, if drawn, are not.
- "ORDER BY id DESC" meaning newest first relies on ids growing over time. That is implied by "from a counter" but never said.
- "conn" (a connection, from lesson 0, though the code does not say where it comes from until section 3).
- "ON CONFLICT DO NOTHING", "409" (first defined in section 4).
- In asides: "OWASP", "A05", "extended query protocol", "error 23503", "ForeignKeyViolationError" (understandable).

**3. EXPLAIN BACK:** The app's data is five tables, one per kind of thing, like DataFrames on disk shared by all requests. A primary key names one row; a foreign key must match a row in another table, so Postgres refuses a message for a missing conversation. SQL says which rows I want (SELECT ... WHERE, UPDATE, INSERT ... RETURNING, ORDER BY ... LIMIT, JOIN), not how to find them, and values go in as parameters ($1, $2) sent apart from the text. Constraints (NOT NULL, CHECK, keys) are checked by Postgres on every write from anywhere, so they protect the data even when some code is wrong.

**4. QUESTIONS:**
- "Credits sit in their own table, one row per user, which section 4 will need." Why? Section 4 never says what a separate table buys. The lost update would happen the same way on a balance column in users. This promise is never cashed in.
- "the app never fetches rows to filter them in Python." Why exactly: the round trip, the volume of rows, or both? What would it cost here?
- "the handler inserts the pair with ON CONFLICT DO NOTHING ... gets the first request's stored answer back". Where is the answer stored, and what if the first request crashed before storing it? (Lesson 7 is promised.)

**5. MISCONCEPTION:** That a foreign key gives the column an index, so messages.conversation_id is fast to search because it is a foreign key. Section 2 drops the index while the foreign key stays, but never says the foreign key does not index anything.

**6. FOLLOW:** 4.

---

## 2. Indexes

**1. LOST AT (main line):** "Without the index the app's read was slower than the 13.9 ms EXPLAIN ANALYZE reported, because the app sends its read as a prepared statement ..., and after five runs Postgres may reuse one plan made without the values, which, without the index, walked the whole table by id in one process." I have to stop here. Why would a plan made without the values be worse, and why "by id"? The main line gives no reason; only the closed aside does. Second stumble in the main line: "(the with-index time is so small that its last digit moves the ratio by a sixth)". This one is cryptic.

**2. UNEXPLAINED:**
- "Index Scan Backward using messages_conversation" and "Parallel Seq Scan on messages (3 processes)" in the table, before the text explains them.
- "3 for looking the conversation up by its primary key (that index's levels and its table page)": I must infer that the conversations index has 2 levels.
- "moves the ratio by a sixth".
- "walked the whole table by id" (which index does it walk? Only the aside says messages_pkey).
- "EXPLAIN EXECUTE", "auto_explain module", "pageinspect module" (named only).
- In asides: "generic plan" (named only there), "estimate of 4,518 against 14,142", "rows=1", "Nested Loop", "Buffers: shared hit ... read", "conversations_pkey".
- At scale: "MongoDB", "compound index", "bucket", "RAM".

**3. EXPLAIN BACK:** An index is a sorted structure beside a table (by default a B-tree a few levels deep) that holds column values and row locations, so Postgres can jump to rows instead of scanning every page. On the read path, the index on (conversation_id, id) means looking at 6 rows and 8 pages instead of 600,000 rows and 10,032 pages: 0.006 ms against 13.9 ms inside Postgres, and 3,851 against 65 reads a second at the app. EXPLAIN ANALYZE shows the plan Postgres chose and what each step did. The index stays 3 levels deep even at 6 million rows, but it costs space (18 MB) and a little on every insert, so you index the queries you actually run.

**4. QUESTIONS:**
- "after five runs Postgres may reuse one plan made without the values". Can I stop it from doing that, and should I? The page gives "check with EXPLAIN EXECUTE" but no setting or fix other than "have the index".
- "a table gets the indexes its queries use, not one per column". How do I know which queries those are before production makes them slow?
- "An index makes the lookup cheap only while its pages are in memory." What happens to the app's 18 MB index when the table grows past memory? Is a sequential scan then also far worse?

**5. MISCONCEPTION:** That prepared statements are a performance bug in themselves, or that the app's plans change at random. The reason the generic plan is harmless with the index is in the aside, not the main line.

**6. FOLLOW:** 3. The core idea and table are clear, but the "At the app" paragraph and the page-count arithmetic load a newcomer with planner internals at the moment the index has just been defined.

---

## 3. Transactions

**1. LOST AT:** None in the main line.

**2. UNEXPLAINED:**
- "HTTPException(402, ...)": I infer it is the framework's way to answer with a status, but it is not named in lessons 0 or 1.
- "conn.execute" (fetchval and fetch were defined; execute was not).
- "pool.acquire()" (forward reference to section 5; fine).
- "UPDATE 0" (explained in place as "changes nothing").
- In the aside: "SQLSTATE 25P02", "SQLite".

**3. EXPLAIN BACK:** A transaction (BEGIN ... COMMIT) applies its statements all together or not at all. That is atomicity: a rollback or any error before the commit discards everything, and a committed transaction survives a crash thanks to the write-ahead log. Sending a credit UPDATE and a message INSERT separately, with the INSERT failing on the foreign key, charged 100 credits for 0 stored messages; inside one transaction, 0 were charged. In Python the transaction is an `async with` block. An UPDATE that matches no row is not an error, so the code must check RETURNING's result. Draw one transaction around the statements that must agree and keep slow work, like the model call, outside it; a failure after the commit is undone by a compensating refund transaction.

**4. QUESTIONS:**
- "the app runs a third, small transaction that refunds the credit". What if the process dies between the commit and the refund, or the refund itself fails? The credit is then lost for good, and nothing says how that is caught.
- "The app's first transaction holds the conversation check, the credit, the message and the history read". Why must the history read be inside the transaction? What does reading inside a transaction give at the default level?
- "A statement sent outside any transaction is committed on its own". Does wrapping statements in a transaction add round trips (BEGIN, COMMIT)? Section 4 says four round trips against one, so is a transaction around a single statement wasteful?

**5. MISCONCEPTION:** That the refund makes the message flow as safe as one transaction ("compensation = rollback"). In fact it is a best-effort fix-up that can itself fail.

**6. FOLLOW:** 5.

---

## 4. Isolation and the lost update

**1. LOST AT:** None in the main line. The closest point is "when B writes, Postgres refuses with a serialization failure (error 40001), because B's read is out of date". I accept it, but I do not know how Postgres can know that (the aside points elsewhere).

**2. UNEXPLAINED:**
- "the dashed bar" (figure element).
- "read committed" is defined, but other levels (for example whether there is anything between read committed and serializable) are not mentioned, so I am left thinking there are two.
- "409" (defined here, after its first use in section 1).
- In the aside: "dirty reads, non-repeatable reads, phantoms, read skew" (listed, sent elsewhere), "serializable snapshot isolation".

**3. EXPLAIN BACK:** Isolation is how much concurrent transactions see of each other's work. At Postgres's default, read committed, each statement sees the latest committed data, and nothing checks that a value read earlier is still true when you write. So two requests read balance 1, both decide it is enough, both write 0, and one update is lost (182 of 200 on a busy row). Three fixes put the check and the change in one place, and each was exact: lock the row with SELECT ... FOR UPDATE; use one conditional UPDATE ... WHERE balance >= 1, which waits for the row's lock and re-checks its condition on the committed row; or run at serializable and retry on error 40001. The single statement was fastest (281 ms for 200), serializable needed 953 retries on a hot row but is the tool for rules that span several rows (write skew, the couple's two accounts).

**4. QUESTIONS:**
- "This is how the app is written." In the real app this UPDATE sits inside the first transaction, followed by the INSERT and the history read. Its row lock is then held until that transaction commits, not for one statement. Does the "one round trip" advantage still hold?
- "why it came out slower than the row lock these runs did not measure". Then what should I conclude about the broken handler's cost?
- "Each await is a round trip to Postgres, and while one request waits, the app's event loop (lesson 1) runs another." Would the same race happen with threads, or with several worker processes or copies of the app? I believe yes, but the page frames it through the event loop only.

**5. MISCONCEPTION:** That the race comes from the event loop. The page's only mechanism sentence is about the event loop switching at an await, so a newcomer may think threads or one-request-at-a-time workers would be safe. The race is between connections and transactions in Postgres and happens across processes and copies too.

**6. FOLLOW:** 4. The stepper and the "why one UPDATE is exact" paragraph are excellent. The "Read it row by row" paragraph is long and carries timings, the unexplained slowness, 409s and write skew in one block.

---

## 5. Connection pools

**1. LOST AT (main line):** "Under load the cost is larger than one connect suggests: 8 users waiting on each other would manage 8 ÷ 11.8 ms, several hundred reads a second, if the connects did not compete for CPU, and they got 96." In a closed loop the users wait on their own answers, not on each other. The sentence then ends with "these runs did not measure whether the app's core or Postgres's two were the limit", so I do not get a reason for 96. Before that, the parenthetical about Docker port forwarding and the 3.7 ms that "were not split" is forensic detail I cannot use.

**2. UNEXPLAINED:**
- "TCP through Docker's port forwarding", "scram-sha-256", "4,096 rounds of hashing", "scram_iterations".
- "the other 3.7 ms ... were not split".
- "copies (lesson 6)".
- In the aside: "degraded (lesson 11)", "session mode", "statement_cache_size=0", "max_prepared_statements". The reason prepared statements clash with transaction pooling is not given.
- Figure: "the repeat whose p99 when holding is the median of the three".

**3. EXPLAIN BACK:** A connection is a network connection, a login and a dedicated Postgres process. Opening one costs about 7.5 ms against 0.023 ms for a query on an open one, so opening per request made the read 31 times slower and cut throughput to 2%. A pool opens connections once and lends them. By the pool rule, connections busy = requests per second × seconds each holds one, so 10 connections held 20 ms serve at most 500 a second. Waits for a connection grow sharply well before 100% (p99 51 ms at 90%) because random bursts queue; past capacity the line grows without end, and a limit on the wait turns seconds of waiting into fast 503s. Holding a connection through the 2.5 s model call caps the app at about 4 messages a second, so at 6 a second the latency climbs through the run; borrowing twice around the call keeps it at 2.53 s.

**4. QUESTIONS:**
- "So the app opens its 10 connections once ... ten rather than one per Postgres core". How was 10 chosen? The pool rule gives a floor and the Tempting box gives a ceiling ("beyond a few connections per core"), but the actual sizing rule is on another page.
- "transaction mode needs asyncpg's statement_cache_size=0". Why? (Presumably a prepared statement lives on one real connection and the next transaction may get another, but the page does not say.)
- "a fast error can be retried or degraded (lesson 11); a slow success may be worthless". If every client retries the 503s at once, does the overload get worse?

**5. MISCONCEPTION:** Sizing the pool to the average from the pool rule ("9 of 10 busy, so it fits"). The table shows the wait already large at 90%. The text says why, but the rule is stated as an equation with only "add headroom" (in the interview box) as guidance.

**6. FOLLOW:** 4. Part 1's parentheticals and the six-column table are heavy, but Parts 2 and 3 land clearly.

---

## 6. Migrations

**1. LOST AT:** None in the main line that stops me. One label mismatch makes me look twice: the text says 'In the run marked "behind a long transaction"', but the table row reads "ADD COLUMN, behind a 4 s transaction".

**2. UNEXPLAINED:**
- "gen_random_uuid()" and "NOT NULL DEFAULT false" in the table, before the text explains them.
- "catalog".
- "ALTER TABLE": its form first appears here and the table only says ADD COLUMN.
- "invalid index", "REINDEX INDEX CONCURRENTLY", "in more than one pass".
- "the client's 60 s limit".
- In the aside: "shared buffers (256MB)", "786 MiB", "VACUUM ... old row versions" (row versions were never taught).
- At scale: "snapshots of its databases (Hadoop, Scalding)".
- Interview: "backfill".

**3. EXPLAIN BACK:** A migration is a versioned script that changes the schema, applied in order by a tool. Every schema change takes a table lock, and what matters is how long it holds it or waits for it. Metadata-only changes (a column with no default or a constant default) take milliseconds. A per-row computed default rewrites the table under ACCESS EXCLUSIVE and blocked reads and writes for about 9 s. Plain CREATE INDEX blocks writes, while CONCURRENTLY does not. Because locks are granted in order, an instant ALTER waiting behind a 4 s open transaction queued every later read and write for 3.5 s. A short lock_timeout with retries capped each stall near 0.5 s. For changes running code depends on, expand then contract: add, write both, move reads, then drop.

**4. QUESTIONS:**
- "Locks are granted in the order they are asked for." Why can't a read that does not conflict with the long transaction go ahead of the waiting ALTER? The rule is stated without its reason.
- "applied in order by a tool that records which scripts have run". Which tool, where does it record that, and is it run before or after the new code is deployed?
- "a CONCURRENTLY build that fails leaves an invalid index behind". Why would it fail, and does an invalid index slow writes or mislead the planner meanwhile?

**5. MISCONCEPTION:** That lock_timeout removes the stall. It caps each stall at the timeout and repeats it on every try (252 reads still took over 100 ms, the slowest 506 ms), and it can give up for good if the blocker stays.

**6. FOLLOW:** 4. The lock-queue paragraph's millisecond timings ("1.70 to 2.90 ms before that try's half second would have run out") are noise on the main line, but the story is clear.

---

## Summary for later

**1. LOST AT:** None.

**2. UNEXPLAINED:** None new. "Generic plan" appears in the terms table as if taught in the main line, but it was named only in an aside.

**3. EXPLAIN BACK:** The summary restates the six ideas with their headline numbers, answers the puzzle (lost updates at read committed; one conditional UPDATE re-checks inside Postgres; a transaction alone does not isolate), and lists the terms. Lesson 3 (tests) is next, because each bug here passed a manual try.

**4. QUESTIONS:**
- "Where does the app keep its data" (the opening's first question). The answer table answers only the second half (what goes wrong); the first half is implicit.
- "What it adds is inside the Postgres box, not a new box". Does anything in this lesson change at many copies of the app, beyond pool counts?

**5. MISCONCEPTION:** That the three fixes are interchangeable. The summary lists them flatly; the cost differences (retries, rules across rows) are only in section 4.

**6. FOLLOW:** 5.

---

## Where a newcomer is most likely to give up

1. **Section 2, "At the app" paragraph and the page-count sentence before it.** Prepared statements, plans made without values, "walked the whole table by id in one process", "8 pages add up from the plan", and "moves the ratio by a sixth" arrive just after the index is defined. This is the densest point of the lesson, and its reason lives only in an aside.
2. **Section 5, Part 1.** The parenthetical breakdown (Docker port forwarding, 8.14 ms against 11.8 ms, 3.7 ms not split), the scram hashing, and "8 users waiting on each other ... they got 96" with no measured reason. Then comes a six-column table.
3. **Section 6, the lock-queue paragraph and the seven-row table.** Many timestamps (5.0, 5.5, 8.5, 9.0 s), "1.70 to 2.90 ms before ...", and a row label that does not match the text. Section 4's "Read it row by row" paragraph is a close fourth.

**The single change that would help most:** take measurement forensics out of the main line and put it into the existing closed asides. The main line would then give each result with one sentence of reason. For example, section 2's "At the app" becomes "0.43 against 31.7 ms at the app; without the index the app's own prepared read got an even slower plan (why: aside)". The 8-page accounting and "a sixth" go to the plan-reading aside. Section 5's connect-cost parenthetical and the unexplained 96 go to an aside. Section 6's millisecond lock timings go to the aside too. Each section's idea would then reach a newcomer without the reader parsing numbers that teach nothing new.

Also fix two smaller points:
- Cash in "Credits sit in their own table ... which section 4 will need", or drop it.
- Make section 6's run label match the table.
