# Checker v5: lesson 7 against the reader's EXPLAIN BACK answers

## Verdict per section

0. Where we are: correct and complete. Adds nothing the lesson lacks. Skips "from none to about 2 s" and the "third wave" detail (minor).
1. Runtime: correct. Skipped: vLLM's 90% rule and trial step. It compares 175,512 with 236,544 without saying vLLM's figure is FlashAttention 2's (222,208 on FlashInfer, the same backend as SGLang). "Every later difference comes from a decision" is fine.
2. Radix cache: correct, complete on split, lock, LRU leaf eviction, min(prefix, length - 1). Skipped: a parent becomes evictable once childless; the walk does not enter the scripted-answer node; 62 of 64 requests match the prediction.
3. Radix tree against hash blocks: correct. Quotes check out (79.5 / 74.5 / 78.4; 36.9 / 46.3; "SGLang with pages of 64 would likely match" is hedged in the lesson too). Skipped: the 18 equal whole-document hits and vLLM's 8 partial hits.
4. Scheduling: correct on fcfs 45.9% / 6.0 s, lpm 87.5% / 1.7 s, dfs-weight 86.6% / 1.5 s, ceiling 88.5%, vLLM 59.9%, the 128 fallback, lpm without a starvation guard. Skipped: in-batch prefix caching (the reader could not state it), the 192-question runs (77.9%, 90.8%), the roomy-pool result (85.5 vs 77.5), hrrn, which does age requests.
5. Prefill-first: correct. Skipped: why it is the default (the lesson's stated reasons); the log-probability rule is stated correctly.
6. Trade: correct on all medians and p99s, 9 batches against about 16 mixed steps, and the p99-hides-the-pause point. Slight blur: "each gap holds about 2 to 4 prompts" (lesson: p99 about 2, longest about 4). Skipped: Little's law, the by-hand count, 256 users.
7. Routing: correct. Skipped: queued load only breaks exact ties.
Summary: correct. No statement in any explanation contradicts the lesson, and nothing was added that the lesson does not say, apart from the reader's own inferences noted above.

## Where the lesson itself is probably unclear (from the explanations and my read)

1. Section 4, in-batch prefix caching. Real defect. "Moved to the back of the queue ... the others still join it" conflicts with "a follower in that next batch computes the shared part again" and with "in-batch prefix caching prevents" side-by-side duplicates. The reader could not state the mechanism.
2. Overlap scheduler and "prefill batch" are used in sections 1, 2 and 4 but defined only in section 5 and its aside. Sections 2's insert timing and 4 depend on them.
3. Section 3 numbers: documents are "1,000 tokens", "1,017" reused, "about 1,030" in section 4's aside; the 14-token template giving vLLM 0 is never said to be "under one block". The scarce-cache paragraph packs eight numbers; "a free queue tail first, last block first" is ambiguous.
4. Section 6: the 6.3 ms is never stated as 59.0 minus 52.7; a prefill of 512 tokens is "about 31 ms" yet the first-sent prompt takes 41 to 48 ms (a batch of one costs more, never explained); the first gap is 258 ms against 251 ms with no reason.
5. Section 5's default rationale: "avoids decode rows reading cache" only moves that cost, and the "mixing price" was measured on FlashAttention 2, not FlashInfer; the lesson admits it is unmeasured but still presents it as a reason.
6. Summary overstates: "with mixed steps it matches vLLM ... the step rule decides" against section 6's worse tails and the closed loop's default-chunk mixed run (771 ms, p99 gap 256.5 ms).
7. Section 7: the motivating example (433-token turn reusing 323) is below the 1,024 gate, so it never triggers the router; the gate's reason ("Indexer prefix scans are truncated") is unexplained.
8. Section 1 main line quotes the 9.37 GiB and 7.0 GiB without the weights (14.3 GiB) or card size (31.8 GiB); only the aside adds them up.

