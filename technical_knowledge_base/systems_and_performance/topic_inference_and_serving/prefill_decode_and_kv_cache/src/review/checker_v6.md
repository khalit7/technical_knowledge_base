# Checker v6: lesson 1 against the reader's EXPLAIN BACK answers

## Verdicts by section

**Opening: correct, incomplete.** Numbers match (33.1 ms, 9.73 ms, 150 times, 117 to 14.3 ms). Skipped: the 35.1 ms first token, the 8.40 ms floor, and that the 150 depends on prompt length. Nothing added.

**1 Autoregressive generation: correct, one imprecise phrase.** Reader: "the work grows with the square of the answer length". The lesson gives N x P + N(N-1)/2: with P fixed, linear in N until N is large against P. Skipped: the 213 times ratio, the 2.30 s answer, the 1.44-times caveat, the 2.8 times growth from attention's n^2. The overhead-bound story and 117 ms are right.

**2 KV cache: correct, incomplete.** 1.60 s against 2.30 s, 6.2 to 14.3 ms and the bf16 divergence all agree. Skipped: why earlier keys and values never change, the cache holding keys and values rather than tokens (12,288 bytes against 4), and the trade of recomputing for reading.

**3 Prefill: correct, incomplete.** 13.05 GFLOP with the output layer at the last position, the 142 crossing, 10.2 and 12.8 ms, 202 TFLOP/s at 91%, 91 to 95% and 85%, and intensity 0.92 x n against 131 are right. Skipped: why 142 and not 131, 3.2 times against 512 times, prompts over 2,048 tokens going in pieces.

**4 Decode: correct, incomplete.** 0.064 ms, 8.40, 9.73, 1.45 TFLOP/s, 0.66%, 0.017 ms, 0.034 ms per 1,000 tokens and the 16,384 exception are right. Skipped: the read being 86% of the step, the 1.31 ms being unsplit and not kernel launching (CUDA graphs), the cache at 11.5% of the read at 32,000 tokens, and the 246,600-token break-even.

**5 KV cache size: correct, incomplete.** Formula, 56 and 12 KiB, GQA (4 heads, 7 times, 392 KiB), 12.63 GiB, 236,544 tokens, 57 and 64 users agree. Skipped: the 98 GiB no-GQA case, 7.22 full-length requests, the 32,768 window, prefix caching.

**6 Latency metrics: correct, incomplete.** TTFT, TPOT, ITL, E2E = TTFT + (N-1) x TPOT, 2,516 ms, 34.26 against 35.1 ms, 12 and 128 ms steps, p99 19.5 against 132 ms are right. Skipped: why TPOT and ITL agree for one user, the "TPOT is the average of the ITLs" box, and the 2,048 budget as cause of the mixed step. Nothing added.

**Summary: correct**, though it repeats the "square of the answer" wording.

## Wrong statements
One: "square of the answer length" (section 1 and the Summary), imprecise as above. No invented facts.

## Where the lesson is probably unclear
1. **Section 6, mixed steps.** One pass carrying decode tokens and prompt pieces from different requests takes two sentences; the reader's account is thin there and names it the likeliest place to give up.
2. **Section 3, 14.14 GB against 14.14 GFLOP.** The page never says 2 bytes and 2 FLOPs per weight make them equal. The 1.09 GB input table (excluded from the read) and the 1.09 GFLOP output layer (separate in the 7B) look like one thing.
3. **Section 5, the desk's-card paragraph.** A dozen figures at once; 14.28 GiB against 14.14 GB reconciled only in a closed aside.
4. **The 150 ratio.** The lesson never states which way prompt length moves it.
5. **Section 1, two quadratics.** Recomputation's N^2 and attention's n^2 are not separated, which probably causes the "square of the answer" slip.
6. **Section 4, context table.** Header reads like the growing cache, values are prompt lengths; unclear whether the 128 steps start at that context or average over it.
7. **Section 4, the 1.31 ms.** 13% of the step stays unaccounted for in the main line.
