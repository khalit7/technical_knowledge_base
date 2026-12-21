# Checker v3: lesson 1 against the reader's EXPLAIN BACK answers

## Verdict per section

**Opening: correct, mostly complete.** Numbers match. Skipped: open-loop timing is why a 10 s run shows 39.2 s waits. Added: "the difference is in how the server holds requests" (the lesson says this later).

**1 Routes and handlers: correct, complete.** Skipped: the route table, token not encrypted, the unbounded `limit` bug, 429/408 retry exceptions.

**2 Concurrency: correct, complete.** Skipped: 5 requests in flight on average, the Little's law link, the open-file fault. "40 threads give 400 a second ... 600 gives 393 finished" matches.

**3 Event loop: correct, mostly complete.** Skipped: the 600-a-second p50. The httpx caveat is stated correctly.

**4 Blocking: correct, complete.** Skipped: the health-check table numbers and the "line grows" mechanism (closed aside).

**5 Workers and GIL: correct, mostly complete.** "about 190 ... loop or 40 threads" matches 192/183. Skipped: the 40 ms socket setting, the 32.8 a second for four one-thread workers, the 3.9 times figure.

**6 Streaming: correct, complete.** Skipped: "60 times", the 0.8 ms headers, credit spent first.

**7 Containers: correct, mostly complete.** Skipped: 381 ms start, 31 MiB, memory limit and OOM killer, "not a small VM". Slight over-attribution: "libraries by hash" appears only in a closed aside (--require-hashes).

**8 Graceful shutdown: correct, mostly complete.** Skipped: the SIGKILL-at-once row, reset vs refused, exit 143 behind an init, the image's own 30 s bound breaking the rule.

No statement in any explanation is wrong, and nothing was added that the lesson does not say.

## Where the lesson itself is probably unclear

1. **Section 8 vs the opening promise.** The opening says "stop it without dropping a request", yet every graceful row shows the 1.3 s message reset. The explanation lists outcomes and never says how requests are saved; that answer (stop traffic first) is only in the interview box. What a client sees when a stream is cancelled, and whether the credit or half reply is kept, is not in the main line.
2. **Section 3 vs 6 and the summary, httpx.** The main line says the real client made the loop slower than threads (97.3 vs 385 a second), yet streaming and the summary present the loop as simply handling many streams. The reader could not reconcile them, and the summary omits the caveat.
3. **Summary wording.** "One process took 600 waits a second" conflicts with 593 finished at 600 offered (offered and finished conflated).
4. **Section 4.** The table's slowest check (6,937 ms) vs the text's 13.2 s is reconciled only by "first repeat", not labelled. Who sends a health check and what a failure does (copy removed or restarted) is never said, so the stakes rest on one sentence.
5. **Section 5.** The explanation dropped the 40 ms setting and the uneven spread, which suggests those main-line detours do not carry the section. Why 40 threads have a worse p99 (235 ms) than the loop (170 ms) is unexplained.
6. **Section 7.** "Lock file" gives no sign in the main line that versions are pinned with hashes.
7. **Opening setup paragraph.** One sentence carries five ideas; the explanation dropped Poisson, open-loop and due-time timing entirely.
