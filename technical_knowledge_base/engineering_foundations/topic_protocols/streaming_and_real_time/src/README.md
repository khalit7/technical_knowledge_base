# src: Streaming an answer

## Rebuilt as lesson 13 of the protocols course (2026-12-26)

New title "Streaming an answer", first lesson of Part 4. The plan is `lesson_plan.md`; the course's network is `../../src/world/`.

- **Tabs**: Reading is new, 33 min plus 7 in closed boxes (26 plus 5 before the reviews). Advanced is the older Reading, whole, with its ids and section numbers (other pages quote sections 2, 4 and 5), 38 min plus 18. Further reading. Before: Reading 38 min plus 18. The lesson is shorter than the plan's 32 minutes because each section keeps to one idea; the reviews filled some of the room.
- **Runs**: `NAME=proto-l13-1 sh lesson13/run.sh [names]` starts one container without a network and runs `lesson13/measure.py` (all: about eight minutes, `quiet` alone four). Outputs: `lesson13/out/`. `lesson13/world13.py` adds one computer to the course's network, the colleague's proxy (203.0.113.15, nginx with only `proxy_pass`), and puts `lesson13/service.py` in the place of the app (comment lines, noticing that the reader left). `python3 lesson13/box.py` works out the live box in Python for all cuts.
- **Programs printed on the page**: `ask_wrong.py`, `ask_right.py`, `ask_sure.py`, and `sse.py` (`fields()`, used by the last two; lesson 17 can build on it); `ask_whole.py` and `ask_no_flush.py` are the two that hold back in section 5.
- **Build**: `bash build.sh`. `lesson13/fill.py` writes `parts/40_js_st_data.js`, fills `@@OUT name@@`, `@@CODE file@@` and `@@V name@@`, and stops if a run no longer says what the text says. The reading time in `parts/10_header.html` is written by hand after `audit_pages`.
- **Checks**: `python3 lesson13/check_numbers.py` (numbers in the text against the runs), `node lesson13/check_lesson.mjs [folder]` (figures, live box against Python for 130 cuts and 8,385 pairs), `terms.json` (term_order.py), `ledger.json` (550 units: 507 depth, 43 fat; the older units all live in Advanced); for Advanced `check_embed.py`, `check_stages.mjs`, `check_ui.mjs`.
- **Corrected in Advanced**: who resumes (OpenAI's background mode, Gemini too, Claude's Resumable Messages is something else), OpenAI's WebSocket mode, voice (`gpt-live-1.2`, WebRTC), WebTransport draft 17, Standard Webhooks `v2a`, `Incremental: ?1`, library versions. All read on 26 December 2026.
- **For lesson 14**: sections 6 to 10 of Advanced (WebSockets, webhooks, voice) belong to its subject; `ledger.json` has their units under the old section numbers 7 to 11.
- **Review round 1 (2026-12-26)**: both readers accept all legal forms except CR alone and a mark at the start (run `legal`: ten forms since round 2, each in one read and byte by byte, `play.py` plays them); case C recorded at the front proxy and at the laptop (run `closing`; `fill.py` asserts who closes what, and draws on nginx's own error log); comments behind the collecting proxy, unchanged and cured (run `patience`); Gemini's resuming corrected in the lesson and in Advanced section 5.
- **Review round 2 (2026-12-26)**: every output names its path (`st-way`: with or without the colleague's proxy); runs `silent_new` (90 s of silence through his proxy: twice no error, once error 18, because both proxies wait 60 s) and `clumps` (113 words come as 77 and 36); `ask_sure.py` parses only the kinds it knows, `legal` has ten forms; the loop variable is `new`, not `part`. `sse.py` is unchanged.
- **Last corrections (2026-12-26)**: `signs.py` (the comment while the model is silent) with `seconds.py`, run `signs`, which also shows that nginx does not compress events unless `gzip_types` names them.
- **Good to know**: with `proxy_http_version 1.1` (the default since nginx 1.29.7) a buffering nginx passed the words on over plain HTTP, but held them over TLS with HTTP/1.1 (`newer.json`).

The rest of this file describes the older page, now the Advanced tab: files named `20_read*.html` there are `30_tab_adv_*.html` now.

# src: Streaming and real-time

Build: `sh build.sh` writes `../index.html` from `parts/` (same assembler as the HTTP sibling: `{{text|url}}` links, `n:<id>` for Notion, `#t-<tab>` for tabs; every JS part in its own script; error box).
Data: `python3 make_data.py` joins `raw/` into `parts/22_js_data.js` (window.SDATA) and computes the key numbers K.
Checks: `node src/check_stages.mjs [shot dir]` from the repo root (the 2026-11-06 rules: every stage plays once scrolled into view and reaches its last step in every mode with one list item per step, the four-ways widget never moves by itself, nothing redraws off screen or moves under reduced motion, splits two columns only from 1100 px, every recorded value in the step lists checked against `window.SDATA`), `python3 html_utils/ledger.py check <page>` (knowledge ledger, `ledger.json`), `python3 check_embed.py` (page embeds exactly the current data; every quoted number in the prose, written as `<span data-k>`, equals K; no secrets or private patterns), `node check_ui.mjs <absolute path to html_utils/node_modules> <shot dir>` (clicks every control at 390 dark and 920 light; NaN, undefined, errors, sideways scroll).
Rerun the measurements: `WORK=<scratch> NGINX=<nginx 1.31.6> HNM=<html_utils/node_modules> sh run_all.sh` (about 3 minutes; ports 30401-30411 and 30420).

## Lab (`lab/`)
| File | What |
|---|---|
| `lab_server.py` | aiohttp server: the root's running answer as SSE (ids, pings, drop, retry, 204, careful cancellation), polling, long polling, WebSocket, edge-case byte streams, a log |
| `relay.py` | TCP relay adding a one-way delay and counting bytes |
| `four_ways.py` | the answer by polling, long polling, SSE, WebSocket through the relay |
| `edge_cases.py`, `parsers_py.py`, `parsers_node.mjs` | 18 SSE parsing cases through 8 parsers (Chrome EventSource via puppeteer) |
| `reconnect.mjs`, `six_limit.mjs` | Chrome EventSource: reconnect timing and Last-Event-ID; six connections per host on HTTP/1.1 |
| `cancel.py` | what the server does after the client leaves |
| `ws_server.py`, `ws_bytes.py` | websockets 17.2 server; a raw-socket client recording every byte |
| `ws_proxy.py`, `ws_proxy_node.mjs`, `nginx_ws.conf.in` | upgrade dropped, idle timeout, Origin check, through nginx, three clients |
| `ws_deflate.py` | permessage-deflate sizes with the library's encoder (input: `inputs/rfc6455_s1.1.txt`) |
| `webhooks.py` | GitHub test vector, Standard Webhooks verification, a delivery run with retries against two receivers |

`raw/wikimedia.json` is a redacted extract of 4 s of Wikimedia's public EventStreams (command in run_all.sh); field values were not kept.
`inputs/` holds the Standard Webhooks spec and GitHub's validation doc as read on 5 October 2026, and the RFC 6455 text used as a long answer.

## 2026-11-19: Fig. 1 and Fig. 9 redrawn flat (2D by default)
- Fig. 1 `sq-hero` (6 steps, `41_js_sc_hero.js`, rewritten): a bespoke RD.anim figure (list `sx-hero`). One row per mechanism on a shared 0 to 600 ms axis, each a small time-sequence diagram (server line on top, client line below): requests up in orange, answers and events down in blue, the held long-polling request as a gold box, the open SSE response or WebSocket connection as a band; every message at its recorded time in `SDATA.fw['100']`, played slowed seven times when its step is shown in view; the row title carries "last token N ms · N requests"; a webhook row (the careful run's 503 then 200, not to scale); step 6 draws the four last tokens as bars. Under 1100 px the card shows only the current row (or the bars) at a fixed height and stays sticky. Its card CSS (the `.sq` classes) is injected by the hero itself, since it runs before `28_js_seq.js`'s first call.
- Fig. 9 `sq-wh` (5 steps, `45_js_sc_wh.js`, rewritten): a 2D sequence on the shared engine `28_js_seq.js` (`window.SQ`, copied unchanged): naive receiver, provider, careful receiver as columns; the two recorded runs merged by time, consecutive timeouts at one receiver merged into one arrow, the finished work per stretch as a note with the statuses stored.
- Both HTML hosts are `<div class="s3R"><div class="s3side"><div id="sq-...">`; `check_stages.mjs` now checks them as autoplaying 2D animations (ANIMS) instead of 3D stages. The other three stages (Fig. 4, 5, 6) stay 3D, so `25_js_s3.js` and `40_js_sc_kit.js` stay.

## 2026-11-07: split layout, five 3D stages, explained and autoplaying animations (the 2026-11-06 rollout)
- **Templates** `02_split.html`, `25_js_s3.js` (renderer v2), `21_js_rd_common.js` and `99_js_tabs.js` (key `stream-page-tab`) copied unchanged; `build.sh` cats `02_split.html` after `01_head.html`.
- **Five stages** (`40_js_sc_kit.js` holds the shared pieces, `window.STK`; then one scene file each), every one with an `ol.sx` step list on the left and no per-step caption:
  - Fig. 1 `stg-hero` (2D `sq-hero` since 2026-11-19; 6 steps, `41_js_sc_hero.js`) replaces the static five-panel hero: one client, one server, a lane per mechanism with every request and event at its recorded time in the 100 ms run (`SDATA.fw['100']`, slowed about seven times), the webhook lane from the careful receiver's run (503, then 200), and the last-token bars side by side.
  - Fig. 4 `stg-tok` (6 steps) replaces the LLM stream anatomy figure: the 50 ms SSE run on one held response, arrivals on a to-scale ruler, TTFT 178 ms and the recorded gaps (49, 48, 51, 49 ms). The last step (an error event after the start) is labelled illustrative.
  - Fig. 5 `stg-rc` (three modes of 4 steps, chips `#rc-mode`) replaces the 15-frame reconnect stepper (the long-replay rule: four explained stretches per run): connections as glass slabs, the Last-Event-ID each reconnect carried, the UI's text with repeats in red. Its caption, counters and "What the three runs show" paragraph became the three step lists.
  - Fig. 6 `stg-ws` (5 steps) is new: the recorded session from upgrade to close, every envelope one frame at its size.
  - Fig. 9 `stg-wh` (2D `sq-wh` since 2026-11-19; 5 steps) replaces the webhook stepper (30 time points): the two receivers side by side, the signature results, then the run in four stretches; the full log is a closed block (`24b_js_wh.js`, static).
- **Widgets** (never autoplay): the four-ways timeline (61 frames; opens on its last frame) and the unmasking stepper inside the session explorer.
- **Splits**: the idea (Fig. 1); 1 (the four-ways widget); 2 (the annotated event, now a card); 3 (six connections); 4 (Fig. 4); 5 (Fig. 5; the resumable log; the cancellation bars); 6 (Fig. 6 beside the handshake); 7 (frame header bits; deflate sizes); 8 (proxy path, its numbered list now in the text); 9 (Fig. 9 beside rules 1 to 3); 10 (gRPC frames). Full width: the running example, You need and terms, the SSE field table and parsing rules, the LLM API formats, the drills, the session explorer, close codes, the WebSocket scale list, the receiver checklist, voice, WebTransport, 11, 12 and every closed block.
- **Removed code**: the hero and LLM anatomy figures in `30_js_rd_figs.js`, the reconnect replay and the unused cancellation table in `24_js_rd.js`, the webhook stepper in `25_js_wh.js` (now `24b_js_wh.js`).
- **A correction found by the new check**: the old text quoted no inter-token gaps; the first draft of Fig. 4's step said 50, 48, 51 and 49 ms, but the recording rounds to 49, 48, 51 and 49 ms; the page says the latter.
- **Ledger**: 550 units (core 411, depth 98, fat 41): units 114 and 364 re-keyed (reworded), 213 (a paragraph heading whose content is now the Fig. 5 step lists) relabelled fat. No units added: the stages draw facts the ledger already held.
- **Length**: Reading core 35.4 to 38.6 min (8,150 to 8,869 words), closed 17.0 to 18.2 (the delivery log block), Further reading 2.7 unchanged. The growth is the step lists (about 1,600 words, of which 8 items sit in the reconnect modes the reader sees only by choosing them); they replace script-drawn captions the audit did not count. Nothing knowledge-bearing was cut.

## The 2026-10-24 rebuild to the teaching contract
Editing only; no new runs (every measured number is from the 5 October 2026 runs in `raw/`).
- **Top**: the core idea in one sentence, a static hero (five mini sequence diagrams: who opens, which way bytes flow, how long it lives), "You need" (HTTP, Networking foundations), New terms. The old "in one screen" table, "Five things to remember" box and Glossary were restatements and are gone (ledger labels them; terms live in New terms and at first use).
- **Tabs**: Reading and Further reading only. The Parser test tab moved into a closed block of section 2 (it is depth: parsing edge cases); the WebSocket bytes tab moved inline into section 7 (it is the visual of framing). Their JS is now `27_js_rd_parse.js` and `28_js_rd_wsb.js`.
- **New visuals** (`30_js_rd_figs.js`, all static, measured width): hero; six connections on HTTP/1.1 against one HTTP/2 connection (section 3, measured 6 of 8, HTTP/2 panel illustrative); LLM stream anatomy drawn to scale on the measured SSE run with the client-side TTFT (section 4); resumable-stream log (section 5, design pattern); cancellation bars from `cancel.json` (section 5, replaces the table); frame header bits of the token "The" (section 7); permessage-deflate sizes to scale (section 7); proxy path with the three failure points (section 8); a gRPC call as HTTP/2 frames (section 10). The reconnect stepper got a connection timeline strip (`24_js_rd.js`).
- **New content this page owns** (brief 2026-10-24): time to first token as the client sees it (two new keys `fw50_sse_first`, `fw100_sse_first` in `make_data.py`); gRPC streaming at the transport level, sourced from gRPC's PROTOCOL-HTTP2.md and PROTOCOL-WEB.md (read 24 October 2026).
- **Moved to closed blocks**: bytes per mechanism and the one-hour derivation, parser test, Wikimedia stream, compression numbers, frame field and close-code reference tables, WebSockets over HTTP/2 and 3, the measured three-client proxy table with curl and nginx log, per-connection cost, serverless and observability, signature formats and verification evidence, provider audio formats, sync engines, the debugging symptom table, interview questions, corrections to the old pages.
- **No autoplay** (superseded 2026-11-06, see above): `21_js_rd_common.js` and `99_js_tabs.js` are the skill templates (storage key `stream-page-tab`); mode switches and frame picks no longer start playback (checked with a scroll-and-wait script: every scrubber stays at 0).
- **Drills**: seven became three (nginx 504, status 200 with an in-stream error, close code 1006); the others' answers are in the prose or became predict prompts before the steppers.
- **Images**: none. Protocols have no physical object to photograph; diagrams carry the mechanisms.

## Length judgement
| | Before (audit 2026-10-23) | After (2026-10-24) |
|---|---|---|
| Reading, core (230 words a minute) | 51.6 min | 34.8 min |
| Reading, closed details | 3.7 min | 17.0 min |
| Other tabs, core | Parser test 2.2 + WebSocket bytes 1.3 + Further reading 2.6 | Further reading 2.5 |
| Visuals drawn in Reading (svg, canvas, img) | 1 | 14 |

Why about 35 minutes is right: the page owns six mechanisms (polling and long polling, SSE with its clients, LLM token streams, cut/resume/cancel, WebSockets from handshake to production, webhooks) plus voice transports, gRPC streaming and WebTransport, and almost every claim is a measured run with its number. About a fifth of the core words are the captions, counters and step lists of the four steppers (four ways, reconnect, webhook replay, frame decoder). What made the old page long without teaching (recaps, glossary, the overview table, reference tables, extra drills) is cut or closed.

## Knowledge ledger (`ledger.json`; `python3 html_utils/ledger.py check`: problems 0)
546 units: core 408, depth 98, fat 40, owned 0, volatile 0. Fat units carry a `note` (headings, wind-ups, glossary and overview restatements, removed drill options, cards for removed tabs). Three units the first draft had dropped were restored on the page (a line with no colon; unknown field names ignored; where an ML engineer meets webhooks).

## Departures from the method
Child-page shape as in `.claude/skills/explainer-page/page-kinds/topic-child.md`. Simulated parts are labelled on the page: the relay models delay only; the webhook schedule is scaled down 60 times and truncated to four attempts; "think" stands for prefill.

## Not run
HTTP/2 and HTTP/3 versions of the SSE and cancellation measurements (EventSource over h2 would need the browser to trust the lab CA); RFC 8441/9220 WebSockets; WebTransport; real voice APIs (credentials). Packet captures (no root).

2026-10-26 (final follow-up sweep): section 5 absorbed Vercel's "client-side aborts are treated as disconnects" and OpenAI's background mode (`starting_after`, about 10 minutes of retention) from Queues, which corrects the old line "No LLM API resumes a generation stream today"; its HTTP link now names section 10 (retries), not 9. Section 9 links Service APIs section 6 for webhook design. Ledger unit 222 re-keyed; four units added.
