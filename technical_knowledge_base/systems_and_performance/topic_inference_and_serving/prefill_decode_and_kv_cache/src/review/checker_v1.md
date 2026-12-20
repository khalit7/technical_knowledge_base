# Checker, lesson 1 (text_v1), against the reader's EXPLAIN BACK answers

I re-derived the lesson's main numbers (150x, 213x, 142 tokens, 0.034 ms, 28.22 GiB budget, 57 users, 2,516 ms); they hold. The explanations are mostly correct; the problems are one overclaim, skipped steps, and shaky places in the lesson.

## Per section

**Opening: correct, thin.** Nothing wrong. Skipped: the first-token 35.1 ms against later 9.73 ms contrast, and the 8,192-token 117 ms figure itself (the reader says only "far longer"). So the reader never took in the number that confused them. Added: nothing.

**1 Autoregressive generation: correct, one imprecision.** Quote: "so the work grows with the square of the answer's length". The lesson says the total grows with the square of the length, and that doubling roughly quadruples only "when the answer is much longer than the prompt"; with P=512 the N x P term dominates at N=256. Skipped: why the last answer token is not run (767, not 768) and the 2.30 s whole-answer time.

**2 The KV cache: correct, complete on the main line.** Skipped: head repetition, the 1.60 s against 2.30 s times, the 10.6/0.16/0.50 ms split. The bf16 near-tie remark matches the aside.

**3 Prefill: correct and complete.** Skipped: why 13.05 GFLOP per prompt token against 14.14 (output layer only at the last position), and the 2,048-token chunking. Quote check: "The rule explains 85 to 95%" is right (91-95% from 512 to 4,096, 85% at 8,192). Not stated by the reader: below 142 tokens the pass is not compute-bound, although the section heading says "compute-bound".

**4 Decode: correct, one overclaim.** Quote: "Each step also reads the KV cache, 0.034 ms per 1,000 tokens of context, which matches the measured rise up to 32,000 tokens." The lesson says it matches within 0.03 ms except at 16,384 tokens, where the measured rise is 0.2 ms above the read (0.75 against 0.55), "not explained here". The reader dropped that exception. Skipped: the 139x rate ratio.

**5 KV cache size: correct, complete.** Skipped: the 300-user row and the remark that a chat's next turn is re-prefilled without prefix caching.

**6 Latency metrics: correct, one omission.** Skipped: the 35.1 ms (client, median) against 34.3 ms (engine, mean) TTFT difference and its 0.8 ms and 1.2 ms parts; the check E2E = 35.1 + 255 x 9.73.

## Where the lesson itself is probably unclear

1. **Toy against desk in the opening.** "on a server written by hand without that store, the token written after 8,192 others took 117 ms instead of 14.3 ms" sits next to the desk's 9.73 ms with no machine named; a reader reads 14.3 ms as slower than the desk. Name the 0.5B toy there.
2. **14.14 GB against 14.28 GiB.** Sections 0-4 say the weights are 14.14 GB (the multiplied ones, without the input table); section 5 says "the weights take 14.28 GiB". Never reconciled (units and which weights). Section 4's formula also adds GB to KiB.
3. **"3.4 times" (end of section 2) against "3.2 times" (section 3).** Different baselines (a decode step, 9.73 ms; a 1-token prefill, 10.2 ms), not said.
4. **Section 2 code caption.** "2 groups, its key-value heads" comes before grouped-query attention is defined; the "Why the toy repeats its key-value heads" paragraph follows a closed aside and looks like main text.
5. **6.2 ms plus 10.6 ms against 14.3 ms** at 8,192 tokens (section 2): the parts do not sum, and the overlap is not said.
6. **767 against 768** (section 1): the unrun last token is explained only by section 2's drawing.
7. **Section 6, 64 users:** why TPOT's median (18.3 ms) is well above ITL's (12.1 ms) is not explained.
8. **"matches within 0.03 ms"** (section 4) sits beside a 0.2 ms exception; reads as an overclaim.
