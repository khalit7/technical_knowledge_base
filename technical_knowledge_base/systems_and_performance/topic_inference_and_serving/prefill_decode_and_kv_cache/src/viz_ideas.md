# Lesson 1 figures

| Section | Figure | Kind | Why this kind |
|---|---|---|---|
| Opening | Lesson 0's request, its first 85 ms (world `requestTimeline`), with the per-token table | timeline to scale | the slow first token against the fast later ones is the question |
| 1 Autoregressive generation | The no-cache loop drawn (4 prompt and 4 answer tokens, one row per pass); the toy's step against n (world `latencyLoad`, log-log) | static diagram + plot | the triangle of repeated work, then its measured cost |
| 2 The KV cache | The same drawing with a cache (filled: run; outlined: kept and read); both loops' step against n | before/after diagram + plot | what changes is the point, so the two drawings are the same frame |
| 3 Prefill | Prefill against prompt length with the step-cost rule and the crossing at 142 (log-log) | plot | flat-then-linear, and how much the rule explains at each end |
| 4 Decode | A decode step's 9.73 ms by part (read, cache, arithmetic, rest); time per output token against context with the cache-read line | bar + plot | the read dominates; the cache adds a little, as predicted |
| 5 KV cache size | One token's cache, 28 layers x 4 heads x K and V; the card's memory and what 64 long conversations need | static diagram + bars to scale | what is kept, then whether it fits |
| 6 Metrics | TTFT, ITL, TPOT and E2E on one streamed request (drawn, one long gap) | static diagram | the definitions differ in what they average |
| Summary | Lesson 0's request to scale, prefill and decode lit | timeline | the lesson's two phases on one request |

No animation: in every section the structure, not a change over time, is the point. No 3D.
