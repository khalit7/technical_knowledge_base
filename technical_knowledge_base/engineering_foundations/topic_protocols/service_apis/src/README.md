# Source of "Designing an API" (until 2026-12-26: Service APIs)

## Rebuilt as lesson 11 of the protocols course (2026-12-26)

The plan is `lesson_plan.md`; the course's network is `../../src/world/`.

- **Tabs**: Reading is new, 33 min plus 6 in closed boxes. Advanced is the older Reading, whole, with its ids and section numbers, 53 min plus 16. Further reading. Before: Reading 52 min plus 16.
- **Runs**: `NAME=proto-l11-1 sh lesson11/run.sh` starts one container without a network and runs `lesson11/measure.py` (about five minutes; names of functions as arguments run only those); `S=box.py sh lesson11/run.sh` records the live box (399 rows of up to three steps). Outputs: `lesson11/out/`. `lesson11/world11.py` puts `lesson11/service.py`, the chat service with the lesson's design, into the course's network without changing it.
- **What is set by hand in the runs**: the answer to the first purchase leaves 3 s late (`late`), the work takes 2 or 2.5 s (`work`), the clock jumps by 25 hours (`/later`), the model needs 70 s, two questions per minute, five changes of the API (`change`). The page says so.
- **Scripts printed on the page**: `buy_naive.py`, `buy.py`, `preview.py`, `all_chats.py`, `job.py`, `three_questions.py`, `program.py`, `check_first.py`, `thin.py`, and `openapi.json`, which the service itself hands out. `job_strict.py` is the second program of section 8.
- **Three LLM APIs**: no call was made. Requests and the form of the answers were read in the three documentations on 26 December 2026 (links at the end of the lesson); `thin.py` carries shortened answers in that form.
- **Outputs are cut** by `fill.py` (six headers, HTML error pages); the opening says so. `SHOW=1 python3 -B lesson11/fill.py` prints them all.
- **Build**: `bash build.sh`. `lesson11/fill.py` writes `parts/40_js_h11_data.js` and fills `@@OUT name@@` and `@@CODE file@@`. The reading time in `parts/10_header.html` is written by hand after `audit_pages`.
- **After round 1 (26 December 2026)**: the life of a key's line in order (working, then credits and answer in one step), as `service.py` does it; `buy.py` goes on after 502, 503, 504 (run `down` in `with_key.json`); 409 and 422 in `openapi.json`; a mark whose entry is deleted (`held` in `pages.json`); a question to a model that is switched off is answered with 502, not with an empty 200; quotes in Advanced 2, 4, 5, 13, 15, 17 brought up to date.
- **Last corrections (26 December 2026)**: when a "working" line may lapse; `buy.py` catches `httpx.TransportError` (run `refused` in `with_key.json`: the first try finds no proxy).
- **Checks**: `lesson11/check_numbers.py` (text against runs), `node lesson11/check_lesson.mjs [folder]` (figures, animations, and the box against the 399 rows), `terms.json` (term_order.py), `ledger.json` (506 units: 327 core, 140 depth, 39 fat; 494 to 506 are new, for section 7, which had none); for Advanced `check_embed.py`, `check_stages.mjs`, `check_ui.mjs`.
- **Corrected in Advanced**: RateLimit draft 12 (`a`, `w`), Idempotency-Key draft 09 (active, value in quotes, 400), Stripe's API v2, which A2A bindings carry JSON-RPC, the client balancer's 11/9/10, status 294 in the GraphQL over HTTP draft, storage defaults of OpenAI's APIs, the Anthropic version header, the Endpoint Picker's new home.
- **Ledger units for later lessons**: lesson 12 (gRPC) has 77 to 289, 405 to 421, 453 to 464 and 491 to 492, and parts of the practice units 342 to 404; lesson 14 (webhooks) 473 and 484 and section 6.

The rest of this file describes the older page, now the Advanced tab: files named `20_read*.html` there are `30_tab_adv_*.html` now.


