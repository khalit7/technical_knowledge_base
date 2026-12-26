# Source of "Topic: protocols"

Root of the topic (storage key `protocols-tab`). Built 2026-10-05 by a team of tab agents (Reading, On the wire, Failure lab, Protocol atlas); the Reading tab was rebuilt as a map at the topic close on 2026-10-24, after the ten children had been rebuilt to the teaching contract (`.claude/skills/explainer-page/teaching/teaching-contract.md`). No new runs.

## 2026-12-26: rebuilt as lesson 0 of the course

Plan: `lesson_plan.md`; course: `course.md`. The Reading tab is new (`parts/20_read_*.html`, `23_js_l0.js`); the old one is the Advanced tab (`parts/30_tab_adv_*.html`, `t-adv`), whole, with its ids and section numbers. On the wire moved to the HTTP page, Failure lab and Protocol atlas to lesson 22 (`the_map_of_protocols/`), the same day; what stands below about these three tabs is their history (`parts/32_*`, `parts/33_*`, `fail/`, `atlas/` are in that folder now).

| Minutes (230 words a minute, `html_utils/audit_pages.mjs`) | Before | After |
|---|---|---|
| Reading, main line + closed asides | 34 + 7 | 25 + 9 |
| Advanced | none | 35 + 8 (the old Reading tab) |
| On the wire, Failure lab, Protocol atlas | 11 + 2, 1 + 1, 6 | unchanged |

- **Figures**: drawn by the world's helpers (`world/world_draw.js`); `parts/11_strip.html`, `20_read_v_map.html` and `22_js_l0_data.js` are written by `node lesson0/make_static.mjs` from one list of lessons (links and times there; run it when a lesson is published), then `bash build.sh`.
- **Numbers**: `lesson0/l0_runs.py` in the world's container, `lesson0/keep.py` writes `ask.out`, `curl.out`, `l0.json`. Five runs; the one shown has the median sum of both waits.
- **Corrected in Advanced**: what an uncached name costs (sections on DNS), API Gateway's limits (read 26 December 2026), "passes every proxy", three and a half trips (not four) before the server starts.
- **First review round (same day)**: all computers shown before section 2; certificate and signing key; the early 200 moved to the streamed answer; the error table cut to three; TLS bytes as text.
- **Second round**: signing only in an aside (lesson 7 teaches it); status 200 is OK, not "accepted"; httpx does not reuse a connection idle for more than 5 s; three examples of failure.
- **Ledger**: 651 units, problems 0. The old Reading tab's core units are now depth (Advanced); re-keyed after rewording: 1, 2, 3, 86, 262, 412, 564, 565, 569.
- **Checks**: `lesson0/check_lesson.py` (numbers, code shown, old ids), `lesson0/check_figs.mjs`, `html_utils/term_order.py` with `terms.json`; the older checks now open `t-adv`.

## 2026-11-07: split layout, a 3D map stage (renderer v2), explained and autoplaying animations (layout rollout)

Method: `.claude/skills/explainer-page/orchestration/briefs/rebuild-page.md`, after all ten children were rebuilt in the same rollout (none of them edited here). Copied unchanged from the templates: `parts/02_split.html` (in `build.sh` after `01_head.html`), `parts/25_js_s3.js` (renderer v2), `parts/21_js_rd_common.js`, `parts/05z_errbox.js.html`, `parts/99_js_tabs.js` (key `protocols-tab`). Replaced parts were kept in `read/retired/parts_2026-11-07/`; retired parts were deleted on 2026-11-18 (in git history).

