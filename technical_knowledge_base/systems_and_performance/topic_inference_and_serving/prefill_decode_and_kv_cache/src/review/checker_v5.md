# Checker v5 (explanations against text_v5)

## Per section

**Opening.** Correct, complete. Nothing added.

**1 Autoregressive generation.** Correct; all figures match (N x P + N(N-1)/2, 163,712 vs 767, 6.2 to 117 ms, 2.30 s vs 1.60 s). Skipped the 213 times figure, the 0.59 ms floor and the "doubling the answer quadruples its work" warning (minor). Nothing added.

**2 The KV cache.** Correct on the main line. Skipped GQA and the FlashAttention contrast with the desk. It states the toy's rise ("because attention still works over every kept key and value") more firmly than the lesson, which says the reasons were not measured.

**3 Prefill.** Correct (91 to 95% and 85% check out). Skipped the Tempting box and the sentence that prompts over 2,048 tokens are prefilled in pieces. The reader's LOST AT is partly wrong: the main line does say the output layer runs only at the last position. What is never given is that layer's size (1.09 GFLOP) for the 7B, so 13.05 still cannot be checked on the main line.

**4 Decode.** Correct, with two omissions. (a) "matching the measured rise within 0.03 ms" drops the text's exception at 16,384 tokens (0.75 vs 0.55 ms). (b) "fewer bytes per token": the text says per step, and also lists batching and speculative decoding (several tokens per read).

**5 KV cache size.** Correct (28.22 = 14.28 + 1.31 + 12.63; 57 users; 392 KiB). The reader's "236,490 by hand" is not a defect: 12.63 GiB is rounded, and 3,696 blocks x 64 = 236,544. Skipped the Tempting box and the fp8 and larger-model asides.

**6 Latency metrics.** Correct. Skipped why TPOT hides pauses: its 255 gaps average the few long ones away, while ITL keeps each one. This is the core of why 19.5 and 132 ms differ.

**Summary.** Correct. Nothing added.

## Where the lesson itself is probably unclear

1. **Section 6, the 64-user paragraph.** The reader could not picture how 64 users share a step with new prompts. The token budget and prompt pieces are taught only in closed asides. This is the biggest gap.
2. **Summary: "The desk serves one user at a time."** This contradicts section 6's 64-user measurement. Reword it as "this lesson served the desk one user at a time".
3. **Section 5, the memory paragraph.** It nests three parentheses and gives three weight sizes. It does not say whether the course's 0.9 gives more or less room than vLLM's default.
4. **Section 5, the motto "until its request ends".** It sits just after the text saying finished requests' blocks stay in memory (prefix caching). The reader read this as a contradiction.
5. **Section 3, "one pass".** The definition says all prompt tokens at once, but prompts over 2,048 tokens are split (aside only), and the table runs to 8,192 tokens.
6. **Summary: "up to about 2,000 tokens".** The main line shows the rule holding to 4,096. The 2,048 budget is only in an aside. The attention formula and 545 ms also appear in the main line only in the summary.
7. **Section 2, "only the newest position needs a query".** True for decode. It does not say that prefill computes queries for all prompt positions. The reader asked exactly this.
8. **Section 4, the 1.31 ms (13% of the step).** It is unexplained, and the lesson rules out launch overhead. The 0.2 ms excess at 16,384 tokens is unexplained too.
9. **Opening.** "150 times cheaper" holds for 512 tokens only. A hint that it depends on prompt length would prevent the misconception the reader named.
