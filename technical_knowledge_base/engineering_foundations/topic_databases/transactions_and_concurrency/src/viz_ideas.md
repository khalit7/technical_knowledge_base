# Visual ideas

## Lesson 9 (2026-12-23)
| Idea | Visual | Why |
|---|---|---|
| Puzzle | two bars of 90 credits to scale | the missing 50 is a length |
| Transaction | stepper: request 1's view beside everyone else's | the point is who sees what, and when |
| Lost update, three repairs, read skew, write skew | recorded two-column timelines, one component | the order of statements is the concept, and the same picture makes the repairs comparable |
| Model call | sketch of two lock times | a length again |

No 3D: only time and two sessions matter. Not drawn: ACID (a table), the retry loop (its real output says it).

## Visualisation ideas: Transactions and concurrency

What the text needs to be understood: (1) what an interleaving is and how one goes wrong; (2) that the same interleaving behaves differently by level and by database; (3) where row versions and snapshots live, so MVCC is not magic; (4) what locks do to waiting; (5) what correctness costs under load.

## Built

| Rank | Idea | Score (teach / real data / cost) | Placement | Data |
|---|---|---|---|---|
| 1 | **Recorded interleavings**: every anomaly as two or three live sessions, one row per step, blocked statements dashed, late finishes marked; chips for every level on both databases | 5 / 5 / 3 | Reading, section 3 (one card per anomaly) | `inputs/matrix_pg.json`, `matrix_mysql.json` from `measure/run_matrix.py` |
| 2 | **Before/after MVCC animation**: the lost update three ways (read committed, FOR UPDATE, serializable with a retry) with the real heap page (pageinspect: xmin, xmax, lock-only flag, commit status) and each session's real snapshot after every step | 5 / 5 / 4 | Reading, section 5 | `inputs/mvcc_trace.json` from `measure/mvcc_trace.py` (Postgres 16.15, conda-forge, for pageinspect) |
| 3 | **Isolation lab** tab: pick anomaly, database, level (or fix), step through the recording with play/scrub; also the lock recordings | 5 / 5 / 3 | Tab | same, plus `extras_pg.json` |
| 4 | **Measured matrix**: 8 anomalies x 4 levels x 2 databases, cell says happened or how prevented, click opens the lab | 5 / 5 / 1 | Reading, section 4 | matrix files |
| 5 | **Contention benchmark** bars: commits/s, retries per commit, p99, lost updates; 4 ways x 2, 8, 32 clients x hot/spread | 4 / 5 / 2 | Reading, section 9 | `inputs/bench_pg.json` from `measure/bench.py` |
| 6 | Lock recordings with mode switches: job queue (FOR UPDATE / SKIP LOCKED / NOWAIT), lock queue (with and without lock_timeout), deadlock (opposite and ordered) | 4 / 5 / 1 | Reading, sections 6 and 7 | `extras_pg.json` |
| 7 | Durability bars (4 settings) and long-transaction stat tiles | 3 / 5 / 1 | Reading, sections 2 and 10 | `extras_pg.json` |

Inspiration: Kleppmann's Hermitage (two-session scripts per anomaly), Jepsen reports (anomaly by level), the PostgreSQL wiki SSI examples, the root's own three-mode lost-update animation (this page adds the row versions and snapshots instead of repeating it).

## Rejected
- **A simulated scheduler** that generates interleavings in the browser: everything here can be recorded for real, and a simulation would have to model InnoDB's update-reads-latest rule and SSI's false positives, which is exactly where simulations go wrong.
- **A dependency-graph (Adya DSG) drawing per anomaly**: precise but abstract for a reader new to the subject; the recordings plus the matrix carry the same lesson. Candidate for a later "deeper" tab.
- **Lock compatibility matrix (8 x 8 table modes)** as a visual: reference material, linked to the Postgres docs instead; the lock-queue recording teaches the one consequence that bites.
- **Animated deadlock wait-for graph**: the two-column recording with the real 40P01 detail ("Process X waits for ShareLock on transaction ...") already names the cycle.
- **InnoDB undo-chain animation**: no equivalent of pageinspect was used for InnoDB; a table comparing the two designs, sourced from the MySQL manual, instead.

