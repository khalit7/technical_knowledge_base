# src: Latency and queueing (lesson 5 of the SWE and system design course)

Build: `bash src/build.sh` (runs `code/l5_theory.py`, then concatenates `parts/` into `../index.html`, filling `@TOKEN@`s from `out/l5.json` and the reading time from `reading_time.txt`). Checks: `sh html_utils/checkpage.sh <page>`, `python3 html_utils/term_order.py <page>`, `python3 html_utils/ledger.py check <page>`, `node html_utils/verify_layout.mjs <page> <shots dir>`, and this page's own `node src/check_figs.mjs <page>/index.html <shots dir outside the repo>` (every control in both tabs at 390 dark, 920 and 1400 light; the knee stepper autoplays, has one list item per step, stays still under reduced motion; a screenshot of every figure).

## Rebuilt as lesson 5 (2026-12-16 course), written 2026-12-20

New page; replaces the queueing, percentiles and Little's law half of `../capacity_planning_and_performance/` (its load testing, balancing, caching and capacity planning go to lesson 6).

- Reading: 37 min, plus 10 in closed asides; Advanced 13 min; Further reading 2 min (audit_pages, after review round 3).
- Sections: opening (the puzzle: p99 22.0 ms at 50% busy, 48.7 at 80%), 1 Percentiles, 2 Utilisation, 3 Queueing delay and the knee, 4 Arrival variability, 5 Little's law, 6 Pooling, summary.
- Ledger (`ledger.json`, the 122 units of the old Capacity page that belong here): core 68, depth 47, owned 3 (load balancing, open-loop load generation and the Load-test lab stay with the Capacity page until lesson 6), fat 4 (navigation sentences: "Two rules for...", "Four results cover...", "Three uses on this page", and the widget defaults note).
- Moved to Advanced: the formulas in one place, the queue explorer (Erlang C and Allen-Cunneen), the Erlang C table, why plan for 60 to 80% (four reasons, the old Scale simulator's 0.7 and 0.6), percentiles in practice (merging, samples, shedding, closed-loop testers, Google's fan-out numbers, hedged requests), the USE method, the pool run in full, the old page's M1 Pro measurements and sizing example (kept for the record, replaced), run details.
- Corrected from the old page: "at 90% a single queue's wait is 9 service times and the p99 is 46" mixed two quantities (mean wait 9S; p99 of time in the system 46S); the "same work" claims now say the work averages 4.4 ms of the core.

## Numbers and where they come from

- The course world (`../../src/world/`): run (a) (one request, saturated closed loop) and run (b) (the knee, Poisson and even arrivals, three repeats); canonical values from `numbers.json`.
- This page's runs, `lab/l5_runs.py` (imports the world's harness; docker lock owner swe-l5; raw samples kept outside the repo):
  - `hist`: the core stack with the 4 ms knob, Poisson at 70% of a freshly measured capacity, 30 s, 3 repeats; the middle repeat by p99 is drawn (`runs/l5_hist.json`).
  - `streams`: the core stack on default settings, Poisson messages at 10 and 20 a second, 40 s after 6 s warm-up, 3 repeats; the model stub's `stub_streams_in_flight` gauge read every 0.2 s (`runs/l5_streams.json`).
  - `pool`: this page's own stack `lab/pool.yaml` (four app copies on cores 11 to 14 with the 4 ms knob and a pool of 10 connections each, Postgres 17.6 on cores 8 and 9, no model stub: six cores, the world's rule); split (random copy) against shared (one line in the generator, four workers) at the same absolute rates, 30 s a point, 3 repeats (`runs/l5_pool.json`).
- Calculated: `code/l5_theory.py` (M/M/1 closed forms, M/D/1 and M/D/c by simulation, Erlang C, timelines from seeded arrivals) writes `out/l5.json` and `parts/22_js_lq_data.js`.
- Sources are cited in each section's sources line; Dean and Barroso and the SRE book quotes were checked against the originals on 2026-12-20.

## Review round 1 (2026-12-20)