**Reading tab.**
- *The idea*: the HTML journey stepper (`25_js_rd_hero.js`, removed) is the stage `stg-hero` (`parts/26_js_sc_hero.js`): the eight protocols as glass plates, top to bottom in the order the request meets them (name, transport, security, HTTP, auth, service APIs, streaming, agent protocols), each labelled with the child page that owns it. Nine steps (one per plate, then the whole path); the camera moves to the plate a step is about and the rest recede; the request flows down as orange dots, the answer back up as green ones, a tool result up as purple "untrusted text"; the far party of each step (resolver, API server, front door, internal services, MCP server) sits to the right; a round-trip counter (uncached name) at the top. The step list `sx-hero` carries the old captions word for word (with their owners), so the per-step caption box is gone. Labels are this page's recorded numbers, the same the list quotes.
- *1 Layers*: the to-scale wrapping stepper is a split with the step lists `sx-lay-req` (8 steps) and `sx-lay-tok` (9 steps) on the left, static HTML. The unwrapping, which was five or six near-identical steps, is now one step whose list item names what each layer does on arrival (the TLS tag check and decryption kept); the caption box is gone. A small correction: the token mode said "Server strips" while unwrapping at the client; it now says the app unwraps.
- *2 Round trips*: text left, the round-trip bar figure right.
- *10 Agents*: the recorded MCP call (closed block) is a split with its step list `sx-mcp` written from the same step data and rewritten on a mode switch; the caption box is gone.
- *6 HTTP*: the loss sentence now points to HTTP's Fig. 4 (`#rd-s7` on the HTTP page) and to On the wire section 4's summary.
- Every other section (one screen, 3 to 9, 11, child pages, glossary) is tables and text: full width. The child cards quote each child's header exactly (checked 2026-11-07 in each child's `index.html`).

**On the wire.** Sections 1 (request bytes) and 2 (waterfall): text left, the figure right; the waterfall's note panel is on the left. Section 3 (anatomy): 15 messages are a long replay, so they play in seven explained stretches (rollout rule 3a): `sx-an` has one item per stretch, marked while any of its messages shows; the per-message panel stays as the live caption with the real bytes. **Section 4 (one lost packet), Khalid's decision of 2026-11-07**: the token-by-token animation is gone (HTTP's Fig. 4 redraws the same `raw/hol/` runs and owns head-of-line blocking); the section keeps its anchor `wi-s-hol`, a summary table computed from the embedded runs (done-at times and the delay of each request), three sentences whose numbers are filled from the data (68, 56 and 43 ms on HTTP/2; 66 ms for A only on HTTP/3; about 1,140 ms against about 400 ms for HTTP/1.1 on one connection; `wire/check_wire.py` recomputes them), the link to HTTP Fig. 4 and the closed "How the loss was made" block. Section 5 (TLS 1.2 against 1.3): the ladder right, a six-flight step list `sx-tls` (written from the recorded messages, with why each flight matters) left, replacing the per-flight panel; the summary table full width below. Section 6 (cold, resumed, reused): a widget (rule 3b): it opens on the finished race and never plays by itself; its explanation is on the left. Section 7 full width.

**Failure lab** (a reader-driven explorer) and **Protocol atlas** (grids, a timeline, a picker) stay full width. The atlas "one message down the stack" walk now stops at its last layer instead of looping and pauses off screen, resuming on return unless the reader took a control (`33_js_stack.js`). **Further reading**: unchanged apart from the child times.

**Kept 2D, and why**: the wrapping bars (byte widths to scale read best flat), the round-trip bars, the waterfall, the anatomy's two stacks and byte panels, the TLS ladder and the race (all time or byte axes), the MCP message lanes (real JSON). The one 3D stage is the map, where the stack of protocols is the structure.

**Length** (230 words a minute, `html_utils/audit_pages.mjs`): Reading 33.0 core + 6.0 closed before, 35.3 + 7.5 after (header: 35 min, plus 7); the added minutes are the step lists, which show every step's text at once where the captions showed one at a time (the hero's nine, the wrapping stepper's two lists, the MCP list in its closed block). On the wire 8.4 + 2.0 before, 11.0 + 2.0 after (the anatomy and TLS step lists added; the loss animation's panel removed). Failure lab, Protocol atlas and Further reading unchanged. Still a map: nothing re-teaches a child.

**Ledger**: 651 units, core 345, depth 69, owned 169, fat 67, volatile 1; problems 0. Re-keyed after rewording: 412, 516, 518, 521, 522, 523, 528, 534. Moved to `owned:engineering_foundations/topic_protocols/http` with keys on HTTP's Fig. 4 step list: 525 (three requests 10 ms apart on one connection), 526 (the packet carrying the first stream's second token is lost). 527 (the "press play" instruction) is fat.

