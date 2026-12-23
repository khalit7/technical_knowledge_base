# Lesson plan: Caching (lesson 12, opens Part 4 "More load, more machines")

**Question**: Emma renames a chat, COMMIT succeeds, the app deletes the copy of her list in Redis, and a minute later the list shows the old title, for ever. How can a deleted copy come back?
**Slogan**: A cache is a copy that can be wrong.
**Prerequisites**: lesson 9 (transaction, lost update), lesson 4 (pages, index, shared buffers), lesson 7 (COMMIT waits for the disk, one clause).

| Section | One idea | Numbers (`lesson12/l12.json`) |
|---|---|---|
| Opening | the puzzle | Redis "Cooking rice", PostgreSQL "Brown rice" |
| 1 The cache | copies of answers; a few users ask most | 9 pages for the list; 1% make 16%, 10% make 42% |
| 2 Cache-aside | the app does all of it | the program's four lines |
| 3 Hit rate | the database sees the misses | 1,000: 100, 50; empty: 1,000 |
| 4 Invalidation | commit, then delete; do not overwrite | three ways, two pairs of requests: 0/828, 160/183, 0/162 of 992 (183 against 162 is chance) |
| 5 The stale set | read, wait, store something old; the copy was gone because a new chat had deleted it | DEL answered 0; 162 of 992; TTL: none later; ticket: 0 |
| 6 How old may it be? | the TTL is the age you accept | 90, 40, 60 instead of 10 |
| 7 Eviction | LRU by hand; LFU; one setting | 1 hit in 6; 7 against 10 in 17; 47,504 refused |
| 8 The stampede | one asks, the others wait | 200, 1, 4, 1 queries; 1,000 ends in one second against 26 |
| When is it worth it? | index first, then the cache | 8,129, 9 and 74,104 pages |
| Real system, summary, interview | semantic cache can be wrong | 0.917, 0.997, 0.735; 42% and 6% |

**Not here**: eviction policies one by one, layers, HTTP caching, KV cache and prompt caching (Advanced, or the pages that own them); capacity of a cold cache (system design).
**Said with care**: the counts depend on the added waits; only the zeros carry over. The skew rests on "one load for each message sent". LFU against LRU is one chosen row. A ticket is refused also when the late answer was right.
**Advanced**: A1 to A12, the page's earlier reading, all ids kept; the system design pages quote these numbers.
