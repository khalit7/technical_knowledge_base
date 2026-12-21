# Checker v2: lesson 1 against the reader's EXPLAIN BACK answers

Overall: all 11 explanations (intro, figure, sections 1 to 8, summary) are correct. No statement contradicts the lesson and every number matches. The gaps are omissions, not errors.

## Per section

- **Intro.** Correct on 10.0 vs 49.0 a second, p99 39.2 s vs 103.5 ms, and open-loop timing. Skips the core setup.
- **Figure.** Correct, complete.
- **1 Routes.** Correct. Skipped: the unbounded `limit` bug, the 500 on a non-ASCII token, retry rules (429, 408), the secret in an environment variable. Overstatement: "the most common API break-in is skipping the ownership check"; the lesson says OWASP lists it first.
- **2 Concurrency.** Correct (10 a second, 400 cap, 393, p99 5.2 s). Skipped: the 300 a second and closed-loop 391 results, the open-file aside.
- **3 Event loop.** Correct (593, p99 102.3 ms, CUDA analogy). Skipped, and consequential: the httpx caveat (97.3 vs 385 a second) and "only one piece of Python runs at any instant" as the reason for the CPU limit. The reader's own question about whether v1 tops out near 100 messages a second shows the caveat was not absorbed.
- **4 Blocking.** Correct (10.0, p99 39.3 s, 0.5 vs 402.7 ms, 6.9 s, fixes). Skipped: the mechanism behind "about 4 requests", and the thread-fix numbers (49.0, falls behind at 600).
- **5 Workers and GIL.** Correct (192, 183, 740, 188; 167 ms as 32 ÷ 192; v1 cannot use `--workers`). Skipped: the TCP_NODELAY fix (529 vs 740), four one-at-a-time workers at 32.8 a second and the uneven spread.
- **6 Streaming.** Correct (41.8 ms, 2,522 ms, 60 times, needs the loop). Skipped: the unexplained 6.7 ms and v3 comparison, the last-token formula.
- **7 Containers.** Correct. Skipped: most layer sizes, the CPU and memory limits (swap, OOM killer), `--host 0.0.0.0`.
- **8 Shutdown.** Correct (SIGTERM, 10 s, SIGKILL, 137 = 128 + 9, bounded drain exits 0, shell swallows the signal). Skipped: the new message at 1.3 s (reset, 200, refused), the SIGKILL-at-once and `sh -c` rows, exit 143 behind an init.
- **Summary.** Correct. Slight conflation: "CMD's program as PID 1 must drain under a bound"; the lesson separates being PID 1 from the bounded drain.

## Added by the reader

Nothing wrong in the explain-backs. Only the questions go beyond the lesson.

## Where the lesson itself is probably unclear

1. **Section 2, architecture paragraph.** Thread, process, event loop, pool, AnyIO and "waits on the loop" arrive together, before the loop is taught.
2. **Section 3, httpx caveat.** It sits in the main line before "model stub" is defined, contradicts the section's message, and is missing from the summary.
3. **Section 4, "about 4 sleeping requests".** It is labelled "reasoned, not measured", and the reader could not reconcile it with the 6.9 s slowest check (about 70 sleeps).
4. **Undefined terms.** "Network port", "socket" and "signal" are used well before section 8 or never defined.
5. **Section 8.** The shell "ignored" SIGTERM with no reason given. The shipped CMD sets a 30 s drain while `docker stop` waits 10 s, which looks like it breaks the lesson's own bound rule.
6. **Intro, p99 of 39.2 s in a 10 s run.** The lesson never says requests are timed until their answer arrives, after the load stops.
7. **Section 6, captured SSE output.** It reads as run together without the blank lines the text describes (possibly a text-export artefact).
8. **Section 1, token.** The lesson never says it is not encrypted: the id is plain text and the HMAC only makes it unforgeable.
