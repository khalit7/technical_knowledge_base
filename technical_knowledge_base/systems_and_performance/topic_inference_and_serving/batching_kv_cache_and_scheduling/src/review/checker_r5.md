# Checker v5: lesson 4 against the reader's EXPLAIN BACK answers

## Per section

**Where we are:** Correct and complete for what it covers. Added nothing wrong. Skipped: the "what that could not say" gap, the By-the-end goals, the setup details (closed loop, medians of 3 repeats, "one run" for chat). Harmless.

**Desk card:** Correct. Skipped the 0.57 GiB reserve figure and the 14.28 GiB vs 14.14 GB reconciliation (aside; the reader notes it). No errors.

**1 Fragmentation:** Correct. Skipped: reserved/internal split while answers are being written (lesson: share holding data is lower still before answers finish), the desk's cache never above 12.5%, the "tempting but wrong" point (a full cache is full of promises). Added nothing the lesson does not say. Note: the reader's question about the paper's 20.4% to 38.2% even with exact lengths is a real gap in the lesson (see unclear list).

**2 Paging:** Correct. Skipped: the 94.3% figure, the 27x faster median first token, the toy's 488 preemptions, the quarter-memory run (1,112 vs 1,730 tok/s), the 205/256 changed answers' cause stated in full (the reader does give batch invariance), block names, the OS analogy, the step-through. Nothing wrong or added.

**3 Capacity:** Correct. Skipped: the null block's reason, 3,695/12 = 307 at the default cap (and cap 256 stopping it first), the "last block first" rule, the at-scale 70B example, "last token never fed back" reason. The explain-back states the last-token fact but not its reason; acceptable.

**4 Preemption:** Correct. Skipped: the rebuild costing one token (named blocks still in the queue), per-wave pauses at 320 (2.8 s median), the fp8 and swap asides, the wave-of-256 comparison. One small imprecision: "a prefill rebuilds whatever was taken" is fine; "2.3% fewer at 292" matches the lesson. Nothing added.

**5 Prefix caching:** Correct. Skipped: the 62.2 ms / 8.62x at 16 users, the 2,056-token prefix and the 8 role-marker tokens that are recomputed because only full blocks are named, the hit-rate aside, SGLang, DeepSeek 56.3%. Nothing wrong.

**6 Eviction:** Correct. Skipped: the experiment's design (A, B, filler, C), the no-partial-hit inference, the unnamed-block exception to LRU, offloading. The "survived 3,712, gone after 3,840" figures match. Nothing wrong.

**Summary:** The reader's remark is accurate: "the oldest is reused first (LRU)" omits that unnamed partly filled blocks go to the front. Their claim that "every formula was taught in the main line" is slightly off: the hit-rate formula is derived only in a closed aside.

Overall: no explanation contains a wrong statement against the lesson; omissions are all secondary measurements and mechanisms.

## Where the lesson itself is probably unclear

1. **Section 6, first two paragraphs.** The no-partial-hit sentence ("go within 32 blocks of one another, two filler requests, a band ... between 232 and 240") is hard to parse, and the gauge arithmetic is dense. The reader's explanation recovers the key idea but needed three rereads.
2. **Section 3, "Where freed blocks go".** Uses block names before section 5 defines them; "last block first" has no reason given.
3. **Names forward reference (section 2 to 5).** "Full blocks get names" says nothing about what a name is; the reader asks for it earlier.
4. **Section 2, after the toy table.** Quarter-memory comparison, 488 preemptions and 205 changed answers come in a row; the point of the quarter-memory comparison (preemptions cost throughput) is not stated.
5. **Section 1, the paper's 20.4% to 38.2%.** Not explained why exact-length reservation still wastes most of the cache.
6. **3,695 usable vs 3,696 blocks** in section 2, used before section 3 explains the held-back block.
7. **Section 4, the 292-wave pause:** 54 steps and 31 ms appear in the main line but are derived only in the aside.
8. **Desk intro:** why a larger cap needs more activation memory is only in the aside; no one-line warning that vLLM does not guarantee room to finish.
