# Lesson plan: Pages and B-tree indexes (lesson 4, opens Part 2 "Inside one database")

**Question**: a chat has 24 messages; PostgreSQL reads 158,069 pages to show them, and 12 after one more line of SQL. What did the line build, and why 12?
**Slogan**: Read a few pages, not all of them.
**Prerequisites**: lessons 1 to 3 (tables, keys, WHERE, ORDER BY, LIMIT, foreign keys), each restated in a clause. Not assumed: page, disk, plan, log.

| Section | One idea | Numbers (PostgreSQL 18.7, `lesson4/l4.json`) |
|---|---|---|
| 1 The page | 8 KB, read and written whole; a row's address is (page, line) | page 78,044: 24 + 252 + 132 + 7,784 = 8,192; 63 rows per page |
| 2 The sequential scan | nothing says where the rows are, so read all | 134 + 157,935 = 158,069; 9,999,976 rows thrown away |
| 3 The index | sorted key to places; then halving, and why it wastes pages | 12 pages; 22 looks on 15 pages |
| 4 The B-tree | a page of signposts divides by hundreds | walk 290, 13,400, 13,540 to (78044, 50); 3 levels, 5 for 10 billion; a split by hand |
| 5 Fetching the rows | walk + different table pages | 3 + 9; 24 shuffled, 2 sorted (index-only 4: aside) |
| 6 Too many pages | an index saves pages; the more pages the rows lie on, the less it saves; on nearly all pages, nothing | 0.74% of rows on 38% of pages (40 real pages drawn); pages saved 98,682, 6,524, none, none; the scan's price 283,069 against at most 48 for a chat; the switch near 16% (there both plans read the same pages), 58% on sent_at; the four printed prices, 201,764 to 280,315, against 283,074 |
| 7 Sargable conditions | the rows must stand together in the sorted list | function, type change, leading %: 4 against 1,177; 177 against 158,069 |
| 8 Two columns | sorted by the first, then the second | 5,792, 13, 21 and 8,129; an ordinary user shows the wrong order |
| 9 What it costs | size, one page per index and insert, order of arrival | 1,000 of the product's own messages with five indexes: 46 + 5 + 58 + 422 + 67 = 598 pages (reply_to's three groups in an aside), random chats about 920 leaves; delete 158,069 against 3 |
| In a real system | the first three indexes; UUID v4 or v7 | 4,880 leaves 71% full against 3,832 at 90% |

**Asides**: signposts against halving in one line, terms table, answers to the checks.
**Not here**: estimates and costs (lesson 5), what to do with a slow query (6), the log (7), LSM-trees (8), row versions and vacuum (10).
**Advanced**: A1 to A12, the page's earlier reading, all ids kept. A3 and A4 went to lesson 7 (2026-12-23); A6, A7 and the lab to lesson 8, A12 to lesson 14 when those lessons are built.
**Two trees**: on id (1, 97, 27,323) and on chat_id (1, 40, 11,096): always say which.
**Time**: Reading 32 min, 7 in asides; Advanced 44 and 14 (unchanged).
