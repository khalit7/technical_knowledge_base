# Lesson 6, Fixing a slow query: plan (2026-12-23)

**Question:** it is slow: what do you do first? **Slogan:** "Find it, explain it, change one thing, measure again."
**Before:** lesson 5 (its five questions are the tool here), lesson 4 (pages, index on two columns, conditions an index can use), 1 and 2 (SQL). **Next:** lesson 7, The write-ahead log.

**Puzzle.** The product is slow, the server is busy, nobody complains about one screen. Five statements fill the hour. Which one first? Most name the report (0.66 s for one call). The answer is the smallest-looking one, the list of the start screen: 0.08 ms on average, 20,000 calls, 73% of all pages. And 400 of its calls, by one user, make 90% of its pages.
**We chose the counts** (said on the page), and the hour is small: 4 seconds of work. The shape is what a real server shows with larger numbers.

**Starting indexes:** primary keys, `chats (user_id)`, `messages (chat_id, sent_at)`, `messages (sent_at, id)`.
**The hour** (`lesson6/measure.py`, seed 6, one connection, the same order every time): 20,000 start screens (400 by user 778, a script that works day and night), each asks for 20 chats and then for the last message of each; one daily report; one export of the newest 25,000 messages in 500 screens; one export of a month with the titles of its chats.

| # | Heading | Worked instance |
|---|---|---|
| start | Slow, and nobody can say where | the puzzle: calls and the time of one call |
| 1 | Find it: pg_stat_statements | the table by total; calls x mean; what a mean hides (max; the log line with $1 = 778) |
| 2 | Explain it: real values | user 53: 9 pages; user 778: 5,792; the five questions; cause: a Sort that takes 10,099 rows and hands up 20 |
| 3 | Change one thing: CREATE INDEX CONCURRENTLY | (user_id, started_at); price; a failed build leaves an INVALID index |
| 4 | Check it: the same workload again | 13 pages; the hour again; pages repeat, times do not |
| 5 | N+1 queries | 163,323 calls, 4 pages each, nothing wrong with the plan; one statement; pages the same, 183,825 trips become 20,502 |
| 6 | A condition the index cannot use | `sent_at::date`; first repair (one more index) does nothing: undo; the range: 187 |
| 7 | OFFSET and keyset pagination | screen 500 reads 25,000 rows for 50; keyset 5 pages; limits |
| 8 | Spilling to disk | a hash join in 8 batches; work_mem 32 MB for this job removes the spill, 245 to 151 ms. Aside: a sort (external merge) whose spill is removed with 128 MB and that gets slower (264 against 326 ms): undone |
| 9 | From symptom to repair | the table; the order of repairs; the whole hour, step by step |
| real | what to switch on before; the AI product's queries; an index proposed by a model | |
| end | summary, exercise (a chat id that became a float), terms, interview | |

**Core ideas: 9.** 1 to 4 are the loop, 5 to 8 are causes, 9 puts them together.
**Traps to defuse:** the leader after a repair is not always a fault (a list always has a first line); total time of the server is not the waiting time of the user; N+1 is not repaired in pages but in trips; a repair can remove the symptom and not help (8); no plan is called slow from one timing.
**Asides (closed):** why the new index is larger; what CONCURRENTLY does; the two sessions' shift of OFFSET stays in the text (one sentence and a run).
**Advanced:** the old sections 7 to 11 of the query planning page, "What professionals set up", the N+1 measurement of the SQL page, the query for unused indexes. A wrong estimate as a cause (the LIMIT trap) is there, A1.
**Figures:** the loop with four cells beside every case; bars by one call or by total; pages of `chats` before and after; round trips on one axis; the index strip for OFFSET (stepper); report pages; spill bars; the hour after each repair.
**Terms, in order:** statement shape, total, mean; the log of slow statements; Sort, top-N heapsort, Bitmap Heap Scan (one clause each); CONCURRENTLY, invalid; round trip, N+1; subquery in SELECT, SubPlan; Rows Removed by Filter; OFFSET, keyset; cast; work_mem, batches, temporary pages; in the aside external merge, quicksort.
