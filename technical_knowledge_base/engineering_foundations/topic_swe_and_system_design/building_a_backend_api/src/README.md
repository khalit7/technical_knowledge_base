# Building a backend API: source

Lesson 1 of the SWE and system design course (plan `../../src/course.md`, row 1; world `../../src/world`). Page prefix `api`, storage key `api-tab`. Built 2026-10-04, rebuilt 2026-10-24 and 2026-11-07 (history at the end); rebuilt from zero as lesson 1 on 2026-12-20.

## Build and checks
`bash build.sh` runs `code/l1_numbers.py` (every number on the page: tokens `@KEY@` into `out/l1.json`, figure data into `parts/22_js_api_data.js` as `window.API`, both from `lab/out/*.json` and the world's `numbers.json`), then joins `parts/` with the world's `figdata.js` and `world_draw.js` (`WD=../../src/world`) into `../index.html`, fills the tokens and `READING_TIME` (`reading_time.txt`, set from `html_utils/audit_pages.mjs`), and prints any unfilled token, unexpanded link or em dash (check the output: it does not stop the build).
- `sh html_utils/checkpage.sh <page>`; `python3 html_utils/term_order.py <page>` (terms in `terms.json`); `python3 html_utils/ledger.py check <page>`; `node html_utils/verify_layout.mjs <page>`; `node <page>/src/check_page.mjs` (this page's own: every stepper to its end, every closed block opened, 1400 px light and 390 px dark, no errors, no NaN, no sideways scroll, no unfilled token).

## Files
- `parts/`: `01_head.html`, `02_split.html`, `05z_errbox.js.html`, `21_js_rd_common.js`, `99_js_tabs.js` (skill templates as lesson 5 uses them; tab key `api-tab`); `10_header.html`; `20_read_a.html` (styles, nav, the opening) to `20_read_h.html` (sections 1 to 8: b routes, c concurrency, d event loop and blocking, e workers, f streaming, g containers, h shutdown), `20_read_z.html` (summary); `22_js_api_data.js` (generated); `25_js_api_figs.js` (every Reading figure, drawn with the world's `SWWD` where it has a drawing: the system diagram, request timelines); `30_tab_adv_a.html` (A1 to A10); `39_tab_more.html`.
- `lab/`: `conc_app.py` (the lab server: a 100 ms wait written five ways, the real model call two ways, about 5 ms of Python, the whole-reply route), `lab.yaml` (the compose stack: the stub on cores 10 and 11, the server on 12 to 15 or fewer, 1 GiB), `run_lab.py` (every run, through the world's harness and docker lock: parts conc, probe, thrcap, stubdirect, cpu, stream, shutdown, container, capture), `runs.sh` (parts in sequence, niced; run detached: `nohup sh runs.sh <parts> > log`), `out/*.json` (results, with setup, machine, date and the app's hash).
- `code/l1_numbers.py`; `terms.json`; `lesson_plan.md`; `ledger.json`; `viz_ideas.md`; `reading_time.txt`.
- Kept as provenance of the earlier page: `service/` and `inputs/` (the 2026-10-04 demo and the 2026-10-24 laptop experiments; their numbers no longer appear except where Advanced says so), `handoff_code_design.md`.

## Final polish, after review round 6 (2026-12-21)
Reports: `review/coldread_r6.md`, `review/checker_r6.md`, `review/expert_r6.md` (paths scrubbed); the expert's `probe_reset.py` is in `review/expert_scripts/r6/`. Sections 4 and 8 scored 3.
- **Section 2's aside (the expert's error):** Little's law gives the whole time in the server. The aside now reads 399.7 a second, 200 / 399.7 = 500.4 ms: about 400 ms waiting for a thread, then 100 ms holding one.
- **Section 4:**
  - The health-check table now shows repeat 1 (453 ms, 6,937 ms), the repeat the text and figure use. The `PR_*` tokens are read from repeat 1.
  - The main line is one plain sentence (up to about 7 s). The aside holds the eight times, the three repeats' p50s and maxima, and the unexplained fast second and third checks.
  - "Path operation functions" glossed.
- **Section 8:**
  - The reset is explained in the main line. Tested by the expert (Docker 29.1.3): docker-proxy accepts on the host port, then fails to connect inward. The killed container was gone at 1.17 s, before the 1.30 s message, so it got a refusal (checked in shutdown.json). A6 now says tested.
  - The first two variants are marked with the image's 30 s bound, in the step list and the table.
  - It now says every run replaced the image's CMD.
- **Section 3:** "likely its pool bookkeeping" in the main line, plus that v3 (defined) must be load tested at its target rate. The aside says "on average" for the 1,400 in flight.
- **Section 5:** the 40 ms is on an otherwise idle connection; under load it cost throughput (529 against 740). The table's worker rows have the setting on.
- **Section 7:** limits are set when the container is started, not stored in the image.
- **Small items:**
  - The opening's span starts at the start of sending (`summarize_open`: span from t0).
  - `need_user` named beside `hmac.compare_digest`.
  - The conc setup label now says the call_ variants ran 5 s (`run_lab.py` and both JSONs).

Checks: checkpage fail=0; term_order 0; ledger 0; `check_page.mjs` 0; verify_layout 3 (file:// only); privacy 0. Reading 47 min plus 12 (core 10,790 words, closed 2,846; Advanced 5,462, 24 min).

## Review round 5 (2026-12-21)
Reports: `review/coldread_r5.md`, `review/checker_r5.md`, `review/expert_r5.md` (paths scrubbed). Sections 3 and 5 scored 3.

- **Section 3 (the lead's final decision):** one main-line sentence, with about 100 a second against the threads' 385. Everything else is in the aside "The real call to the model":
  - the lab pool had no limit (`max_connections=None`);
  - about 1,400 calls in flight (97.3 x 14.3 s);
  - the likely cause, httpcore 1.0.9's pool bookkeeping (version checked in the image), marked "likely, not profiled";
  - like with like: outside Docker httpx 126 against aiohttp 583; inside Docker httpx 97.3;
  - v3's shared client (1,000 connections) and "load test", both defined.
- **Section 1 (the expert's error):** the broken pydantic sentence is rewritten as two sentences. `ge` and `le` explained. Why the token is signed although the user is looked up.
- **Section 2's aside:** the 200-user runs from thrcap.json: threads 400 a second, p50 501 ms (Little: 200 / 399.7 = 500.4 ms); the loop 1,965 a second, p50 101.5 ms.
- **Section 5 split:**
  - Main line: cores as places, 740 against 192 (about 3.9x), the 40 ms in one sentence, and the rule (one process per core; each worker holds its own memory).
  - New asides: one on Little's law and the threads' p99; one on the four one-thread workers.
- **Who sends `def` handlers to the pool:** FastAPI, through Starlette's `run_in_threadpool` and AnyIO (checked in fastapi/routing.py and starlette/concurrency.py). Section 2's step, the caption and the drawing now agree with section 4.
- **Section 4:** copy and load balancer defined.
- **Section 4, declined:** the second and third health checks "arrived when no blocking request was queued" is not what probe.json shows. The blocking requests ran back to back from 1.8 ms. The page now gives the expert's count (no blocking handler ran while they waited) and says why was not worked out.
- Section 5: listening socket and "accepts" defined.
- Section 7: the Debian layer has no kernel; "Docker's build cache".
- Section 8: deploy defined, and the exit code is "the number Docker reports" (128 + n for a signal).

Checks: checkpage fail=0; term_order 0; ledger 0 (two keys re-keyed); `check_page.mjs` 0; verify_layout 3 (file:// only); privacy 0. Reading 46 min plus 12 (core 10,675 words, closed 2,737; Advanced 5,422, 24 min).

## Review round 4 (2026-12-21)
Reports: `review/coldread_r4.md`, `review/checker_r4.md`, `review/expert_r4.md` (paths scrubbed). The expert found no errors. A fresh reader scored sections 3, 4 and 8 at 3. Fixes replace text where they can:
- **Section 3:** the client result now has its cause (httpx's pool with hundreds of calls in flight, 97 a second; aiohttp 583 in the expert review). It also says what this means for the app: v3 uses one shared httpx client, `max_connections=1000` (checked in `v3/chatapp/model_client.py`), so that client needs its own load test.
- **Section 4:**
  - The "cannot even read" sentence was replaced by the pass model in one sentence.
  - A clause on why the finished rate sits near 50. Checked in probe.json: 507 sent, span 10.1 s, so 50.2. The conc run gives 49.0.
- **Section 8:**
  - Refusal and reset are defined in the run paragraph; A6 keeps only the guess.
  - Exit code is defined there. SIGTERM and SIGKILL were already defined at the section's start. The 128 + 9 note is shortened.
  - The new message at 1.3 s is said to test traffic not stopped first.
- **Summary:**
  - "Answered every one of 600 a second (593 by the lesson's measure ...)". Checked: 5,996 answers over a 10.1 s span.
  - Declined: the checker's "only 391 was measured". thrcap measured 400 with 200 users (399.7). The row now says 391 with 40 users and 400 with 200.
- **Smaller clauses:**
  - How a pydantic model attaches to a route (v1's `send_message` signature added to the snippet).
  - `uvicorn app:app` decoded.
  - Swap, pages and kernel defined.
  - Proxy, Kubernetes, downstream service and database driver, a clause each.
  - Workers share the parent's listening socket (checked in uvicorn 0.37: `main.py` binds, `Multiprocess(..., sockets=[sock])`).
- **The threads' p99:** the 224 to 258 ms range across repeats is given. The GIL's 5 ms switch interval (`sys.getswitchinterval()` 0.005) is offered in the GIL aside as a likely, unmeasured cause.
- **Ledger:** two lesson-2 keys re-keyed (lesson 2 reworded).

Checks: checkpage fail=0; term_order 0; ledger 0; `check_page.mjs` 0; verify_layout 3 (file:// only); privacy 0. Reading 47 min plus 10 (core 10,720 words, closed 2,409; Advanced 5,362, 23 min).

## Review round 3 (2026-12-21)
Reports: `review/coldread_r3.md`, `review/checker_r3.md`, `review/expert_r3.md` (paths scrubbed); the expert's `poll_batches.py` is in `review/expert_scripts/r3/`. Every section scored 4. Only the listed items were fixed, a clause each.

- **Section 4's aside (the expert's error).** asyncio's `_run_once` checks its sockets once per pass, then runs every task that was ready (checked in Python 3.12's base_events.py; the app installs no uvloop). So N sleeping requests let about 5N arrive before the next check. The expert counted 1, 5, 33 and 168 handlers between checks.
- Section 4: who polls a health check, and what failing it does.
- Opening: "without cutting the requests it has started". Section 8: a drain finishes only what is inside, and a new request is turned away (reset in all three graceful runs), so stop traffic, then drain.
- Summary: 593 of 600 a second, and the loop is only as concurrent as the library it awaits.
- Section 5: the threads' worse p99 (235 against 170 ms, from cpu.json), its cause stated as not measured. The 40 ms stays one sentence.
- Section 6: `r`, `aiter_lines` and `async for` named, and `event: done` as a named SSE event type. Section 7: lock file defined.
- Opening setup sentence split in two. Section 8: "the same 30 s as the image".
- `nagle` rerun on 2026-12-21 under the lock. It now records `ulimit -n` read inside both containers (65536); the numbers are unchanged within noise (two workers 41.6 ms, was 41.0). A10 says so.
- Ledger: four keys re-keyed (lesson 2 had reworded one sentence).

Checks: checkpage fail=0; term_order 0; ledger 0; `check_page.mjs` 0; verify_layout 3 (file:// only); privacy 0. Reading time 45 min plus 10 (core 10,398 words, closed 2,353; Advanced 5,387, 23 min).

## Review round 2 (2026-12-21)
Reports: `review/coldread_r2.md`, `review/checker_r2.md`, `review/expert_r2.md` (paths scrubbed); the expert's scripts are in `review/expert_scripts/r2/`. Sections 2, 4, 5 and 7 scored 3: round 1 had put measurement detail into the main lines. No Docker runs were needed this round.

Errors fixed:
- **Section 4.** "About 4 sleeping requests" was wrong. The check waits behind every request the loop has read but not yet run, a line that grows. The text now quotes probe.json's first repeat (101 ms rising to 6.9 s), the slowest check (13.2 s, in repeat 3), and that only 8 or 9 checks were sent. An aside gives the mechanism, with the expert's counts (0, 23, 62, 211 handlers; 362 tasks).
- **Section 7.** The caption said "only the top layer"; it now matches the text (the COPY layers from the changed one onwards).

Detours moved into closed asides:
- Section 1: the unbounded `limit` and the non-ASCII token.
- Section 2: the 300 a second and 40-user results.
- Section 3: the httpx caveat. One main-line sentence stays, and the stub is now defined.
- Section 5: TCP_NODELAY (one main-line sentence remains). The uneven spread is one sentence about connections; its arithmetic is in A4.
- Section 6: the unmeasured 6.7 ms.
- Section 7: the line-by-line Dockerfile aside. It covers WORKDIR, ENV, EXPOSE, `--require-hashes`, `--host` (network interface and forwarded port defined), the layer sizes, the containerd note and the `docker run` time.
- Section 8: refusal against reset and the proxy, now in A6 with "here"; the image's 30 s bound.

Added:
- Section 2's server paragraph is now six one-sentence steps, with process, thread and socket defined.
- Section 1: network port defined, `async def` in a clause, the token not encrypted, OWASP "leading risks".
- Signal is defined in section 7. The intro says requests are timed until their answer, after sending ends.
- Section 8:
  - The shell ignores SIGTERM because, as PID 1 with no handler, the kernel applies no default action.
  - The world image's `--timeout-graceful-shutdown 30` is named as breaking the bound rule. The first two shutdown runs used it, which is why the long replies met SIGKILL.
- The open-file aside now says asyncio stops accepting for 1 s at a time and logs each failure (checked in Python 3.12's `_accept_connection`, ACCEPT_RETRY_DELAY 1).
- A10 now gives the run dates, says which runs predate the raised limit, and why they stand.
- "roughly 188" became "about 188" (1 / 0.00531 s).
- The captured SSE stream now uses real newlines, so text exports keep the blank lines. On the page they were already there.

Checks:
- checkpage fail=0; term_order 0 (three new terms: network port, socket, signal); ledger 0 (three units re-keyed).
- `check_page.mjs` 0; verify_layout 3 (the file:// fetches); privacy 0.
- Reading 44 min plus 10 (core 10,222 words, closed 2,329; Advanced 5,373, 23 min).

## Review round 1 (2026-12-20)
Reports: `review/coldread_r1.md`, `review/checker_r1.md`, `review/expert_r1.md` (paths scrubbed). Most sections scored 4; sections 7 and 8 scored 3.

Two lab faults, both found by the expert review and both confirmed here before rerunning:
- **TCP_NODELAY under `--workers`.** uvicorn 0.37's `bind_socket` makes the socket as `socket.socket(family=...)`. That gives proto 0, so asyncio's `_set_nodelay`, which requires `proto == IPPROTO_TCP`, never sets TCP_NODELAY. Nagle's algorithm plus the client's delayed ACK then adds about 40 ms per answer.
  - Run `nagle`: one process 0.14 ms; `--workers 2` and `--workers 4` 41.0 ms; either with TCP_NODELAY 0.14 ms.
  - `conc_app.py` now sets the option when `NODELAY=1`, and every worker run sets it. The `*_nagle` variants keep the old behaviour, for comparison.
- **Open-file limit.** Docker gave the container `ulimit -n` 1,024 (checked in the image: 1024; the host has 1,048,576). `lab.yaml` now sets `ulimits: nofile: 65536` on the app and on the stub.
- **Rerun, all with the raised limit:** `nagle`, `conc`, `cpu` and `thrcap`. The `call_*` variants ran again after the stub's limit was raised too (`conc:call_threads,call_async`, merged into `conc.json`). Their numbers barely moved: the loop went from 94 to 97, so the stub's limit was not the cause. The first results are kept as `lab/out/*_r0_nofile1024.json`.
- **Not rerun:** `probe`, `stream`, `shutdown`, `container`, `capture` and `stubdirect`. They are one-at-a-time runs, or 50 a second, or the stub alone, so they hold far fewer than 1,024 connections.

Numbers that changed:
- Threads at 600/s: 210 became 393 a second. Offload at 600/s: 215 became 394.
- The real call at 600/s: the loop 47 became 97 a second (repeats 86 to 122), with no failures now. Threads 277 became 385.
- Four CPU workers: 532 (2.8x one process) became 740 (3.9x). The split across workers is now even, and one request alone takes 5.3 ms, not 46.
- Four one-thread workers: 29.7 became 32.8 a second. Below 40 because of the uneven connection split: the busiest worker had 154 of 494 requests, 15.4 s at its 10 a second, against a 15.5 s span.
- Four async workers at 600/s: p99 143 became 103 ms. The 143 ms comes back at 50/s without the option.
- thrcap is unchanged within noise: 391 and 400 for 40 and 200 users, 294 at 300/s open.

Text fixes:
- Section 1: query parameters and `Header(None)`. The unbounded `limit`, with the `Query(20, ge=1, le=100)` fix. The 4xx and retry wording (429 and 408). The token check: no stored list, but a user lookup. The non-ASCII token that gives a 500.
- Section 2: how the server is built, with a new drawing `api-srvfig`. AnyIO's pool as a limit of 40. The 210/s aside now names the open-file limit.
- Section 3: the real-client caveat.
- Section 4: why the health check waits behind about 4 requests (the mechanism, not the count per pass, is stated).
- Section 5:
  - The per-process data warning for v1.
  - The p50 as queueing: Little's law, 32 / 192 a second = 167 ms.
  - The uneven split behind 32.8.
  - A 40 ms aside.
- Section 6: OpenAI's format explained before the code. v3 introduced. Anthropic's event list marked "for example", with the full list.
- Section 7:
  - The whole Dockerfile, so CMD (v3) and the schema/seed COPY are shown.
  - `--require-hashes` and `--host 0.0.0.0` in a clause each.
  - The layers: unpacked 88 + 46.2 + 61.5 MB + 148 kB in 5 COPY layers, about 196 MB; base about 134 MB. The 256 MB of `docker image ls` is the containerd store's disk usage, which adds the 60.2 MB compressed copy (`lab/out/image_size.json`).
  - Swap, then the OOM killer, which kills a process, not necessarily the container.
- Section 8:
  - Listening socket, refusal against reset, and Docker's port forwarding defined. The port-forwarding guess moved to A6.
  - 137 = 128 + 9 with the convention. 143 and init defined.
  - The warning box now says the exit code shows who ended the process, not whether replies survived: the bounded drain exited 0 after cutting every reply.
  - Pod, readiness and load balancer defined.
  - No new figure for the shutdown variants: the `sx-api-shut` stepper already draws five of them as timelines, and the table lists all six (the single-command shell is in the table and the text only).
- A6: one graceful-shutdown timeout bounds both waits.
- Opening: the p99 said in words.
- The expert's scripts are kept in `review/expert_scripts/` (scrubbed): the source of the numbers quoted from the review.
- Section 4's "why about 4 requests" is labelled as reasoned, not measured. Section 5 shows 494 / 15.5 s = 31.9 for the first repeat, beside the 32.8 median. Lesson 5 linked on the opening's Poisson clause, and the open loop defined there.
- Lesson 2 linked by relative path (`../database_behind_a_service/`): it has no Notion id yet. Switch to `n:` once it has one.

Checks after the round:
- checkpage fail=0, em dashes 0.
- term_order 0 problems.
- `check_page.mjs` problems 0 (now also shoots `api-srvfig`).
- verify_layout: 3 problems, the same file:// kb_index.json fetch errors as before.
- ledger: 0 problems. 25 lesson-2-owned units were re-keyed to lesson 2's wording. Unit 1155 (cursor paging) moved to Service APIs, which teaches paging; lesson 2 does not.
- Privacy grep: 0 hits (both lists; 4 private patterns read).
- Reading time 46 min plus 7 (Advanced 23), from audit_pages: core 10,549 words, closed 1,600, Advanced 5,181.

## Rebuilt as lesson 1 (2026-12-16 course), 2026-12-20
- **Why**: the course plan (approved 2026-12-20) makes this page lesson 1, taught from zero on the course's running world. The old page served an expert reader, measured on a laptop over loopback, and carried the data layer.
- **Measured before**: Reading 32 min core plus 5 closed, Further reading 3 (`html_utils/audit_pages.mjs`).
- **Runs** (all 2026-12-20, CPU only, Docker under the course lock, `docker compose down -v` after every repeat; 3 repeats unless said): conc (one at a time, threads, async, async with a blocking call, async with the call offloaded, four workers of each kind, the real call two ways; 50 and 600 a second, open loop, 10 s), probe (health check every 200 ms), thrcap (300 a second; closed loops of 40 and 200), stubdirect, cpu (32 users, 5 ms of Python), stream, shutdown (six variants), container (layers; five timed starts), capture (v1's exchanges). About 40 minutes of runs in all.
- **What moved where**: the data layer (pools and their arithmetic, never holding a connection across the model call, one transaction per unit of work, the stuck key's transaction side, N+1, parameters against SQL injection, async drivers) to lesson 2, The database behind a service (its ledger units are labelled owned by that page; 8 of them wait for keys that page does not show yet). ASGI, middleware order and dependencies, validation depth and JSON's rules, the OWASP list and secrets, background work, health checks and lifespan, the stop sequence, the production handler and the stuck key, the checklist before real users: Advanced A1 to A9. The old laptop measurements were replaced by this lesson's runs; where a behaviour is still described from them (middleware order, settings precedence), A1 and A3 say so. The old one-line webhook summary's "52 minutes" is corrected to Stripe's 5 minutes (A10).
- **Visuals**: the world's system diagram (opening, summary); one request's stages with their early answers (section 1); a stepper of the first ten requests, one thread against forty (section 2, list `sx-api-conc`); the event loop's turns (section 3, drawn from the rule, labelled); health-check latency during three runs (section 4); requests a second with CPU work (section 5); streamed against whole (section 6); image layers (section 7); a stepper over the stop variants (section 8, list `sx-api-shut`). The old 3D stages were not carried over: none showed depth that carried information for this lesson.
- **Conventions**: named headings with a definition box first, the core ideas in the opening and summary, "So far ... Next:" recaps, closed "Why" asides, optional checks, figures whose first step states the setup, At scale and In an interview boxes; the holding rule stated once in section 2 and reused.

## History before the course

### 2026-11-07: split layout, five 3D stages, explained and autoplaying animations (the 2026-11-06 rollout)
- **Templates** `02_split.html`, `25_js_s3.js` (renderer v2), `21_js_rd_common.js` and `99_js_tabs.js` (key `api-tab`) copied unchanged; `build.sh` cats `02_split.html` after `01_head.html`. The page's `#t-read .an-ctl` rules no longer reach the stage bars (`:not(.stg-bar)`); `.ba-stick` keeps a stage and the panel under it in view together at 1100 px and wider.
- **Five stages**, each with an `ol.sx` step list on the left and no per-step caption:
  - Fig. 1 `stg-hero` (5 steps) replaces the static service figure; its caption became the steps. Structure only (no timings); the pool's 5 + 10 and the 40 threads are the defaults the page quotes.
  - Fig. 2 `stg-life` (7 steps) replaces the 2D stepper of section 2: the recorded `GET /trace` passes the stage plates, the logged order (`API_DATA.runs.trace.order`) written on each; the step's artefact (ASGI scope, log lines, the code) sits under the stage, set by `onStep`.
  - Fig. 3 `stg-pool` (5 steps) is new: the pool arithmetic of section 5 (5 + 10, 20 pods, 300 and 600 against 100) as bars on plinths, then holding against borrowing twice, labelled a schematic in the step text. The hold and N+1 sliders stay 2D beside their own paragraphs.
  - Fig. 4 `stg-conc` (four modes: 3, 3, 4 and 3 steps) replaces the 50-bar timelines: every request of the recorded run is a ball placed by its recorded send time, executor (the loop, a thread, or its worker) and answer time, and each step plays one stretch of the run's own clock (the long-replay rule, case a). With plain `def`, the ten second-wave requests are drawn waiting for a thread until 500 ms before their answer: inferred from the answer times, and said so in the step. The four-on-one-scale summary stays under the stage in 2D. The "What the bars show" bullets became the four step lists.
  - Fig. 5 `stg-shut` (two modes: 6 and 5 steps) replaces the 12- and 11-event lane stepper (grouped into explained stretches); the paragraph after the old card became the steps. The idle keep-alive connection is drawn closing at "Shutting down" (uvicorn's `Server.shutdown` asks every connection to close then; the run records only the failed request on it), said in the scene's header comment.
- **2D animations with step lists**: the handler stepper (`sx-llm`, its captions moved into the list; the small service figure became a one-line stage label above the code) and the stream replay (`sx-sse`, its per-step caption dropped; the arrival times are in the list).
- **Splits**: the idea (Fig. 1), 2 (Fig. 2), 3 (validation before and after), 4 (the onion), 5 (Fig. 3; the hold slider; the N+1 slider), 6 (Fig. 4 and the summary), 7 (the settings ladder), 8 (the background-work timeline), 9's "What a stop actually looks like" (Fig. 5), 10 (the handler code; the stream). Full width: 1's table and timing, the exchanges block, 4's table and object authorisation, 5's transaction and correction, 6's "So which shape?" table and deployment, 8's table, 9's health boxes, lifespan and checklist, 10's production list, 11 and every closed block.
- **Kept 2D**: the onion, the validation bodies, both sliders, the settings ladder, the background timeline, the summary bars, tables and code (flat by nature or one number on an axis). No real image (nothing physical to show).
- **Checks**: `check_stages.mjs` (new); `check_page.mjs`'s never-autoplay assertion became "nothing moves under reduced motion", and its prose check reads `textContent` so step lists of modes not on screen count.
- **Ledger**: 528 units (core 96, depth 50, owned 252, fat 130): unit 116 re-keyed ("One blocking call in an async handler", now step 3 of Fig. 4's blocking mode); 8 units added for the recorded values now in step lists (middleware order, the pool arithmetic, the thread waves, the worker bursts, the await range, both shutdown totals, the stream's arrival times).
- **Length**: Reading core 27.7 to 34.2 min (6,380 to 7,864 words), closed 5.4 unchanged, Further reading 2.8 unchanged. The growth is the step lists, which carry what the old script-drawn captions said (the audit did not count those) plus the four section 6 bullets and section 9's run paragraph they replaced; about 470 of the words sit in modes the reader sees only by choosing them (three handler styles and the 1 s timeout), so one mode per figure reads in about 32 minutes. Nothing knowledge-bearing was cut; the section 2 recap paragraph was condensed to its one new rule.

### The 2026-10-24 rebuild: what changed and why
The page used to teach the whole API surface from zero (HTTP, JSON, REST, errors, pagination, idempotency, auth, rate limits, webhooks, SSE, versioning, OpenAPI, gRPC). The protocol pages rebuilt on 2026-10-24 now own those: Service APIs (errors, pagination with this page's Postgres measurement, idempotency keys, rate limits, webhooks, versioning, OpenAPI, gRPC), HTTP, Auth, Streaming and real-time. This page became the owner of **the service behind the contract**, as the brief set out:
- **Top**: the core idea in one sentence (every request runs one pipeline inside one worker process; keep each stage bounded), a hero figure of that pipeline with what the handler borrows and the process's own life, "You need", new terms, and a closed one-line-per-subject table of what moved where (with the key fact and link for each).
- **New core sections, each with its visual inline**: the request lifecycle (stepper over a recorded request: real ASGI scope, measured middleware order), middleware against dependencies against handler (static onion from the recorded order; table), authorising the object in the query (kept, OWASP API1), the data layer (pool arithmetic from Running Postgres; a before/after slider for holding a connection across the model call, Little's law, reproducing Capacity planning's 11,570 by construction; N+1 before/after with four round-trip presets from Query planning and the root), async against threads against workers (measured: 50 requests x 500 ms in four styles; blocking in `async def` made every request wait 25.4 s, the 40-thread pool shows as a second wave, four workers split 20/14/9/7), configuration and secrets (measured pydantic-settings precedence, the missing-setting error, `SecretStr`), background work (measured inline 506.3 ms against BackgroundTasks 4.2 ms; table against a queue), health checks and graceful shutdown (recorded SIGTERM stepper: new connection refused, idle keep-alive closed, slow request finished, background job awaited, lifespan shutdown, exit at 3,426 ms; with a 1 s timeout both cancelled), and the LLM endpoint end to end (stepper over the real handler code with the production additions, plus the captured stream replay).
- **Kept from the old page**: validation (with the before/after of FastAPI's default against problem details), the framework timing, the transaction in the handler and the stuck-key correction, BOLA, disconnect detection, the production checklist (shortened to what other sections do not cover), mistakes that teach something new, JSON rules, corrections (closed).
- **Removed visuals**: the HTTP anatomy widget (HTTP owns the message), the pagination bars and drift animation (Service APIs owns pagination and carries the measurement), the idempotency animation, the JWT verifier and webhook verifier (Service APIs, Auth and Streaming own them), the dated-versions widget and the Breaking or not? quiz tab (Service APIs owns versioning; the contract also rules out quizzes). The Wire lab tab became a closed block inside section 2 (it is the demo's reference data, not a tool used across the page).
- **No autoplay** (until 2026-11-07, when the rollout made every animation play once in view): `21_js_rd_common.js` and `99_js_tabs.js` were the skill templates of the time.
- **Title**: kept as in `pages.json`, which no longer describes the page; a new title is proposed in the report.

### Length judgement
| | Before (audit 2026-10-23) | After (2026-10-24) |
|---|---|---|
| Reading, core (230 words a minute) | 50 min | 27 min |
| Reading, closed details | 1 min | 8 min |
| Other tabs (Wire lab, Breaking or not?) | 5 min | 0 (tabs removed; exchanges in a closed block) |
| Further reading | 3 min | 3 min |
| Visuals drawn inline in Reading (audit count, svg/canvas/img) | 0 | 11 |

Why 27 minutes is right: the page now teaches nine service mechanisms (lifecycle, validation, middleware and dependencies, object authorisation, the data layer, concurrency shape, configuration, background work, shutdown and health) and a worked endpoint that ties them together, most of them with a measurement made for this page; the old 50 minutes was mostly API-contract material that four protocol pages now own with their own measurements. About a fifth of the core words are step captions and figure captions. The closed blocks hold the exchanges reference, mistakes, JSON rules, contract details not yet on Service APIs, and the corrections.

### Knowledge ledger (`ledger.json`, `python3 html_utils/ledger.py check`: problems 0)
520 units: core 88, depth 72, owned 230 (Service APIs 149, Auth 41, HTTP 20, Streaming and real-time 20), fat 130. 514 were drafted from the old page by `ledger.py init`; 6 were added by hand for knowledge the old page drew only by script (the quiz, the idempotency and drift animations, the JWT and webhook widgets). Fat units carry a `note`: the old title, nav and reading-time lines, headings and one-screen summary lines restated by the owner pages, definitions the reader already has, pointers to removed tabs and widgets, the glossary (terms now defined at the top or on their owners), one unverified OpenAI error shape. About twenty contract units that the owner pages do not carry yet (Hyrum's law, reason phrases, PUT against PATCH, about:blank, Stripe-Should-Retry, the end-of-list rule, filters in the cursor, keyset corners, atomic phases, OpenAPI 3.2) stay here as depth in the block "Contract details kept here until Service APIs and HTTP carry them".

### Departures from the page-kind shape, and why
- **The title no longer matches the content**; `pages.json` is the lead's to change.
- **Two measured runs on loopback**, not a real deployment: the shutdown run uses uvicorn's own signal handling, not Kubernetes; the preStop advice is from the Kubernetes docs, not measured. The four-worker split (20/14/9/7) is how macOS handed out connections on this laptop; Linux may spread them differently.
- **The section 5 visuals are derived, not measured here**: they reuse Capacity planning's 1,157 requests a second and 1 ms per borrow, Query planning's 0.056 ms round trip and 1.42 against 0.22 ms, and the root's round-trip presets, so the numbers agree with those pages by construction.

2026-10-26 (final follow-up sweep): the closed block "Contract details kept here until Service APIs and HTTP carry them" is gone: Service APIs (sections 2 to 4) and HTTP (section 2) now carry those units, and one sentence links them; the demo's hex-encoded cursor stays here, and "JSON has no date type" moved into this page's JSON rules block. Ledger units 46, 80, 136 to 138, 140, 141, 151, 157, 179, 189, 198, 201, 202, 206, 246 to 250, 386 and 511 relabelled `owned:`.

### 2026-11-19: 3D stages judged against "When 3D earns its place"
- Fig. 2 (one request, stage by stage): 3D stage `stg-life` redrawn flat as `rd-life-card` (`34_js_life.js`, RD.anim, same 7 steps, the artefact panel under it unchanged): the stages top to bottom, the request down the left, the response back up the right, the logged order as tags. Why: a pipeline reads the same flat (the onion of section 4 owns the nesting).
- `src/check_stages.mjs` still names the removed stage ids; the converted figures are checked by `html_utils/checkpage.sh` and `verify_layout.mjs` until it is updated.
