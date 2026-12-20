# Checker v2: lesson 1 against the cold reader's EXPLAIN BACK answers

## Verdicts by section

**Where we are: correct, nearly complete.** The 33.1 ms / 9.73 ms / 150x comparison and the toy's 117 ms vs 14.3 ms all match. Skipped: the first token arriving at 35.1 ms (the lesson's opening contrast). Nothing wrong, nothing added.

**1. Autoregressive generation: no explanation given, so it cannot be judged.** The reader wrote none. The section's claims are uncovered: one token per pass over everything so far, the toy loop, 163,712 vs 767 positions (213x), the toy's 6.2 -> 117 ms, and the 213x work costing only 1.44x the time. The reader's QUESTIONS show it took the 1.44x as "the cache hardly matters", which suggests that caveat landed badly.

**2. The KV cache: correct, mostly complete.** Every statement matches (causal mask, only the newest token run, 6.2 ms to 1,024, 14.3 vs 117 ms at 8,192, same answer in exact arithmetic, rounding only in bf16). Skipped: the whole-answer times (1.60 s vs 2.30 s), why the step still rises (attention over the cache, 10.6 ms), and the 12,288 B per token. Nothing added. Judged from the reader's own questions, the "only the newest position needs a query" step is not closed in the main line: the reader had to work out that earlier positions' hidden states are never needed.

**3. Prefill: correct and complete on the main idea.** The max(read, arithmetic) rule, the crossing near 142 tokens, 0.92 x n against 131, 10.2 ms for 1 token and 12.8 for 128, and 202 to 210 TFLOP/s all match. Skipped: the 13.05 vs 14.14 GFLOP difference (output layer), the 91-95% explained-by-rule figures, and chunking into 2,048-token pieces. The reader's "adds up to about 11%" is true only at 8,192 tokens (under 1% at 512), a small overstatement.

**4. Decode: correct and complete.** About 1 FLOP per byte against 131, 8.40 of 9.73 ms, 0.064 ms of arithmetic, 0.034 ms per 1,000 context tokens, about 1.1 ms at 32,000, 119 tokens/s at most: all as in the lesson. Skipped: the 0.66% / 139x rate comparison and the 16,384-token anomaly. Added, outside the explain-back: the "weights are 98% or more of the read" in the reader's misconception line. The lesson does not say that, and it is wrong at 32,000 tokens (14.14 of 15.98 GB, about 88%).

**5. KV cache size: correct, complete enough.** The formula, 56 and 12 KiB, GQA 4 vs 28 heads, 392 KiB without, 12.63 GiB = 236,544 tokens, 57 of 64 users fit, 300 at 768 fit: all match. Skipped: the 90% budget, the 32,768-token window, and the cache being the binding limit rather than weights or arithmetic (only partly covered). Nothing added.

**6. Latency metrics: correct and complete.** The TTFT, E2E, TPOT and ITL definitions, p99 19.5 vs 132 ms at 64 users, and "name the metric and the statistic" all match. "Its TTFT is about 0.8 ms smaller" matches the 0.84 ms. Skipped: E2E = TTFT + (N-1) x TPOT as a worked check (35.1 + 255 x 9.73 = 2,516 ms). The reader's "1.2 not 1.1 ms" is within rounding of the table, not an error.

## Where the lesson itself is probably unclear
1. **Section 2, long-context paragraph** (10.6 ms of attention, "25 times the read", "not measured", overlap with Python). Three caveats in one paragraph, "explicit mask" and FlashAttention unexplained, and it blurs the clean picture of a cached step. The reader followed at 3 of 5, the lowest. The reader's proposed fix (one main-line sentence, rest in an aside) is sound.
2. **Section 3, "118 vs about 100".** The lesson says hardware lesson 4 "rounds the same count" to about 100, and the reader cannot reconcile 118 with 100. The table's "Step-cost rule" column also omits the "+ overhead" that the formula includes.
3. **Section 5, memory-budget sentence and "7.22 requests".** Ten figures with mixed GB and GiB, and the 7.22 line invites the reading that a request reserves its full window. The lesson never says a request holds only the tokens it has so far.
4. **Section 4, attention's arithmetic over the cache** is left out of the decode rule with no reason given, so the rule looks incomplete at long context. FlashAttention is never connected to the toy-vs-desk difference in how much attention costs.
5. **Section 6, "API server" and "engine core"** appear without introduction; the cause of the 132 ms pauses (prefill sharing a step) is only pointed to.
6. **Section 1's 1.44x remark** invites "recomputation is cheap in practice"; the lesson should say the toy hides the cost under fixed overhead.
7. **"Lesson 0's sketch ... passed kv"** may not be in lesson 0's summary, which the reader says contains no such sketch (not checked here).