## What the methodology lacked for this page
Nothing structural. One addition worth recording: when the subject is concurrency, a *recorded* trace (real sessions, a coordinator, block detection through the server's own wait events) is both cheaper and more trustworthy than an illustrative animation, and a single harness then feeds the Reading cards, the matrix and the lab tab.

## Added 2026-10-24 (teaching-contract rebuild)
| Idea | Kind | Placement |
|---|---|---|
| Hero: the lost update and its three fixes as two-lane session diagrams, from recorded runs | static diagram | top |
| SSI dangerous structure on the read-only anomaly (C to A to B to C, pivot A) | static diagram | section 4 |
| Snapshot visibility: the real snapshot 744:744: on the xid axis and the two versions on the page | static diagram | section 5 |
| Lock queue: A granted, B (ALTER TABLE) waiting, C queued behind B | static diagram | section 6 |
| Deadlock wait-for graph, opposite order against same order | static diagram (the 2026-10-04 rejection was of an animated one) | section 7 |
| Outbox: one transaction, a relay with SKIP LOCKED, the queue | static diagram | section 11 |
| Long transaction: pages and read latency as bars | bars | section 10 |
| Durability and contention bars redrawn as SVG at the measured width | bars | sections 2, 9 |
Still rejected: the Adya dependency graph per anomaly (the SSI figure shows the one cycle that matters), an InnoDB undo-chain animation (no InnoDB page dumps were recorded).

## Added 2026-11-06 (split layout, five 3D stages, renderer v2)
| Idea | Kind | Placement | Data |
|---|---|---|---|
| Fig. 1 hero: the lost update and its three fixes as two session timelines with the balance between them (height = committed value), statements as blocks, reads and writes as flowing dots, row locks as gold bars | 3D stage, 5 steps (replaces the 2D two-lane panels) | top | TXD.engines.pg lost runs (16.2) and TXD.mvcc serializable (16.15, with the retry), parsed by `27a_js_sc_tl.js` |
| Fig. 2 write skew on the rota: the same timelines with two rows (Ana, Raj); repeatable read, serializable with the two rw dependencies as arcs, FOR UPDATE | 3D stage, 5 steps (new) | section 3 | TXD.engines.pg writeskew runs |
| Fig. 3 MVCC: every version of Ines's row standing on a glass heap page (height = balance, xmin and xmax under it), the two sessions with their real snapshots and xids, reads and writes as flows; three modes | 3D stage, 8, 8 and 12 steps, three step lists (replaces the 2D RD.anim and its generated captions) | section 5 | TXD.mvcc (pageinspect dumps) |
| Fig. 4 lock queue: table, a glass lock gate, A granted, B and C queued; the drain and the lock_timeout run | 3D stage, 5 steps (replaces the static queue diagram) | section 6 | TXD.extras.traces lock_queue, lock_queue_timeout |
| Fig. 5 deadlock: two rows, two transfers, held locks as slabs, waits as red flows forming the cycle; then one lock order | 3D stage, 6 steps (replaces the static wait-for graph) | section 7 | TXD.extras.traces deadlock, deadlock_ordered |
Kept 2D, and why: durability, contention-benchmark and long-transaction bars (numbers on an axis), the snapshot on the xid axis (an axis reads best flat), the SSI dependency cycle (three nodes and three arrows; depth adds nothing), the outbox (a three-box structure). The recorded traces, the matrix and the SQL stay text. The Isolation lab stays a widget the reader steps (no autoplay, no step list): it is a tool over all 88 recordings, not one explained animation.
Rejected: a 3D long-transaction scene with 109 page tiles (Running Postgres in production owns vacuum and draws chat_state's pages in 3D; here the two numbers, 1 page against 109, are the point and bars say it); a 3D SSI graph.
