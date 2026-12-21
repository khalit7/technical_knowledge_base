# Expert review v1, lesson 6 (Capacity planning and performance), Reading and Advanced

## Errors

1. Section 1, At scale: "wrk2's README shows a server paused for 1.4 s: the original wrk reported a p99 of 6.04 ms, wrk2 1.27 s, for the same run." Both numbers come from one wrk2 run: 6.04 ms is wrk2's own "Uncorrected Latency" histogram (`--u_latency`), 1.27 s its "Recorded Latency" histogram. The original wrk was not run. Fix: "wrk2's README shows a server paused for 1.4 s: timed from the send, as traditional tools time, the p99 was 6.04 ms; timed from the scheduled send, 1.27 s, in the same run" (github.com/giltene/wrk2 README, Example 2).

2. Section 4, At scale: "Envoy, the proxy under most service meshes, balances by least requests by default with two random choices." Envoy's `Cluster.lb_policy` defaults to ROUND_ROBIN (it is enum value 0). Only LEAST_REQUEST's `choice_count` defaults to 2. Istio, not Envoy, makes LEAST_REQUEST its default (since 1.14). Fix: "Envoy's least-request policy samples two hosts by default ('Defaults to 2 so that we perform two-choice selection'); Istio uses it as its mesh default."

3. Section 4, At scale: AWS ALB "offers 'least outstanding requests' as the alternative to its default round robin". ALB also offers weighted random, and A3's own quote names it ("least outstanding requests or weighted random routing algorithms"). Fix: "as one of the alternatives".

4. Section 6 table, Japanese 1.63. `fetch_peaks.py` takes `sorted(daily)[15]`, the upper of the two middle values of 30 days. The true median is 1.624, so 1.62 (my `expert_l6/wiki.py`). German 1.92 and English 1.24 are unaffected.

5. Section 7, "Which capacity is which", row "The same, usable at a p99 under 50 ms: 217 reads/s". This is the value section 2 calls optimistic ("plan from the random-arrival curve ... ≈ 182"). The row should lead with about 182 and note 217 as the evenly spaced figure.

## Doubtful but defensible

- App cost: one copy is priced as one m7i vCPU, which is one hyperthread. The copy was measured on a dedicated physical core of a Ryzen 9950X with its SMT sibling idle, and a Zen 5 core is clocked well above an m7i core. So the copy count and the app's cost are understated, possibly by about 2x. The conclusion holds (0.5% of the bill), but the plan should say so.
- Run cpu gives 0.281 ms of the core per read at about 1,000 reads/s, which implies about 3,550 reads/s at most. The saturated runs gave 3,893 (257 µs a read). The page does not explain the gap (per-wakeup overhead falls as the loop gets busier).
- "at 21 copies it would not [fit]": 20 x 10 = 200 equals max_connections. That fits only because the image's POSTGRES_USER is a superuser. A normal role loses `superuser_reserved_connections` (3), so the limit is 197.
- Cache aside, "the p99 falls between the slowest hit and the fastest miss (4.0 ms)". With numpy's interpolation the p99 is effectively the slowest of the 3,960 hits (an outlier of about 4 ms), not a midpoint.
- "with equal work round robin is as good as looking (p99 40.0 ms against 34.0)": that is 18% worse than least outstanding. "Close to" is safer.
- A2's py-spy version (0.4.2, 3.3 to 3.14) is correct for 2026-10-04 but stale: 0.4.4 and 3.15 now.
- A3: Mitzenmacher's simulation claim was not checked against the paper.

## Checked and correct

- **Runs and world.** Every token in `out/l6.json` matches its run JSON: co, step, prof and fix, lb, lbslow and cpu. The world's numbers match too: knee, cache (all cells, stampede 300/1,568, 1/184, 1/146, pool 20), the request split and 3,769. The inference sweep (c16 and c64, 35.0 s to ready) and the prices ($1.39 on 2026-12-18; $0.2016) match as well. Stacks match the asides (cores, POOL 10, max_connections 200, k6 1.3.0). The abridged open.js matches `k6/open.js`.
- **Recomputed independently** (`expert_l6/formulas.py`, `expert_l6/wiki.py`): the whole plan (5/9 copies, 46/69/99/123 GPUs, $96.36, 99.5%, $0.000231, 2.9x, 14x, 28x), Amdahl 1.19 and 1.21, the slow copy 160/81/2.0x/11%, Mitzenmacher, Erlang C, cache mean 0.96, stampede 1,500 ms, M/M/1 9 and 46, A9, German and English peak factors.
- **Sources.** The wrk2 quote; Envoy's choice_count; the SRE book (three requirements; the N + 2 quote in chapter 18); Slack (1,200 servers, 7:01 to 7:15).
- **Not run.** No code block was run: the k6 and proxy blocks need a stack, and no check needed Docker, so no Docker was used.
