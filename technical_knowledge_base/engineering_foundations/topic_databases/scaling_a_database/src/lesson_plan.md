# Lesson 13, "Scaling a database": the plan

Place: part 4 "More load, more machines", closes it. Needs lessons 4, 7, 9, 10; names 11, 12, 14, 17 without links until they are live.
Question: one server is full: what next? Slogan: "Climb one step at a time; the shard key is the door that locks."
Puzzle: three complaints on one day (reading is slow, the disk is full, writing cannot keep up). A colleague: "We need sharding." Which of the three needs it? None on that day: copies for reads; months that are dropped for the disk and for the nightly DELETE that slows the writes. Ten times the product needs it.
Core ideas: 1 what runs out, 2 the read replica, 3 partitioning, 4 sharding, 5 the shard key, 6 work across shards, 7 logical shards.

| Section | words | by hand | run | figure |
|---|---|---|---|---|
| Start | 450 | three complaints | - | the ladder |
| 1 What runs out | 700 | 40 million messages a day in five lines | - (assumed limits, said so) | bars against the limits |
| 2 Read replica | 1,000 | 28,000 reads over three servers | copies: 1,000 reads and +1,000 rows each; forced missed write; position test | stepper: three servers, log positions |
| 3 Partitioning | 1,100 | eight messages in two days | months: pages, DELETE against DROP, locks | month boxes per question |
| 4 Sharding | 950 | eight messages on two servers | shards: four servers, router in Python | stepper: which server is asked |
| 5 Shard key | 700 | - | keys: 10 million rows counted | bars per key |
| 6 Across shards | 800 | Karim gives Lucia 20 credits | shards: one commit, one dead server; same email twice | in the text |
| 7 Logical shards | 550 | users 1 to 20 from 4 to 5 servers | keys, shards: 80% against 18.5% | 48 groups |
| Which step, cases, real system | 550 | | OpenAI 2026, Notion 2021 and 2023 | |
| Summary, interview, problem | 900 | | | |

Main line about 7,300 words (31 to 33 minutes), at most 35, asides at most 6. If longer: section 7 becomes one table, then the cases go.
The old Reading is the Advanced tab, A1 to A13, ids kept.
