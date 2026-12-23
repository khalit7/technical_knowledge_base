# Lesson plan: Transactions and isolation (lesson 9, opens Part 3 "Many users at once")

**Question**: Karim has 90 credits; two requests cost 50 and 30; both succeed, there is no error, and 60 are left. Who gave 50 credits away?
**Slogan**: All of it or none of it, as if you were alone.
**Prerequisites**: lesson 7 (the log, restated in a clause); SELECT and COUNT. UPDATE, INSERT, CHECK, lock, session, deadlock and thread are explained in a clause.

| Section | One idea | Numbers (PostgreSQL 18.7, `lesson9/l9.json`) | Minutes, about |
|---|---|---|---|
| Opening | the puzzle | 90 = 50 + 30 + 10, and 60 | 2 |
| 1 The transaction | all or none; an error in the middle | killed: 9 and 90 without, 8 and 90 with; 23514, 25P02, COMMIT answered ROLLBACK | 4 |
| 2 ACID | four promises; atomic is not isolated | the runs of section 1 | 2 |
| 3 The lost update | read, compute outside, write | 60; both orders give 10 | 3 |
| 4 Three repairs | in the UPDATE, FOR UPDATE, stricter level | 10 each; `UPDATE 0`; 40001 | 4 |
| 5 Snapshots and levels | per statement or per transaction | 690 against 590 | 4 |
| 6 Write skew | same facts read, different rows written | 4 chats at REPEATABLE READ, 3 at SERIALIZABLE | 4 |
| 7 The retry loop | the whole transaction again | a complete program, its output | 2 |
| 8 Which level | the default first | table | 1 |
| Real system, summary, interview | reserve, call, settle; the outbox | 90, 50, 58; the job gives 40 back, then settle gets UPDATE 0 | 6 |

**Asides**: request 1 rolls back; the false refusal and an index; the gate at REPEATABLE READ; terms table.
**Not here**: row versions, VACUUM, lock kinds, deadlocks (lesson 10); pools (11); outbox, sagas, SKIP LOCKED, idempotency keys (system design). That course's "The database behind a service" shows the lost update with other numbers (user 7, balance 10, 50 requests) in one pass; here it is taken step by step.
**Said with care**: REPEATABLE READ refuses because the *written* row changed since the snapshot; tracking *reads* is what SERIALIZABLE adds. READ COMMITTED's waiting UPDATE goes on with the newest row. SERIALIZABLE may refuse harmless transactions. Which request is refused is one run, not a rule.
**Advanced**: A1 to A11, the page's earlier reading, all ids kept. A5, A6, A7, A10 go to lesson 10 and the durability half of A2 to lesson 7 when those are built; A11 is taught in system design.
