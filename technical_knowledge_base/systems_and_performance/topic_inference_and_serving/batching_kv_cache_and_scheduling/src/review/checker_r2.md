# Checker v2: lesson 4 against the reader's EXPLAIN BACK answers

## Per section

**Where we are.** Correct. Carries "shrinks the room to 224,256" without explanation (section 3). Numbers check (15.0%, 56, 291).

**Desk card.** Correct but thin: omits the three working-memory items; no reconciliation of 14.28 GiB with 14.14 GB (the lesson never says it is the input table), and the card's total memory is never given, so 12.63 cannot be checked.

**1 Fragmentation.** Correct, complete. Skipped the 13.3% = 554/4,153 arithmetic and the aside's limits. "554" (versus 57 + 498 = 555) is explained only in section 3's n - 1 rule.

**2 Paging.** Correct: blocks, table[p // 64], p % 64, 5.7%, 403 vs 56, toy 2.3x, 1.6x, 27x, 205 of 256 differing by batch invariance. Skipped 94.3% and the 488 preemptions (aside only). Nothing added.

**3 Capacity.** Correct: usable blocks / blocks per request, n - 1, 3,503/12 = 291, exact N - 291, 307 with the 256 cap binding first, 403 on chat. Skipped the 280 to 291 waves and the 70B box. Gap: activations grow 0.51 GiB but the room falls 0.65 GiB; the other 0.14 GiB is unnamed.

**4 Preemption.** Correct on the main line (291 free of 292, 63 x 29.1 ms = 1.83 s, 2.3%, 9.5%, 17.5%, 9.7 s). Skipped the 0.61 s tail, 187 preemptions, 2.8 and 6.2 s pauses. Nothing wrong added.

**5 Prefix caching.** Correct: hash chain, 36 vs 2,084 tokens, 9.17x, 8.62x, 5.67x, shared text first. Skipped 11.3 vs 60.6 ms per token and the 8 trailing tokens. Reader says the page does not give why a key depends on earlier tokens; it states it ("a key depends on every earlier token"), without a reason. Aside title "98% at 16" vs measured 97.53% is a rounding nit.

**6 Eviction.** Correct: LRU, survived 3,712 blocks, gone at 3,840 vs 3,695 usable, 57% gauge counts cached finished blocks as free. Skipped the 128 x 16 estimate and why it outlived one room (aside). Nothing added.

**Summary.** Correct. "Held-back block" purpose never given. Figure says "medians of 2 repeats", sources say "3 and 2".

## Errors the reader exposed

1. Section 2 step list: A's third block has 22 of 64 (42 more tokens), B's first has 40 (24 more). B fills first, so B should get block 4 and A block 5 (A's table 0, 1, 2, 5). The lesson has them reversed (the figure likely too).
2. "The block freed last is handed out first": A's blocks 0, 1, 2, 4 are freed "at once", so the order is undefined and C's block 0 is unexplained.
3. The toy's rule (last freed first) reads as opposite to section 6's LRU; only a closed aside reconciles them.

## Where the lesson is probably unclear

- Section 4's definition and pause analysis: "freed blocks keep their contents and are found by name" needs names (section 5) and the free queue (section 6 closed aside). Highest priority.
- Section 2 step list (errors above).
- Desk card and section 3 memory accounting (14.28 vs 14.14, total memory, 0.14 GiB).
- Opening: why the cap shrinks the room waits until section 3.
- Section 1: reserved vs internal share of 86.7%; 64 users was the loop's limit, not the room's.
- Section 4: the 23.4 to 28.3 ms rise "not measured" collides with lesson 3's compute roof.
- Paging's cost (admitting on the prompt alone, then preempting) is only in an aside.

Fix: put the free queue in the main line before section 4 and correct the step list.
