# The running world of the databases course

Every lesson author reads this first. The plan is [../course.md](../course.md). This folder holds the world's data, its helpers, its canonical numbers and the shared drawings. Quote numbers from `numbers.json`, never from memory or from an old page.

## The story
**People talk to an AI model in a chat product. Each message has tokens, tokens cost credits, and somebody must keep all of it.** It starts as eight messages in one file, becomes five small tables that can be checked by hand, and grows to 100,000 users, 1 million chats and 10 million messages in a real PostgreSQL. The questions stay the same; what changes is how many rows there are, how many people ask at once, and what breaks.

The big data is generated: say so where a number comes from it (its skew is ours, not a law of nature).

## The small tables
`small.sql` (the same text runs on PostgreSQL and on the page's SQLite), `small.json`, and `small_data.js` for the drawings. All written by `by_hand.py`.

**users** (id, user_name, email, tier, city, country, joined_on)
| id | user_name | tier | city | country | balance in **credits** (user_id, balance) |
|---|---|---|---|---|---|
| 1 | Emma | pro | Berlin | Germany | 500 |
| 2 | Karim | free | Paris | France | 90 |
| 3 | Lucia | pro | Madrid | Spain | 240 |
| 4 | Oskar | free | Berlin | Germany | 150 |

**models** (id, model_name, credits_per_token): 1 mini 2, 2 standard 5, 3 large 20.

**chats** (id, user_id, model_id, title, started_at)
| id | user | model | title | |
|---|---|---|---|---|
| 1 | 1 Emma | 2 standard | Cooking rice | four messages |
| 2 | 1 Emma | 3 large | A poem | one |
| 3 | 3 Lucia | 1 mini | Welsh greetings | one |
| 4 | 2 Karim | 1 mini | Money back | two |
| 5 | 2 Karim | 2 standard | New chat | none |

**messages** (id, chat_id, reply_to, sender, body, tokens, sent_at)
| id | chat_id | reply_to | sender | body | tokens | sent_at |
|---|---|---|---|---|---|---|
| 1 | 1 | NULL | user | How do I cook rice? | 6 | 2 March 2026, 09:00 |
| 2 | 1 | 1 | assistant | Rinse it, add two cups of water, simmer for 15 minutes. | 18 | 2 March, 09:01 |
| 3 | 2 | NULL | user | Write a poem about rain. | 5 | 2 March, 09:05 |
| 4 | 1 | 1 | assistant | Use twice as much water as rice and keep the lid on. | 18 | 2 March, 09:07 |
| 5 | 3 | NULL | user | How do I say good morning and good night in Welsh? | 14 | 3 March, 08:30 |
| 6 | 1 | 4 | user | And brown rice? | 4 | 3 March, 10:15 |
| 7 | 4 | NULL | user | Can I get my money back? | 12 | 3 March, 10:20 |
| 8 | 4 | 7 | assistant | Yes. A refund takes about five days. | **NULL** | 3 March, 10:21 |

- Message 8 has arrived, its token count has not (it will be 16). Message 1 was answered twice: 2 and 4 both reply to it, and message 6 goes on from 4.
- Balances are what is left now, after the counted messages. Both sides' tokens cost the same here; real prices differ for input and output, and a real request pays for the earlier messages again. Say it once.
- Token counts are the provider's; they are not meant to be recounted from the text.
- **The city decides the country**, and both stand in users. That is a repetition (lesson 3 names it and leaves it in on purpose), and it is what misleads the planner in lesson 5.

## Names
| Name | Why, and what not to write |
|---|---|
| Emma, Karim, Lucia, Oskar | the four users. Oskar has no chat; Karim is the one with little money |
| `user_name`, `sender`, `body`, `tier` | because `name`, `role`, `content`, `text` and `plan` are keywords of PostgreSQL 18 (allowed, but coloured by editors), and "plan" means a query plan in this course |
| `sender` is `user` or `assistant` | the message of a person, the reply of the model |
| `everything` | the one wide table of lesson 3 |
| `charges`, `daily_usage` | tables that lesson 2 adds (`CHARGES`, `USAGE` in `by_hand.py`); not in `small.sql` |
| request 1, request 2 | the two sessions of lessons 9 and 10 (`first`, `second` in the records). Never "T1", "transaction A" |
| the chat 500,025; the user 778 | the big tables' examples: a chat of 24 messages; the heaviest user, 10,099 chats |

SQL keywords in capitals, names in lower case, `snake_case`, a statement ends with `;`.

## Terms: one word, one meaning
| The course uses | Meaning | Mentioned once, then not used |
|---|---|---|
| table | rows with the same columns | relation |
| row | one fact of a table | record, tuple (lesson 10: PostgreSQL's messages say tuple) |
| row version | one of several copies of a row (lesson 10) | tuple |
| column | one named value of every row | field, attribute |
| page | 8 KB, the unit PostgreSQL reads and writes. **Never** a web page (say "screen" or "site") | block (EXPLAIN and the settings say block and buffer) |
| pages read | page visits of a query, found in memory or not; the same page twice counts twice | buffers hit, buffers read (lesson 5 separates them) |
| memory of the server | PostgreSQL's shared buffers (named in lesson 4) | buffer pool |
| index | a second, sorted structure that says where rows are | |
| key | primary key, foreign key; "index key" in full | |
| query | a SELECT | |
| statement | any SQL command; a script is several | |
| query plan | the way chosen by the planner | execution plan, access path; "optimizer" is the planner elsewhere |
| estimate, actual | rows expected, rows found | cardinality (once, lesson 5) |
| request | what a user's click starts in the app | |
| session | one open connection and its state | backend (the process of a session, lesson 11) |
| transaction | statements that count as one | |
| lock, waits | who may change a row; a session **waits**, it does not "hang" or "block" | |
| the log | the write-ahead log (WAL), from lesson 7. Text messages of the server: "the server's messages" | journal, redo log |
| server | the running PostgreSQL | instance, cluster (PostgreSQL's word for its data folder) |
| commit | the moment the changes count | |
| tokens | the model's units of text, always a number here | token as a word of a search index (lesson 17 says "word") |

## How it grows, with the by-hand facts
Every query and answer is in `numbers.json`, `by_hand` (keys in brackets): SQL text, answer, how. `runs/recorded.json` has PostgreSQL's own output in the form the live box takes.

| Stage | Lessons | Facts |
|---|---|---|
| **1. One file**, `chats_file/chats.json` and `add_message.py` [`file`] | 0 | one new message of about 130 bytes reads and writes the whole file: 1,223, 1,555,146 and 157,513,898 bytes at 8, 10,000 and 1 million messages. Killed while writing: 0 of 8 messages left, or 5,010 of 10,000 and a file that no longer opens. Two writers: 9 messages, 10 expected, no error |
| **2. The small tables** [`filter`, `null`, `aggregate`] | 1 | tokens > 10: 4 rows; <= 10: 3 rows; together 7 of 8. `<> 18`: 5 rows. `NOT IN (18, 14)`: 4 rows. `id NOT IN (SELECT reply_to ...)`: **no** rows; NOT EXISTS: 5. COUNT(*) 8, COUNT(tokens) 7, SUM 77, AVG 11, with NULL as 0: 9.625 |
| [`join`, `double`] | 1 | users with chats: 5 rows, Oskar gone; LEFT JOIN 6 rows. Balances: 980 is right, joined with chats 1,420 (Emma and Karim twice, Oskar never), users with a chat 830 |
| [`group`, `cost`] | 1 | tokens per chat 46, 5, 14, 12; HAVING > 10: chats 1, 3 and 4; WHERE tokens > 10 first: chat 1 falls to 36. Credits spent: Emma 330, Lucia 28, Karim 24; standard 230, large 100, mini 52 |
| [`window`] | 2 | chat 1 so far: 6, 24, 42, 46. Messages 2 and 4 tie: ROW_NUMBER 1, 2; RANK 1, 1, then 3; DENSE_RANK 1, 1, then 2. Top message per chat: 5 rows with RANK, 4 with ROW_NUMBER. `SUM(...) OVER (ORDER BY tokens)`: the tie shows 46 twice |
| [`steps`, `tree`, `write`] | 2 | tokens per user and day: Emma 47 and 4, Karim 12, Lucia 14. Replies below message 1: 2, 4, 6. Up from message 6: 6, 4, 1 (three messages, not the chat's four). Upsert 12 + 16 = 28, sent twice 44. Charge 16 x 2 = 32: 90 to 58; sent twice 26; `retry.sql`: 58 however often |
| **3. One wide table** [`wide`, `model`] | 3 | `everything`, 8 rows, 10 columns. Update: Emma moves, an update reaches 4 of her 5 rows, she lives in Hamburg and Berlin. Insert: no place for Oskar or chat 5. Delete: message 5 goes and Lucia with it. Way out: users, chats and models each get their own table, each fact once. Splitting `everything` gives back 3 users, 4 chats and 3 models, not 4, 5 and 3: what was never in it is lost |
| **4. The big tables** [`big`] | 4 to 6, 8, 12 to 17 | below |
| **5. Two sessions** [`sessions`] | 9, 10 | 90 credits, requests of 50 and 30, right is 10. Read, then write the result: READ COMMITTED ends at 60 without an error; REPEATABLE READ gives request 2 error 40001 and ends at 40 (then it must try again). `balance = balance - 50`, or SELECT FOR UPDATE: 10. A deadlock: error 40P01 |
| **6. The killed server** [`crash`] | 7 | 1,000 commits answered, then SIGKILL: the table's file holds 0 rows, the log 167,400 bytes; after recovery 1,000 rows, and none of the 500 uncommitted ones |

**Numbers that still coincide** (small counts cannot all differ): 3 models and 3 users with chats; 4 users, 4 chats with messages and 4 rows with more than 10 tokens; Lucia's 28 credits (lesson 1) and Karim's 28 tokens after the upsert (lesson 2). Do not set these side by side. All sums, averages, thresholds and token counts within one lesson differ (`check_world.py`, 5).

**SQLite and PostgreSQL differ** on one by-hand query, `window.top_nulls`: in descending order PostgreSQL puts NULL first, SQLite and DuckDB last. Write `NULLS LAST`. Also: SQLite shows times as the text stored, psql adds `+00`; SQLite does not check column types; `retry.sql` (a write inside WITH) runs on PostgreSQL only. DuckDB 2.0 refuses `small.sql` because of one reference only, the one from messages to messages: leave out that `REFERENCES messages(id)` (`check_world.py`, `NOFK`).

## The big tables
`gen_big.py`, seed 7, the same columns as the small tables, primary and foreign keys, **no other index**. Skew: 40% of users in the United States, 17 countries with three cities each; the 1,000 heaviest users have 159,315 chats, the median user 6; half of the chats have 6 messages or fewer, 1% more than 60, the longest 973; 29,574 are empty; people come back days later, so a chat's messages lie apart; 10,327 replies have no token count; 9,985 messages contain "refund" and 4,774 say "money back" without it. `tier` also has `team`. Texts are put together from short sentences and are much shorter than their token counts suggest: never use their length as evidence.

| Table | Rows | Pages | Bytes | Primary key index, pages |
|---|---|---|---|---|
| users | 100,000 | 1,177 | 9,641,984 | 276 |
| chats | 1,000,000 | 8,129 | 66,592,768 | 2,745 |
| messages | 10,000,000 | 158,069 | 1,294,901,248 | 27,422 |
| credits | 100,000 | 443 | 3,629,056 | 276 |

messages as Parquet (zstd): 184,251,077 bytes.

**Lesson 4** (`big`, lesson 4), the 24 messages of chat 500,025:
| How | Pages read |
|---|---|
| no index, sequential scan | 158,069 (all) |
| index on `chat_id` | 12 = 3 levels of the index + 9 table pages |
| index on `chat_id` INCLUDE (`tokens`), only SUM(tokens) asked | 4 = 3 levels + 1 page of the visibility map (the small file that says which table pages need no check; named in lesson 10). Table never visited |
| one message by its id | 4 = 3 + 1 |

The B-tree of `messages_pkey` has 3 levels: 1, 97 and 27,323 pages. `users_pkey` has 2: 1 and 274. The index on `chat_id` is smaller (11,138 pages) because equal keys are stored once. 24 messages on 9 pages, not 24: a question and its answer are neighbours.

**Lesson 5**, estimate against truth (statistics of the template):
| WHERE | Estimate | True |
|---|---|---|
| city = 'Berlin' | 3,633 | 3,632 |
| country = 'Germany' | 6,073 | 6,002 |
| both | **221** | 3,632 |
| city = 'New York' AND country = 'United States' | 9,586 | 23,958 |
| city = 'Paris' AND country = 'Germany' | 173 | 0 |

After `CREATE STATISTICS ... (dependencies)` and ANALYZE: 3,547 and 24,247 (these move with every ANALYZE), but Paris in Germany becomes 3,077 (true: 0): that kind of statistics assumes the values fit together. The tokens of all New York users: with the wrong estimate a nested loop visits 1,605,436 pages, with the better one hash joins 167,375 (and write 17,384 more to temporary files, because `work_mem` is 4 MB). **In time they are about equal** (about 1 s each, rough; `numbers.json`). Likely reason, not measured: the whole database is in the operating system's cache here, though not in PostgreSQL's 128 MB, so a visit is cheap wherever it lands; on a cold disk the difference should be larger. An honest limit of counting pages. Do not call the first plan "slow".

**Lesson 6**, the latest 20 chats of user 778: index on `user_id` 5,792 pages (all 10,099 chats fetched, then sorted); index on (`user_id`, `started_at`) 13.

**Lesson 7**, `crash.py`. By default all 1,000 commits answered survive: 0 bytes of the log were still only in the server's memory at the kill. With `synchronous_commit=off` the last commits are lost: all of 1,000 quick ones (211,640 bytes not yet written out), the last 2,525 of 30,000 (324,512 bytes). How many depends on the moment of the kill, so quote it as one run; that only the last ones go is the rule. With `fsync=off` nothing is lost, **because a process kill is not a power cut**: the operating system lives on and still holds what was written to it. A kill shows that the server's own memory is gone. It cannot show data lost for want of fsync, nor half-written pages; say so, and take those from the documentation.

## Lesson by lesson: what to use, and what the world cannot show
| Lesson | Use | Not here: bring a guest or say so |
|---|---|---|
| 0 | `chats_file/`, `file.*`; the courseMap | a power cut; the two writers are forced into the bad order, not caught by luck |
| 1 | `empty`, the live box; `filter` to `cost` | NULL in a join key |
| 2 | `window`, `steps`, `tree`, `write`; `retry.sql` (PostgreSQL only); `window.top_nulls` for the live difference | |
| 3 | `everything`, `wide.*`, `model.*`; the city and country left in users; `pg_small` for a column added while the app runs | a many-to-many relation: add a table for it |
| 4 | `pg_big`; `big`, lesson 4; `DBW.pages` | |
| 5 | `pg_big`; `big`, lesson 5; full plans in `runs/big.json` | a wrong plan that is clearly slower in time on this computer: search for one or say so |
| 6 | `pg_big`; user 778; foreign keys without an index (`chats.user_id`, `messages.chat_id`, `messages.reply_to`); `body ILIKE` | pg_stat_statements must be loaded at the start: `World(..., more={'shared_preload_libraries': 'pg_stat_statements'})` (not tried) |
| 7 | `crash.py` | power cuts, torn pages |
| 8 | the messages from Parquet into RocksDB, beside `pg_big` | no RocksDB helper |
| 9 | `sessions.py`, Karim's credits | SERIALIZABLE and phantoms: write the steps, `play` runs them |
| 10 | `play` with the deadlock; `pg_small` with autovacuum on; pageinspect, pgstattuple | |
| 11 | `pg_small`; a second `World` in its own folder for the restored copy | a standby: dbw.py starts single servers only |
| 12 | the chat list of one user (778, or one with the median 6 chats) | no Redis helper |
| 13 | shards by user: user 778 has 99,541 of the 10 million messages, 1% | real machines and networks |
| 14 | `parquet/messages.parquet` in DuckDB against `pg_big`: tokens per model | |
| 15 | `parquet/` | an object store |
| 16 | the latest 50 messages of a chat (1% of chats have more than 60; the longest 973) | |
| 17 | small: "Can I get my money back?" has no "refund", its reply has. Big: 9,985 messages with "refund", 4,774 with "money back" and without it | embeddings; the big texts are too uniform to judge the quality of a search |
| 18 | `DBW.COURSE`, the tables above | |

## Start a server
Environment, outside the repository: `~/kb_data/db/env/bin` (PostgreSQL 18.7, Python 3.12 with psycopg, duckdb, pyarrow, redis, numpy, pandas). `P=~/kb_data/db/env/bin/python`.
```python
import sys; sys.path.insert(0, WORLD_FOLDER)
from dbw import World
with World('pg_small', 55404, '~/kb_data/db/lessons/l4') as w:    # copies the template, starts it, stops it at the end
    w.run('CREATE INDEX messages_chat_id ON messages (chat_id)')
    print(w.explain('SELECT * FROM messages WHERE chat_id = 77'))
```
Or in a shell: `$P dbw.py start pg_small 55404 FOLDER`, `$P dbw.py psql FOLDER "SELECT 1"`, `$P dbw.py stop FOLDER`.

- Templates: `pg_small` (1,000 users, 10,000 chats, 100,000 messages), `pg_big` (1.7 GB, copied in about a second), `empty` (the five small tables), `blank`. The first two live in `~/kb_data/db/world/`; `parquet/` beside them. Never start a template itself (dbw.py refuses).
- Ports: 55400 + the lesson's number; 55450 is the world's. A port in use, a folder inside the repository and a second server in one folder are refused. `w.remove()` stops and deletes your copy: do it at the end.
- `w.count(sql)`: rows, estimate, pages, nodes. `w.explain(sql)`: the plan as text. `w.size(name)`, `w.btree(index)`, `w.pages_of(sql)`, `w.record(script)` (for the live box), `w.psql(sql)` (a terminal's own output), `w.kill_hard()` (only this folder's own server, checked by its working directory).
- `sessions.py`: `play(w, ['first', 'second'], steps)`; `show(record)` prints it. `crash.py`: `crash(more, commits, open_rows)`.

**Settings**, in every template: `jit = off`, `max_parallel_workers_per_gather = 0` (one process, short plans), `autovacuum = off` (nothing changes behind your back; lessons 10 and 11 turn it on), `io_method = sync` (18's default is worker), time zone UTC. Written down but left at their defaults: `shared_buffers = 128MB`, `work_mem = 4MB`, `effective_cache_size = 4GB`, `random_page_cost = 4`. Text sorts by code point (C.UTF-8), page checksums are on. A lesson that changes one says so on the page.

What an author must know:
1. PostgreSQL 18 prints `Buffers` with EXPLAIN ANALYZE by itself, `actual rows` with two decimals (`24.00`), and `Index Searches`. Older texts look different.
2. Pages are stable from run to run; the split into hit and read is not. Quote the sum.
3. The statistics are a random sample stored in the template. Estimates stay the same until you run ANALYZE. The table's row count for the planner is 10,000,420, the real one 10,000,000.
4. The template was vacuumed, so an index-only scan visits no table page. After an UPDATE it does.
5. `w.count` runs a SELECT twice (EXPLAIN ANALYZE) and reports the second (the first also looks up a few catalog pages). `w.explain(INSERT ...)` really inserts.
6. With autovacuum off nobody runs ANALYZE for a table you create or fill: run it, or the planner guesses.
7. ids are INTEGER to keep the small tables short; a real product takes BIGINT. Say it in lesson 3.

## The drawings and the live SQL box
In the page's `src/build.sh`, with `WD` this folder (the root: `WD=world`, a lesson: `WD=../../src/world`):
```bash
for f in $WD/small_data.js $WD/world_draw.js; do echo '<script>'; echo "/* $(basename "$f") */"; cat "$f"; echo '</script>'; done
```
Pages with a live box also add `$WD/../parts/31_js_sql_a_engine.js` (926 KB: SQLite 3 as WebAssembly, sql.js 1.14.2) in the same way; it starts at the first run. **That file must survive the rebuild of the root.** Then, inside the page's render callback: `DBW.draw(el, 'table', {name: 'messages', lit: [2, 4]})`. Options are listed above each function.
| Drawing | What |
|---|---|
| `strip`, `courseMap`, `place(lesson)` | as in the ML fundamentals course, so the root's `make_static.mjs` works with `DBW`, `dbw-` classes and **5 + 1 cards**: lesson 18 stands alone in "Read last" and belongs to no part in the strip |
| `table` | a small table (`name`), the wide one (`everything`) or any `columns` and `rows`; `lit`, `dim`, `gone` rows, `bad`, `good` cells, `cols` to show fewer (it says which are missing). Too narrow: each row becomes a block, nothing is dropped |
| `pages` | a table's pages as squares, the ones read filled in; with many pages one square stands for several and the drawing says so |
| `timeline` | a record of `sessions.py`: steps down, one column per session, waiting hatched until the step that ends it; `upTo` for a stepper |
| `sqlBox(el, {sql, pg, setup, auto})` | the live box: fresh small tables for every run, PostgreSQL's recorded answer beside it when they differ. `pg` is what `w.record(sql)` returned |

Colours are the template's variables only: read or chosen `--c1`, second session `--c4`, waiting `--c5`, wrong `--bad`, right `--good`. Titles, questions and slogans live once, in `DBW.COURSE`; `check_draw.mjs` compares them with course.md ("after it you can" was written here). `demo.html` (not published) shows everything; open it from disk.

## Files and commands
| File | What |
|---|---|
| `by_hand.py` | the small tables, every question and answer; writes `small.sql`, `small.json`, `small_data.js`, `chats_file/chats.json` |
| `retry.sql` | a charge that can be sent twice |
| `chats_file/` | `add_message.py` (15 lines) and `three_failures.py` |
| `gen_big.py`, `measure.py` | the big tables; their counts |
| `dbw.py`, `sessions.py`, `crash.py`, `record.py` | servers; two sessions; the killed server; PostgreSQL's answers for the box |
| `runs/`, `build_numbers.py`, `numbers.json` | the records; the canonical numbers |
| `world_draw.js`, `build_demo.py`, `demo.html` | the drawings |
| `check_world.py`, `check_draw.mjs` | the two checks |

| Step, from this folder | Time (rough) |
|---|---|
| `$P by_hand.py`; `$P gen_big.py small`; `$P gen_big.py big` | 20 s |
| `$P chats_file/three_failures.py`; `$P sessions.py`; `$P crash.py`; `$P record.py`; `$P measure.py` | 1 min |
| `$P build_numbers.py`; `$P build_demo.py` | 1 s |
| `$P check_world.py` | 5 s |
| `node check_draw.mjs [folder for screenshots]` | 20 s |

`check_world.py` works out every by-hand answer in plain Python, SQLite, DuckDB and a live PostgreSQL, makes the 100,000 messages again, and counts the big ones with DuckDB on the Parquet files; `check_draw.mjs` runs every by-hand script on the page's own SQLite.

The old generator, tables and measurements (`../plan`, `../sql`) stay as they are for the old tabs. They have other columns (`role`, `content`, `plan`) and other numbers: do not mix them with these.

## Found out while the lessons were written (2026-12-23)
- **Lesson 5's puzzle asks about two cities**, and its page counts 2,441,049 pages against 167,375 in the tables; the New York question above (1,605,436) is a second example, not the puzzle.
- **Credits** has four rows in the small tables. `pg_small` has a larger one; a page that shows an index at work on credits must say which it uses.
- **The log after the kill**: 167,400 bytes in one run of `crash.py`, 173,384 in another; quote one run and call it one.
- `World(..., more={...})` settings are forgotten when the server is started again after a kill: give them again.
- `sessions.py` sets its own `deadlock_timeout`; a page that says "after one second" (the default) must run with the default.
- psycopg sends small Python integers as `smallint`: a prepared or overloaded call may choose another function or plan than the same number typed in psql; add a cast.
- `pg_small` has no index on `reply_to`: every DELETE of a message reads the table once for the foreign key.
- Lessons 13 to 17 brought guests: standbys (13), DuckDB and Parquet (14), Iceberg (15), MongoDB 8.0.40, Cassandra 5.0.9 and Redis 8.12 (16), pgvector 1.0.0 (17). Each lesson's `src/lesson<n>/` says how they were started.
