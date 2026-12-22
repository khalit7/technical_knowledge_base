# src: Observability: logs, metrics and traces (lesson 12 of the SWE and system design course)

Build: `bash src/build.sh` (runs `lab/l12_data.py`, then concatenates `parts/` into `../index.html`, filling the `@TOKEN@`s from `out/l12.json` and the reading time from `reading_time.txt`). Storage key for the open tab: `obs-tab` (unchanged).

Checks, from the repo root unless stated:
- `sh html_utils/checkpage.sh <page>`, `python3 html_utils/term_order.py <page>` (`terms.json`), `python3 html_utils/ledger.py check <page>`, `node html_utils/verify_layout.mjs <page> <shot dir>`.
- `node <page>/src/check_ui.mjs <shot dir>`: every control on every tab at 390 dark and 920 light; the burn figure against promtool's minutes; the alert lab's JavaScript against `recompute_out.json`. In `src/`: `python3 recompute.py` (the earlier version's numbers).
- Runs, all on the CPU in Docker under the world's docker lock (no GPU used): `lab/l12_runs.py` (all of them; about 40 minutes on a quiet machine; one incident repeat per call of `incident`; `quiet` waits for a quiet machine; results in `runs/`), then `lab/l12_extract.py` (one entry per message, from the raw logs kept outside the repo) and `lab/l12_rules.py <promtool>` (the alert rules played through promtool, seconds, no containers). `lab/l12.yaml` lays the lesson over the world's base and observe stacks. The code printed on the page is cut from `lab/l12_watch.py`, `lab/l12_tracing.py` and `lab/rules.yml` between their page marks, so it is what ran.

Parts: `20_read_a..g` (Reading), `29_js_l12_figs.js` (its figures), `22b_js_l12_data.js` (generated), `30_tab_adv_a` (A1 and the tab's styles), `30_tab_adv_b` (A2 to A21), `21b_js_adv_shim.js` (draws the old widgets when the Advanced tab opens), `32_tab_real`, `39_tab_more`; `21_js_data`, `22_js_rd_avgpct`, `23_js_wf`, `24_js_rd_a`, `25_js_rd_b`, `26_js_rd_ix`, `27_js_rd_c`, `31_js_alab`, `32_js_real` serve the old widgets.

## Rebuilt as lesson 12 (2026-12-22, the 2026-12-16 course)

Reading time (`audit_pages`): before, Reading 39 min and 8 closed, Real telemetry 3, Further reading 3. After round 1: Reading 34 min and 4 in closed asides (30 and 2 before it); Advanced 50 min, all in closed blocks; Real telemetry 3; Further reading 3. After round 2: Reading 34 min and 5 in closed asides (7,861 words in the main line). After round 3: Reading 33 min and 6 in closed asides (7,584 words in the main line). After the final polish: 33 min and 6 (7,583 words).

Ledger: 425 units (410 old, 15 new): core 301, depth 49, volatile 2, fat 73. `check`: 0 problems.

### Final polish (2026-12-22)

Round 4 scored every section 4 or 5. Changed: the repair's key must be one that a rerun makes again (user and month for a monthly renewal); the job of the incident sent no keys, so the provider has to be asked who was charged; sampling lowers the p99 (4.54 to 3.44 ms), only the p50 hardly moves; `labels` attaches severity=page to the alert; the second rule is printed where it is explained; a who-is-who line opens The third answer; the job loops over the 1,000 users until it is stopped. The timeout question moved to a closed aside. Section numbers are unchanged: The third answer keeps its own heading without a number, because a number would move sections 7 and 8.

### Round 3 (2026-12-22)

Sections 7 and 8 scored 3, the rest 4 or 5. No container was started.

- **Section 8** opens the limit with three numbers (1, 14.4 and 24 bad messages in 1,000); the derivation of 14.4 is in a closed aside; the budget column, 7 of 8 dead copies and the incident's 0.1% are in A1.
- **Section 7** keeps what every trace costs, what a share saves and its price; the thirds of the slow requests, the spans a second and the search with every trace kept are in A1.
- **Section 6**: the client's code is in a closed aside; the main line says that it writes one header.
- **Error**: the provider's key protects the payment only. The job adds 10 to the balance, so a rerun needs the key stored in the same transaction as the credits; the page also says now that the provider charges the card.
- The gauge's figures are labelled as rebuilt from the log; the p99 of the fault is quoted as "over 3 s" outside the histogram's example (3,589 ms over the two minutes, in the repair table).

### Round 2 (2026-12-22)

Section 8 scored 3, every other section 4 or 5; the expert had three errors. Every item was checked against the stored runs, the code or the library's source; no container was started.

- **Section 8**: the 36 minutes are worked by hand before the table; four situations stay in the lesson, the rest moved to A1; a hang and 7 of 8 dead copies were added to `l12_rules.py` (both leave the rules silent); the budget the incident used is worked from its own burn rate (0.1%), not from the product's 300,000.
- **Errors**: a page that is too slow to scrape also slows the app (stated without a number: not measured on our app); the unexplained slow requests are a third, not two thirds; the app we ran has no limit on a message's database calls, so lesson 11's 500 ms did not apply (`send_message` in the world's `main.py`).
- **Full pool**: one spell of 1.126 s in the shown repeat; 123 chats opened in it, the quickest 315 ms (the reviewer's 98, over 390 ms, came from a shorter window inside it, 167.8 to 168.7 s).
- **The gauge** in the fault is rebuilt from the log (`waiting` in `l12_extract.py`), not read from Prometheus.
- **Log and trace** of one message start within 0.2 ms of each other; the log's clock stops 1 ms (normal) and 10 ms (slow) after the trace's first token.
- **Runs**: the limit on other programs' CPU was 1 core at first. One attempt was rejected at 4.7 cores, the next was stopped, and the limit was raised to 2 before any repeat was kept. A1 says so.
- httpx could be wrapped (opentelemetry-instrumentation-httpx 0.58b0), but its span ends when the response's headers arrive (its source, `_handle_async_request_wrapper`), before a streamed reply is over.

### Round 1 (2026-12-22)

Newcomer's scores: opening 5, s1 5, s2 4, s3 4, s4 5, s5 4, s6 4, s7 4, s8 4, summary 5. Expert: 9 errors, 4 doubtful points, each checked here by a run, promtool, the library's source or its documentation before it was changed.

- **The third answer** has a heading of its own after section 6: one timeline of the same seconds (trace, Postgres's lock log, the connection, the job's own batch line, the commit) with a stepped figure (`l12-wait`); `l12-chain` lost its job box. The first draft showed the job's first batch, because only three batch lines were kept; `l12_runs.py` now keeps them all, so the incident was run again and every incident number on the page is new.
- **The full pool**: stuck messages hold all 10 connections, so opened chats wait too (`l12_extract.py`, `pool_full`).
- **The page rule**: `or vector(0)` (silent before in a total outage after a restart), 4xx refusals left out of the SLO; `l12_rules.py` plays both, each also without the fix, and hours without traffic and a quiet night.
- **Cardinality**: 15 series, not 14 (`_created`); a page slower than the scrape interval loses the metrics; the app also gets slower, because it keeps writing pages that nobody receives.
- Smaller: X-Request-Id is missing on a crash; a reply that breaks off counts as 200; two workers count apart; the first token is what `call_next` waits for only because the handler waits for it (`main.py`, `first_token`; Starlette's `call_next` returns at `http.response.start`); an estimate above the last limit is 10 s; the figure's p50 lies below the true value.
- **Runs**: a first rerun was thrown away because other programs used about 6 cores at the same time. `l12_runs.py` now measures the CPU of programs outside the run (`other_cores`) and repeats a run where it is above two cores of 16 on average; it never looks at the results to decide. Three of six incident attempts were thrown away (`tries_other_cores`). Repeat 3, the quietest (0.5 cores), is the middle one and is shown. The page and series runs carry the same check; cost and restart are from the first round, before it existed.
- Not taken as written: "the ticket" as what reports our two-minute fault. A ticket rule over days would not ring for it either (two minutes at a burn rate of about 24 are 0.1% of the budget), so the page names the users and the graph.

Found while measuring: the p99 of a traced request rises more than its p50 (4.5 against 0.8 ms). The guess that Python's 5 ms thread turn explains it did not hold (a 0.2 ms turn changed nothing); of the 363 slow requests (over 2 ms) about a third would be slow anyway (119 without tracing), about a third (127) overlap an export, and the last third is unexplained; the page says so. One lab start failed on a port that was in use and was run again.

- One fault carries the lesson: a credit top-up job that holds row locks for a whole batch because it asks the payment provider inside the transaction. Nothing fails, the p50 stays, a few messages wait for seconds. The metric shows that, the trace where, Postgres's lock log and the job's line why; the repair is measured.
- From the course world: the 28 against 21 ms (run g, `../../src/world/runs/observe.json`). Everything else was measured here.
- Removed: the four 3D stages (their steps are now numbered lists in A2, A8, A10 and A13; the lesson's own 2D figures replace them) and `check_stages.mjs`.
- Old errors fixed: numbers that only the scripts filled in (median 910 ms, 103 lookups and others) are now in the static text; the links to ML system design no longer name a section; the slowest-replica row says that its 103 lookups are of the incident minute; the October demo is labelled as its own small service; versions are dated.

Where each section of the earlier page is now:

| Earlier section | Now |
|---|---|
| Top: three signals, one trace ID, terms | Reading, opening and summary; A2 |
| 1 Why observability, the running example | Reading, Where we are; A3 |
| 2 Logs | Reading 1; A4 |
| 3 Metrics | Reading 2; A5 |
| 4 Percentiles done right | Reading 3; A6 |
| 5 PromQL | Reading 2 and 3; A7 |
| 6 Cardinality | Reading 4; A8 |
| 7 Golden signals, RED, USE | A9 |
| 8 Traces | Reading 5; A10 |
| 9 traceparent | Reading 6; A11 |
| 10 Sampling, exemplars | Reading 7; A12 |
| 11 OpenTelemetry | Reading 5; A13 |
| 12 Profiling | A14 (the app's own profile: lesson 6) |
| 13 One incident, two ways | Reading, The third answer, and summary (this lesson's incident); A15 |
| 14 Dashboards | A16 |
| 15 Alerting | Reading 8; A17 |
| On-call; Tools and prices; Production practice; Mistakes | A18; A19; A20; A21 |

## The earlier version's real data (Advanced A2 to A21, Real telemetry)
- `demo/`: the instrumented services (`api.py`, `dep.py`, `common.py`), load generator, `prometheus.yml`, `run.sh`, `analyze.py` (writes `inputs/demo_data.json`), `bench.py`, `rules/` (SLO rules plus promtool unit test, passing with promtool 3.15.0), `otelcol.yaml` (validated with otelcol-contrib 0.162.0). Run with `uv run --no-project --python 3.12 --with opentelemetry-sdk==1.45.0 --with prometheus-client==0.26.0`; Prometheus and the collector binaries live in scratch. About 4 minutes.
- `inputs/`: `demo_data.json`, `explorer_logs.json`, `replica_stats.json`, `bench.json`, `profile_collapsed.txt`, `exemplars.json`.
- `avgpct.py` (new 2026-10-24, seconds, no new measurement): the averaged-percentile figure from `replica_stats.json`, to `out/avgpct.json`. Then `make_data.py`.

## Checks
- `python3 recompute.py`: the SRE workbook's figures (one error found: the low-traffic "1,000x" burn rate is 100x), the alert engine (`alertlab.py`) on 7 incidents x 5 SLOs, the demo figures. ALL OK.
- `node <this folder>/check_ui.mjs` from the repo root: every control at 390 dark and 920 light and the alert lab's JavaScript against `recompute_out.json` on all 35 runs. problems 0. (Its old "the incident animation is still on step 0 after scrolling to it" assertion was removed on 2026-11-07; `check_stages.mjs` now checks that it plays in view and never moves under reduced motion.)
- `node <this folder>/check_stages.mjs [shot dir]` from the repo root (2026-11-07): at 1400 light, 920 light and 390 dark the four stages and the incident animation play when scrolled into view, reach their last step (both incident modes) with one list item per step, stop redrawing off screen and never move under reduced motion; splits are two columns at 1400 only; every number in the step lists is checked against `DEMO` (spans, buckets, log lines, sampling counts), `OBS_CARD`, `demo/otelcol.yaml` and the incident captions (`OBS_IX`). problems 0.
- `python3 html_utils/ledger.py check <page>`: problems 0.

## 2026-11-07: split layout, four 3D stages, explained and autoplaying animations (the 2026-11-06 rollout)
- **Templates** `02_split.html`, `25_js_s3.js` (renderer v2), `21_js_rd_common.js`, `99_js_tabs.js` and `build.sh` copied unchanged (storage key `obs-tab`).
- **Four stages**, each with an `ol.sx` step list on the left and no per-step caption, all driven by the recorded run:
  - Fig. 1 `stg-hero` (7 steps) replaces the three-column 2D hero: the incident's slow request `abb78623...` passes load generator, chat-api, retrieval (replica r3-cold) and the model call, its clock replaying the trace's own span times; then its three records land on three glass plates: the incident minute's real histogram buckets with the exemplar ringed, its eight spans, its two log lines; then one trace ID threads the three. The old columns' text (cost per signal included) became steps 4 to 7. Layout schematic, said so.
  - Fig. 2 `stg-trace` (5 steps, section 8, new): the waterfall lifted into depth, one lane per service, children stacked on parents within their own service; steps build the typical trace (`75f41503...`), carry `traceparent` from the CLIENT span to retrieval's SERVER span as a dot, rescale to the slow trace and move in on the CLIENT span's recorded fields and the header retrieval logged on receipt. The clickable 2D waterfall stays beside the instrumentation code as a widget.
  - Fig. 3 `stg-card` (6 steps, section 6, new): one cube per series for the calculator's defaults (12, 60, 240, 2,400), then the 100-value model label and the 10,000-value tenant label as fields of whole 2,400 sets; counts, samples a second and disk a day from the calculator's own formula (`OBS_CARD`). The calculator stays 2D beside its own paragraph.
  - Fig. 4 `stg-otel` (5 steps, section 11) replaces the 2D OpenTelemetry path: SDK, OTLP receiver, memory_limiter, tail_sampling (traces only, as in `otelcol.yaml`), batch and the three exporters; dots in proportion to the replayed sampling counts (657 in, 114 kept, all 90 slow or failed, 543 dropped; head sampling 69 and 8 of 90). The old figure's caption became the steps.
- **2D animation with step lists**: the incident animation (section 13) has two lists, `sx-ix-a` and `sx-ix-b`, written from its captions (`OBS_IX` keeps them for the check); the per-step caption box is gone; the mode buttons swap the list and replay.
- **Splits** (text left, visual right): the idea (Fig. 1); 2 logs (the real line; redaction before and after; the incident's log stream); 3 metrics (the `/metrics` text); 4 percentiles (the toggle; averaged percentiles; histogram_quantile); 6 (Fig. 3; the calculator); 8 (Fig. 2; the waterfall widget beside the code); 9 (traceparent); 10 (sampling bars; exemplar lines); 11 (Fig. 4); 12 (benchmark and flame graph); 13 (the incident animation); 14 (the dashboard row); 15 (the Pyrra image beside the burn-rate formula; the alert lab). Full width: the owners note, You need and terms, 1 (monitoring against observability, the running example), the log-cost box, the metric types table, 5 PromQL, 7 RED and USE, the OpenTelemetry parts table and maturity, the symptom table, the six-rule table, Alertmanager and runbooks, every closed block, and the Real telemetry tab (a reader-driven explorer).
- **Kept 2D**: the percentile histograms and averaged-percentile bars, histogram_quantile, PromQL, the traceparent byte layout, the sampling bars, the flame graph, dashboards, the alert lab's burn-rate lanes and the incident chart (curves, bars on an axis, text artefacts). No new real image (the Pyrra dashboard photo already shows the one physical-looking artefact).
- **Ledger** (problems 0): 410 units, core 287, depth 49, volatile 2, fat 72. Units 108, 113, 149, 156 and 204 re-keyed to their reworded sentences; 4 units added for the recorded values now in step lists (Fig. 1 to 4).
- **Length**: Reading core 34.9 to 40.3 min (8,037 to 9,260 words), closed 7.5 unchanged, Real telemetry 3.3 and Further reading 3.2 unchanged. The growth is the step lists, which carry what the old hero columns, the OpenTelemetry caption and the incident animation's script-drawn captions said (the audit did not count the last), plus the trace and cardinality walk-throughs; about 230 of the words are the incident's second mode, seen only by choosing it. Nothing knowledge-bearing was cut.

## The 2026-10-24 rebuild to the teaching contract: what changed and why
- **Top**: the core idea in one sentence; a new hero figure (one real slow request as a histogram count with its exemplar, a mini trace, and its log line, joined by one trace ID, with the burn-rate alert named); a one-line "You need"; eight new terms. The old "In one screen" table and "five ideas" list were recaps of the sections (fat), except their cost-per-signal column, which is now in the hero.
- **Sections renumbered 1 to 15** in the subject's order: why and the running example, logs, metrics, percentiles, PromQL, cardinality, RED and USE, traces, traceparent, sampling and exemplars, OpenTelemetry, profiling, one incident, dashboards, alerting.
- **New visuals inline**: averaged percentiles (real replica p99s; the ownership brief names "averaged percentiles lie", which had only a mistakes line), the OpenTelemetry path (a structure that had only a table), and a real Pyrra SLO dashboard photo beside the burn-rate formula.
- **Alert lab tab moved into Reading section 15**: it explains one mechanism (choosing an SLO alert rule), and the Reading tab described it in words; the precision and recall matrix and the generated PromQL went into a closed block. Tabs are now Reading, Real telemetry (a dataset used across the page) and Further reading.
- **No autoplay**: the template controller replaced the old one (which played on first scroll), and the incident animation no longer plays on a mode switch.
- **Closed depth**: versions and the three outages, native histogram history, the precision and recall matrix, alert fatigue, on-call numbers, tools and list prices with the chat product's sizing, the production checklist, and the four mistakes the sections do not already show.
- **Deleted as fat**: the glossary (every term is defined at first use), eight mistakes that restated sections, the "In one screen" recap, signposts and wind-ups.

## Length judgement
| | Before (audit 2026-10-23) | After (2026-10-24) |
|---|---|---|
| Reading, core (230 words a minute) | 45.0 min | 34.9 min |
| Reading, closed details | 1.6 min | 7.5 min |
| Alert lab tab | 3.4 min | moved into Reading |
| Real telemetry tab | 3.3 min | 3.3 min |
| Further reading | 3.1 min | 3.1 min |
| Visuals inline in Reading (svg/img counted by the audit) | 8 | 13 |

Why 35 minutes is right: the page owns four subjects that other pages link to (the three signals, percentiles done right, OpenTelemetry and propagation, SLO burn-rate alerting), each taught with a real artefact from the run; about a fifth of the core words are captions, quoted definitions and the alert lab that used to be a tab. What was cut is restatement; what is optional (on-call, prices, checklists, history) is closed.

## Knowledge ledger (`ledger.json`)
406 units: core 284, depth 49, volatile 2 (Datadog and Honeycomb list prices, kept here in the closed Tools block, dated 2026-10-04), fat 71 (each with a `note`). 402 drafted by `ledger.py init`; 4 added by hand for the new figures and the core sentence. Keys were drafted as the longest phrase of each unit found on the rebuilt page and reviewed by hand where short.

## Departures from the child-page method
- The burn-rate lab differs from the sibling Reliability engineering's Error budget and alerts tab on purpose: that one spends budget with the final rules; this one compares the workbook's six rules.
- The averaged-percentile figure's pooled value is a bound, not a measurement: per-lookup retrieval times were not kept by the 2026-10-04 run. Rerunning `demo/run.sh` with lookups logged would give the exact value (about 4 minutes, not done here).
