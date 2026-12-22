# src: Failure and defences: timeouts, retries and overload (lesson 11 of the SWE and system design course)

Build: `bash src/build.sh` (runs `lab/l11_data.py`, then concatenates `parts/` into `../index.html`, filling the `@TOKEN@`s from `out/l11.json` and the reading time from `reading_time.txt`). Checks: `sh html_utils/checkpage.sh <page>`, `python3 html_utils/term_order.py <page>` (terms in `terms.json`), `python3 html_utils/ledger.py check <page>`, `node html_utils/verify_layout.mjs <page> <shot dir>`, `node src/check_ui.mjs <shot dir>` (every control), `python3 recompute.py && node check_engine.mjs` (the earlier version's figures and the lab). Storage key for the open tab: `l11-tab`.

## Rebuilt as lesson 11 (2026-12-22)

The page was a reference, "Reliability engineering: timeouts, retries, circuit breakers, SLOs, incidents": fifteen sections, each mechanism in turn. It is now a lesson with one question (how does one slow dependency take down the whole app, and how do you stop it?), eight sections and one recommendation. The plan: `lesson_plan.md`.

- **Runs** (three repeats each, Docker on the CPU, under the world's docker lock): `lab/l11_runs.py slow_model storm stall health`, results in `runs/`. `OWNER=swe-l11 KB_SCRATCH=~/kb_data/swe/scratch`. The app is the world's, wrapped by `lab/l11_app.py` (a limit per kind of request, off by default); the model stand-in is the world's with two faults added (`lab/l11_stub.py`: a late first token, a gap between tokens); `lab/l11_copies.yaml` adds two copies for the health-check run. Section 3's table and the 1.50 s are the world's run (f).
- **Why a fault in the stand-in and not in Toxiproxy** for the slow model: a latency toxic also delays the streams already under way, and removing it waits on every open connection. The slow database is a Toxiproxy toxic.
- **SLO window: 30 days**, one for the course. Lesson 5 already says "over 30 days", the workbook's burn-rate thresholds and the 43 minutes are for 30 days. The cost, a changing number of weekends, is said in section 8. The error budget card (Advanced A14) and `recompute.py` moved from 28 to 30 days.
- **Reading time** (audit_pages): Reading 34 min, plus 6 in closed asides (the earlier page: 40, plus 8); Advanced 61 min, in closed blocks; Resilience lab 4 min of text; Further reading 4 min.
- **Retired**: the six 3D stages (`33_js_sc_kit.js` to `39_js_sc_bulk.js`, `25_js_s3.js`) and `check_stages.mjs`; their step lists are numbered text in Advanced.
- The laptop measurements of October (`lab/old_laptop/`, `inputs/`) stay in Advanced, labelled as such.

## Round 1 (2026-12-22)

Newcomer's scores: opening 5; section 1: 5 for the mechanism, 3 for the opening table; sections 2 to 8: 4, 3, 4, 4, 4, 4, 5; summary 4. The expert listed 9 errors and 4 doubtful points.

- **The breaker (E1, E2, E3).** The course's `resilience.py` leaves its trial's place taken for ever when the trial ends in an error it does not list or is cancelled, and `model_client.py` does not turn a refused connection into a `ModelError`, so a dead model is never counted. `lab/l11_resilience.py` is the corrected copy; `L11_BREAKER=world` runs the first one. New runs `breaker_cases` (dead from the start; slow, then refused, then well) and `breaker_again` (the old cases with the corrected breaker: 74, 71 and 57 calls against 74, 72 and 57, the storm unchanged), and in-process checks in `lab/l11_checks.py`. **No number of the first version moved because of it**, so the first tables stay. The budget ends the storm sooner than the breaker; the page says so.
- **The fact behind each table (newcomer).** Section 1: where 28, 111 and 17 s come from, and why the reads stay at 1.8% after the recovery (runs `drain` and `held`, below). Section 3: two database answers for each read, 60 ms, the 170, and what became of each attempt (run `work`). Section 5: the expected calls, and why five failures and 2 s. Section 6: the 20 ms. Section 7: the check's limit and interval, readiness and the database, the canary's 5%. Section 8: 266%, and one definition of a bad event.
- **Why reads fail at all, corrected.** The first version said the core was not the problem. It was: Python 3.12's asyncio does not stop after a failed accept at the open-files limit (CPython issue 151615, fixed for 3.16), and the failed accepts filled about three quarters of the core. Run `held` measures it (`L11_SAMPLE`), and repeats the fault with the missing `return`: then 98 to 100% of the reads are answered. Run `drain` keeps the load on for 130 s after the fault: the app does not come back, so it is a metastable failure, not a slow drain.
- **"Most open files" is now the most during the fault**, as the table's heading says (with the 2 s timeout 183, not the whole run's 206); the row left section 5's table, where it showed no difference.
- **Section 4 reordered**: the loop, the two states, the one thing that ends it, three ways, the budget. "Tickets", not "tokens", in the budget's jar. Below about 62 reads a second the app must heal; it may heal sooner (E4).
- **Also**: the deadline code of A5 bounded each step, not the call, and still called after the deadline (E5; new code run in `l11_checks.py`); a server hears that a user has left only once the reply has started (E6, measured); which layer retries (E7); a dead process against a dead machine (E8); one set of SLOs, 99.9% (E9); lessons 9 and 10 linked.

## Round 2 (2026-12-22)

Newcomer's scores: opening 5; sections 1 to 8: 4, 4, 4, 5, 5, 5, 4, 5; summary 5. The expert confirmed the CPython finding and listed 5 errors and 4 doubtful points.

- **Section 1: two causes, separated.** Our load shares open connections among all reads (`world.py`, `_session`), so with the corrected Python nearly all reads survived and the failure looked like a Python mistake. Run `fresh` gives every read a new connection (`L.run(fresh=True)`): the file limit alone lets no read in once it is reached (43% answered in the fault, all before that) and ends about 15 s after the fault; the failed accepts add nothing during the fault and keep the app down for good after it. Section 1 tells them in that order, each on its row of one table. The opening's table stays (it is the run with shared connections). Run `cures`: the 2 s timeout with new connections, and a restart at second 60.
- **Breaker: a 4xx other than 408 and 429 is our own mistake** and is not counted (`Rejected` in `lab/l11_resilience.py` and in the printed code; the trial gives its place back). A call cancelled in its backoff no longer frees another call's trial. Both in `lab/l11_checks.py`. No run has a 4xx, so no number moved.
- **Readiness**: one answer in section 7, A12 and A19, with its price, beside what Kubernetes's page says today.
- **Reconciled**: 71 ms (asyncpg's shielded release, clean-up included) with the 100 ms; the 17 ms left section 4; 183 = 112 + 50 plus bunching, and the 206 is gone; 49 s and 48 s (a sender waits up to 60 s); 14 calls; 428 files; 2.8 s and 17 s left section 7, which says what a 500 ms database timeout would change; 43% against 66% (overlapping repeats) moved to A1.
- **Said**: a first token after 2.5 s counts as bad; the app cannot promise more than its model; the seven defences were never run together.

## Round 3 (2026-12-22)

Newcomer's scores: opening 5; sections 1 to 8: 3, 4, 4, 5 (then 4), 4, 5, 4, 5; summary 4. The expert confirmed section 1's table, uvloop and the breaker, and found 3 errors.

- **Section 1**: the line at the door is introduced before it is used (the operating system keeps it; 2,049 places, checked in the runs and with a small socket test; someone who gives up is not taken out of it and still costs a file and work). Why the app does not come back is one numbered loop, after the general cause; its figure (failed accepts take 84% of the core) is now from the table's own run.
- **Breaker**: the lab's `Rejected` is the printed one, an `Exception` and not a `ModelError`; `patched_main` in `lab/l11_resilience.py` gives the app's handler its two changed lines (catch `Rejected`: refund, free the key, answer 500). A reply that ends without a token is a `ModelError`. New run `rejected`, and both cases in `lab/l11_checks.py`. No earlier run has a 4xx or an empty reply, so no number moved. Two rules, two paragraphs.
- **Section 3**: the paragraph on attempts leads with its point; the counts are in an aside, with the 100 ms timeout that ends later because the reader waits for the clean-up.
- **Also**: section 2's late replies in one sentence, the p99.9 as the lower bound; "at a higher rate too" in section 4; what "not ready" does in section 7, and that the course's `/readyz` asks the database every time (A12); the summary no longer uses section 2's example deadline as a setting.

## Round 4 and final polish (2026-12-22)

Round 4: the newcomer gave every section 4 or 5; the expert's two errors were wording. Changed sentences only, no run, number, figure or section: section 1 (the 50 other files; loop steps 1 and 5; the opening's run tied to the loop; what ended the failure), 2 (where the 49 s went), 3 ("is too, if it carries"), 4 (the budget was not run alone), 5 (one switch per thing; breakers that count a share; the `limit` clause in the code aside), 6 (importance by smaller limits), 7 (the readiness check at the start, and the kind of balancer), 8 (the user's 2 s against the timeout's). A few sentences in 1, 2 and 4 were shortened to pay for it: the main line went from 7,673 to 7,753 words, so 34 min instead of 33.

**At publish** (other files; nothing of this is done here):
- `pages.json` and Notion: title "Failure and defences: timeouts, retries and overload"; prereqs lesson 10 (`43e5c17b0d0d810ba58cc239ba6e5361`) and lesson 5 (`43c5c17b0d0d817aa6dde057a267d521`); now it has the old title and none.
- `OWNERS.md`: the row "Reliability engineering: SLIs, ..." becomes "Failure and defences (SWE lesson 11): ...", with cascading and metastable failure added.
- **Links that break**: `{{Reliability engineering, Fig. 1}}`, `{{Fig. 3}}` and `{{Fig. 4}}` in the SWE root's `30_tab_adv_d.html` point to `#stg-hero`, `#stg-amp` and `#stg-storm`, which are gone. Use `#l11-casc`, `#l11-retry` and `#l11-meta`.
- **Section numbers on other pages**: the same file's "(sections 3 to 5 and 12)" is now sections 2 to 5 and 8; Gateways and routing's "its section 14" (the SDK's retries) is now Advanced A17. ML system design's `#l11-brk` is right.
- **Titles in links**: about 65 links on some 50 pages still say "Reliability engineering". Reading times quoted elsewhere: `check_times.py --fix`.

Where each section of the earlier version is now:

| Earlier section | Now |
|---|---|
| The idea in one screen; terms | Reading, opening and section 1; whole in Advanced A2 |
| 1 What "reliable" means, nines, chains | section 8 (budget); A3 |
| 2 How things fail | sections 1 and 4; A4 |
| 3 Timeouts and deadlines | section 2; A5 |
| 4 Retries, backoff, jitter, budgets, hedging | sections 3 and 4; A6 |
| 5 The retry storm, measured on a laptop | re-measured with the app in section 4; the laptop's in A7 |
| 6 Idempotency | a clause in section 3 (lesson 7 owns it); A8 |
| 7 Circuit breakers | section 5; A9 |
| 8 Bulkheads, shedding, degradation, before and after | section 6; A10 |
| 9 Rate-limit algorithms | an aside in section 6; A11 (this page owns them) |
| 10 Health checks | section 7; A12 |
| 11 Safe deploys | section 7; A13 |
| 12 SLOs, error budget, burn-rate card | section 8; A14 (lesson 12 builds the alerts) |
| 13 Incidents and postmortems | A15 |
| (new) AWS, October 2025 | A16 |
| 14 LLM calls | an aside in the summary; A17 (lesson 13 owns the subject) |
| 15 Chaos testing | A18 |
| Closed depth: starting configuration, glossary | A19 |
| Resilience lab tab | unchanged, references updated |

What follows describes the earlier versions; part names and section numbers in it are theirs.

## 2026-11-07: split layout, six 3D stages, explained and autoplaying animations (the 2026-11-06 rollout)
- **Templates** `02_split.html`, `25_js_s3.js` (renderer v2), `21_js_rd_common.js`, `99_js_tabs.js`, `05z_errbox.js.html` and `build.sh` copied unchanged (storage key `rel-tab`). The two `{{text|#s-...}}` links the old build expanded became plain anchors, so the template build needs no page rule.
- **Six stages**, each with an `ol.sx` step list on the left and no per-step caption; every number in the lists is checked by `check_stages.mjs` against what the scene computes (`window.RSN`):
  - Fig. 1 `stg-hero` (7 steps) replaces the 2D "where each defence acts" chain: phone app, edge, our chat API with its 20 workers, the provider; the slowdown fills the workers (6 of 20, then 20 of 20), the queue (458) and the failures (403, 175 of them history loads) from the engine's `before` preset; then bound the wait, cap the retries (2.5 against 1.0 attempts per request, the measured storm, mean of 3 seeds), refuse or cheapen (`after` preset: 0 failed, 336 by the fallback); the last step labels where each defence acts (the old chain's text). Layout schematic, said so.
  - Fig. 2 `stg-dl` (4 steps) replaces the 2D deadline chain: a glass column of time left over each hop (10 s, 7 s spent, 3 s left, expired; illustrative, as before) and the measured useful work with and without skipping expired work (15.9% and 22.4%, MEAS mean). Its old caption became steps 3 and 4.
  - Fig. 3 `stg-amp` (4 steps) replaces the 2D amplification chain: one stream per attempt, 3, 9 and 27, a bar per layer, then retries at one layer. Counts are arithmetic.
  - Fig. 4 `stg-storm` (7 steps, new): the measured runs (seed 1), one policy per step, as a bar field of HTTP attempts per second (answered share green) under a glass plane at 160 a second (40 in the slowdown), with the load generator, queue and 4 slots replaying the second shown. The old "What it shows" paragraph became the steps. The 2D chart (any policy, any seed) and the table stay beside and under it.
  - Fig. 5 `stg-brk` (5 steps) replaces the 2D state machine: closed, a window of the last 20 outcomes filling, open with the fallback, half-open trials, closed again, on the engine's `after` run (315 refused, 336 by the fallback, open 6.0 s, 0 failed); resilience4j's defaults (the old figure's numbers) are in the steps.
  - Fig. 6 `stg-bulk` (5 steps, new): bulkheads. The before design's 20 workers as one pool, then as two pools of 10. New engine presets `bulk_msg` and `bulk_hist` (each pool run on its own at 50 a second) were added to `22_js_engine.js` and `recompute.py`; `check_engine.mjs` now compares 22,043 numbers, 0 differences. Results: 175 history loads fail with one pool, 0 of 2,053 with two; the provider pool still fails 242.
- **The before/after animation** (section 8) had 16 one-second steps; it is now six explained stretches (the long-replay rule), each stretch playing its seconds, with two step lists `sx-ba-before` and `sx-ba-after` written from the old captions (the caption box is gone; the counters stay). The mode buttons swap the list and replay.
- **Splits**: the idea (Fig. 1); 1 (nines table and chain); 2 (metastable loop); 3 timeouts (measured latency); deadlines (Fig. 2); 4 retries (Fig. 3); backoff and jitter (the jitter toggle); 5 (Fig. 4; then the measured chart beside the limits block); 7 (Fig. 5); 8 bulkheads (Fig. 6); shedding (goodput curve); before and after (the animation); 9 (rate limiter card); 10 (probe figure); 11 (waves); 12 burn rate (the incident card); 14 (streaming timeouts). Full width: You need and terms, retry budgets and hedging, the measured table, 6 idempotency, degradation (its ladder is an HTML row), the SLI definitions and table, 13 incidents, 15 chaos, every closed block, the Resilience lab tab (a reader-driven tool) and Further reading.
- **Kept 2D**: nines table, chain product, metastable loop, latency histogram, jitter, the measured chart and table, goodput, the before/after time series, rate limiters, probes, waves, burn-rate card, streaming timeouts (curves, bars on an axis, tables and small flow diagrams that read flat). No real image: nothing physical teaches here.
- **Checks**: `check_stages.mjs` (new; problems 0); `check_ui.mjs`: its "the before/after animation does not move by itself" assertion was removed. `shot_figs.mjs` no longer lists the four figures that became stages.
- **Ledger** (problems 0): units 95, 136, 157 and 160 re-keyed to their reworded sentences.
- **Length**: Reading core 33.5 to 40.5 min (7,714 to 9,312 words), closed 8.3 unchanged, Resilience lab 3.1 and Further reading 3.7 unchanged. The growth is the step lists: about 335 words are the before/after captions that script drew before (invisible to the audit), 143 of them in the After mode seen only by choosing it; the other six step lists (about 1,430 words) carry what the four replaced figures and the old "What it shows" paragraph said and walk through the hero, the storm, the breaker and the new bulkhead run. Nothing knowledge-bearing was cut. Visuals counted by the audit in Reading: 12 to 17.

## The 2026-10-24 rebuild to the teaching contract
**What changed and why.**
- **Top**: the core idea in one sentence, a hero diagram (where each defence acts on one chat request), "You need" with the owners of neighbouring concepts, and new terms. The old "In one screen" table and "three ideas" box are carried by the hero, the core sentence and the "work added against work removed" paragraph.
- **A visual beside every core idea** (12 new, all drawn at the measured width): dependency chain, metastable loop, measured latency histogram (real data), deadline propagation, retry amplification, jitter before/after (seeded, checked), breaker state machine, goodput against offered load (the verified engine at 13 loads), probe failure to action, rollout waves, streaming timeouts. The Error budget tab moved inline into section 12 (it explains one mechanism); the Resilience lab stays a tab because it is a tool used across sections 3 to 8.
- **New sections the page owns per OWNERS.md and the brief**: 14, LLM calls (529 and 503 overload codes, SDK retries twice by default, errors after a 200 on a stream, first-token and idle timeouts, retries cost quota; sources fetched 2026-10-24) and 15, chaos testing at the level of when it pays (Principles of Chaos Engineering, Chaos Monkey's weekday 9 to 15 default). Blast radius is defined at the top and used in bulkheads and deploys.
- **Depth into closed blocks**: library defaults and code, retry budgets by library, hedging's numbers, the experiment's limits, breaker defaults and Hystrix's history, adaptive limits, Stripe's four limiters, incident roles, severity levels, the starting configuration, the glossary, the 2026-10-04 status-page reading.
- **Links instead of re-teaching**: idempotency keys (Building a backend API; Distributed systems fundamentals section 9), alert rules (Observability's Alert lab), API-surface rate limits (Service APIs), gateway fallbacks (Gateways and routing), serving SLOs (LLM serving in production), testing (Testing and quality).
- **No autoplay**: template `21_js_rd_common.js`; the before/after animation no longer starts on a mode switch; `check_ui.mjs` checks it stays on step 0.
- **Deleted as fat**: the common-mistakes list (every item restated a core section), meta notes, wind-ups, the old tab bar.
- **Images**: none. The page teaches mechanisms; the SRE book's figures are CC BY-NC-ND, outside the allowed licences.

**Length judgement.**
| | Before (audit 2026-10-23) | After (2026-10-24) |
|---|---|---|
| Reading, core (230 wpm, `audit_pages.mjs`) | 45.7 min (10,504 words) | 33.4 min (7,678 words) |
| Reading, closed details | 1.1 min | 8.3 min |
| Other tabs, core | lab 3.1 + error budget 1.9 + further reading 3.4 | lab 3.1 + further reading 3.6 |
| Visuals drawn in Reading | 3 (audit count) | 17 drawn (audit counts 12; five horizontal diagrams are under its 80 px height) |

Why 34 minutes is right: the page owns fifteen mechanisms that each need their number, picture and source (the ledger's core units are needed to understand one of them), and it gained two owned sections (LLM calls, chaos testing). What made the old page long (library tables, code, defaults, history, a mistakes list restating the core) is closed or deleted; about a fifth of the core words are figure captions.

**Ledger** (`ledger.json`, `python3 html_utils/ledger.py check`: problems 0): 491 units: core 394, depth 66, fat 31. 475 drafted by `ledger.py init`, keys picked by a matcher and the unmatched 65 reviewed by hand; 7 added for script-rendered tables and figures (keys written into static captions); 9 added for the new LLM and chaos content.
