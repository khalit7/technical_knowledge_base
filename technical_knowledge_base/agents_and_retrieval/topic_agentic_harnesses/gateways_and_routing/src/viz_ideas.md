# Gateways and routing: visual ideas

Central question: what does a gateway actually do to one model call, and does its configuration mean what it says? Every visual is drawn from a recording or from LiteLLM's source at 1.104.0.

## Built
| Idea | Why | Placement |
|---|---|---|
| One request through the proxy, nine stages in source order, three scenarios (miss, cache hit, failing deployment), step animation with captions and counters | before/after on the same request; fixes the order (budget reserved at auth, cache lookup after routing) | Reading, one screen |
| Strategy bars: share of 40 requests per copy and wall time, seven strategy settings | the cost-routing trap is visible as one solid bar | Reading 2 |
| Failure strips: every call that reached the failing copy, four configurations, gaps shaded | 429 vs 503 cooldown regimes and the allowed_fails default trap at a glance | Reading 3 |
| Retry-layer lanes: provider calls per user request, three SDK settings, user error line | calls continuing after the user's error is the lesson | Reading 4 |
| Rate-limit ticks with LiteLLM's anchored windows shaded, burst vs steady | the boundary double burst on a real key | Reading 5 |
| Budget animation: 20 simultaneous calls, budget bar with spend and reservations; reservation off / no max_tokens / max_tokens 16, all recorded | before/after of the same wave under three admission policies | Reading 6 |
| Cache table; translation cards showing the upstream path and body | the outgoing format is the finding | Reading 7, 8 |
| OpenRouter inverse-square shares on real endpoint lists, model picker | "same model" = many prices, precisions, contexts | Reading 9; filters in Routing lab |
| Router quality vs strong-call share, with random line and perfect router | how to judge a router; threshold slider in Routing lab | Reading 10, Routing lab |
| Failure lab: event-by-event replay of 11 recorded cases, lanes, counters, per-request table | lets the reader check every claim of sections 3 and 4 | tab |
| Limits lab: recorded trace vs LiteLLM rule replay (exact) vs calendar window, sliding log, token bucket; limit slider; budget runs per call | the same traffic through four algorithms; algorithms themselves taught on Reliability engineering | tab |
| Routing lab: E1 swimlanes per strategy, OpenRouter filters (quantisation, context, max price, sort), 48-question table with replies | depth for sections 2, 9, 10 | tab |

## Rejected
- A generic animated explainer of the five rate-limiting algorithms: Reliability engineering already has it; linked.
- A semantic-cache threshold lab: Caching has one; linked.
- A gateway simulator of a hundred requests: the parent's Production stack has it.
- A latency-routing simulator with arbitrary latencies: the recording plus the source rule (per-output-token latency, unseen = 0, timeout penalty 1,000) teach it; a simulator would be invented numbers.
- OpenRouter live price history: one dated snapshot is enough; price-history tabs were removed elsewhere in the knowledge base.

## What the methodology lacked
"Reproduce a published figure" became "reproduce the recording from the source rule": the LiteLLM window rule reproduces all 153 recorded rate-limit decisions (with one fitted clock offset), and the budget outcomes follow the reservation rule exactly.

## 2026-10-24 rebuild
- Added: a static hero (structure: callers, gateway duties in order, groups and fallback), HTML boxes so it stacks at phone width.
- Moved inline: the four-limiter replay (section 5), OpenRouter filters (section 9), router threshold slider with labels on the curve (section 10). Replays of every attempt, every budget call, the strategy swimlanes and the question table sit in closed blocks beside their sections.
- Removed: the recorded-ticks rate-limit chart (the first two rows of the four-limiter replay show the same), the unfiltered OpenRouter bars and the static router curve (superseded by the widgets that contain them).
- Rejected: a cascade animation (one sentence and the table row say it; no recording to animate), a vendor dashboard image (unclear licence, teaches nothing the recordings do not).

## 2026-11-06 rollout (split layout, renderer v2)
- Built as 3D stages: Fig. 1 one request through the proxy (replaces both the static HTML hero and the 2D pipeline stepper; three scenarios with their own step lists), Fig. 2 the seven routing strategies as piles of the 40 recorded requests (replaces the strategy bars), Fig. 3 retry chains on a time axis with SDK, gateway and provider rows (replaces the retry-layer lanes), Fig. 4 the recorded burst through four limiters as tanks filling and draining in six stretches, Fig. 5 the budget waves as a glass tank with reservations and spend (replaces the 2D budget animation).
- Kept 2D: the failure strips (a timeline of marks; depth adds nothing), the cache table, the translation cards (text and JSON), the OpenRouter share bars with filters (a bar chart a reader filters), the router quality curve (a curve against a share), and the three closed-block replays.
- Long replays turned widgets (no autoplay, no step list, open on the last frame): the 40-request strategy replay, the 11-case attempt replay and the four-limiter replay with its limit slider. `RD.scrub` in `parts/21z_js_fgw_scrub.js`.
- Rejected: a 3D failure-strip stage (cooldowns read best as gaps on a time axis), a 3D OpenRouter market (the inverse-square shares are numbers on a bar, a flat chart says it).

# The lesson of 2026-12-25 (Reading tab)

| Figure | Section | Kind | Why |
|---|---|---|---|
| five questions, one 503 | start | static | the run that everything is tried on |
| three programs, with and without a gateway | 1 | switch | where the keys lie |
| nine questions in three rows, one for each try of the client | 2 | static, measured | each third question is for nobody |
| A goes away, B takes over | 3 | animation, 5 steps | the order of questions, and what each cache knows |
| 30 questions at two addresses | 4 | switch, measured | the large result is read twice |
| arrival of 12 pieces | 5 | static, measured | a held stream looks healthy at its end |
| move the switch | 6 | explorer | the jump at question 19 |
| two routers over one try | 7 | static | what each of them sees |
| from one key to every key | 8 | static | four missed chances |

Rejected: a 3D stage (nothing has depth); the bill as an animation (the reader moves the switch).