`sh build.sh` writes `../index.html` from `parts/` (same assembler as the HTTP sibling: `{{text|url}}` links, `n:<id>` for Notion, `#t-<tab>` for tab links; every JS part in its own script; error box). Tabs (since 2026-10-24): Reading and Further reading. Since 2026-11-07 the Reading tab uses the split layout with four renderer v2 stages (section below).

| Parts | What |
|---|---|
| `20_read.html` | Reading styles and section nav |
| `20_read_a.html` | top (core idea, hero, you need, new terms), 1 styles compared |
| `20_read_b.html` to `20_read_e.html` | 2 REST done properly, 3 OpenAPI and schema-first, 4 idempotency keys and retries across services, 5 rate limits and quotas, 6 webhooks, 7 LLM provider APIs |
| `20_read_f.html` to `20_read_k.html` | 8 protobuf, 9 gRPC on the wire (the frame stepper), 10 deadlines, 11 status and retries, 12 connections, 13 load balancing (the balancer runs), 14 browsers and the gRPC family, 15 GraphQL, 16 JSON-RPC, 17 choosing plus closed reference blocks (ML serving, debugging, rehearsal) |
| `02_split.html`, `25_js_s3.js` | the split layout and the 3D renderer v2 with `S3.stage` (skill templates, unchanged); `build.sh` cats `02_split.html` after `01_head.html` |
| `21_js_rd_common.js`, `99_js_tabs.js` | the skill templates (`RD.anim` plays once in view; storage key `svcapi-page-tab`) |
| `22_js_data.js` | `window.SA`, generated by `make_data.py` |
| `23_js_read_a.js`, `24_js_read_b.js` | recorded numbers into prose, protobuf widgets, deadline animation, failures, retries, pings, balancing tables, GraphQL, drills |
| `25_js_figs.js` | 2D figures: annotated call, schema fan-out, webhook stepper (`sx-hook`), LLM formats, status codes |
| `31_js_call.js`, `32_js_lb.js` | the frame viewer and the balancer-run timelines: widgets the reader drives (never autoplay; the timelines open on their last frame) |
| `40_js_sc_kit.js` | this page's scene pieces (`window.SAK`): parties, glass plates, envelopes to scale, bars on plinths, mode chips |
| `28_js_seq.js` | `window.SQ`, the shared 2D sequence engine (parties as columns, time down the card, RD.anim with the step list; copied unchanged, 2026-11-19) |
| `41_js_sc_hero.js`, `43_js_sc_dl.js` | Fig. 1 hero (`sq-hero`, a 2D sequence on `SQ`) and Fig. 3 deadlines (`sq-dl`, a 2D time-axis figure on `RD.anim`, using the `SQ` card style); 3D stages until 2026-11-19 |
| `42_js_sc_idem.js`, `44_js_sc_lb.js` | Fig. 2 idempotency, Fig. 4 load balancing (3D stages) |

## Data
Everything measured lives in `raw/` and reaches the page only through `make_data.py` -> `parts/22_js_data.js` (`window.SA`). Prose numbers that vary between runs are written through `data-sa="path"` placeholders filled from that object, so a rerun cannot leave stale text.

| Script (`lab/`) | Records | Raw file |
|---|---|---|
| `llm.proto`, `llm_v2.proto` | the running request as protobuf; v2 and a bad reuse for the evolution runs | |
| `pb_bytes.py` | the request byte by byte (own wire walker), JSON vs protobuf, varints, zigzag, packed, evolution, 1M-float tensor in four formats | `pb.json` |
| `infer_server.py`, `frame_proxy.py`, `frames_run.py` | three gRPC calls through a logging h2c proxy (hyperframe + hpack decode each direction) | `frames.json` |
| `gateway.py`, `deadline_run.py` | client -> gateway -> inference, four propagation modes | `deadline.json` |
| `nginx_lb.conf.in`, `lb_run.py` | L4 (stream) and L7 (grpc_pass) nginx, client policies, scale-up timelines | `lb.json` |
| `status_run.py` | 12 failure cases, retry policy, keepalive GOAWAY, reflection | `status.json` |
| `graphql_run.py` | N+1 with and without a loader, fan-out and static cost, partial failure, over-fetching (toy data) | `graphql.json` |
| `idem_run.py` (2026-11-07, standard library only, port 30550, about 4 s) | a toy front door with SQLite: one lost reply without a key, with a key, a retry while the first runs (409), a key reused for another body (422) | `idem.json` |