**Checks (2026-11-07)**: `sh html_utils/checkpage.sh`: tabs 5, emdash 0, errbox 1, clipped 0, fail=0; `node src/check_stages.mjs` (new: the hero stage, the wrapping stepper in both modes, the MCP stepper in both revisions and the TLS ladder play once in view, have one list item per step and reach their last step; the anatomy's fifteen messages map onto its seven items and a click jumps; the race never plays and opens on its last frame; flows stop off screen; nothing moves under reduced motion; splits two columns at 1400 in Reading and On the wire; no errors, NaN, undefined or sideways scroll in any tab at 1400 light, 920 light and 390 dark): 0 problems; `node src/read/check_read.mjs` (its never-autoplay assertion removed, the stage's id-less bar skipped): 0 problems; `python3 src/read/check_embed.py`: 15 checks, 0 bad; `python3 src/wire/check_wire.py` (adds the section 4 summary numbers): ok; `node src/wire/ui_check.mjs` (the loss controls removed): ok; `python3 src/fail/check_embed.py`: 0 failures; `python3 src/atlas/check_embed.py` and `node src/atlas/at_check.mjs`: OK.

## Build and check
- `bash build.sh` writes `../index.html` from `parts/`.
- `sh html_utils/checkpage.sh <this page>`: tabs 5, emdash 0, errbox 1, clipped 0, fail=0 (2026-10-24).
- `python3 html_utils/ledger.py check <this page>`: problems 0.
- Own checks, all passing on 2026-10-24: `read/check_embed.py` (recordings embedded exactly, 15 recorded numbers), `node read/check_read.mjs` (every Reading stepper in every mode at 390 dark and 920 light, nothing moves before the reader acts, details, tab links), `wire/check_wire.py` and `node wire/ui_check.mjs <index.html> <dir>`, `fail/check_embed.py` (39 cases, 167 runs), `atlas/check_embed.py` and `node atlas/at_check.mjs <dir>`.
- `parts/21_js_rd_common.js` and `parts/99_js_tabs.js` are the skill templates (no autoplay; a `#t-...` hash opens that tab).

## Tabs
| Tab | Decision on 2026-10-24, and why |
|---|---|
| Reading `t-read` | **Rebuilt as a map** (below). |
| On the wire `t-wire` | **Kept.** The running request on HTTP/1.1, 2 and 3 with DNS, TCP, TLS and HTTP timed on one waterfall, one lost packet across the three versions, TLS 1.2 against 1.3 and cold, resumed and reused connections: it spans Networking foundations, TLS and HTTP, and the children link to it rather than re-measuring it. |
| Failure lab `t-fail` | **Kept, case names unchanged** (Auth cites "Expired JWT", "Wrong audience", "Missing scope: authenticated but not allowed", "OAuth redirect URI mismatch", "mTLS: client certificate missing" and the 429 case; HTTP, Streaming, Service APIs, TLS and DNS cite others). 39 failures from every layer on one request, organised by symptom: the cross-layer debugging tool. One stale pointer fixed: the ndots case pointed to DNS's removed Pod resolver lab, now to its sections 6 and 7 (`fail/catalog.py` and the embedded data). |
| Protocol atlas `t-atlas` | **Kept.** The root-owned map of 32 protocols. |
| Further reading `t-more` | Child pages in reading order with the times their headers state; section numbers updated; Building a backend API's line now says API design lives on Service APIs. |

