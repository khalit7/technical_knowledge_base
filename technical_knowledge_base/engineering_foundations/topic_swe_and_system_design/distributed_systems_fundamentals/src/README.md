# src: Replication and consistency (lesson 9 of the SWE and system design course)

Build: `bash src/build.sh` (runs `lab/l9_data.py`, then concatenates `parts/` into `../index.html`, filling the `@TOKEN@`s from `out/l9.json` and the reading time from `reading_time.txt`). Storage key for the open tab: `dsf-tab` (unchanged).

Checks, from the repo root unless stated:
- `sh html_utils/checkpage.sh <page>`, `python3 html_utils/term_order.py <page>` (`terms.json`), `python3 html_utils/ledger.py check <page>`, `node html_utils/verify_layout.mjs <page> <shot dir>`. verify_layout reports the 3D stage (A3) as "did not autoplay": it sits in a closed block of the Advanced tab; `check_stages.mjs` opens the blocks and checks that it does.
- In `src/`: `python3 recompute.py && node check_recompute.mjs` (the seven histories, the 2026-10-04 table), `node check_page.mjs all <shot dir>` (every control, with all blocks open), `node check_stages.mjs <shot dir>` (the quorum stage and the lag stepper of the Advanced tab), `python lab/l9_printed.py` (runs the code as the page prints it, against the replica stack).
- Runs: `lab/l9_runs.py` (docstring says what each does), about 35 minutes for all, Docker on the CPU under the world's docker lock: `OWNER=swe-l9 KB_SCRATCH=~/kb_data/swe/scratch python -B l9_runs.py split newold failover policy block stall pause`. Results in `runs/`. `lab/replica2.yaml` adds the second replica to the world's stack.

## Rebuilt as lesson 9 (2026-12-22, the 2026-12-16 course)

Before: "Distributed systems fundamentals", one page for the whole subject, 46 min core reading and 10 in closed blocks (audit_pages, 2026-12-22). Now the first half is a from-zero lesson; the second half waited in the Advanced tab (blocks B1 to B9) and went to lesson 10 the same day (next section).

Reading time (audit_pages): before, Reading 46 min and 10 closed, Further reading 4. Now Reading: 33 min, plus 7 in closed asides; Advanced 18 min, in closed blocks (54 before B1 to B9 left); Further reading 3 min. The 33 minutes are the length the lesson needs: seven ideas, each with a definition, a run or a worked figure, the tempting mistake and a recap, for a reader who starts from zero. The earlier page covered twice as many ideas in 46 minutes, for a reader who knew them.

- World: the course's Postgres with one or two streaming replicas; user 7's credits; a shared conversation's title for the histories (the values 0, 1, 2 of the old lab are now "New", "Trip", "Rome").
- From the course world: the 500 lost writes and the 1.0 ms position wait (run c, `../../src/world/runs/replica.json`), etcd's cut-off member (run h, `etcd.json`). Everything else was measured here.
- Found while measuring: killing a primary whose replica keeps up lost no confirmed write in five tries, so the lesson says that the loss needs a replica that is behind. With `remote_apply` a reader can see a new value on the replica and then the old one on the primary (2 to 4 of 1,000). One report plus one migration holds a replica up for the full 30 s of `max_standby_streaming_delay`.
- The first run with two replicas failed: both ran `pg_basebackup` at once and one container stopped. The second replica now waits for the first. The middle repeat of run block was slower throughout (another job on the machine); the page prints medians and says how much the repeats differ.
- Spelling: linearizable and serializable throughout, as in the sources and in lesson 2 (the earlier page had -is-).

Where each section of the earlier page is now:

