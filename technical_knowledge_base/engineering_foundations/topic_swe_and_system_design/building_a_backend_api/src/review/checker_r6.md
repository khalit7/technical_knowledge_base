# Checker v6: explain-back answers against the lesson

No explanation contains a wrong statement, and none adds anything the lesson does not say. They are accurate but selective; omissions per section:

- **Opening.** Correct (10.0 a second, p99 39.2 s vs 103.5 ms, open loop, v1 in dictionaries). The reader's question on what "finished per second" is divided by is a real small gap: the lesson says "until the last answer" but not that the span starts at the first send.
- **1. Routes.** Correct. Skipped: path and query parameters, 405, the OWASP paragraph, the "valid token is not permission" point, and why the id is signed although the user is looked up (the signature proves the server issued it).
- **2. Concurrency.** Correct (holding rule, 10 and 400 a second, p99 102.8 ms, 393 at 600, places ran out not CPU).
- **3. Event loop.** Correct (about 60 waiting, p99 102.3 ms, threads 393, httpx about 100 vs 385, async is neither faster nor parallel).
- **4. Blocking.** Correct on the idea (10 a second, p99 39.3 s; health check waits seconds vs under 1 ms in the one-thread server; fixes: def, to_thread giving 49 a second, async library). Skipped: the table values (402.7 ms, 6,937 ms), the eight check times, why the line grows, asyncio debug mode.
- **5. Workers and GIL.** Correct (192 / 183 / 740 / 188; cores as places; v1 cannot use workers). Skipped: the 40 ms socket effect, the 3.9 times, loop workers at 600 a second equalling one loop, four one-thread workers at 32.8 a second.
- **6. Streaming.** Correct (SSE shape, async for, 41.8 ms vs 2,520 ms, same total, needs the loop). Skipped: the 60 times, the total-time formula, the 200-status-before-the-reply caveat (only in an aside).
- **7. Containers.** Correct (layers, digest, hashes, code last, limits, PID 1 and exec form).
- **8. Shutdown.** Correct (SIGTERM and SIGKILL, 10 s, 137, bounded drain 5 s giving 633 tokens and exit 0, shell as PID 1 keeps taking work, move traffic first). Skipped: the SIGKILL-at-once row, exit 143 behind an init, the three different outcomes of the 1.3 s message as a result, the image's own 30 s bound.

## Where the lesson itself is probably unclear

1. **Section 4, health-check numbers.** The table does not say whether it shows repeat 1 or medians. Repeat 1's eight times have a median of about 450 ms, not 402.7 ms, and the text's "slowest in any repeat 13.2 s" sits beside a table slowest of 6,937 ms. "The expert's count" is unintroduced in the main line.
2. **Section 8, reset vs refusal.** A reset is defined as "something accepted the connection", yet uvicorn is said to have closed its listening socket and the client got a reset. The reader expected a refusal. The answer is deferred to A6.
3. **Section 8, drain bound.** The main line never says the first two variants used the image's 30 s bound; only a closed aside does.
4. **Section 3, httpx sentence.** It reverses the section's result with the vague "client's own bookkeeping" and never says what v1 should do.
5. **Section 7, "limits are part of the package".** Every example sets limits at docker run, so it reads as if the image carries them. How a run replaces CMD is also unsaid.
6. **Section 5, 40 ms.** A loose fact in the main line; whether the table includes it is left to an aside.
