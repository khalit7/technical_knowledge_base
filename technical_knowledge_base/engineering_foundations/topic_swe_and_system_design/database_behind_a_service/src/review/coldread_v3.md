# Cold read, lesson 2 (text_v3): Databases for a service

Read as: an ML engineer who knows PyTorch, losses, gradients, expectations and variance, and a decoder-only transformer; who has read lesson 0's and lesson 1's summaries and nothing else on backends. SQL known only as "SELECT, INSERT and UPDATE" by name (lesson 0's term table).

---

## Where we are (opening, puzzle, setup)

**1. LOST AT.** Main line, mildly: "Written as one statement, exactly 10 were charged." and the table row "One statement: UPDATE ... WHERE balance >= 1". I know UPDATE only as a name from lesson 0's table; I can guess what "WHERE balance >= 1" means, but why one statement should behave differently from read-check-write is left for later (fine for a puzzle). A second small stop in the setup paragraph: "The 50 spends above were released at the same instant on 50 network connections to the lab copy, opened beforehand; inside it each request borrowed one of its 10 Postgres connections". Two different kinds of "connection" in one sentence (client to app, app to Postgres); I had to reread to keep them apart.

**2. UNEXPLAINED.** "UPDATE ... WHERE balance >= 1" (syntax not yet taught); "overwrite each other" (the mechanism, deferred to section 4, acceptable); "with each handler variant chosen per request" (chosen how: a header, a route?); "released at the same instant" (how a client does that); "being rebuilt" (lesson 1 "being rebuilt": does that mean what I read may change?).

**3. EXPLAIN BACK.** Lesson 0 traced one message; lesson 1 built a server whose event loop keeps many requests in flight. Many requests in flight all touch the same rows in Postgres. When a user with 10 credits sends 50 spends at once and the handler reads the balance, checks it in Python and writes back balance minus one, all 50 are charged and the balance ends at about 5; written as one statement, exactly 10 are charged. The runs use the app, Postgres and a model stub in containers on one machine, with a lab copy of the app for handler variants, a pool of 10 Postgres connections, and three repeats per run.

**4. QUESTIONS.**
- "only 5 credits were taken for 50 replies": if every request checks the balance before spending, how can any request with an empty balance pass the check? (Answered in section 4; the puzzle works.)
- "at most 10 spends were in Postgres at once and the rest waited their turn": if only 10 run at a time, is the race limited to those 10, and would a pool of 1 have hidden the bug?
- "Where does the app keep its data, and what can go wrong when many requests change it at once?": is this a Postgres problem only, or would any database (or a Python dict shared by coroutines) do the same?

**5. MISCONCEPTION.** That the race needs true parallelism (many CPU cores); a reader who learned in lesson 1 that the event loop runs one piece of Python at a time may think one process cannot race with itself.

**6. FOLLOW.** 4.

---

## 1. Tables, keys and SQL

**1. LOST AT.** Main line: "A fifth table, idempotency_keys, records the key a client attaches to a request, so that a request sent twice is carried out once". Who makes the key, and how does storing it make the second request do nothing? The At scale box gives a partial answer ("the second insert of that pair fails on the key, so the work is done once") but not how a failed insert stops the work or how "a retry with the same key returns the first result"; lesson 7 is promised. Small text slip right after: "one table per kind of thing, like a DataFrame that lives on disk..." is a fragment starting lowercase; I wondered whether a sentence was missing.

**2. UNEXPLAINED.** "bigserial" (defined, fine); "the file schema.sql" (fine); "(this page's inference for Stripe)" (unclear what is inferred); "RETURNING" when no row comes back: what does fetchval give then (None?); "fetchval"/"fetch" (defined in a clause, fine); "LIMIT $2" with 10 in Python, while the read path uses LIMIT 20 (two different history reads, not said); "created_at" (defined in a clause, fine); "extended query protocol" (aside, named only); "OWASP" (aside); "23503", "ForeignKeyViolationError" (aside, defined); "outbox table (lesson 8)" (figure caption, deferred).

**3. EXPLAIN BACK.** The app keeps its data in five tables, each holding one kind of thing as rows with named, typed columns. A primary key names one row; a foreign key must equal the primary key of a row in another table, so Postgres refuses, for example, a message for a conversation that does not exist. SQL says which rows to read or change (SELECT, UPDATE, INSERT, and JOIN to combine two tables in one statement), and values travel as parameters ($1, $2) apart from the text, which also prevents SQL injection. Constraints (NOT NULL, CHECK, keys) are checked by Postgres on every write from any code, so a check in Python is not enough.

**4. QUESTIONS.**
- "Credits sit in their own table, one row per user, which section 4 will need." Why not a balance column on users? Section 4 never says what the separate table buys.
- "no row comes back when the balance was too low": what does the Python variable `left` hold then, and how does the handler turn that into a 402?
- "the second insert of that pair fails on the key, so the work is done once": does the handler insert the key before doing the work, in the same transaction? What does the second request receive?

**5. MISCONCEPTION.** That the history read (LIMIT $2, 10 in the example) and the read path (LIMIT 20, with the join) are the same query, or that the idempotency key alone already returns the first result to a retry.

**6. FOLLOW.** 4.

---

## 2. Indexes

**1. LOST AT.** Main line: "Without the index the app's read was slower than the 13.9 ms EXPLAIN ANALYZE reported, because EXPLAIN with the values typed in can show a different plan from the one the app's prepared statement (a statement Postgres plans once and then reruns with new values) actually runs: check the real one with EXPLAIN EXECUTE on the prepared statement, or let the auto_explain module log the plans of real slow statements." Why would the same query get a different plan? The reason (generic plan, unknown limit) is only in the closed aside, and the sentence hands me two tools I have never seen. Earlier, a lesser stop: "with each conversation's id written into the text": section 1 just told me never to paste values into SQL, so why is it done here? (The answer comes later, implicitly.)

**2. UNEXPLAINED.** "Index Scan Backward" (explained in the next paragraph, fine); "Parallel Seq Scan ... (3 processes)" (explained after the table); "8 users waiting on each other (closed loop)": closed-loop users wait for their own answers, not for each other, so "waiting on each other" reads wrong; "The 8 pages it touched are the tree's levels (three here, below), the table pages holding those 6 messages, and the lookup of the conversation": I cannot make the 8 add up; "its last digit moves the ratio by a sixth" (clever but cryptic); "EXPLAIN EXECUTE", "auto_explain module" (named only); "pageinspect module" (named only, fine); "WHERE conversation_id + 0 = $1 cannot use it" (no reason given why a function on the column defeats the index); aside: "generic plan", "Nested Loop" (named, not explained), "cost=a..b in its own units", "Buffers: shared hit"; At scale: "MongoDB", "bucket" in ((channel_id, bucket), message_id).

**3. EXPLAIN BACK.** An index keeps some columns' values sorted with the location of each row, usually as a B-tree, so Postgres can jump to the rows a query needs instead of reading the whole table. The app's index on (conversation_id, id) lets the read path look at 6 rows and 8 pages instead of 600,000 rows and 10,032 pages: 0.006 ms against 13.9 ms inside Postgres, 0.43 ms against 31.7 ms at the client, and 3,851 against 65 reads a second. A B-tree page holds a few hundred entries, so the tree stays at 3 levels even at 6 million rows, while a scan grows with the table. An index costs space and a little time on every write, so you add the ones your queries use and check with EXPLAIN ANALYZE, on the real query with real values.

**4. QUESTIONS.**
- "Without the index the app's read was slower than the 13.9 ms": why would Postgres ever pick a plan for the app that is twice as slow as the one it picks under EXPLAIN? (Answered only in the aside.)
- "An index makes the lookup cheap only while its pages are in memory." (At scale) How much slower is a lookup when pages come from disk, and how would I know my index no longer fits? The main line never mentions memory against disk.
- "a table gets the indexes its queries use, not one per column": how do I find which queries the app actually runs and which are slow, short of guessing (auto_explain is only named)?

**5. MISCONCEPTION.** That EXPLAIN ANALYZE with the values typed in always shows what the app runs (the page says otherwise, but in one dense sentence); or, from the tempting box, that a two-column index helps any query naming either column.

**Asides.** The generic-plan aside is the hardest text so far: "it expects 6 rows for any conversation, so it plans to stop after the first, a sixth of the way through the backward walk" and "A conversation has fewer messages than any limit, so the walk never stops early" need several rereads ("any limit": does it mean the limit 20?). Why Postgres switches to a generic plan at all (to save planning time) is not said. The closed-loop arithmetic (2 cores ÷ 65 a second; 8 × 30.8 ms ÷ 2) is followable with lesson 0's users ÷ throughput rule.

**6. FOLLOW.** 3.

---

## 3. Transactions

**1. LOST AT.** None in the main line. (A small doubt, not a stop: the code's UPDATE has "AND balance >= 1" but nobody checks whether it changed a row, so the next INSERT seems to store a message free when the balance is 0.)

**2. UNEXPLAINED.** "the handler answered 404, 'no such conversation', as it should": how the handler learns this (from the foreign-key error?) is not said; "write-ahead log" (defined in a clause, fine); "SQLSTATE 25P02" (aside, defined); "SQLite" (aside, named only); "compensating change" (aside, defined).

**3. EXPLAIN BACK.** A transaction groups statements that Postgres applies all together or not at all (atomicity): BEGIN opens it, COMMIT makes every change permanent and visible at once, ROLLBACK or any error throws them away; a lone statement is committed on its own (autocommit). Sending 100 messages to a conversation that does not exist, the handler without a transaction charged 100 credits for 0 stored messages; inside one transaction it charged 0. Committed work survives a crash because Postgres writes it to its write-ahead log first. Draw the boundary around the statements that must agree and keep slow work (the model call) outside, which means a failed model call after the first commit needs a new transaction that refunds the credit.

**4. QUESTIONS.**
- "a failed model call cannot be rolled back; the app runs a third, small transaction that refunds the credit": what if the app crashes before the refund runs? The credit is then lost for good?
- "The app's first transaction holds the conversation check, the credit, the message": the real app checks the conversation first and would answer 404 before spending; so can this failure happen in the real app at all, or is it only the lab handler's?
- "await conn.execute("UPDATE credits ... AND balance >= 1", uid)": if the UPDATE changes no row (no credits), what stops the INSERT from storing the message anyway?

**5. MISCONCEPTION.** That a transaction protects concurrent requests from each other; the tempting box addresses it well. A second: that "visible ... at the same instant" means other requests are paused while the transaction runs.

**6. FOLLOW.** 5.

---

## 4. Isolation and the lost update

**1. LOST AT.** Main line, mildly: "The row lock and the one statement cost about the same here (327 and 281 ms for all 200, against 364 ms for the broken handler): requests for one row take turns either way". If the broken handler takes no lock at its read, why is it the slowest of the three? The reason (its UPDATE still locks the row, and it sends four round trips) is not stated, so the numbers look backwards.

**2. UNEXPLAINED.** "(the dashed bar)" (figure element, fine with the figure); "error 40001" (defined as serialization failure); "409, conflict: the handler's own answer" (defined, fine); "with one exception for the rows an UPDATE changes" (defined in the next paragraph, fine); "write skew" (defined by example; the two-accounts example is hard to picture in one read: "a user may overdraw one of two accounts as long as the two together stay above zero"); aside: "dirty reads, non-repeatable reads, phantoms, read skew", "serializable snapshot isolation" (named only, with a link, acceptable); At scale: "hot wallet" (defined).

**3. EXPLAIN BACK.** Isolation is how much concurrent transactions see of each other; an anomaly is a result no one-at-a-time order could give, and the lost update is when two requests read a row, compute in the app and write back, so one write replaces the other. Postgres's default level, read committed, lets each statement see the latest committed rows but never checks that an earlier read is still true at the write, so the broken handler charged 50 requests for 10 credits and lost 182 of 200 updates on a busy row. Three fixes were exact: lock the row on read (SELECT ... FOR UPDATE), do the check and the change in one UPDATE ... WHERE balance >= 1 (Postgres re-checks the WHERE against the newly committed row), or run at serializable and retry the refused transactions. They differ in cost: the single statement was fastest, the lock close behind, and serializable needed 953 retries for 200 requests with a few giving up, though it alone covers rules spanning several rows.

**4. QUESTIONS.**
- "Fix 1, lock the row ... makes every other request wanting it wait": does a plain SELECT from another request (say, showing the balance) also wait, or only other FOR UPDATE reads and writes?
- "2 to 6 of the 200 gave up in each repeat (answered 409 ...)": the table says 0 updates lost for serializable, but those requests were not charged and not served; is that acceptable, and how would a real client handle a 409?
- "Postgres refuses with a serialization failure (error 40001), because B's read is out of date": how does Postgres know B's read is out of date, and does tracking that cost every transaction something even with no conflict?

**5. MISCONCEPTION.** That FOR UPDATE blocks every reader of the row, so the balance page freezes while someone spends; or that serializable is simply "the safe level" and should be the default.

**6. FOLLOW.** 4.

---

## 5. Connection pools

**1. LOST AT.** Main line: the load table's row "110% | 542" under "Reads per second". The text just said ten connections held 20 ms each can serve at most 500 a second; how did it serve 542? It seems the column is the rate sent (offered), not the rate served, but the header does not say so, and the 50% row (246, half of 493) fits either reading. Earlier, a smaller stop in Part 1's parenthetical ("The lab copy's read with its own connection, 11.8 ms, adds the query, the close and the request itself, and its connect runs from a container on one core rather than from the machine; these runs did not split that difference either"): I could not tell what I was meant to take from it.

**2. UNEXPLAINED.** "Docker's port forwarding"; "scram-sha-256", "4,096 rounds of hashing" (explained enough); "pg_sleep" (explained by use); "open loop" (defined in a clause, fine); "(repeats 79.0 to 113)" ranges with no word on why the p99 varies so much; "2% of reads waited more than 1 ms" (not in the table); "max_connections" (defined); "Running Postgres in production, section 7, gives the usual sizing rule" (the rule itself not given); "PgBouncer", "transaction mode" (defined in a clause); aside: "session mode", "statement_cache_size=0", "max_prepared_statements"; "degraded (lesson 11)".

**3. EXPLAIN BACK.** A connection to Postgres is a network connection, a login and a Postgres process of its own; opening one took 7.54 ms against 0.023 ms for a query on an open one, so opening one per request cut the read to 96 a second from 5,203. A pool keeps a fixed number open and lends them; with 10 connections each held 20 ms it can serve at most 500 reads a second, and as the load nears that, the wait for a connection grows sharply (p99 51.4 ms at 90%, 207 ms at 100%, seconds past it), while a 100 ms limit on the wait turns the excess into fast 503s. The pool rule: connections busy on average = requests per second × seconds each is held. Holding a connection through the 2.5 s model call limits the app to about 4 messages a second, and at 6 a second the line grew to 10.73 s at the median by the end of the run.

**4. QUESTIONS.**
- "8 users waiting on each other would manage 8 ÷ 11.8 ms, several hundred reads a second, if the connects did not compete for CPU, and they got 96": what was the limit, then? The page says these runs did not measure it, which leaves the main lesson of Part 1 resting on a guess.
- "Postgres runs only as many statements at once as it has cores; beyond a few connections per core the extra ones mostly wait for each other": so what pool size should the app's Postgres (two cores) have? Why is the app's pool 10?
- "Which is better depends on the user: a fast error can be retried or degraded": if the client retries a 503 immediately, does that not add load to an already full pool?

**5. MISCONCEPTION.** That the pool only causes trouble when it is 100% busy; the table shows the wait rising well before, but a newcomer who reads "a pool of 10 can serve at most 10 requests at once" will think below 500 a second there is no wait. Second: reading "Reads per second" as served and concluding the limit is soft.

**6. FOLLOW.** 3.

---

## 6. Migrations

**1. LOST AT.** Main line: "In the run marked 'behind a long transaction', another connection had opened a transaction, read one message and stayed open for 4 s ... the ALTER TABLE asked for the strongest, 0.5 s later, and had to wait". I could follow the lock queue idea, but the timeline (the change "starts five seconds in", the ALTER 0.5 s after the transaction, the transaction ending at 9.0 s, a try started at 8.5 s, "1.70 to 2.90 ms before that try's half second would have run out") does not add up without working it out on paper: it only fits if the transaction opened at 5.0 s and the ALTER at 5.5 s, which contradicts "Five seconds into each 16 s run, one change starts".

**2. UNEXPLAINED.** "applied in order by a tool that records which scripts have run" (which tool does the app use?); "gen_random_uuid()" and UUID (explained the next paragraph by effect only); "due then (scheduled to be sent then ...)" (defined, fine); "Reads over 100 ms ... 0 of 3,060" and "689 of 3,153" (why different totals: explained in the table note); "CREATE INDEX CONCURRENTLY ... in more than one pass" (why slower, why several passes); "an invalid index"; "deploy" (defined in a clause); aside: "shared buffers, 256MB", "VACUUM", "786 MiB", "the client's 60 s limit", "(the review's, not measured here)" ("the review" means nothing to a learner); "volatile default", "clock_timestamp()" (aside, fine); At scale: "Hadoop, Scalding" (named only, fine).

**3. EXPLAIN BACK.** A migration is a versioned script that changes the schema, applied in order by a tool, and every schema change takes a lock on its table; ACCESS EXCLUSIVE, the strongest, makes every other statement wait. What matters is how long the lock is held: a metadata-only change (a new column with no default or a constant default) holds it for milliseconds, a rewrite (a per-row computed default) blocks reads and writes for the whole copy (8.6 s here), plain CREATE INDEX blocks writes while it builds, and CREATE INDEX CONCURRENTLY lets writes continue. Because locks are granted in order, even an instant change that waits behind a long open transaction makes every later request queue behind it (3.6 s here); a short lock_timeout with retries limits each stall to about half a second. For a live app: lock timeout, metadata-only changes, concurrent index builds, backfill in small batches, and expand then contract for renames and type changes, since old and new code run together during a deploy.

**4. QUESTIONS.**
- "every read and write that arrived after the ALTER queued behind it, though none of them conflicted with the long transaction": why does Postgres not let compatible locks jump the queue? Would that not avoid the whole trap?
- "fill it in small batches (each batch a short transaction ...), then set the default": does the backfill not race with new inserts arriving between "add column" and "set default"? Which rows are left empty?
- "applied in order by a tool that records which scripts have run": what happens if two copies of the app run the migration tool at the same time during a deploy?

**5. MISCONCEPTION.** That a change's own duration predicts its impact ("it takes 3 ms, so it's safe"); the page attacks this directly, which is good. A second one the page may create: that a lock timeout makes the change safe in every case, whereas it can fail repeatedly and never run.

**Asides.** The rewrite aside reads like lab notes (three repeats with 6 s, 54 s and 7 s backlogs, an unmeasured hypothesis attributed to "the review", a check for other containers); a learner gets "the backlog can last far longer than the change" but little they can use, and may lose trust in the numbers.

**6. FOLLOW.** 3.

---

## Summary for later

**1. LOST AT.** None.

**2. UNEXPLAINED.** None new; "Testing and quality", "N+1 queries", "the stuck idempotency key" (Advanced tab pointers, fine).

**3. EXPLAIN BACK.** The database is where every request meets every other. Data lives in tables linked by keys, changed by SQL with parameters and protected by constraints; indexes make reads cheap at some write cost; transactions make a unit of work all or nothing; at read committed a read-then-write in Python loses updates, fixed by one conditional UPDATE, a row lock or serializable with retries; a pool lends connections and its size follows the pool rule; migrations must hold their lock briefly and use a lock timeout.

**4. QUESTIONS.**
- "What is still broken, and next: lesson 3": the lesson fixes the spend but the idempotency key (a retried request charged twice) is still pending until lesson 7; is the app as built today safe against a double-clicked Send?
- "a pool of connections sized by the pool rule": what is the app's pool now, still 10, and is that the size the rule gives?

**5. MISCONCEPTION.** That the wall is solved by a new box; the growing-diagram caption correctly says no box is added.

**6. FOLLOW.** 5.

---

## Where a newcomer is most likely to give up

1. **Section 2, from "At the app" into the generic-plan aside.** The main line says the app's own read was slower than EXPLAIN showed and hands over EXPLAIN EXECUTE and auto_explain without the reason; the aside with the reason (generic plan, planner's 10% guess, "a sixth of the way", "fewer messages than any limit") is the densest text of the lesson.
2. **Section 5, Part 1's hedged parenthetical and Part 2's load table.** "Reads per second" of 542 at 110% against a stated maximum of 500 looks like a contradiction; six columns plus repeat ranges, an open loop and a limit column arrive together; and Part 1's central claim (opening per request is expensive under load) ends in "these runs did not measure whether the app's core or Postgres's two were the limit".
3. **Section 6's lock-queue paragraph and the rewrite aside.** The timeline numbers (0.5 s later, 8.5 s, 9.0 s, 1.70 to 2.90 ms) do not reconcile with "five seconds into each run" without paper, and the rewrite aside is lab-note hedging ("the review's, not measured here").

**The single change that would help most:** in section 2's main line, replace the "EXPLAIN with the values typed in can show a different plan ... EXPLAIN EXECUTE ... auto_explain" sentence with one plain sentence of cause ("the app sends the query as a prepared statement; after five runs Postgres may reuse one plan made without the values, and without the index that plan walked the whole table by id in one process"), and leave the tools and the 10% arithmetic to the aside. (Close second: label section 5's column "Reads sent per second", or add the served rate.)
