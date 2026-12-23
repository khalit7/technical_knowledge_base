# Lesson 5, The query planner: plan (2026-12-23)

**Question:** how does the database choose a way to run your query? **Slogan:** "It guesses how many rows, then takes the cheapest way."
**Before:** lesson 4 (page, sequential scan, index, walk, bitmap scan, price list 1 / 4 / about a hundredth). **Next:** lesson 6, Fixing a slow query.
**Puzzle:** the tokens that the assistant wrote for the users in New York and Los Angeles. One plan visits 2,441,049 pages, almost fifteen times the tables; after two short statements that change neither the query nor an index, 167,375. What did the server not know?
**Never** call the first plan slow: visits are not disk reads. Measured: cold 4.0 against 1.2 s, warm 1.4 against 1.0 s.
**Why this query** (round 1): the plan must improve because of the row estimate alone. It holds also when the number of different chats is corrected; New York alone does not.

Indexes that exist, said in the opening: the primary keys, `messages (chat_id)` (lesson 4), `chats (user_id)`.

| # | Heading | Worked instance | Words, about |
|---|---|---|---|
| start | One question, almost fifteen times the pages | the puzzle | 450 |
| 1 | The query plan | sum of tokens of the 24 messages: two steps, read from the deepest; estimated 33, actual 24 (33 promised for section 3) | 750 |
| 2 | Cost | users: 1,177 + 1,000 = 2,177, with one condition 2,427; index against scan for the 24 messages, 9.27 against 283,074 | 700 |
| 3 | Statistics | Berlin 1,090 of 30,000 = 3,633; the 33 = rows / distinct chats; histogram in an aside (chats before 9 April 2025) | 800 |
| 4 | The independence assumption | Berlin and Germany 221 against 3,632; area figure for the two cities; repair; Paris in Germany and the mcv kind | 800 |
| 5 | Nested loop join | users and chats by hand: 20 tests, or 4 walks | 450 |
| 6 | Hash join | the dict: 4 + 5; then users with id <= k, loop against hash, in pages | 550 |
| 7 | Merge join | two sorted lists; messages per chat | 400 |
| - | The puzzle solved | what the plan did; two ways for the last step, named A (one walk per chat) and B (one pass over messages) before any price; one table of prices; the crossing; what the server did | 700 |
| 8 | Reading EXPLAIN ANALYZE | five questions on the Berlin export | 750 |
| real | statistics go stale (eval results after a load); SQL from an ORM or a model; EXPLAIN ANALYZE of a DELETE | | 400 |
| end | summary, choice table for joins, terms; interview | | 600 |

**Core ideas (8):** sections 1 to 7 and "Reading EXPLAIN ANALYZE" (8). "The puzzle solved" applies them and has no number. The histogram arithmetic is an aside: one calculation per section.

**Which run is canonical.** Before: the world's template statistics (stable; every estimate repeats). After: the world's recorded run (`runs/big.json`: 3,547, 24,247, 3,077), with the share of Los Angeles from our own sample. ANALYZE draws a new sample, so our own run differs; the script records its own ANALYZE as a second sample, then puts the four recorded shares (and our own for Los Angeles) back with `pg_restore_attribute_stats`, checks the estimates against that run, and only then prices the alternative plan. Control: ANALYZE without the statistics object changes nothing.

**Traps to defuse in the text**
- the better plan has the higher price (304,819 against 396,703): prices compare only under one estimate;
- visits are not disk reads; loops; rows are per loop;
- 3,633 becomes 3,547 because ANALYZE drew a new sample;
- a price is not a time.

**Asides (closed):** histogram arithmetic; why the scan is not always priced like this; the merge join's sort; time, cold and warm; why 17 messages in one line and 5.1 in the next; do right row counts give the fewest pages.

**Advanced:** the old Reading whole, A1 to A11, ids kept, "This was section N of ..."; corrections of inv_b C. **Lab:** stays a tab, its eight plans rerun on 18.7 on the course's tables, with its own data file (scene 37 of the Advanced tab keeps the 16.2 record).

**Figures:** plan tree with estimate and actual per step (sections 1, 8, 9); price bars (2); sample shares (3); histogram (3); area (4); two prices against the number of chats (the puzzle solved); three join steppers (5, 6, 7).
**Terms, in order:** plan, step, estimated and actual rows, loops; cost; planner; statistics, ANALYZE, most common values, histogram, distinct values; independence, selectivity (share); extended statistics, dependency; nested loop, outer and inner, hash join, build, merge join; spill.