Rerun everything: `WORK=<scratch> NGINX=<nginx 1.31 with http_v2 and stream> sh run_all.sh` (about 2 minutes; ports 30500 to 30549 on 127.0.0.1; only its own processes are stopped; no network needed). nginx is the root Failure lab's build (`../../src/fail/README.md`). Versions: Python 3.13, grpcio 1.84.0, protobuf 7.36.2 (upb), graphql-core 3.3.0, h2 4.4.1, hpack 4.2.0, hyperframe 6.1.0, nginx 1.31.6, macOS 27 on an M1 Pro.

## Checks
- `python3 check_embed.py`: the embedded data equals `make_data.data()`; 35 hand-typed prose claims recomputed from `raw/`; the page's varint logic against the library's bytes; every Notion link is in `pages.json`; no secrets, home paths, LAN addresses or private patterns (`../../src/private_patterns.py`).
- `node src/check_stages.mjs [shot dir]` from the repo root (2026-11-07): the four stages and the two 2D animations play when scrolled into view, every mode reaches its last step with one list item per step, the two widgets never move by themselves, nothing redraws off screen or moves under reduced motion; splits two columns at 1400 px and one below 1100; every recorded value in the step lists checked against `window.SA`.
- `node src/check_ui.mjs <out dir>` from the repo root: every control at 390 px dark and 920 px light (reduced motion), every stepper in every mode scrubbed, every frame clicked, the stages' mode chips, nothing moving by itself under reduced motion, no errors, NaN, undefined, missing values or sideways scroll; screenshots of every figure (full and mid-sequence).
- `python3 html_utils/ledger.py check <this folder>`: every unit of the knowledge ledger is on the page.
- `sh html_utils/checkpage.sh <this folder>`.

## Departures from the child-page method
None of substance. The page links rather than repeats: balancing algorithms (Capacity planning), rate-limit algorithms and retry budgets (Reliability engineering), HTTP method semantics, HTTP/2 framing, timeouts and SDK retries (HTTP), streaming transports (Streaming and real-time), tool calls down to tokens (Building a harness), gateway translation and budgets (Gateways and routing), routing across serving replicas (LLM serving in production), the root's Failure lab cases. Since 2026-10-24 REST design is taught here, not on Building a backend API. `viz_ideas.md` lists built and rejected visuals; `inputs/sources.md` lists the primary sources.

## What could not be seen or run
No packet capture (no sudo): the frame proxy sees exactly the bytes the two programs exchanged, not TCP segments. No real GPU or model: the inference service emits fixed tokens on a configured schedule (0.12 s, then every 0.05 s). Envoy was not run (nginx covers L7); KV-cache-aware routing is described from project sources, not measured.

## 2026-11-07: split layout, four 3D stages, explained and autoplaying animations (the 2026-11-06 rollout)
- **Templates** `02_split.html`, `25_js_s3.js` (renderer v2), `21_js_rd_common.js` and `99_js_tabs.js` (key `svcapi-page-tab`) copied; the template's `rd-new` easing rules added to `20_read.html` (this head predates them); `#t-read .an-ctl` rules no longer reach the stage bars.
- **A new recording**: the idempotency stepper was illustrative, so `lab/idem_run.py` (standard library, SQLite, about 4 s) now records the lost reply four ways (`raw/idem.json`, `SA.idem`). The work time (0.3 s), the client's timeout (0.2 s) and the price (10 credits) are the toy's settings and are labelled illustrative; statuses, headers, counts and times are measured. Recorded on Linux with Python 3.12 (the October recordings were on macOS).
- **Four stages**, each with an `ol.sx` step list on the left and no per-step caption:
  - Fig. 1 `stg-hero` (6 steps) replaces the static hero; its caption and the hop labels became the steps. Data: the request's JSON (117 bytes) and gRPC frame (49 + 5) sizes, the L7 balancer's 10 / 10 / 10.
  - Fig. 3 `stg-idem` (modes: no key 5, with a key 5, retry too early 4, key reused 3 steps) replaces the 2D sequence stepper; client, front door, the keys plate and the messages plate, credits as a bar.
  - Fig. 4 `stg-dl` (4 modes x 5 steps) replaces the 25-frame deadline lanes (the long-replay rule: five explained stretches per run); 40 token slots per party fill as tokens are generated, forwarded and received; the A to D bullets under the old card became the four step lists.
  - Fig. 5 `stg-lb` (8 steps) replaces the balancer-placement diagram; the "Two rows surprise people" and "Behind plain L4" paragraphs became steps 1 to 8.
