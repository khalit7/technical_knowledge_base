# Checker v3

Overall: every explanation is correct on numbers and mechanisms; no wrong statement found. Gaps are small omissions, two overstatements, and several places where the lesson itself is unclear.

## Per section
**Opening:** correct, complete (0.065 vs 9.73 ms, 150x; 117 vs 14.3 ms). Nothing added.

**1. Autoregressive generation:** correct (last-position scores, N x P + N(N-1)/2 vs P + N - 1, 213x, 6.2 to 117 ms, 2.30 vs 1.60 s hidden by overhead). Skipped the 10.4 s vs 2.5 s desk estimate. Slightly loose: "grows with the square of the answer's length"; N x P is linear in N.

**2. KV cache:** correct (causal argument, query only for newest, prefill fills cache, 1.60 vs 2.30 s, bf16 rounding). Skipped GrowingCache/dim=2, the float32 test, 12,288 B. Overstatement: the reader says the rise is "because attention works over every kept key and value". The lesson says so but adds that the cause was not measured and bytes are not the cost (25x read time).

**3. Prefill:** correct (one read for n rows, max(8.40, n x 0.059) + overhead, crossing 142, 0.92n vs 131, 202 then about 210 TFLOP/s, attention as residual). Skipped why 13.05 vs 14.14 GFLOP (output layer only at last position) and the 91 to 95% explained range.

**4. Decode:** correct (0.064 ms vs 8.40 ms, intensity about 1, 1.45 TFLOP/s = 0.66%, 0.034 ms per 1,000 tokens, 12% at 32,000, 8.42 of 9.73). Overstatement, quote: "the other 1.31 ms isn't launch overhead (vLLM uses CUDA graphs)"; the lesson only says it is not "kernel launching one by one from Python". Skipped the 139x rate gap with prefill.

**5. KV cache size:** correct (formula, 56/12 KiB, GQA 7x = 392 KiB, 28.22 = 14.28 + 1.31 + 12.63 GiB, 236,544 tokens, 64-token blocks, 14.0 vs 98 GiB, 57 vs 8 users, prefix caching). Skipped the 32,768 window (7.22 requests) and the 300-user row. Added: "recompute it later" read as re-prefill (inferred, not stated).

**6. Latency metrics:** correct (definitions, 2,516 ms, 34.26 vs 35.1, TPOT p99 19.5 vs ITL p99 132). Skipped why median TPOT 18.3 exceeds median ITL 12.1, and the mean-weighting box. Added: the "2,048-token budget gives about 120 ms" inference (not in the lesson).

**Summary:** correct, complete.

## Where the lesson is probably unclear
1. **Section 6, 64-user paragraph:** relies on mixed prefill-and-decode steps not taught until lesson 3; 12.1 ms and 132 ms unexplained. The reader's one-sentence fix is sound.
2. **Section 2 code caption:** key-value heads (14 query to 2) appear before GQA is defined; "explicit mask" unexplained; the 14.3 ms is unexplained in the main line.
3. **Section 3 parenthesis:** "118 ... about 100 ... the 0.5B's 94" cannot be reconciled; 94 appears from nowhere.
4. **Section 4:** "what it is, a closed aside below says", but the aside says it is not split (broken promise). The 0.2 ms excess at 16,384 tokens is unexplained, and the summary's "plus about 1.3 ms" reads as constant. The factor 4 in "4 x 28 x 3,584" is not derived (section 3 uses 2 x width x n^2). The table header "Context (prompt tokens)" conflicts with the definition of context.
5. **Section 1:** the superlinear 4,096 to 8,192 jump has no stated cause; "course world", "canonical run" and "lesson 0's sketch ... kv" are undefined.
6. **Section 5:** "it already has 12.63 GiB" reads as occupied, not reserved; why 90%, and the admission policy, are unexplained.
7. **Summary:** MLA is listed as a defined term but appears only in a closed aside.
