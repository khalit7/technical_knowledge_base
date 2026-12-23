# Lesson plan: SQL: windows, steps and safe writes (lesson 2)

**Question**: how do you ask harder questions, and check SQL that an LLM wrote?
**Puzzle**: a charge of 32 credits was sent, the network dropped, the program sends it again. Karim had 90. 58 or 26? Answered in section 7.
**Slogan**: Name the steps; then check each one.
**Prerequisite**: lesson 1 (SELECT to LIMIT, NULL, joins, GROUP BY, fan-out, order of evaluation). Said again in a clause: token, credit, NULL, transaction, primary key.

| Section | One idea | Numbers | Words |
|---|---|---|---|
| Start | the lost answer | 90, 32; 58 or 26 | 450 |
| 1 Window functions | a sum that keeps the rows | 46; 6, 24, 42, 46; LAG: 4 comes after 2 and answers 1 | 800 |
| 2 RANK and ROW_NUMBER | what a tie does | 5 rows, 4 rows; NULLS LAST | 750 |
| 3 WITH | steps that can each be run | 8, 4, 4, 2 rows; Emma 47, Lucia 14, but Karim 1 of 2 counted | 800 |
| 4 Recursive queries | repeat a step until it finds nothing | 6, 4, 1; down 1, 2, 4, 6 | 700 |
| 5 INSERT, UPDATE, DELETE | WHERE decides how many rows | 1 row, 8 rows; 77, 128, 77; then Karim 28 | 800 |
| 6 Upsert | insert or, if the key exists, update | 12, 28, 44 | 550 |
| 7 Idempotent write | an id that may exist once | 90, 58, 58, 58 | 850 |
| 8 Parameters | a value never becomes SQL | 1 row, 5 rows, an error | 650 |
| 9 Checking SQL you did not write | six questions and two limits | 4, 4, 5, 8; 2,500; 2,920 against 980 | 850 |
| Exercise, summary, interview | | | 1,000 |

**Overflow rule**, decided before writing: over 35 minutes, LAG leaves section 1 for Advanced first (the cheaper cut), then the exercise shrinks. Recursion stays in the main line: it is what an app does to build a model's context.
**Closed asides**: the five tables; ties in a running sum; what WITH costs; cycles; one transaction, why; the charge as one statement; two retries at once; more about parameters; the limits of a time limit.
**Not here**: two requests that race (lesson 9; the old figure is in Advanced), idempotency keys in services (system design, Slow work), frames, LAST_VALUE, MERGE, DISTINCT ON, set operations (Advanced), N+1 (lesson 6), table design (lesson 3).
**The wrong query of section 9 was written by us**, with typical faults, and the page says so.
