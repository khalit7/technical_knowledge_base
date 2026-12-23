# Lesson plan: Data modelling (lesson 3, last of Part 1)

**Question**: which tables should exist, and how do you change them later?
**Puzzle**: Emma moves from Berlin to Hamburg, the update reports success, and she lives in two cities. Answered in sections 1 and 2.
**Slogan**: One fact, one place (section 2).
**Second thread**: the price at the time of a message. Section 3 finds that it is missing (330 credits become 376), sections 8 and 9 add it while the app runs.
**Prerequisite**: lesson 2. Said again in a clause: token, credit, primary key, foreign key, transaction, NULL.

| Section | One idea | Numbers | Words |
|---|---|---|---|
| Start | one user, two cities | 4 rows and 1 | 400 |
| 1 The wide table | facts about four things in each row; three accidents | 8 rows; 4 of 5; 0 rows for Oskar; 9 "messages"; Lucia gone | 650 |
| 2 Normalisation | what decides a column? | 3, 4, 3 and 8 rows; 1 row changed, 5 shown | 800 |
| 3 Denormalisation | may a fact stand twice? If the original changes, must this one? | Berlin 2; 4 against 3; 330, 376 | 700 |
| 4 Relationships | the many side points; both many: a table of pairs; one CREATE TABLE read out line by line | 3 pairs | 750 |
| 5 Keys | a number that means nothing | ids 1, 2, then 4; 2,147,483,647 | 550 |
| 6 Constraints | rules for every program | five refusals; 3 instead of 4; 6 left after the cascade | 800 |
| 7 Types | the type is a rule too; jsonb for what varies | 08:30 and 22:30 the day before; 0 rows | 600 |
| 8 The lock queue | a quick change that stops everybody | 1,581 pages before and after; 31,661 and 33,715; 3.26 s, 0.26 s | 750 |
| 9 Expand and contract | the plan with what old and new code see; batches; new rows first, old rows later, in two transactions | 100,000 rows, 10 batches; 1 row forgotten | 850 |
| Exercise, summary, part recap, interview | | 12 against 8 rows; ratings 1 of 3, then 2 of 3 | 1,300 |

**Overflow rule**, decided before writing: over 35 minutes, section 5 folds into 4, and the types become a table only.
**Closed asides**: the five tables; did the split lose anything; the counter and its check; composite foreign keys no (Advanced); what the locks are called; what a fill does to other writers; when a default is computed per row.
**Round 1 of the review** (newcomer and expert): CREATE TABLE read out before its first use, the reason for the queue, section 9 in a new order, NOT VALID and VALIDATE each in its own transaction, INSERTs with column names; replacing a column and the normal forms are asides.
**Round 2**: a table of locks in section 8 (who holds what, how long, who must wait), and section 9 read off it; the exact page counts of a rewrite and the row-lock run moved to the aside.
**Round 3**: section 8 tells the story first with two plain locks, then the rule, then the table without VALIDATE, whose lock now comes in section 9 where it is used.
**Round 4**: section 9 has five steps (the release that writes and the release that reads are two), and its later parts carry the number of their step.
**Round 5**: step 4 shows the rule on three rows in a table.
**Not here**: sizes of keys (lesson 4), row versions (10), finding the blocker (11), rename drawn step by step, normal forms, soft delete, tenants, enums, naming, Alembic (Advanced).
