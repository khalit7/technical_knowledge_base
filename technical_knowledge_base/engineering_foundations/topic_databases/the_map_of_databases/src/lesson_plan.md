# Lesson 18, Databases: the map: plan

Kind: synthesis and reference, read last. No new idea that a decision depends on; every row links to the lesson that shows it.

Question: eight wishes of a product manager; how many databases does this product need? Answer, counted at the end: one PostgreSQL, a folder of Parquet files read by a library, a backup elsewhere.

A reader who finished it, given a wish: says which store to start with, what would make them add a second, what that costs, and which lesson shows it.

| Section | What it settles | Sources |
|---|---|---|
| Start | the eight wishes; the reader writes down a number | |
| 1 The course on one page | six ideas; one charge in nine steps: plan, find, lock, new version, commit, answer, standby, checkpoint, clean-up | lessons 4, 5, 7, 10, 11 |
| 2 What each kind of store keeps together | eleven kinds: cheap, dear, the promise you lose, one measurement, when to start with it | 4, 8, 13 to 17 |
| 3 Five questions that choose | a decision drawing; the eight wishes; wish 7 calculated; three one-way doors | all |
| 4 Words easily mixed up | eight words with their meanings | 4, 7, 9 to 17 |
| 5 From what you see to what you check | ten complaints, first query, way out | 1 to 3, 6, 9 to 13, 17 |
| 6 Numbers worth keeping | thirteen numbers and what each is good for | 4, 7, 10 to 14, 16, 17 |
| Close | the answer; what would change it; where to go | |

Tempting wrong ideas: every wish needs its own product; a standby is a backup; comparing numbers of two rows of the main table; a large number of events a second means Cassandra.
Fairness: the tests used different data (said above the table). Graph: only what lesson 16 measured. Time series: no product was measured, said in the row.
