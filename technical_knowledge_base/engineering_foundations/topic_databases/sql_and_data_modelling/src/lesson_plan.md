# Lesson plan: SQL: filter, join, group (lesson 1)

**Question**: how do you ask a table a question?
**Puzzle**: message 8 is neither in "18 tokens long" nor in "not 18 tokens long". Answered in section 3.
**Slogan**: Say what you want, not how to get it.
**Prerequisite**: lesson 0 (table, row, column, key, query as words; each said again in a clause).

| Section | One idea | Numbers |
|---|---|---|
| 1 SELECT and WHERE | rows first, then columns | tokens > 10 keeps 4 of 8 |
| 2 ORDER BY and LIMIT | a table has no order | message 1 rewritten: 1..8 becomes 2..8, 1 |
| 3 NULL | a condition can be unknown | 4 + 3 = 7 of 8; the repair returns 6 |
| 4 Join | every pair, then those that match | 4 x 5 = 20, 5 true |
| 5 Left join | rows without a partner stay | 6 rows; ON 4, WHERE 2; NOT EXISTS |
| 6 Aggregates | many rows, one number | 8, 7, 77, 11; 9.625 with a false 0 |
| 7 GROUP BY and HAVING | one row per group | 46, 5, 14, 12; 46 against 36 |
| 8 Fan-out | a join repeats rows, a sum counts them again | 980, 1,420, repaired 980 in three steps; DISTINCT 740 instead of 1,240 |
| 9 Order of evaluation | evaluated in another order than written | 8, 5, 3, 2, 2, 2, 1: Lucia 14 (without HAVING: Karim 12) |
| From Python | parameters | |
| Exercise | tokens per user, empty chats, credits spent | 51, 14, 12; chat 5; 330, 28, 24 |

**Closed asides**: the five tables, NOT IN and NOT EXISTS, IS DISTINCT FROM and sorting NULL, grouping by the key, terms.
**Not here**: windows, CTEs, writes, injection (lesson 2); schema design, migrations (lesson 3); how the database finds the rows (lessons 4 and 5). FULL, CROSS and self joins, ROLLUP, FILTER: Advanced.
**Time**: Reading 30 min, 8 closed (after the final polish).
