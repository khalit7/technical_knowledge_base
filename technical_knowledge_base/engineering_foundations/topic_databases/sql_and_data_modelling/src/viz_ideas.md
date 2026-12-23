# SQL and data modelling: visualisation ideas (built and rejected)

## The lesson (2026-12-23)
| Section | Built | Why this form |
|---|---|---|
| Opening | two rows of eight squares, message 8 in neither | the puzzle as a picture |
| 1 | the table, rows picked, then columns (3 steps) | the order of work is the point |
| 2 | ids before and after a rewrite (static) | one comparison |
| 3 | three trays with a choice of six conditions | the reader moves message 8 |
| 4, 5 | the grid of pairs, then the same grid with a NULL column (4 steps each) | one picture for inner, left, ON and WHERE |
| 6 | the column as COUNT(*), COUNT(tokens) and AVG see it (static) | what is skipped |
| 7 | squares into groups into rows, HAVING strikes one (4 steps) | the change is the point |
| 8 | the credits to scale, repeats hatched (static) | 980 against 1,420 |
| 9 | seven steps with their row counts, and where each is written | the order against the text |

Rejected: Venn diagrams for joins (they hide that a row can appear many times); a 3D stage (depth carries nothing here; the Advanced tab keeps its four).

(Since 2026-12-23 the visuals of the old sections 4 to 11, of injection and of generated SQL are with lessons 2 and 3; what follows is their history.)

Question the page keeps returning to: "will this query, schema or schema change give the right answer, and keep giving it while the product changes and traffic flows?" The reader is new to SQL in depth, so most visuals are real queries he can run and change.

## Built (score: computable / reproduces / shows what prose cannot / corrects a misconception / measures the central question)
| # | Idea | Placement | Score | Data |
|---|---|---|---|---|
| 1 | **Runnable example boxes** (38): every example runs live in the page's SQLite (sql.js 1.14.2, the root's engine) next to the PostgreSQL 16.2 result recorded offline; disagreements flagged per statement | Reading, every section | 2+2+2+2+2 | examples.py, pg/run_examples.py, inputs/examples.json |
| 2 | **Normalisation before/after animation**: user 7's 59 real message rows; the same rename and the same buggy code path in a wide table (59 rows to write, 5 written, two names) and in the normalised schema (1 row) | Reading 9 | 2+2+2+2+2 | root data.json; counters checked by recompute.py |
| 3 | **Lock queue before/after animation** from three measured runs: long transaction without lock_timeout (7 reads wait up to 3.26 s for a 1 ms change), with lock_timeout 500 ms and retry (worst 0.27 s), no long transaction | Reading 11 | 2+2+2+2+2 | pg/measure_queue.py, inputs/queue.json (pg_locks snapshot shown) |
| 4 | **ALTER TABLE, measured** tab: 21 changes on 2,000,000 rows, locks read from pg_locks, rewrite from relfilenode, read/write blocking probed, safe recipe, linear scaling to your row count (labelled estimate); cards on phones | Own tab | 2+2+2+2+2 | pg/measure_alter.py, inputs/alter.json |
| 5 | **Exercises lab** tab: 28 graded exercises in 4 levels, graded by comparing result sets in the page's engine; offline expectations checked | Own tab | 2+1+2+1+2 | ex/exercises.py, ex/check.py, check_page.mjs |
| 6 | **Join explorer**: 8 joins (incl. semi, anti, NOT IN) on the same 5 users and 3 markets, with a NULL-market toggle that empties NOT IN | Reading 2 | 2+1+2+2+1 | in page |
| 7 | **Window frame stepper** over chat 11's real rows: SUM, 3-row AVG, LAG, RANK, LAST_VALUE default vs whole frame | Reading 4 | 2+1+2+2+1 | values checked against recompute.py |
| 8 | **B-tree leaf before/after** (illustrative, 6 keys per page): sequential vs random keys, fill, splits, pages touched | Reading 8 | 1+1+2+1+1 | model re-implemented in recompute.py |
| 9 | **Key type bars, measured**: bigint vs UUID v4 vs v7 at 1M and 10M rows: insert time, index size, WAL | Reading 8 | 2+2+1+2+1 | pg/measure_keys.py |
| 10 | **N+1 bars, measured** with SQLAlchemy 2.1.3: lazy vs selectinload vs joinedload vs one SQL, N = 10/50/200, direct and through a 1 ms delay proxy; the queries x round trip model shown against the measurement | Reading 12 | 2+2+1+2+1 | pg/measure_n1.py, pg/delay_proxy.py |
| 11 | **Live SQL injection** (concatenated vs bound, five payloads incl. a stacked UPDATE) | Reading 13 | 2+0+2+2+1 | in page |
| 12 | Real Alembic autogenerate output and its offline SQL | Reading 11 | 2+0+1+1+1 | pg/alembic_demo.py |
| 13 | Predict-then-reveal on NOT IN | Reading 2 | 1+1+1+2+1 | recorded results |

