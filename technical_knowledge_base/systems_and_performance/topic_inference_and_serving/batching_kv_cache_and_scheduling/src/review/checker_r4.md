# Checker v4: explanations against lesson 4

Lesson arithmetic spot-checked (56, 13.3%, 403, 291, 307, 92, 9.17x, 5.67x, hit rates, 12.63 GiB account, 786 users): all hold.

## Per section

**Intro/puzzle/setup: correct, incomplete.** Skipped the fourth measurement detail (15.5 ms vs 142 ms) and the 12.5% vs 15% remark. Nothing added. The reader's "57.75, not 56" complaint is the reader's own sum: 56 needs the prompt counted, which only section 1 says.

**Desk card: correct, one copied error.** Reader repeats: "The 14.28 GiB is larger than lessons 0 to 3's 14.14 GB because it includes the input table and counts in GiB." The lesson says this, but the unit half is backwards. A GiB count is smaller than the same bytes in GB, so counting in GiB cannot make 14.28 larger. Only the 1.09 GB table (plus the 0.10 GiB) explains it. Lesson error. Skipped: the 0.57 vs 1.04 GiB figures.

**1 Fragmentation: correct, nearly complete.** Skipped: "while an answer is still being written the share is lower still", the 12.5% desk figure, the "Tempting, but wrong" box, the limit 1,024/2,048 aside, and the check-yourself (18.6%). Added by reader: "growing means copying" (lesson says it). No wrong statement.

**2 Paging: correct, incomplete.** Skipped: the toy's 488 preemptions and their cost, the quarter-memory run (1,112 tok/s, fewer than slots), 84 of 205 changed answers not from preemption, the 256 identical answers in the control (reader gives it only as "same answers"), the block-size aside. "Because batches differed" is the lesson's account, but the lesson adds that the exact operations were not traced; reader states it as settled.

**3 Capacity: correct, incomplete.** Skipped: the null-block reason, At scale (70B: 160 KiB/token, 786 users), check-yourself (92), "never-used and partly filled blocks first". Reader's "freed longest ago first" is half the rule.

**4 Preemption: correct, one imprecision.** Quote: "an fp8 cache doubles the room". Lesson: 1.87 times (224,256 to 419,840 tokens), not double. Reader also drops the fp8 kernel caveat (FlashInfer vs FlashAttention 2) and writes "removed the preemptions in these runs" without it. Skipped: why the newest request is chosen, the 0.52 s vs 0.57 s distinction, the wave-of-256 aside, 2.8 s at 320, "preemption loses nothing" box. Nothing else added.

**5 Prefix caching: correct, incomplete.** Skipped: 1 user 1.37x requests/s, the prefill 2,084 to 36 tokens, the 8 template tokens after the last full block recomputed, the hit-rate aside, the always-recompute-the-last-token rule, SGLang, DeepSeek 56.3%. The reader's misconception note ("a hit skips prefill entirely") matches the lesson. No added claims.

**6 Eviction: correct, incomplete.** Skipped: no partial hit and why (32 blocks = two fillers), the 128 running vs 57% gauge computation, the free-queue mechanics (front/back) and why the prefix outlived one room. Reader's "all 32 blocks at once" is the lesson's. Nothing added.

**Summary: correct.** Skipped formulas' detail and the glossary; fine.

## Where the lesson is probably unclear (judged from the explanations)

1. **Section 6 and section 3: free-block queue.** Reader reproduced the LRU result without the mechanism, and flagged "the back" as undefined. The queue (named blocks to the back, unnamed to the front) sits only in a closed aside. Biggest gap.
2. **Section 4: "found again" and "costs one token"** depend on block names (section 5), and the lesson never says outright that answer blocks are named too.
3. **Section 1: "The arithmetic accounts for all of it"** is ambiguous: reader could not tell whether reservation was run or computed (it was computed).
4. **Desk card aside: GB vs GiB sentence** is backwards (above).
5. **Section 2 toy results:** many numbers at once; "a quarter of the memory" is used before it is described.
6. **Section 6: "132 requests of 16 (a newcomer still holds 15)"** confuses; **null block** purpose unstated; **70B on 8 GPUs** pooled as one room without saying how.
