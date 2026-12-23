# Lesson plan: NoSQL: start from the question (lesson 16, Part 5)

**Question**: opening a chat shows its latest 50 messages; with the index on chat_id PostgreSQL reads 177 pages. "We should use NoSQL for that." Would it help, and what would you give up?
**Slogan**: Start from the question, then choose the layout.
**Prerequisites**: lessons 7 and 9; lessons 3 and 4 are used.

| Section | One idea | Numbers (`lesson16/l16.json`) | Minutes, about |
|---|---|---|---|
| Opening | the puzzle | 158,069 and 177 pages; 587 messages on 173 pages | 2 |
| 1 Start from the question | a layout is good for a question | 2 boxes or 1 | 2 |
| 2 Read together, stored together | clustering, denormalising, in PostgreSQL | 22, 7 (54 later), 5, 10 pages; 247 against 28,460 bytes of log | 4 |
| 3 Document store | the chat as one object; embed or reference | after a restart 4 pieces (440,000 bytes) against 1 (110,000), 1,010,000 for a document of 7,044 messages; at a checkpoint 278,528 bytes, packed, for that one; about 116,000 messages to the wall | 5 |
| 4 Wide-column store | partition key and clustering key; a table per question | 50 rows read; 1,005,496 with ALLOW FILTERING | 4 |
| 5 Key-value store | one key, in memory; durability is a setting | 0, 1,000, 1,000 of 1,000; 585 ms to the disk; 76,000 against 100 to 200 writes a second | 3 |
| 6 What you give up | rules, transactions, joins, unplanned questions | message 9 in one table of two; 1 and 90, 0 and 90, 1 and 40 | 4 |
| 7 What you gain | the token names the machines; three copies, quorum, the later time wins | a made-up ring of 0 to 99; about 250,000 messages on each of four machines | 4 |
| 8 Which one, when? | PostgreSQL until a number speaks against it | 22 pages, 12 writes a second, 1.29 GB | 1 |
| Real system, summary, interview | agent state as JSONB | 102 pages against 1,429 | 4 |

**Asides**: why 5 index pages and whether the chat is a fair example; graph databases; terms.
**Not here**: LSM-trees (8), caching (12), spreading PostgreSQL (13), search (17), quorums in full (system design). DynamoDB, time series and graphs: Advanced.
**Said with care**: counters of different engines are not one unit; MongoDB's log notes only the change (we expected a rewrite); a killed process is not a power cut, so everysec and always differ in the time to the disk, not in the kill; four machines are a calculation, one ran; a chat document of 83 kB reads less than 50 scattered ones, one of 1 MB more, so what speaks against one document is growth (reading, writing at the checkpoint, the wall), and up to 83 kB the checkpoint costs the same. All MongoDB numbers come from a replica set of one. Copies on several machines come before the logged batch and the lightweight transaction.
