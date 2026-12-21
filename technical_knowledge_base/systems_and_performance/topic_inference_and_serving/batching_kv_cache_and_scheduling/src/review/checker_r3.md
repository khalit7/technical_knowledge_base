# Checker v3: lesson 4 against the reader's explain-back answers

Overall: every explanation is correct. No statement contradicts the lesson. The gaps are omissions plus two small tilts.

## Per section

**Where we are:** Correct (three measurements, 17.5% loss). Skips workload setup details.

**Desk figure:** Correct. Skips the derivation of 15.04 (31.36 less 15.67 less 0.65) and the 12.61 versus 12.63 rounding.

**1 Fragmentation:** Correct (13.3%, 86.7%, 56 versus 64, 46% at limit 1,024). Skipped: the paper's 20.4% to 38.2%, the "lower still while answers are written" point. Tilt: "must reserve" is stronger than the lesson's "the simplest cache".

**2 Paging:** Correct (p // 64, 94.3%, 403 versus 56, 2.3x, 1.6x, 27x, 488 preemptions). Skipped: the 5.7% last-block waste, the stepper, the OS analogy, both asides. Omits the 121 / 84 split of the 205 changed answers and that the quarter-memory run did worse than the slots.

**3 Capacity:** Correct (n − 1 positions, 3,503 / 12 = 291, N − 291, free-queue order). Skipped: why the room shrinks at cap 512, the 307 versus 308 note, the null block's meaning, AT SCALE.

**4 Preemption:** Correct on policy, pauses (1.8, 2.8, 6.2 s), 63 × 29.1 ms, 2.3% and 9.5%, 17.5% with 9.7 s. Skipped: the 0.52 s tail, the free-block arithmetic (3,503 − 3,212 = 291), the unexplained 256-to-280 slowdown, "vLLM 0.35 has no swap mode". Added (conflation): the last sentence ties the fp8 result to the recompute-versus-swap reason; the lesson keeps them in separate asides, and also says fp8 quality and the kernel change are unmeasured or confounding.

**5 Prefix caching:** Correct (hash chain, 9.17x, 8.62x, 5.67x with two causes, stored once, shared text first). Skipped: only full blocks are named (8 tokens recomputed), the hit-rate aside, SGLang, DeepSeek 56.3%.

**6 Eviction:** Correct (3,712 survived, 3,840 gone, no partial hit, 57% gauge). Skipped: the A/B/C protocol, the 128-to-133 running calculation, why the prefix outlived one room, offloading. It repeats "LRU" without the renewal-on-hit step.

**Summary:** Correct and complete at summary level.

## Additions not in the lesson
None substantive: "must reserve" (section 1) and the fp8 tie (section 4).

## Where the lesson itself is probably unclear
1. **Section 3, shrinking-room paragraph.** Every explanation drops it. "Trial step", "memory outside PyTorch" and "14.53 to 14.69 GiB with the weights" do not match the desk figure's 14.28 or 15.04. The null block is opaque.
2. **Section 3, "What happens to a freed block".** It teaches names and queue order before prefix caching exists. The explanations keep only a bare rule.
3. **Section 4, "The whole wave pays too".** The 256-versus-291 throughput inversion clashes with lesson 3. The 0.52 s and 0.57 s read as one delay. The lesson admits "not explained".
4. **Desk figure accounting.** The 0.65 GiB and the three weight figures (14.14, 14.18, 14.28) come before anything is taught.
5. **Section 6, LRU claim.** The main line asserts it. Only the aside justifies it (a hit renews a block).
6. **Section 1, why contiguous.** "Read by every later step, so contiguous" is a non sequitur. The Orca "three rules" are unexplained.
7. **Section 2, "did worse than the slots".** It compares a quarter of the memory with full-memory slots, which is easy to misread.