- **2D animations with step lists**: pagination (`sx-pg-0`, `sx-pg-1`, swapped with the mode) and the webhook delivery (`sx-hook`); their script-drawn captions moved into the lists. **Widgets** (long replays, case b): the frame viewer (up to 26 frames) and the four balancer timelines (71 frames; open on the last) never autoplay.
- **Splits**: the idea (Fig. 1), 2 (resources and errors beside the annotated call; pagination beside its stepper), 3 (schema fan-out), 4 (Fig. 3), 5 (rate-limit headers), 6 (webhook stepper), 7 (LLM formats), 8 (varint box and byte strip), 9 (frame viewer beside the four gRPC-specific points), 10 (Fig. 4), 11 (status-code decisions), 12 (the recorded pings), 13 (Fig. 5), 15 (N+1 bars). Full width: section 1's table, versioning, "across services", the LLM table, schema evolution, the REST-against-gRPC table, retries, 13's tables and the run timelines, 14, 16, 17 and every closed block.
- **Kept 2D**: byte layouts, code, headers and tables (flat by nature), the annotated call, the schema fan-out (a one-to-five diagram), the status-code decisions, the pagination lists and the webhook sequence diagram, the N+1 bars and the ping table.
- **Checks**: see below; `check_ui.mjs`'s never-autoplay assertion became "nothing moves under reduced motion" (autoplay is checked by `check_stages.mjs`).
- **Ledger**: 493 units (core 316, depth 138, fat 39): 14 re-keyed (8, 11, 12, 25, 164 to 167, 170, 244, 247, 250, 251, 463: their sentences now live in step lists), 9 added for the stages' facts (the idempotency recording, the hero's SSE bytes, run D's waste, the age run's share).
- **Length**: Reading core 48.1 to 55.2 min (11,071 to 12,688 words), closed 15.9 unchanged, Further reading 2.9 unchanged. The growth is the step lists (2,045 words), of which 756 sit in modes the reader sees only by choosing them (cursor pagination, three idempotency runs, three deadline runs): read in one mode per figure the core is about 52 min. About 400 words are new knowledge (the four recorded idempotency runs); the rest replaced script-drawn captions the audit did not count, the deadline bullets and two load-balancing paragraphs. Nothing knowledge-bearing was cut.

## 2026-11-19: two stages drawn flat, one figure handed to its owner
- Fig. 1 (`sq-hero`) and the deadline figure (`sq-dl`, now Fig. 3) were 3D stages whose depth carried nothing; they are now 2D: a sequence figure on the shared engine `28_js_seq.js`, and a time-axis figure (deadline, give-up, RST_STREAM per hop and the end of the work on one clock). Same steps, step lists, data and numbers; `check_stages.mjs` and `check_ui.mjs` check them as 2D animations. Idempotency and load balancing (now Fig. 2 and Fig. 4) stay 3D, so `25_js_s3.js` and `40_js_sc_kit.js` stay.
- The pagination stepper (Fig. 2, `rd-pg`) was removed (the figures after it were renumbered: idempotency Fig. 2, deadlines Fig. 3, load balancing Fig. 4): its cost numbers are drawn on Query planning and performance, which owns them; its offset-against-cursor behaviour (c6 shown twice, c3 never) is now prose in section 2, full width, with the numbers and a link to the owner. Ledger: problems 0.

