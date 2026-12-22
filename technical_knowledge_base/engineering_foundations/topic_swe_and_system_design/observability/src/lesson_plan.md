# Lesson 12 plan: Observability: logs, metrics and traces

Course plan row 12 (`../../src/course.md`). Question: how do you see what the app is doing in production, and know when to wake someone?
Slogan: "Metrics tell you that, traces tell you where, logs tell you why."
Prerequisites: lesson 11 (SLO, error budget), lesson 5 (p50, p99), lesson 2 (transactions, row locks). Next: lesson 13 (ML system design).

## World
One copy of the app at its share of lesson 6's busy hour (28 messages and 111 opened chats a second), 1,000 active users, Postgres 17.6, the model stand-in, Prometheus, Jaeger. The fault: a credit top-up job that renews 100 users in one transaction and asks the payment provider (60 ms each) inside it, so row locks are held for about 6 s and a few messages wait at `UPDATE credits`. It breaks lesson 2's rule, nothing fails (all 200), the p50 does not move, and only the three signals together find it. Runs: `lab/l12_runs.py` (incident, cost, restart, series), `lab/l12_rules.py` (promtool).

## Opening
Some users say it is slow; the server's own lines all say 200 OK. Running puzzle until "The third answer", after section 6.

## Sections (question / worked instance / wrong idea / check)
1. Structured logs: what happened to this one request? The app's line, field by field; the slow ones found. Wrong: log every step.
2. Metrics: what are all requests doing? Scrape, counter and rate across a restart (run restart), gauge, the code. Check: rate and a lost scrape.
3. Histograms: how slow are the slowest messages? Buckets, p99 by hand against the log's truth; "that". Wrong: the average. Asides: averaging p99s; 28 against 21 ms.
4. Cardinality: why not one counter per user? The multiplication, run series. Box: Cloudflare. Check: a multiplication.
5. Traces and spans: where did the time go? Stepper: a normal and the slow message; "where". Aside: the pool's reset statement. Check: a gap.
6. Context propagation: how does one trace cross services? traceparent; the ID in logs. Wrong: "OpenTelemetry does this by itself".

The third answer (a story step, no new core idea): one timeline of the same seconds from the trace, Postgres's lock log and the job's own batch line; "why"; the full pool; the repair, measured. Box: interview.
7. Sampling: must we keep every trace? Run cost; one step; how to find a kept slow trace. Aside: tail sampling. Box: Dapper.
8. Burn-rate alerts: when should somebody be woken? 14.4 derived, two windows, what counts as failed, the 36 minutes by hand, four situations through promtool (the rest in A1), silence (dead app, hang). Wrong: page on causes. Box: interview.
Summary: the incident in order; what to build first and its price; ideas; next.

## Advanced
A1 this lesson's runs; A2 to A17 the earlier version's sections in their order; A18 to A21 its closed blocks (on-call, tools and prices, checklist, mistakes). Real telemetry: kept.