## Rejected
- Rebuilding the root's logical-order animation and INNER/LEFT join animation: linked instead.
- PGlite (Postgres in WebAssembly) so Postgres-only examples run live: several MB, over budget; recorded results cover it.
- A query-plan or join-algorithm visual: owned by Query planning and performance and the root's Query plans tab.
- Isolation-level animation for upserts: owned by Transactions and concurrency.
- Entity-relationship editor: high build cost; the schema diagram plus the relationship cards teach the same.
- Measuring UUID point-lookup latency: differences inside noise at these sizes on a shared laptop.

## Methodology notes for this page
- Timings were noisy because other measurements ran on the same laptop: the page shows all repetitions and leans on index size and WAL bytes, which are stable.
- Keys generated inside the database cost more than the insert itself (gen_random_uuid 12.9 s per 1M here), so generation is timed apart.

## 2026-10-24 rebuild
Built: evaluation-order figure; three-valued logic tables; join grid of pairs (added to the join explorer); fan-out on user 1; GROUP BY against OVER before/after; recursive CTE stepper; upsert race before/after (illustrative timing); eight modelling shapes; constraint refusals with Postgres errors; expand and contract stepper; checks on generated SQL.
Removed: the B-tree page-split animation (owned by Storage engines and indexes, which draws and measures it and has a lab); linked instead.
Rejected: an isolation-level view of the upsert race (Transactions and concurrency owns it); a time-zone timeline (the runnable boxes and one rule cover it; moved to a closed block).

## 2026-11-06 rollout: split layout, six 3D stages (renderer v2), explained and autoplaying animations
Built in 3D (each the spatial form of a relational idea, driven by the page's own data):
- Fig. 1 hero: one real query as a pipeline (10,000 pairs on a glass plate, the 200 true pairs as a staircase, WHERE keeps 90, GROUP BY folds them into free 47, pro 37, team 6), then one write meeting the foreign key.
- Fig. 2 joins: the grid of pairs as tiles, true pairs raised, unknown pairs marked U, what each of nine joins keeps streaming into a result stack (replaces the 2D grid and its mode buttons).
- Fig. 3 grouping: chat 11's 16 rows as bars at one scale, folded into two stacks (the sums) and then kept with the partition total behind each row, then the running total (replaces the 2D before/after).
- Fig. 4 windows: the frame as a glass box sliding over the 16 rows, results in a front row; one step per function, the row sweep played inside the step (replaces the 16-frame 2D stepper with six mode buttons).
- Fig. 5 normalisation: user 7's 59 message rows with the name as a cap on each; the rename, the buggy path, then the caps lifted into one users row (replaces the 2D two-mode animation).
- Fig. 6 expand and contract: the two columns of chats and the running code versions, reads and writes as flows (replaces the 2D stepper).
Kept 2D, and why: the evaluation-order matrix and the three-valued truth tables (tables read flat); the schema (text: columns and keys); fan-out (a small tree with counts, flat is clearer); the upsert race (two timelines); key-type bars, N+1 bars (numbers on an axis); the eight shapes (mini schemas are text); constraint refusals (SQL and error text); the lock queue (a timeline: time on an axis), now in explained stretches; the recursion stepper (a chain, depth adds nothing), now in explained stretches; the checks diagram (a flow chart of text boxes).
Rejected: a 3D lock queue (sessions as lanes over time reads best flat); a 3D schema hero (columns are text; the query pipeline makes a better first picture).

2026-11-19: Fig. 5 (normalisation): 3D stage `stg-norm` redrawn flat as `rd-norm-card` (`61_js_norm.js`, RD.anim, same 7 steps): user 7's 59 message rows as slabs grouped by chat with a name cap each, then the normalised users, chats and messages below (faint until step 5), the six users without chats. Why: tables are flat; the lesson is the count of rows a rename writes.
2026-11-19: Fig. 6 (expand and contract): 3D stage `stg-ec` redrawn flat as `rd-ec-card` (`62_js_ec.js`, RD.anim, same 7 steps): the running code versions above, title and name as two columns of cells, writes and reads as purple and teal arrows, the backfill in three batches. Why: two columns and the code; depth carried nothing.