Reports in `review/` (cold read, checker, expert; scores: opening 4, sections 1 and 2 at 5, section 3 at 3, sections 4 to 6 at 4, summary 5). Applied:
- Section 3: the idea (why the wait explodes, the factor), Kendall's notation and how each theory line was computed now come before the figure; the factor is said to set the mean wait, with the p99 following it only roughly (also in the summary's puzzle table).
- One statement in section 2 of what sits inside S (handler, database share, uvicorn) and outside it (0.45 ms network and client time; the generator's send lag, about 0.6 ms); the no-wait floor is the measured 5.2 ms.
- Timer against S compared mean with mean (4.28 ms against 4.39 ms; planning on the timer lands at 97.5% busy, not 99.7%).
- The M/D/1 line is now exact (`code/md_exact.py`, the finite-sum distribution of the wait; the world's simulated line is 2 to 4% high at 90 and 95%); section 6's split line is exact and its shared M/D/4 line averages four seeds of four million arrivals (cached in `out/l5_cache.json`); the "within 1%" claims are gone (shared at 824 reads/s is 7% below its line).
- Even-arrival tail marked not established (a Lindley calculation with the app's own spread gives p99 9.5 ms against 22.8 measured); Kingman's assumptions and its heavy-traffic limit stated; why batching helps and when a separate pool is worth its cost.
- A9's low-load oddity: mostly the generator's send lag (1.04 against 0.57 ms).
- Smaller: SLOs "usually" percentiles (the SRE book's own mean example, checked); leaf servers and fan-out defined; p99.9 marked rough (5 reads); run (a)'s setup given; round robin defined; the 70% row added to section 6's table; split/shared ratio within repeats (2.2 to 3.0); 100% row's spread is the p50's; m7i.xlarge has 4 vCPUs; core 14 is a Docker cpuset; Borg's saving labelled as lending reserved capacity, a neighbour of queueing pooling; the opening's setup reordered and lightened.
- Not done: attributing the exact M/D/1 formula to Erlang and Crommelin (could not check a source this session).

## Review round 2 (2026-12-20)

Reports in `review/r2_*` (scores: opening 4, section 1 at 5, section 2 at 3, section 3 at 3, sections 4 to 6 at 4, summary 5). Approach change: each section's main line keeps the idea, its input and its measured effect; the measurement bookkeeping moved whole into one closed "How this was measured" aside in sections 2, 3, 4 and 6.
- Section 2: the fixed part stated once (a lone read's client time 4.82 ms minus S = 0.42 ms, plus the send lag about 0.6 ms: about 1 ms); the world's 0.45 ms offset explained as client time minus the timer, which also holds the 0.1 ms inside S; the uvicorn attribution marked inferred.
- Section 3: the factor's values, the 80% case and "the factor sets the mean wait, the p99 follows roughly" stay in the main line; theory lines, M/M/1's 4.6 rule and mean against p99 (exact M/D/1: the wait's p99 grows 3.1 times from 50% to 80% because the share of reads that wait rises; from 80% to 95% theory grows 4.0 times against the factor's 4.75, the measurement 6.2) in the aside; the knee's position depends on the server.
- Exact M/D/1 formula cited as Erlang's result in Crommelin's form (1932), see Franx (2001), as Wikipedia's M/D/c article cites them; Franx's record checked through Crossref, the paper not read.
- Section 4: the unexplained even-arrival tail in the aside with this page's own `code/even_lindley.py` (p99 9.5 ms against 22.8 measured); "two levers of the same size" replaced by what the product says; batching's per-job cost defined; Kingman "can be far worse".
- Section 6: result first, then why (fewer waits, and four servers working the line off); capacities and the round trip in the aside; the M/D/4 line given as a four-seed mean with its standard error; the check gives its own numbers.
- Opening: the course world and runs (a) and (b) defined with a link; why latency is timed from the scheduled arrival. Section 5: why run (a)'s reads wait 17.2 ms; "more at peaks" made concrete. Summary caption reconciled. A9: lag-removed p50s are approximate.

## Review round 3 and final polish (2026-12-20)

Reports in `review/r3_*`; every section scored 4 or 5. Applied:
- Section 6's M/D/4 line now averages 64 seeds of four million arrivals (final expert check: 16 seeds understated the seed-to-seed spread); at 824 reads/s it is 55.6 ms, single seeds vary by about 1.4 ms, standard error about 0.2 ms; measured shared is 7% below it.
- A read that never waits: about 5.2 ms at the median, about 5.4 ms on average.
- Kendall's notation: M is exponential (memoryless), D constant, G any other spread; M/M/1's mean wait is exactly twice M/D/1's.
- Section 2 now says what S holds (the core's time per read; Postgres waits overlap other reads on the event loop, asyncpg), why eight users saturate the core, introduces the timer before using it, and gives the open-loop generator's reason for timing from the schedule (coordinated omission moved here from the opening).
- Run (a) described as timed single reads and messages split by Server-Timing plus a saturated test; Crommelin's pages added.
- Clauses: spread of latencies is waiting; the knee as a share of capacity does not depend on S; this app's operating range (60 to 80% busy); Little's 2.7 reads include about 1 ms outside the app; "becomes free first"; what holds a shared line in production; load balancer, tenant, cell, cache hit, 503 defined (HTTP page linked); Twitter's rate peak separated from gap variability; summary's 4.6W dropped.
