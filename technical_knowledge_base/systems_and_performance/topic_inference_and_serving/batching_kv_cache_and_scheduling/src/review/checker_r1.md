# Checker report, lesson 4 (text_v1), against the reader's EXPLAIN BACK answers

## Per section

**Intro/puzzle/setup**: Correct, complete for the three questions. Skips setup details. Nothing wrong added.

**Desk figure**: Correct. The reader's 14.28 GiB vs 14.14 GB confusion is a lesson gap (never reconciled).

**1 Fragmentation**: Correct, nearly complete (three kinds, 4,153 vs 554, 13.3%/86.7%, 56 vs 64, 20.4% to 38.2%). Skips the "Tempting, but wrong" (full cache holds promises), the aside (limits of 1,024 and 2,048 give 46% and 25%), check-yourself.

**2 Paging**: Correct (any free block when the last is full, table[p // 64], 5.7%, 403 vs 56, 2.3x requests, 1.6x tokens/s). Incomplete: skips the code and stepper, the quarter-memory row (slower than slots), the toy's preemptions, the 205 of 256 changed answers (only the identical-at-16 case is given), the "why 64" aside.

**3 Capacity**: Correct. Skips the 307 vs 308 note, the 280/288/290 waves, AT SCALE (70B, 790 users), check-yourself.

**4 Preemption**: Correct on mechanism, 1.8 s, 6.2 s median, 9.5%, 17%. Skips the 2.3% at 292 and 0.57 s catch-up, the 320 wave, longest pauses, the 23.4 to 28.3 ms note, all three asides. The reader's suggestion that the pause is a wait for room is its own inference; the lesson says the pause's parts "were not measured separately".

**5 Prefix caching**: Correct (hash chain, 2,084 to 36 tokens, 15.5 vs 142 ms, prompt order, full blocks only). One imprecision: "requests per second rose 5.67 times, because long prefills no longer slowed everyone's decode steps"; the lesson gives that slowdown (60.6 vs 11.3 ms per token) as an addition to the saved prefill, not the sole cause. Skips 8.62x and the 1-user row, blocks held once, the date example (0 of 32), the 9 unshared tokens, the hit-rate aside, SGLang, DeepSeek 56.3%.

**6 Eviction**: Correct (queue rules, LRU, survived 3,712, gone at 3,840, 57% gauge). Skips the A/B/filler/C protocol, why survival slightly exceeds one room (unnamed last blocks reused), the offloading aside.

**Summary**: Correct; skips formulas and terms table.

Nothing the reader added contradicts the lesson, apart from the two points marked as inference or imprecision.

## Where the lesson itself is probably unclear
1. Section 2's stepper has C take block 0 (A's) while blocks 8 to 23 were free longer; section 6 says freed blocks go to the back. Flagged twice by the reader.
2. Section 2 code: `self.bs` undefined (read as batch size), shapes and padding of short tables unstated.
3. The 205 of 256 changed answers: not tied to lesson 2's batch invariance.
4. Section 4: 9,671 tokens/s vs lesson 3's 4,128 unexplained (shorter prompts); "the rule above" names no rule; what a pause is made of is unsaid.
5. 403 vs 3,695 / 9.2 = 401: arithmetic not shown; "usable blocks" appears only in section 3.
6. Prefix caching: "when a request ends, keep its blocks" vs sharing among 16 concurrent users; when a block becomes shareable is unclear.
7. "The filler never ran all its requests at once" (57% gauge): no reason given.
8. Weights 14.28 GiB vs 14.14 GB, vLLM's working memory, why cap 512 shrinks the room, the held-back block's purpose, and 12.5% vs about 15% (64 x 554 / 236,544): unexplained in the main line.
