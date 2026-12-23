# Plan of lesson 17, "Search in a database: words and vectors" (2026-12-23)

**Question of the lesson.** Support asks for every message about refunds. `body ILIKE '%refund%'` visits all 158,069 pages of the table, and misses the messages that say "money back". Two faults: too much is read, and too little is found.

**Reader.** Knows lessons 0 to 5 (pages, B-tree, planner, prices). Has not studied search. Embeddings: knows them as "a list of numbers from a model" from work; said again in one clause.

**Running world.** `inbox`: six messages (5, 7, 8 from the course's small tables, 9 to 11 new, with two error codes that differ by the order of two digits). `messages`: the 10 million rows, for counts of pages only. `passages`: 100,000 real paragraphs (openings of Wikipedia articles), given to users at random: Emma 1,000, Karim 10,000, Lucia 100, for recall and the filter.

| part | one idea | carried by |
|---|---|---|
| Start | two faults of ILIKE | counts: 158,069 pages, 9,985 found, 4,774 missed |
| 1 The B-tree | nothing to look up without a beginning | six messages in sorted order |
| 2 Full-text search | compare word stems, not letters | three messages, server's output; figure: found by words |
| 3 The GIN index | one entry per word | pages before and after; log records of 1,000 INSERTs three ways |
| 4 The order of the hits | ts_rank sees one row; BM25 all | four ties at 0.0304; a typing error with pg_trgm |
| 5 Search by meaning | near vectors, similar texts | distances of six messages; error E4012 where meaning picks the wrong code; figure: found by meaning |
| 6 The vector index | approximate: may miss some | recall@10 of one question by hand (9 of 10), then 500 questions at four settings |
| 7 The filter | the index gives near ones, the filter throws them away | question 64: 40 looked at, 0 of Emma's; steps; three ways out; the planner's price |
| 8 Hybrid search | add 1 / (60 + place) | five hits by hand; one SQL statement; 1,456 questions |
| For nothing, what it costs | one transaction, one WHERE; memory, building, new model | two sessions and a DELETE; bytes by hand |

**Not taught here, linked:** inverted index and BM25 (retrieval course), graph index (Vector indexes from the inside). **Old page:** whole in Advanced, A1 to A13.