| Earlier section | Now |
|---|---|
| The idea in one screen, problem table, terms | B1: lesson 10, Advanced A2 |
| 1 Why it is hard | B2: lesson 10, Advanced A3 |
| 2 Time and order | B3: lesson 10, Reading 3 to 5, Advanced A4 |
| 3 Replication | Reading 1 to 4; the 2026-10-04 laptop measurement, the lag stepper, consistent prefix, Patroni, several leaders and CRDTs in Advanced A2 |
| 4 Quorums | Reading 6 (the slider widget, relabelled); the 3D stage, Cassandra's levels, what weakens a quorum in Advanced A3 |
| 5 Consistency models | Reading 5 (the checker, with titles for numbers); the sources' definitions, session guarantees, linearizable against serializable, causal+ in Advanced A4 |
| 6 CAP and PACELC | Reading 7 (the toggle, relabelled); the theorem's words, what CAP does not say, Abadi's classes in Advanced A5 |
| 7 Consensus, Raft, the cluster to break | B4: lesson 10, Reading 6 to 8, Advanced A5, tab Raft lab |
| 8 Leases and fencing | B5: lesson 10, Reading 9, Advanced A6; fencing defined in Reading 4 here |
| 9 Idempotency end to end | B6: lesson 10, Advanced A7 (the lesson's version is lesson 7) |
| 10 Partitioning | B7: lesson 10, Reading 1 and 2, Advanced A8 |
| 11 Transactions across machines | B8: lesson 10, Advanced A9 |
| 12 Real systems, Jepsen | B9: lesson 10, Advanced A10 |

Ledger: 563 units: core 166, depth 14, fat 125, owned 258 (249 of them lesson 10's: 237 from B1 to B9, 12 about sources in Further reading). Units of the old sections 3 to 6 were rekeyed to the lesson's sentences. `check`: 0 problems.

## B1 to B9 handed to lesson 10 (2026-12-22)

Lesson 10 is `../partitions_clocks_and_consensus` (Notion id 43e5c17b0d0d810ba58cc239ba6e5361). For pages that point to a section here by name:

| Block here | Place in lesson 10 |
|---|---|
| B1 The whole picture, terms | Advanced A2 |
| B2 Why it is hard | Advanced A3 (skewed clocks also Reading 3) |
| B3 Time and order | Reading 3 to 5, Advanced A4 |
| B4 Consensus, Raft, the cluster to break | Reading 6 to 8, Advanced A5, tab Raft lab |
| B5 Leases and fencing tokens | Reading 9, Advanced A6 |
| B6 Idempotency end to end | Advanced A7 |
| B7 Partitioning | Reading 1 and 2, Advanced A8 |
| B8 Transactions across machines | Advanced A9 |
| B9 What real systems choose, Jepsen | Advanced A10 |

- Checked before removing: the 237 ledger units of these blocks each have a key in lesson 10's built page, and every sentence was compared with it by its words. One piece of advice was missing there and stays here, at the end of A3: three or five members, not four.
- In the ledger the 237 units are now `owned:` by lesson 10, with its keys and unit numbers.
- Removed with the blocks: scripts 23, 26, 27, 29, 31 (two), 34, 36, 38, 39, `check_raft.mjs`, `clocks_def.py`, the ring, clock and Raft parts of the other checks, the styles only they used, and seven Further reading sources that lesson 10 has (Raft, distributed locking, etcd 3.4.3, Spanner, Lamport, all Jepsen reports, Amazon DynamoDB).
- `#l9a-B` is the paragraph that links to lesson 10.

## Review round 1 (2026-12-22)

A cold reader, a checker and an expert. Main line 7,648 words before, 7,632 after (audit_pages).
- Section 5 (the weakest): a table of the seven histories comes before the four models, and each model is defined by pointing at its rows. `lab/l9_data.py` writes the table: linearizable and sequential from `recompute_out.json`, causal and eventual (by hand) from `32_js_hist.js`. The order that makes history 2 sequential is found by trying all of them.
- Section 6: with read repair quorum reads do not go back (Cassandra's "monotonic quorum reads"), but versions are clock times, so the store is still not one copy.
- Section 7: two meanings of partition; 69 ms only when commits wait for that replica; waiting counts as refusing. etcd's 1.1 s is a median, with the leader cut off on purpose (`r_etcd.py`).
- Expert errors fixed: which machine may stop with "any one of two", the cost table's caption, "no GPU used", the definition of a quorum in A3, the AWS 2025 sequence in B5.
- Section 2: where the lag's milliseconds go was not measured, and the page says so. The 30 s limit covers one cause of lag only.
- Section 4: how to turn off a machine that does not answer; "any one of two" is not a fence.
- `build.sh` counts words after filling the tokens.

## Review round 2 (2026-12-22)

Main line 7,632 words before, 7,632 after (audit_pages).
- Section 5 again: each model is defined first, with the histories it allows or forbids beside it; the table of all seven comes last, as the recap. All seven stay: 2 and 4 get the same verdicts for different reasons (section 6 needs 4), and so do 6 and 7 (the Postgres paragraph needs 7). Every "allowed" and "forbidden" in the text is written by `lab/l9_data.py` from the same results as the table. The position test gives read-your-writes and no more. ZooKeeper's documentation is the source for a store whose reads are sequential.
- Section 6: check and spend must be one step; write set and read set defined.
- Section 3: an error on a commit means "unknown" (now in the main line). Section 4: how the app is pointed at the new primary.
- GitLab's size limit read in its source (`load_balancing/host.rb`): a replica is used if it is under the time limit or under the size limit.
- `check_stages.mjs` runs its parts (each layout, and at 1400 and 390 each stage) at the same time, each in its own browser: the same checks and pictures in less time.

## Review round 3 (2026-12-22)

Main line 7,632 words before, 7,526 after (audit_pages).
- Section 5 teaches three models in the main line: linearizable, causal, eventual, with histories 1 to 4 and their small table. Sequential is one closed box, with histories 5 to 7, the order that fits histories 1 and 2, the table of all seven and ZooKeeper; a tick box shows the same in the figure. The histories were renumbered (`histories_def.py`, `32_js_hist.js`): 1 stale read, 2 new then old, 3 effect before cause, 4 own write missed, 5 two orders, 6 as with one copy, 7 old then new. The causal rule is stated for reads. Read-your-writes and monotonic reads are parts of causal (Jepsen, "PRAM" and "Causal Consistency").
- Section 7: the example of latency against consistency is a read from the nearby replica against one that asks the far primary (Abadi 2012, case 2b); section 3's wait buys that no confirmed write is lost. The figure's fourth state is now copy 3 asking first.
- Section 3: a lost connection or a timeout during a commit means "unknown"; an error that Postgres itself returns does not.
- Section 4: "any one of two is no fence" moved to the closed check; a majority does not replace the fence.
- Section 2: why asking for the position after the write is safe. Section 6: how the nine pairs are counted. Section 8: a message carries its transaction's start time (`DEFAULT now()` in the app's schema).

## Review round 4 (2026-12-22)

Main line 7,526 words before, 7,523 after (audit_pages).
- Section 5: "Where our Postgres stands" is a table of four ways of reading. Its cells come from `ways_of_reading.py` (every order of events, one to three replicas; output `ways_of_reading.json`), which also checks each row's promise; `lab/l9_data.py` fills them in.
- Section 6: read repair is played on the figure's copies. Section 2: the policy table's rows are separate reads (`l9_policy.json`: stale 91, 80, 83; moved to the primary 49, 87, 53), so they do not match one to one.
- Position after the commit has returned; `synchronous_commit = off` in Advanced A1. Section 4's closed check: an old primary that still reaches one replica goes on confirming writes. "Versions", not "histories", outside section 5.

## Review round 5 (2026-12-22)

Main line 7,523 words before, 7,571 after (audit_pages).
- Section 5: causal is shown on history 3 before its rule; history 3 is now called "One reader goes back to the older title"; every row of the ways-of-reading table has its reason. `ways_of_reading.py` also tries the position test with the last read remembered: both promises hold.
- DynamoDB: the choice is per read of a table. Section 6: the count of pairs, and two columns for copies down. Section 8: the bill's case (dated 31 January, committed 1 February).
- Section 3: a client's cancel ends the wait for a replica; `statement_timeout` does not (PostgreSQL 17 source: `finish_xact_command` disables it before the commit, `SyncRepWaitForLSN` ends on a cancel).

## Final polish (2026-12-22)

Round 6 scores: opening 5, sections 1 to 8: 5, 4, 4, 5, 3, 4, 4, 4, summary 5; expert 0 errors, 3 doubtful. Main line 7,571 words before, 7,570 after (audit_pages).
- Section 5: "allowed" means not ruled out; the phone call has its story; the ways-of-reading table names each history; both tables ask which histories can happen; which part of causal the app uses.
- Section 8: read the primary's position after January's transactions have finished. Section 3: asyncpg sends a cancel when its timeout runs out (`protocol.pyx`, `_on_timeout`).
- Section 2: the position test's idea before its functions; writes that slip in moved to a closed box. Section 7: what an etcd majority confirms. Section 6: "any one machine can die" holds for 2 and 2.

## Earlier versions of this page (kept for their provenance)

The build note of that time: Built 2026-10-04; rebuilt 2026-10-24 to the teaching contract; `measure_replication.py` (real Postgres 16.2 primary and replica via the pgserver wheel) wrote `inputs/replication_local.json`; `handoff_queues.md` and `handoff_reliability.md` hold older provenance. File names below are of that time.

### 2026-11-07: split layout, four 3D stages, explained and autoplaying animations (the 2026-11-06 rollout)
- **Templates** `02_split.html`, `25_js_s3.js` (renderer v2, as `33_js_s3.js`), `21_js_rd_common.js` and `99_js_tabs.js` (key `dsf-tab`) copied unchanged; `build.sh` cats `02_split.html` after `01_head.html`. The page's `#t-read .an-ctl` rules no longer reach the stage bars (`:not(.stg-bar)`). `22_js_hero.js` and `26_js_fence.js` were removed.
- **Four stages** (`35_js_sc_kit.js` holds the shared machine, log-stack, tag, timer and cross pieces), each with an `ol.sx` step list on the left and no per-step caption:
  - Fig. 1 `stg-hero` (5 steps, `36_js_sc_hero.js`) replaces the 2D hero; its numbered list became the steps. Illustrative layout.
  - Fig. 2 `stg-q` (5 steps, `37_js_sc_quorum.js`, new): Dynamo's (3,2,2), Cassandra ONE / ONE and QUORUM with 5 copies, drawn as the widget draws them (the read takes the worst R); `window.DSF_QSTEPS`. The slider widget moved into its own split, "Try any N, R and W".
  - Fig. 3 `stg-raft` (8 steps, `38_js_sc_raft.js`) replaces the 2D guided tour: `34_js_raft_trace.js` runs the page's own model (seed 11) through eight stretches and records every state and message; each step plays its stretch (the long-replay rule, case a), messages as dots, logs as slabs coloured by term, timers as draining columns, heartbeats flowing at rest. The step list's numbers (S1 times out first at 227 ms, a four-way split vote in term 1, S3 leads term 2 at 444 ms, S2 wins term 3 224 ms after the crash, entries 7 and 8 never commit, terms climb from 4 to 11) are `DSF_RTRACE.facts`, checked by `check_stages.mjs`; `check_raft.mjs` checks the trace's safety too. The free mode stays as a widget beside "Break it yourself" (it never plays by itself).
  - Fig. 4 `stg-fence` (two modes, 5 steps each, `39_js_sc_fence.js`) replaces the 2D fencing timeline; the mode chips swap the step list (`sx-fence-0`, `sx-fence-1`).
- **2D animations with step lists**: the replication-lag stepper (`sx-repl-0` to `-3`) and the idempotency stepper (`sx-idem-0` to `-2`); their script-written captions became the list items, the counters stay.
- **Model fix**: the Raft model's event line "heard no leader for N ms" printed the new random timeout instead of the one that had just run out; it now prints the elapsed one (the random sequence is unchanged, so every run is the same).
- **Splits**: the idea (Fig. 1), 1 partial failure (the four silences), 2 (clocks widget), 3 (measured table; then the lag stepper), 4 (Fig. 2; then the slider widget), 5 (history checker), 6 (CAP toggle), 7 (Fig. 3; then the free-mode widget), 8 (Fig. 4), 9 (the idempotency stepper), 10 (the ring widget). Full width: the problem table, habit, new terms, owners note, partitions-pauses-clocks, failover, multi-leader, leaderless, linearisable against serialisable, PACELC, why consensus, hot keys, 11, 12 and every closed block.
- **Checks**: `node <page>/src/check_stages.mjs [shot dir]` from the repo root (new): at 1400 light, 920 light and 390 dark the four stages and two animations play when scrolled into view, reach their last step in every mode with one list item per step, stop redrawing off screen and never move under reduced motion; the Raft widget never moves by itself; splits are two columns at 1400 only; the step lists' numbers match the trace, the quorum settings, the fencing amounts and the measured table.
- **Phones**: under 520 px Fig. 1 and Fig. 4 look along their long axis so the scene fills the tall card, and side labels hide (the steps name the parts).
- **Ledger** (problems 0): 563 units, core 376, depth 69, owned 9, fat 109 (unchanged counts); units 302, 478, 479, 480 and 554 re-keyed to the stage's step list and the free-mode text.
- **Length**: Reading core 40.3 to 49.4 min (9,260 to 11,358 words), closed 9.7 to 9.8, Further reading 3.9 unchanged. The growth is the step lists (2,178 words), which carry what the script-drawn captions of the tour, the fencing, replication and idempotency steppers said (the audit did not count those); 833 of those words sit in modes not on screen, so one mode per figure reads in about 46 minutes. Nothing knowledge-bearing was cut.

### Reading parts (2026-10-24)
| Part | Section | Visual |
|---|---|---|
| `20_read_a` | Styles, nav, the idea in one screen: core sentence, hero, running example, "You need", problem-technique table, the invariant habit, new terms, who owns the neighbours | hero `22_js_hero.js` (new, static annotated diagram) |
| `20_read_b` | 1. Why it is hard: four reasons to leave one machine, partial failure, timeouts, partitions, pauses, clocks; closed: fallacies, failure models, Brewer 2017, Cloudflare leap second | `22_js_net.js` (four silences) |
| `20_read_c` | 2. Time and order: happened-before, Lamport, vector, HLC, TrueTime; closed: CockroachDB offsets, ClockBound | `27_js_clocks.js` |
| `20_read_d` | 3. Replication: leader and followers, sync or async (measured table), lag anomalies, failover, multi-leader, leaderless; closed: what does not transfer, the LSN wait, Patroni | `23_js_repl.js` (stepper, no longer plays on a mode switch) |
| `20_read_e` | 4. Quorums; closed: Cassandra levels, read repair, anti-entropy | `24_js_quorum.js` |
| `20_read_f` | 5. Consistency models as a ladder, with the history checker inline; linearisable is not serialisable; correction box | `32_js_hist.js` (moved from the Consistency lab tab; verdicts drawn as ladder rungs with Jepsen's availability per rung) |
| `20_read_g` | 6. CAP read correctly, PACELC | `28_js_cap.js` (new, four-mode toggle: stale answer, refusal, copy in flight, synchronous +69 ms) |
| `20_read_h` | 7. Consensus and Raft step by step, with the five-server cluster inline; closed: election timings, the etcd 0.4.1 stale-read bug, how the simulation is checked | `31_js_raft_model.js`, `31_js_raft_ui.js` (moved from the Raft lab tab) |
| `20_read_i` | 8. Leases and fencing tokens, Jepsen and AWS evidence, correction box | `26_js_fence.js` (no longer plays on a mode switch) |
| `20_read_j` | 9. Idempotency and exactly-once as an end-to-end property (new section): at-most-once and at-least-once, the end-to-end argument quoted from Saltzer, Reed and Clark (1984), the recipe, Kafka's limit, jetcd | `29_js_idem.js` (new stepper: blind retry, dedupe in the middle, key at the end) |
| `20_read_k` | 10. Partitioning: range or hash, consistent hashing, hot keys, rebalancing, shard key; closed: secondary indexes, routing | `25_js_ring.js` |
| `20_read_l` | 11. Transactions across machines (2PC, Spanner, dual writes, links to owners); 12. what real systems choose (closed table) and Jepsen (closed table) | |

(2026-10-24 state; superseded by the 2026-11-07 section above.)

### What changed and why (2026-10-24)
- **Top**: the core sentence, a hero figure (shards, leaders and followers, a stale read, an etcd group, numbered to the four jobs), "You need", new terms. The 50-entry glossary and the old reading-time line were deleted as fat: every term is defined where it first appears.
- **Two lab tabs moved inline.** Each explained one mechanism, so the Raft cluster now sits in section 7 and the history checker in section 5, beside the claims they prove. Tabs left: Reading and Further reading.
- **The consistency ladder is drawn**: the checker's verdicts are rungs from linearisable to eventual, each with its availability under partition (Jepsen's model pages, checked 2026-10-24).
- **New visuals**: the hero, the CAP and PACELC toggle (the CAP proof as a picture; the old viz_ideas rejection is reversed because CAP is core and had no picture), and the idempotency stepper.
- **New section 9** on idempotency and exactly-once as an end-to-end property, which OWNERS assigns here; Kafka's mechanics stay with Queues, retries with Reliability engineering, the HTTP key with Building a backend API.
- **Owned elsewhere now**: isolation levels and write skew (Transactions and concurrency), Long Fork's cause (Scaling a database), the standby query gotcha (Running Postgres in production), the database families table (Topic: databases). The old Transactions section became "Transactions across machines".
- **Order follows the ownership list**: why it is hard, time and order, replication, quorums, consistency, CAP, consensus, leases, exactly-once, partitioning, then cross-machine transactions and reference tables.
- **Depth closed**: fallacies, failure models, incident details, Postgres specifics, Cassandra levels, election timings, simulation notes, real-systems and Jepsen tables.
- **Deleted as fat**: the glossary, the common-mistakes list (each item restated a core section), navigation and transition sentences, tab cross-links.
- No autoplay: the template controller, and the replication and fencing steppers no longer start on a mode switch; a scroll-through at normal and reduced motion leaves every scrubber at 0 and the Raft clock at 0 ms.
- SVG labels raised to at least 11 px (clocks, Raft, histories, fence, replication). Prose uses British spelling (linearisable, serialisable); quotations keep their source spelling.
- No real image: the page is about mechanisms, and no photo or source figure would teach more than the diagrams (step 4 of the brief).

### Length judgement
| | Before (2026-10-23 audit) | After (2026-10-24) |
|---|---|---|
| Reading, core (230 words a minute, `html_utils/audit_pages.mjs`) | 49.1 min (11,291 words) | 40.3 min (9,262 words) |
| Reading, closed details | 2.2 min | 9.7 min |
| Other tabs, core (Raft lab, Consistency lab) | 2.9 min | 0 (moved inline) |
| Visuals drawn in Reading | 7 | 10 |

Why about 40 minutes is right: the page owns ten mechanisms, taught from zero (partial failure, logical clocks, three replication styles, quorums, the consistency ladder, CAP and PACELC, Raft, fencing, end-to-end idempotency, partitioning), each with its numbers and its picture, and it absorbed both lab tabs plus a new section. About a tenth of the core words are widget captions and counters. What made it long before (glossary, mistakes list, incident and product detail, reference tables) is deleted as fat or closed.

### Knowledge ledger (`ledger.json`; `ledger.py check`: problems 0)
563 units: core 376, depth 69, owned 9, fat 109. 552 were drafted by `ledger.py init` from the old page; 11 were added by hand (script-rendered presets and steppers, and the new content). Keys were found by matching word n-grams of each unit against the rebuilt page, then reviewed by hand; fat units carry a `note`.

2026-10-26 (final follow-up sweep): the history checker's result line reads "Linearisable order" (British spelling, as the verdict table already did); quoted sources keep "linearizable".

The expert check of this polish (review/2026-12-22_expert_final.md) found no errors; two of its optional points were applied by the lead (asyncpg cancels only at a timeout you set; `pg_stat_activity` is read on the primary).
