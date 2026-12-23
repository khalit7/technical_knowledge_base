# Lesson 10, Row versions, locks and vacuum: plan

Question: how do readers and writers stay out of each other's way, and what does it leave behind? Puzzle: a request has written 40, another one still reads 90 and nobody waits; and a table of four rows has 89 pages. One answer: the old version is still there.
Running instance: Karim's row (user 2, 90 credits). Charge 50 (transaction 801), charge 30 (802), charge 10 rolled back (803): four versions on one page, followed by one drawing of that page through sections 1, 2 and 5.

| # | Core idea | Worked instance | Evidence (lesson10/l10.json) |
|---|---|---|---|
| 1 | The row version | 90, then 40 beside it: made by 801, ended by 801 | versions |
| 2 | Visibility (MVCC) | two questions, four cases, readers A, B, C see 90, 40, 10 at the same moment | versions, exercise |
| 3 | The row lock | request 2 waits for transaction 801; commit gives 10, rollback gives 60 | two: wait, wait rollback, who does not wait; who waits |
| 4 | The deadlock | Karim pays Lucia 20 while Lucia pays Karim 35; 40P01; smaller id first | two: deadlock, same order; deadlock by the clock |
| 5 | VACUUM | 3 versions removed, place reused, 1,581 pages stay 1,581; threshold 50.8 and 2,000,050 by hand | versions, cleaning, autovacuum |
| 6 | The old snapshot | 20,000 updates: 1 page against 89; seven holders, four hold | growth, holders |

In a real system: one counter row for every message, an evaluation run, how to find the holder, how to repair (usage, autovacuum).
Said on the page: autovacuum off in all runs except two; the loops run with synchronous_commit off (counts do not depend on it); deadlock_timeout 200 ms in the drawn record, the default 1 s in the six timed runs.
Tempting wrong ideas: an UPDATE overwrites; VACUUM makes the file small; every open transaction holds VACUUM back; the server picks the guilty one in a deadlock.
HOT stands in a closed aside; one sentence in section 5 says that a page cleans itself.
Advanced: sections 5, 6, 7, 10 of "Transactions and isolation", 5 and 6 of "Running Postgres in production", HOT of "Storage engines and indexes", with their 16.x numbers named as such; new: the eight table lock modes, SSI's memory, logical slots.
Next: lesson 11.
