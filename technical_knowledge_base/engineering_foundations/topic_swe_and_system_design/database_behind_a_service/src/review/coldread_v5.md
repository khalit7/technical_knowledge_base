# Cold read, lesson 2 (text v5): an ML engineer who has never built a backend

Read in order after summ/swe0.txt and summ/swe1.txt only. "Main line" means text a reader cannot skip; "aside" means a [CLOSED ASIDE]. The At scale and In an interview boxes are open boxes, so I count them as main line, but judge them separately where it matters.

---

## Where we are (opening, puzzle, setup)

**1. LOST AT.** Main line, in the setup paragraph: "Where a section needs a handler written in a way the app is not, a lab copy of the app runs beside it on its own core: ... with each handler variant chosen per request." I can guess (a second copy of the app with extra routes, a flag picking the variant), but "chosen per request" is not said to mean anything concrete (a route? a header?). Then "each on its own network connection from the test client to the lab copy, opened beforehand": "the test client" is new, and why opening the connections beforehand matters (so connection setup does not spread the 50 out in time) is not said. Neither stops me for long; the puzzle itself is clear.

**2. UNEXPLAINED.**
- "UPDATE ... WHERE balance >= 1" (in the table): lesson 0 named UPDATE, but the "..." and the WHERE condition on an UPDATE are only explained in sections 1 and 4. Readable as a promise, not yet as SQL.
- "Postgres 17.6" (the version matters to nobody yet; harmless).
- "the test client".
- "each handler variant chosen per request".
- "Advanced tab" (I assume a tab of the page; fine).
- "the red mark" in the figure (described in the caption; fine).
- "(being rebuilt)" after lesson 1's name in "You need": reads like a note to the authors; a learner wonders whether lesson 1 is finished and whether to read it.
- The core-ideas list names "Isolation and the lost update" and "Migrations" with no gloss here (acceptable: they are headings to come).

**3. EXPLAIN BACK.** Many requests in flight at once all reach the same rows of Postgres, such as one user's credits row. If 50 requests each read a balance of 10, check it in Python and write back the balance minus one, all 50 get charged replies but the balance only drops to about 5, because writes overwrite each other, and the exact count varies run to run. Doing the check and the subtraction in one statement inside Postgres charges exactly 10. The lesson runs the app and Postgres in containers on one machine, with a lab copy of the app for the variants, a pool of 10 connections, and three repeats per run.

**4. QUESTIONS.**
- "all 50 were answered as charged, though only 10 credits existed, and the balance ended at 5, not 0": if only 10 can be in Postgres at once (the pool), how can 50 all read a balance of at least 1? (Answered in section 4 only implicitly: the balance never went below 5, so every read saw at least 1.)
- "Written as one statement to the database that checks the balance and subtracts in a single step, exactly 10 were charged": why is one statement safe when two are not? Is Postgres running the 50 one at a time?
- "at most 10 spends were in Postgres at once and the rest waited their turn for one": if only 10 run at once, does making the pool 1 fix the bug? (Never asked or answered; a natural newcomer idea.)

**5. MISCONCEPTION.** That the bug comes from async Python (the event loop switching between requests), so threads or a lock in Python would fix it. Section 4 corrects this, but the opening sentence about the event loop invites it.

**6. FOLLOW.** 4.

---

## 1. Tables, keys and SQL

**1. LOST AT.** Main line: "Credits sit in their own table, one small row per user, so that when section 4 makes the requests for one balance take turns, only that user's other requests wait, and nothing else does." I do not yet know that requests can be made to take turns on a row (locks come in section 4), and even granting it, I cannot tell what "nothing else" would wait if credits were a column of users: requests for the same user would wait either way. The reason is stated but I cannot reconstruct it.

Second stop, in the At scale box (main line): "While the first request is still doing its database work before the model call, the retry's insert waits for it to finish". Why an INSERT would wait for another transaction is locking, taught in section 4; "rolls its key back" uses rollback, taught in section 3.

