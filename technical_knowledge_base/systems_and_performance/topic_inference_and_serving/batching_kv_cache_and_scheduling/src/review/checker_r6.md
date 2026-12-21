# Checker v6: lesson 4 against the reader's EXPLAIN BACK answers

Overall: every explain-back is correct against the lesson; I found no wrong statement. Differences are omissions and two small additions.

## Opening
Correct. Skips setup details (closed loop, one run) and the 12.5% versus 15% reason. Added: nothing.

## 1. Fragmentation
Correct (4,153 against 554, 13.3%, 86.7%, 56, the paper's 20.4% to 38.2%). Skipped: the paper's three reservation rules, that the figures were computed, not run on a reserving server, the desk's 12.5% peak.

## 2. Paging
Correct (p // 64, 5.7%/94.3%, about 403, 2.3x, 1.6x, 27x, exact control). Skipped: the stepper walk-through, the quarter-memory run (1,112 tokens/s, below the slots' 1,730), 488 preemptions, and the 205 of 256 answers that differed (batch invariance). The last is the biggest omission: the reader says only "exact".
Added: "16 x 1,024 x 12 KiB" for the 192 MiB; the lesson does not say it (arithmetic right).

## 3. Capacity
Correct (ceil formula, null block, 3,503/12 = 291, N-291, 307, 403, free-queue order). Skipped: the room figures (3,504 blocks, 224,256 tokens), why 308 became 307, the 70B at-scale figure.

## 4. Preemption
Correct (newest request, front of queue, pauses 1.8/2.8/6.2 s, 2.3% and 9.5%, 17.5% and 9.7 s, swapping no help, recompute only). Skipped: the 54 steps at 31 ms behind the pause, that rebuilding costs one token, why the wave itself loses time.
Imprecise: "fp8 double the room (1.87x measured)". The lesson says 1.87x, not twice, and gives why. The fp8 results and kernel caveat are not mentioned.

## 5. Prefix caching
Correct (hash chain, 2,084 to about 36, 9.17x, 5.67x, stored once, date example, 8 leftover tokens). Skipped: the 5.67x has two causes in the lesson (own prefill shorter; other requests' decode faster, 11.3 against 60.6 ms); the reader gives only the second. Also skipped: the 2,056-token template detail, the hit-rate rule (93.4%, 97.5%), DeepSeek's 56.3%.

## 6. Eviction
Correct (free queue, a hit renews, 3,712 survived and 3,840 lost, 57% gauge counts running requests only, offloading 112 MiB at 4 ms against 126 ms, not measured). Skipped: the A, B, filler, C design, the 15 to 16 ms against 141 ms numbers, why the prefix outlived one room.

## Summary
The reader's "unsupported claim" in "What is still open" is fair, but the lesson frames it as a pointer to lesson 5.

## Where the lesson itself is probably unclear
1. Section 2's toy paragraph: "192 MiB", "pages unlimited", how requests were sent, three results packed together; the quarter-memory run seems to contradict the section, and the 205 changed answers did not register.
2. Section 4's main-line pause arithmetic: "that long" points at 10 steps, not 54; "about 26 ms" is unlabelled; the aside is needed.
3. Section 3's "Where freed blocks go": the queue is taught before the prefix cache that motivates it.
4. Section 5: a key depends on every earlier token, with no reason; the two causes of 5.67x compressed to one.
5. The slogan "Memory, not compute, decides how many users fit" against the desk, where the cap of 256 decides first (403 > 256); flagged twice.
6. Opening: dense puzzle paragraph; "untouched" and the cap-512 room shrink in a parenthesis.
7. Sections 1 and 4: reserved turning into internal; why a 292nd request is admitted when 291 fit.
