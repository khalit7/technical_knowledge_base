# Visuals of Streaming an answer (lesson 13, 2026-12-26)

Used: every computer with its job; when the five words come, before and after; one part and the last part as bytes; how a crash turns into a proper end, computer by computer (review round 1); an event that arrives in two reads (animation, four steps); three events to cut by hand with a wrong and a right reader (live box); five deltas adding up; four endings side by side; the proxy that collects (animation, five steps); nginx's clock with and without comments; what the service kept and what Ana asks for; words read and words written after Stop.

Not used: a picture of the four ways to get news (the Advanced tab has a recorded one, Fig. 2); 3D (depth would carry nothing).

The rest of this file is about the older page, now the Advanced tab.

# Visualisation ideas: Streaming and real-time

What the text needs to be understood: (1) how the four push mechanisms differ in latency and cost on the same answer;
(2) what an SSE event is, byte by byte, and how parsers read it; (3) what happens when a stream is cut, with and
without ids; (4) what a WebSocket frame is and why clients mask; (5) why webhooks need dedupe and order-independence.

## Built (score out of 10: teaching value, real data, uniqueness against the root and siblings)

| Idea | Score | Where | Data |
|---|---|---|---|
| One answer, four ways: polling, long polling, SSE, WebSocket on one clock, RTT toggle 50/100 ms, counters for text, requests and bytes | 9 | Reading s1 (before/after animation, never autoplays) | measured: four_ways_rtt50/100.json (relay.py adds delay, counts bytes; median run of 7) |
| Cut mid-answer: Chrome EventSource reconnect replay, no ids against ids against ids + retry + 204, repeated tokens highlighted | 9 | Reading s5 (before/after stepper) | measured: reconnect.json (Chrome 148) |
| Webhook deliveries replayed: naive receiver against careful receiver, side by side, counters for work runs and stored status | 8 | Reading s9 (before/after stepper) | measured: webhooks.json |
| Parser test: 18 byte streams x 8 parsers, predict then reveal, full matrix | 8 | Reading s2, closed block (was tab t-parse) | measured: parsers.jsonl |
| WebSocket bytes: recorded session frame by frame, bytes coloured by field, unmasking stepper, header-size calculator | 8 | Reading s7 inline (was tab t-ws) | measured: ws_bytes.json |
| SSE event anatomy, click a line | 6 | Reading s2 | the running example's bytes |
| Proxy failure matrix for WebSockets (three clients x five cases) | 7 | Reading s8 (closed table) | measured: ws_proxy*.json, nginx log, curl |
| Cancellation bars (naive vs careful, think vs tokens), replaced the table | 8 | Reading s5 | measured: cancel.json |
| Hero: five mini sequence diagrams (who opens, direction, lifetime) | 8 | top | illustrative shapes |
| Six connections per host vs one HTTP/2 connection | 7 | Reading s3 | measured six_limit.json; HTTP/2 panel illustrative |
| LLM stream anatomy with client-side TTFT, to scale | 8 | Reading s4 | measured four_ways_rtt50.json |
| Resumable stream: job, log, any handler | 7 | Reading s5 | design pattern |
| Reconnect timeline strip inside the reconnect stepper | 6 | Reading s5 | measured reconnect.json |
| Frame header bits of the token "The" | 7 | Reading s7 | measured ws_bytes.json |
| permessage-deflate sizes to scale with memory per connection | 7 | Reading s7 | measured ws_deflate.json; memory from the library docs |
| Proxy path with three numbered failure points | 6 | Reading s8 | measured ws_proxy*.json |
| gRPC call as HTTP/2 frames | 6 | Reading s10 | PROTOCOL-HTTP2.md |

## Rejected
- Webhook replay as a Gantt chart: the measured times run 0 to 40 s with almost all events in the first 3 s; the two-column step lists read better than a squeezed or broken time axis (2026-10-24).
- A real photo: nothing physical to show (2026-10-24).
- Re-drawing the SSE chunk-parsing lab: the JavaScript event-loop child page (event_loop_promises_and_streams, section 5) owns it; linked.
- A Nagle/token clumping timeline: Networking foundations owns it (section 7, TCP timeline tab); linked.
- A proxy timeout chain builder: the HTTP page's Timeout chain tab owns it; linked.
- Buffering-proxy and SSE idle-cut demos: the root's Failure lab cases; linked by name.
- An interactive webhook simulator with sliders (handler time, timeout, failure rate): the measured replay teaches the same with real data; a simulator would be illustrative only.
- Voice bandwidth calculator: three derived numbers fit in a formula box.
- WebSocket over HTTP/2 (RFC 8441) demo: support not verified in the tools at hand; said so on the page.

## What the methodology lacked
Nothing for this page; the "predict, then reveal" drills and the per-case parser predictions came from the reader brief (interviews and debugging), not from the visualisation scoring.

## 2026-11-07: the split-layout rollout (renderer v2 stages)
Built: five 3D stages, each driven by the recorded runs, each with an `ol.sx` step list: Fig. 1 hero (one answer four ways plus the webhook lane, `fw['100']` and the careful webhook run), Fig. 4 token stream over one held response (`fw['50'].SSE`, a to-scale ruler with TTFT and the gaps), Fig. 5 cut and resume (three modes from `rc.scenarios`), Fig. 6 WebSocket upgrade to close (`wsb.frames`, envelopes to scale), Fig. 9 webhooks, two receivers side by side (`hooks.delivery`, `hooks.signatures`). They replace the static five-panel hero, the LLM stream anatomy, the reconnect stepper and the webhook stepper (its full log stays in a closed block).
Kept 2D: the four-ways timeline (a time axis; a widget opening on its last frame, never autoplaying: 61 frames is a long replay), the SSE byte annotation, the six-connection panels, the resumable-log diagram, the cancellation bars, the frame header bits, the recorded session explorer and its unmasking stepper (a widget the reader drives), the deflate bars, the proxy path, the gRPC frame list, every table: each is a layout, a value on an axis or a byte layout.
Rejected: a 3D six-connection scene (the point is a count, six of eight, which the flat panel shows at a glance); a 3D debugging map (a table).

## 2026-11-19: two stages redrawn flat
- 2026-11-19: Fig. 1 hero, 3D stage to a 2D timing figure (RD.anim, `sq-hero`). Its depth only separated one lane per mechanism; what the reader needs is when each message travels and which way, so the rows now share one time axis (0 to 600 ms) and each is a two-line time-sequence diagram with every message at its recorded time in `fw['100']`. Every label kept (GET, POST, GET Upgrade, 101, event counts, the held box, "one response, held open", "one connection, both ways", tokens, "last token N ms · N requests", the webhook's POST signed, HTTP 503, retry, HTTP 200, signature checked, the last-token bars). The 1400 px crowding of "one connection" against "last token 431 ms" is gone: the band label sits above the server line and the last-token label in the row title.
- 2026-11-19: Fig. 9 webhooks, 3D stage (two runs side by side in depth) to a 2D sequence on `28_js_seq.js` (`sq-wh`): three columns (naive receiver, provider, careful receiver), the recorded attempts as arrows with their results, the finished work as notes with the stored statuses. Depth carried nothing: three parties and messages in time order.
