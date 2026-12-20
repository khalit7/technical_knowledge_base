# Checker v4: explain-back answers against the lesson

Verdict: no explanation states anything wrong. Every number I checked (0.065 vs 9.73 ms, 213x, 142-token crossing, 0.92n vs 131, 202 TFLOP/s and 91%, 0.66%, 56 KiB, 12,288 B, 392 KiB, 236,544 tokens, 57 users, 2,516 ms, 0.84 ms, 132 vs 19.5 ms) matches the lesson. Nothing added beyond the lesson (the 119 tokens a second and 0.84 ms come from closed asides, but are in the lesson).

## Per section (correct; what was skipped)

**Opening**: Correct, complete.

**1 Autoregressive generation**: Correct. Skipped: the 2.30 s whole answer; the point that the toy's 213x work costs only 1.44x time because overhead hides it; the reason for growth between 512 and 4,096 tokens (the lesson gives none).

**2 KV cache**: Correct. Skipped: why the step still rises to 14.3 ms at 8,192 (attention reads every kept key and value; the explanation gives the number, not the cause); "the cache stores what layers computed, not the tokens".

**3 Prefill**: Correct. Skipped: why a prompt token is 13.05 GFLOP but an answer token 14.14 (output layer runs only at the last prompt position), which is the lesson's answer to "is the work the same?"; the rule's 91 to 95% coverage; the 32.8 vs 33.1 ms note; chunked prefill.

**4 Decode**: Correct. Skipped: the unexplained 1.31 ms; the 246,600-token point where cache equals weights; "twice the FLOPs does not help".

**5 KV cache size**: Correct. Skipped: the 28.22 GiB budget at 90% and 14.28 GiB of weights; the 32,768-token window and 7.22 requests; prefix caching keeping finished blocks; that 236,544 is shared by all users.

**6 Latency metrics**: Correct. Skipped: why median TPOT (18.3 ms) exceeds median ITL (12.1 ms); the 2,048-token step behind the 132 ms; that a mean TPOT weights requests equally while a mean ITL weights gaps equally; the 2 ms around the prefill.

**Summary**: Correct. Skipped: the 545 vs 568.1 ms attention check.

## Where the lesson itself is probably unclear

1. **Section 6, "Why both TPOT and ITL"** (hardest, reader FOLLOW 3): rests on the 2,048-token step budget, found only in a closed aside of section 3, on lesson 3's 11.24 ms, and on an unstated workload (the 64 users' prompts).
2. **Section 1, "Beyond that, the step grows"**: a reason is given only for 4,096 to 8,192; 512 to 4,096 is unexplained.
3. **Section 1, toy loop**: `logits [1, vocabulary]` suggests scores only at the last position, while the prose suggests they are computed everywhere.
4. **Section 3**: "118 / 94 / about 100" does not say which model the hardware lesson's "about 100" refers to; "scheduler" is used before section 6 defines it.
5. **Section 4 rounding**: formula gives 8.41 ms and a remainder of 1.31 (9.73 - 8.41 = 1.32); the aside says 8.42 ms.
6. **Section 2 caption**: key-value heads and GQA are packed into one clause, three sections before GQA is taught.
7. **Opening and section 5 units**: 14.14 GB vs 7.6 B x 2 = 15.2 GB is explained only in a section 5 aside; 14.14 GB vs 14.28 GiB reads as two amounts; "canonical run" and "world numbers.json" appear undefined; why 90% is not said.
8. **Section 6 vs lesson 0**: "64 requests in 2.5x the time of one" and 11.24 ms per step (1.16x) are not reconciled.