**2. UNEXPLAINED.**
- "bigint" (in the check aside's schema line; bigserial was defined, bigint was not, though I can guess it is the plain 64-bit integer).
- "conn" (an asyncpg connection object; inferable from lesson 0's pool).
- "execute" is not here, but "fetchval"/"fetch" are explained. Fine.
- "take turns" (forward reference to section 4).
- "rolls its key back", "deletes it", "409" (409 is glossed), "the handler stored in the same row" (the first request's answer stored in the idempotency row: which column? the figure may show it).
- "Postgres's extended query protocol" (aside; a name only, acceptable).
- "error 23503", "ForeignKeyViolationError" (aside; fine as names).
- "OWASP's Top 10 ... A05" (aside; fine).
- Figure caption: "Not drawn: the outbox table (lesson 8), empty here." The section says "the app's five tables" and this caption says there is a sixth. "outbox" is unexplained. This contradicts the heading of the worked instance.
- "lesson 7 builds the rest" (fine as a pointer).

**3. EXPLAIN BACK.** The app keeps its data in five tables, one per kind of thing, each a set of rows with named, typed columns; a primary key names one row, and a foreign key must match another table's primary key, so Postgres refuses, for example, a message for a conversation that does not exist. SQL says which rows to read or change (SELECT, UPDATE, INSERT, and JOIN to pair rows of two tables by a foreign key), never how to find them, and values travel as parameters ($1, $2) separate from the statement's text, which prevents SQL injection. UPDATE ... RETURNING hands back the new balance, and no row comes back when the WHERE fails. Constraints (NOT NULL, CHECK, keys) are rules Postgres checks on every write from any code, so they hold even when a handler is wrong. A table of idempotency keys lets a retried request be carried out once.

**4. QUESTIONS.**
- "Credits sit in their own table, one small row per user, so that ... only that user's other requests wait, and nothing else does": what would wait if the balance were a column on users? Profile updates? Something else?
- "the handler inserts the pair with ON CONFLICT DO NOTHING ... so a retry inserts nothing and gets back the first request's answer": how does the retry get the answer if its insert did nothing? A second read? And what if the client sends the same key with a different message?
- "A constraint is checked inside Postgres for every write from anywhere": does checking every foreign key on every insert cost time? (Section 2's index cost is measured; the constraint's cost never is.)

**5. MISCONCEPTION.** That the idempotency table is the fix for this lesson's puzzle (the double spend). It prevents a retried request from being charged twice; it does nothing for 50 different requests spending one balance. The box sits in the section before the race is shown, and the interview box in section 4 mentions both in one breath.

**6. FOLLOW.** 4 (the definitions and SQL walkthrough are clean; the reason for the credits table and the At scale box lean on sections 3 and 4).

---

## 2. Indexes

**1. LOST AT.** Main line, in the table, then the paragraph: the table says "Pages touched (8 KB each): 8" with the index, and the text says "finding any key reads one page per level" with "3 levels". 3 is not 8, and the main line does not reconcile them; the breakdown (4 index pages, 1 table page, 2 + 1 for conversations) is only in the closed plan-reading aside. Smaller stop just before: "with each conversation's id written into the text": section 1 just said never paste values into the text. Why do it here? The reason (the app's prepared statement gets a different plan) comes only later, in an aside.

**2. UNEXPLAINED.**
- "with each conversation's id written into the text" (why, given section 1's rule).
- "Index Scan Backward" ("Backward" is explained after the table; fine).
- "the index on 600,000 messages has 3 levels, and still 3 on the 6,000,000": why a few hundred entries per page gives 3 levels for both is left as arithmetic for me (a few hundred cubed is millions); not hard, but not said.
- "pageinspect module" (a name; fine).
- "because of how the app sends its query" (main line; the reason is in the aside, which counts).
- In the aside: "prepared statement" and "generic plan" (defined), "estimated cost ... 4,518 against 14,142, in the planner's own units", "the plan's Limit line, rows=1", "Forced to a generic plan" (forced how?), "auto_explain", "EXPLAIN EXECUTE" (named, not shown).
- In the plan-reading aside: "Nested Loop", "conversations_pkey", "Buffers: shared hit", "read pages asked from the operating system", "pg_statio counters" (aside; acceptable).
- Check aside and Discord box: "if the table still fits in memory", "could no longer fit in RAM": the main line never said where a table's pages live (disk, Postgres's memory, the OS cache). "An index makes the lookup cheap only while its pages are in memory" is a conclusion I have no model for. "bucket" in Discord's key is unexplained. "MongoDB" is a name.

**3. EXPLAIN BACK.** An index is a second, sorted structure beside a table, kept as a B-tree a few levels deep, that lets Postgres jump to the rows it needs; without it, Postgres reads every page of the table and tests every row (a sequential scan). On the read path the index on (conversation_id, id) meant 6 rows and 8 pages looked at instead of 600,000 rows and 10,032 pages, 0.006 ms inside Postgres instead of 13.9 ms, and 3,851 reads a second at the app instead of 65. Because a B-tree page holds hundreds of entries, the tree stays at 3 levels even at ten times the rows, so the lookup stays flat while a scan grows with the table. An index costs space (18 MB here) and a little on every insert, so you add the ones your queries use and confirm with EXPLAIN ANALYZE, preferably on the plan the app really runs.

**4. QUESTIONS.**
- "Without the index the app's read was slower still than EXPLAIN's 13.9 ms, because of how the app sends its query": if EXPLAIN ANALYZE can show the wrong plan, should I ever trust it? (The aside answers: use EXPLAIN EXECUTE; but the interview box and the summary still say "run EXPLAIN ANALYZE".)
- "a table gets the indexes its queries use, not one per column": how do I find which queries a busy app runs, and which are slow, without reading the code? (auto_explain is named in an aside only.)
- "An index makes the lookup cheap only while its pages are in memory": how big can an index get before that happens, and how would I know?

**5. MISCONCEPTION.** That the generic-plan problem is a general reason prepared statements are slow and should be avoided. The aside says the cause is the parameterised LIMIT plus a missing index, and that with the index it disappears, but a skimmer takes away "prepared statements chose a 2x worse plan".

**6. FOLLOW.** 4 in the main line (clear story, good numbers); the prepared-statement aside alone would be a 2 for this reader (planner costs, the 10% guess, forced generic plans, the core-time arithmetic).

---

## 3. Transactions

**1. LOST AT.** None in the main line. (A small pause: "the handler answered 404, 'no such conversation', as it should": the lab handler turned the foreign key error into a 404, which is not shown, but the meaning is clear.)

**2. UNEXPLAINED.**
- "conn.execute" (new beside fetchval and fetch; obvious from context).
- "HTTPException" (lesson 1 used FastAPI and status codes; fine).
- "SQLSTATE 25P02" (aside; fine).
- "Transactions and concurrency, section 1" (a link; fine).

**3. EXPLAIN BACK.** A transaction is a group of statements Postgres applies all or nothing: BEGIN opens it, COMMIT makes every change permanent and visible at once, and ROLLBACK or any error before the commit throws them all away (atomicity); a lone statement commits by itself. Spending a credit and then storing a message for a nonexistent conversation, 100 times, took 100 credits and stored nothing without a transaction, and took nothing inside one. In asyncpg the transaction is an `async with` block that commits at its end or rolls back on an exception, and the code must check UPDATE's result because matching no row is not an error. Draw one transaction around each unit of work and keep slow work, like the model call, outside, which is why a failed model call needs a separate refund transaction.

**4. QUESTIONS.**
- "the app runs a third, small transaction that refunds the credit": what if the process dies between the model failing and the refund? The credit is then lost, which is the very thing transactions were meant to prevent. Is that accepted, or fixed later?
- "The app's first transaction holds the conversation check, the credit, the message and the history read": why must the history read be inside? It only reads.
- "COMMIT makes every change in it permanent and visible to other requests at the same instant": before COMMIT, can another request see my uncommitted UPDATE? (Answered in section 4 for read committed: it sees the last committed value; but not here.)

**5. MISCONCEPTION.** That a transaction also protects against other requests (the "Tempting, but wrong" box addresses exactly this, well placed).

**6. FOLLOW.** 5.

---

## 4. Isolation and the lost update

**1. LOST AT.** Main line, in the stepper: "Fix 3 ... when B writes, Postgres refuses with a serialization failure (error 40001), because B's read is out of date." How Postgres knows a read is out of date (it must be tracking what each transaction read) is not said; the aside only names "serializable snapshot isolation" and points away. I can accept it as a black box, but I would stop and wonder. Later, in the costs paragraph: "why it came out slower than the row lock these runs did not measure", an admitted open question in the main line that leaves me unsure what to conclude about the broken handler's timing.

**2. UNEXPLAINED.**
- "the dashed bar" (a figure element, described in words; fine if the figure shows it).
- "error 40001" (glossed as serialization failure; fine).
- "409, conflict: the handler's own answer for 'try again later'" (glossed; but 409 meant "still in progress" in section 1's idempotency box, so the same code now means two things).
- "2 to 6 of the 200 gave up in each repeat" next to "updates lost: 0" in the table: was a given-up request charged? Presumably not (its transaction was refused), so "0 lost" means "every charge counted", but the case was described as "every one of them should be charged", which 2 to 6 were not.
- "write skew" (named; defined by the couple example; fine).
- Aside: "dirty reads, non-repeatable reads, phantoms, read skew", "serializable snapshot isolation" (names only, aside; fine).
- "hot wallet" (glossed).

**3. EXPLAIN BACK.** Isolation is how much concurrent transactions see of each other's work; a lost update happens when two requests read the same row, compute in the app, and write back, so the second write replaces the first. Postgres's default level, read committed, lets this happen because each statement reads the last committed value and nothing checks that an earlier read is still true at write time; transactions, the event loop and threads are not the cause or the cure. Three fixes all made the counts exact: one conditional UPDATE ... WHERE balance >= 1 (Postgres re-checks the condition on the newly committed row), SELECT ... FOR UPDATE (lock the row before reading it), or serializable with retries (Postgres refuses a transaction whose read went stale). On one busy row the single statement was fastest, the row lock close, and serializable needed 953 retries for 200 requests with a few giving up; serializable and locking both rows are the tools for a rule across several rows (write skew). The rule: check-then-change in one place.

**4. QUESTIONS.**
- "The row lock and the one statement cost about the same here (327 and 281 ms for all 200, against 364 ms for the broken handler)": 281 ms for 200 one-round-trip updates is about 1.4 ms each; if requests for one row take turns, what is each turn spent on? And why is the broken handler, which takes fewer locks, the slowest?
- "This is the app's own statement; the app runs it inside its first transaction (section 3), so the row stays locked until that transaction commits": then in the real app is the cost closer to the row lock's than to the 281 ms measured "for the statement alone"? Does that matter for a user who double-clicks?
- "Fix 3 ... Postgres refuses with a serialization failure ... The handler runs the whole transaction again": who writes the retry loop, and how many retries are reasonable? (20 here, and some still gave up.) Should serializable ever be the default for an app?

**5. MISCONCEPTION.** That the pool of 10 limited the damage, or that a smaller pool (even 1) is a sensible fix. Nothing in the section says why that is the wrong fix (it serialises every user's requests, not just one row's), and the setup made a point of "at most 10 spends were in Postgres at once".

**6. FOLLOW.** 4 (the stepper and "why one UPDATE is exact" are excellent; the costs paragraph is dense and carries an unexplained result and the 409 ambiguity).

---

## 5. Connection pools

**1. LOST AT.** Main line, Part 1's parenthesis: "(Opening means TCP through Docker's port forwarding, then a new Postgres process and a password check; the run did not time those parts separately. Opening, SELECT 1 and closing took 8.14 ms together from the machine; the lab copy's read with its own connection below, which connects from its container over Docker's network, took 11.8 ms, and the other 3.7 ms, the request itself and the read's own query among them, were not split.)" I have to stop and do bookkeeping of three numbers measured two different ways, and "Docker's port forwarding" vs "Docker's network" is unexplained. Then: "under the stack's login rules, recorded in the run, a connection from outside Postgres's container uses scram-sha-256, in which the client derives its proof from the password with 4,096 rounds of hashing": the point (logging in costs CPU) is buried in specifics I cannot evaluate.

**2. UNEXPLAINED.**
- "Docker's port forwarding", "Docker's network" (lesson 1 taught containers, not their networking).
- "scram-sha-256", "4,096 rounds of hashing", "scram_iterations" (main line).
- "the stack's login rules" (what rules?).
- "pg_sleep" (glossed; fine).
- "open loop" (defined well; fine).
- "p99 of the wait for a connection" (clear).
- "Little's law" (lesson 0 named it for lesson 5; fine as a pointer).
- "max_connections", "PgBouncer", "transaction mode", "session mode" (glossed in the box and aside; fine).
- "(lesson 6)", "(lesson 11)" (forward pointers; fine).
- "Running Postgres in production, section 7, gives the usual sizing rule": the rule is referred to but not given.

**3. EXPLAIN BACK.** A connection to Postgres is a network connection, a login and a Postgres process of its own; opening one cost 7.54 ms against 0.023 ms for a query on an open one, so opening per request made the read 31 times slower and cut throughput to 2%. A pool opens a fixed number once and lends one per request; the pool rule says connections busy on average = requests per second x seconds each is held, so 10 connections held 20 ms serve at most 500 reads a second. Near that capacity, requests queue for a connection and the p99 climbs steeply, from 25.6 ms at half load to 207 ms at full and seconds past it; a 100 ms limit on the wait turns the excess into fast 503s. Holding a connection through the 2.5 s model call caps the app near 4 messages a second, so at 6 a second the line grew without end, while borrowing twice kept every message at 2.53 s. Making the pool huge is not the fix: hold connections less, size pools with the rule, and put PgBouncer in front when copies multiply.

**4. QUESTIONS.**
- "8 users ... would manage 8 ÷ 11.8 ms, several hundred reads a second, if the connects did not compete for CPU, and they got 96 (why so few was not measured...)": if a connect is CPU-bound, whose CPU, and would a faster login method fix it? The lesson stops at "likely".
- "beyond a few connections per core the extra ones mostly wait for each other (Running Postgres in production, section 7, gives the usual sizing rule)": so how many connections should Postgres have in total? I am given the pool rule for the app side but not the cap on the database side.
- "Why the wait jumps as the pool nears full, well before every connection is busy all the time: requests arrive at random, so bursts find the pool full": does that mean I should run pools at 50%? What share is safe? (Deferred to lesson 5.)

**5. MISCONCEPTION.** That a pool timeout of 100 ms is free: the 503s it produces are failures the user sees (89.9% answered at 110%), and the aside says so, but the main line presents the limited column as the good outcome.

**6. FOLLOW.** 3 (Parts 2 and 3 are clear and well measured; Part 1's main line carries too much measurement accounting and login detail before the simple point "opening is expensive").

---

## 6. Migrations

**1. LOST AT.** Main line, "Three kinds of change": "a CONCURRENTLY build can fail (a deadlock with another statement, or, for a unique index, a duplicate value found during the build), and a failed one leaves an invalid index behind, which must be dropped, or rebuilt with REINDEX INDEX CONCURRENTLY." "deadlock" and "unique index" are never defined. Earlier, a smaller pause at "the slowest read and the slowest write that were due then (scheduled to be sent then: each request's time counts from the moment it should have gone out...)": understandable after a reread.

**2. UNEXPLAINED.**
- "a tool that records which scripts have run": which tool does the app use? (Not named; I cannot picture it.)
- "Postgres's catalog" (glossed only as "the table's description").
- "CREATE INDEX takes a weaker lock" (unnamed; fine).
- "deadlock", "unique index", "invalid index", "REINDEX INDEX CONCURRENTLY".
- "gen_random_uuid()" appears in the table before its gloss in the next paragraph.
- "slower and in more than one pass" (why more than one pass?).
- "1.70 to 2.90 ms before that try's half second would have run out": a coincidence of timing that takes effort to parse and teaches nothing I need.
- "backfill" (interview box; described in the rule paragraph without the word).
- Aside: "shared buffers", "786 MiB" (against the earlier "78 MB" for the table and MB/MiB mixed), "VACUUM" (glossed), "the client's 60 s limit".
- Stripe box: "snapshots of its databases", "Hadoop, Scalding" (names; fine for an At scale box).

**3. EXPLAIN BACK.** A migration is a small versioned script that changes the schema, applied in order by a tool, and every schema change takes a lock on its table; what hurts is how long that lock is held or waited for. Metadata-only changes (a column with no default or a constant one) held the strongest lock for a few milliseconds and nobody noticed; a computed default rewrote 6,000,000 rows under the lock and stalled reads and writes for about 9 s; CREATE INDEX blocked writes for its 1.2 s, and CREATE INDEX CONCURRENTLY blocked nothing. Because locks are granted in order, even an instant ALTER waiting behind one long transaction made every later read and write queue for 3.5 s; a short lock_timeout with retries capped each stall at 0.5 s. For a live table: use a lock timeout, prefer metadata-only changes, build indexes concurrently, backfill computed values in small batches, and change columns running code reads by expanding and then contracting.

**4. QUESTIONS.**
- "Locks are granted in the order they are asked for": why does Postgres not let the reads, which do not conflict with the long transaction, go ahead of the waiting ALTER? (Presumably so the ALTER is not starved for ever; not said.)
- "fill it in small batches (each batch a short transaction that locks only the few thousand rows it updates...), then set the default": why set the default last and not first? And while the batches run, how do new rows get a value?
- "SET lock_timeout = '500ms' ... -- on 'canceling statement due to lock timeout': wait, retry; alert after a few attempts": who does the retrying, the migration tool or me? And does a lock_timeout also apply to the app's own requests (should they have one)?

**5. MISCONCEPTION.** That CREATE INDEX CONCURRENTLY is always the better choice; the text says plain CREATE INDEX is right for a quiet or new table, but the summary and the rule ("build indexes CONCURRENTLY") drop that qualification.

**6. FOLLOW.** 4.

---

## Summary for later

**1. LOST AT.** None (everything was taught above).

**2. UNEXPLAINED.** "(being rebuilt from Testing and quality)" after lesson 3's name, again a production note. "rewrites and plain index builds block": a plain index build blocks writes only, which the section said; "block" alone overstates it. The Indexes line says "check with EXPLAIN ANALYZE" while section 2's aside says EXPLAIN ANALYZE with values typed in can show a different plan than the app runs (the terms table does mention EXPLAIN EXECUTE).

**3. EXPLAIN BACK.** The database is where every request meets every other: describe data with tables, keys and constraints; make reads fast with indexes; make units of work all-or-nothing with transactions; stop lost updates by doing check-then-change in one place; size connection pools by rate x time held and never hold one through slow work; and change live tables with short lock timeouts and expand-then-contract. The puzzle's 50-for-10 was lost updates at read committed, fixed by one conditional UPDATE, and a transaction alone did not help because atomicity is not isolation.

**4. QUESTIONS.**
- "including one that sends 50 spends at once against a balance of 10": will a test like that catch the race every time, given the balance varied from run to run?
- "What it adds is inside the Postgres box, not a new box": is there any point where the one Postgres itself becomes the wall (too many writes to one row, too many connections)? Lesson 6 or later?

**5. MISCONCEPTION.** That the idempotency key and the conditional UPDATE solve the same problem (the interview answer lists them together).

**6. FOLLOW.** 5.

---

## Where a newcomer is most likely to give up

1. **Section 5, Part 1** (main line): the parenthesis reconciling 7.54, 8.14, 11.8 and 3.7 ms, Docker's port forwarding versus its network, and scram-sha-256 with 4,096 rounds of hashing, all before the simple point that opening a connection is expensive. Followed by "why so few was not measured".
2. **Section 1's At scale box** on idempotency keys: it uses waiting on another request's insert (locks, section 4), rollback (section 3), a 409 that later means something else, and stored answers, all before any of those is taught, and it is easy to mistake for the fix to this lesson's puzzle.
3. **Section 4's "Read it row by row" paragraph**: costs, an unexplained timing result ("these runs did not measure"), 953 retries, 2 to 6 given-up requests against a "0 lost" column, and then the write-skew couple, all in one paragraph. (Close behind: section 2's prepared-statement aside, for anyone who opens it.)

## The single change that would help most

Move the measurement bookkeeping and "not measured" caveats out of the main line into the asides (or the sources line), so each main paragraph states the claim, the one number that shows it, and the reason. The clearest cases: section 5 Part 1's parenthesis and the scram-sha-256 sentence (main line keeps "opening costs 7.54 ms, a query on an open one 0.023 ms; opening per request cut the read to 2% of the throughput; logins cost CPU"), section 4's unexplained broken-handler timing and the 2 to 6 give-ups (with the 409 split into a short sentence of its own), and section 6's "1.70 to 2.90 ms before that try's half second would have run out". As a second change, move section 1's idempotency box after section 4, or cut it to two sentences and a pointer to lesson 7.