## The 2026-10-24 rebuild: what changed and why
Rebuilt to the teaching contract (`.claude/skills/explainer-page/teaching/teaching-contract.md`) and to a new ownership: this page now owns service API styles, including REST done properly (resources, custom methods, long-running operations, error formats, pagination, versioning), OpenAPI and schema-first design, idempotency keys and retries across services, rate limits and quotas at the API, webhooks, and LLM provider APIs as an API-design case. Those were taught on Building a backend API (sections 7, 8, 10, 12, 13, 15, 16) and are now taught here, with their sources and that page's Postgres measurement quoted (`inputs/pagination_pg.json`, copied with its provenance); the ledger records them as "absorbed".
- **Top**: the core idea in one sentence, a hero (the running request through three styles, each hop labelled with the sections that teach it), "You need", new terms. The old "ten things to remember" list and the end glossary were restatements (fat).
- **Every core idea has its visual inline**, chosen by the kind of concept: annotated call (structure), pagination and idempotency before/after steppers, schema fan-out (structure), rate-limit headers (real shape), webhook delivery stepper (process), three LLM API designs on one tool-call round trip (before/after), status-code decisions (structure), balancer placement on measured counts (structure). The two lab tabs explained one mechanism each, so they moved into the Reading: the frame stepper into section 9 (replacing a compact table of the same frames), the balancer runs into section 13.
- **Depth closed**: Fielding and Richardson, the IETF and Stripe idempotency table, zigzag and packed fields, tensors, the 17-code table, the 11 failure cards with their three lessons, run B's accidental rescue, HTTP disconnect handling, limits, health and reflection, the inference-gateway side channel, tRPC row by row, GraphQL fan-out, ML serving reference, debugging table, drills and interview questions.
- **No autoplay**: `21_js_rd_common.js` and `99_js_tabs.js` are the skill templates; the deadline animation no longer plays on a mode switch; `check_ui.mjs` confirms every step counter is still 0 after load.
- **Corrections kept visible**: tensors against base64, retries by default, JSON-RPC in agent protocols.

## Length judgement
| | Before (audit 2026-10-23) | After (2026-10-24) |
|---|---|---|
| Reading, core (230 words a minute, `html_utils/audit_pages.mjs`) | 51 min | 46 min |
| Reading, closed details | 2 min | 16 min |
| Other tabs, core | One gRPC call 1.6 + Balancer lab 2.0 = 3.6 min | none (moved inline) |
| Core total, excluding Further reading | 54.6 min | 46 min |
| Visuals drawn in Reading (audit count, SVG, canvas or image) | 0 | 7 (plus the HTML-drawn deadline lanes, frame stepper, balancer tracks, byte strip, N+1 bars and LLM-format panes) |

Why 46 minutes is right: the page absorbed six concepts it now owns (REST design, schema-first, idempotency, rate limits, webhooks, LLM provider APIs: about 2,600 words of core, each with its own visual) and still got shorter, because what made the old page long (the code table, failure cards, tensors, serving table, debugging table, drills and interview answers, accidental-rescue explanation, restated summaries) is now closed or deleted as fat. Each remaining section answers one of the five questions the core sentence names, with numbers measured here or sourced inline; cutting further would drop a mechanism (deadline propagation, connection pinning, schema evolution) that the rest of the knowledge base links here for.

## Knowledge ledger (`ledger.json`, `python3 html_utils/ledger.py check`: problems 0)
473 units: core 301, depth 133, fat 39. 452 were drafted from the old page by `ledger.py init` (old Reading, One gRPC call and Balancer lab tabs, Further reading); 14 were added by hand for script-rendered tables and widgets (keys in static captions); 7 record what was absorbed from Building a backend API. Fat units carry a `note` (headings, pointers to removed tabs, restatements, button labels).

2026-10-26 (final follow-up sweep): absorbed the last contract units Building a backend API kept in a closed block: PUT against PATCH with RFC 7396, about:blank and Stripe-Should-Retry (section 2, errors), AIP-158's empty end token, allow-listed filters, filters bound into the cursor, descending keysets and Winand's article (section 2, pagination), Hyrum's law (section 2, versioning), Brandur Leach's atomic phases (section 4); and GitHub's "does not automatically redeliver failed deliveries" from Queues (section 6). Ten ledger units added.