## What changed in the Reading tab
- **Top**: the core idea in one sentence and a hero stepper, "One request's journey": eight steps (DNS, TCP, TLS, HTTP, auth, the provider's internal services, SSE, MCP and A2A), each with its measured cost from this page's recordings, how it fails, and the child that owns it; a round-trip counter (`parts/25_js_rd_hero.js`; captions are static HTML, so the ledger sees them). New terms (six).
- **One screen**: the comparison table, now with "how it usually fails" and an Owner column, plus SSH and the GPU fabric.
- **One short section per layer**, each with only the distinction that shows across children and a Go deeper line naming the child's sections: layers with the to-scale wrapping stepper (kept: it spans HTTP, TLS, TCP and IP on the running request) and a one-command-per-layer toolbox table; **round trips** (new section: which handshakes the transport, TLS and reuse choices cost, a static bar figure, the measured 53 against 107 ms and 108 against 54 ms); DNS (caching as the failure surface, rebinding where DNS meets agents); transport (TCP, UDP and QUIC compared in one table; idle timeouts as the cross-layer fact; RDMA in two sentences); TLS against SSH (one trust table); HTTP (the version table, and the three HTTP facts other layers must handle); streaming (the four delivery mechanisms); service APIs (the four styles, deadlines, L4 against L7); auth (seven credentials compared); agent protocols (MCP, A2A and commerce compared; the trust boundary); debugging and choosing (kept); child cards with header times.
- **Retired** (every unit is `owned:` with its key on the child): the TCP window animation and BDP calculator (Networking foundations sections 3 to 5), the TLS handshake recording (TLS section 2), the DNS walk and recorded answers (DNS sections 2, 5 and 10; DNS records the same interception finding and the same 1,800 s negative cache), the HTTP status table and request panes (HTTP sections 1, 2 and 6), the SSE byte dump and WebSocket and webhook paragraphs (Streaming sections 2, 6 and 9), protobuf and REST, gRPC and GraphQL detail (Service APIs sections 2, 8 and 15), keys, OAuth flows, PKCE example and the JWT recording (Auth sections 2, 4 to 7), MCP roles and the protocol-level threats (MCP sections 1, 3 and 8), A2A and UCP detail (Agent-to-agent sections 2, 11 and 12), the ten interview questions (each answer restated a kept section; labelled fat). Old parts were kept in `read/retired/parts/`; retired parts were deleted on 2026-11-18 (in git history).
- **Kept in a closed block**: the recorded MCP tool call carrying a hidden instruction (`parts/27_js_rd_mcp.js`), because MCP and its siblings link to it as the root's evidence for the trust boundary and no child records it; the toolbox recordings.
- **Correction**: the old section 3 quoted the lsof pair as port 59598; the recording (`read/code/out/t5_lsof.txt`) says 49197, which the toolbox caption now shows.
- **Privacy**: the lsof recording showed the login name as process owner; it reads `dev` in the recording and the embedded data, and `read/gen_data.py` and `read/code/r1_toolbox.sh` now rewrite it at run time.

## Length judgement
| | Before (2026-10-23 audit) | After |
|---|---|---|
| Reading, core (230 words a minute, `html_utils/audit_pages.mjs`) | 63 min | 33 min |
| Reading, closed details | 5 min | 6 min |
| On the wire | 8 + 2 | 8 + 2 |
| Failure lab | 1 + 1 (39 cases drawn by script) | unchanged |
| Protocol atlas | 6 | 6 |
| Further reading | 5 | 7 (child cards added) |
| Visuals in Reading | 4 steppers (layers, TCP, TLS, MCP) | 3 steppers (journey, layers, MCP in a closed block) and one static figure (round trips) |

Why about 33 minutes is right: the topic has ten children of 32 to 46 minutes each, and the root is the only place that compares them on the same request, so it keeps a comparison table per layer (transports, TLS against SSH, HTTP versions, delivery mechanisms, API styles, credentials, agent protocols), the definitions those tables need for a reader new to networks, and the two cross-child tables (symptom to layer, which protocol when). Every mechanism is now one orienting sentence and a link. Shorter would mean dropping a comparison table that no child holds.

## Knowledge ledger (`ledger.json`)
651 units drafted by `ledger.py init` from the page as built before the close: core 348, depth 69, owned 167 (Networking foundations 31, DNS 28, Auth 27, TLS 26, Streaming 15, Service APIs 14, MCP 11, HTTP 11, Agent-to-agent 4), fat 66, volatile 1 (Paper2Agent, carried by the 21 September 2026 tech-news issue); problems 0. Keys were found by script (whole sentence, then numbers with a neighbour word, then phrases of five to nine words, the root first and the section's owning child next) and the residue labelled by hand; fat units are headings, wind-ups, widget instructions, navigation, interview question stems and answers that restate kept sections. Some owned keys are the owner's own phrasing of the same fact (the DNS recording's per-cache TTL countdown, TLS's ClientHello size with the hybrid share), because the child recorded the same thing with its own numbers.

## For other pages
- Auth section 9 was trimmed at this close: MCP's authorization flow (eight steps, the recorded SDK stepper and the mix-up) is now one paragraph and a link to MCP section 7, which owns it; Auth keeps audience binding, no passthrough, the confused deputy and the credential rules.
- Outside this topic, stale links (not edited here): Gateways and routing cites "Service APIs (its Balancer lab)" (twice) and "HTTP (its Timeout chain tab)"; those are now sections 13 and 9.
