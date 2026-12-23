# Lesson 8, LSM-trees: plan

Question: what if you mostly write? Puzzle: the next 1,000 events with random ids change 916 pages in PostgreSQL; RocksDB takes them without touching or reading one of its 24 old files. How can sorted data be written without touching the sorted data? Marked "wider".
Running instance: nine events (two-digit ids, tokens as values), a memtable of three: files 17:18 52:6 80:5 | 17:20 35:12 64:14 | 52:9 64:15 91:4. The same nine entries are written, flushed, read (17, 58), filtered (58, 48), merged (6 left) and one is deleted (35). `lesson8/by_hand.py` checks it.

| # | Core idea | Worked instance | Evidence (lesson8/l8.json) |
|---|---|---|---|
| 1 | Scattered writes | 916 x 8,192 = 7,503,872 bytes for 32,000 | puzzle |
| 2 | The memtable | 52, then 17: order of the log, order of memory | kill, moments |
| 3 | The SSTable and the flush | three files; 17 stands in two | moments |
| 4 | Newest first | get 91, 17, 58: 1, 2, 3 files | by_hand |
| 5 | The Bloom filter | 10 bits, two places; 58 refused, 48 a false alarm | filter |
| 6 | Compaction | nine entries read, six written; levels; leveled or tiered on six files by hand | levels, tiered |
| 7 | The tombstone | delete 35; the queue | queue |
| 8 | Amplification | bytes per event: 345 / 32 = 10.8; 3,930 / 32 = 123; four settings, each as a sum | puzzle, bill, larger, quarter, copies, check, short |

Fairness, said on the page: same events, 32 MB each, the disk waited for after every 1,000, checksums on, no compression; RocksDB does not check whether an id exists (run again with the check: same bytes written, about one block looked into per 28 events), its levels are small. Writing costs a B-tree much when a page collects few new keys before it is written: random keys, an index larger than memory, frequent checkpoints. 128 MB: 10.8 with one checkpoint, 40.4 with ten, against 8.8; ids in order 7.9 against 2.4.
Tempting wrong ideas: a read compares all files; a delete just leaves the key out; "random writes avoided, so written once".
Closes Part 2 (recap of lessons 4 to 8 and one problem). Next: lesson 9.
