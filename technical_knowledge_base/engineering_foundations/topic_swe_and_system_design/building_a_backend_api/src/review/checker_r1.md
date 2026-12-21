# Checker v1: lesson 1 against the reader's explanations

Overall: no explanation states anything false. The numbers quoted (10.0, 39.2 s, 49.0, 593, 402.7 ms, 532, 41.8 ms, 381 ms, 137) all match the lesson. The explanations are summaries: they skip the measured details and the fixed procedures below, and each adds one small thing the lesson does not say.

## Per section

**Where we are.** Correct. "It finishes about all of them in about 100 ms" matches 49.0 a second, p50 101.7 ms. Skipped: the same cores in both runs, and the table's p99 of 103.5 ms.

**The app figure.** Correct and complete.

**1 Routes.** Correct but thin. Skipped: the limits on fields ("an unlimited content field is how one request sends you 2 GB"); 4xx means do not resend unchanged, 5xx means a retry may work; the 405 and unknown-path answers come from the router before any handler; the secret is read from an environment variable; a valid token is not permission (the "Tempting, but wrong" item, which is OWASP's first entry). Added: "checkable without a lookup" is the lesson's own words, so it is fine.

**2 Concurrency.** Correct. Skipped: the definition of a thread and of the AnyIO pool; the 40-thread run's 49.0 a second and p99 103.0 ms; the 385 a second measured under steady load; the p99 of 18.8 s at 600 a second; the average of 5 requests in progress; the link to Little's law. The "why only 210" aside is correctly left out.

**3 Event loop.** Correct. Skipped: "uvicorn runs one process, one loop"; the CUDA analogy and where it breaks; that the 593 a second came with p50 101.3 ms. "Holding about 60 at once" is the lesson's wording.

**4 Blocking.** Correct. Skipped: the 200 ms health-check probe design; the 6,937 ms worst case; the fix's numbers (49.0 at 50 a second, 215 at 600); the third fix, "a plain def". It mentions that one, so only the numbers are missing. Added: nothing.

**5 Workers and GIL.** Correct. Skipped: the 32-user closed-loop setup; the holding rule with cores as the places (1 ÷ 5.3 ms); the busiest worker serving 2.2 to 4.4 times the least busy; four one-thread workers giving 29.7 a second. Not skipped, but compressed: "connections stuck unevenly". The lesson's reason is that each kept-open connection stays with the worker that accepted it.

**6 Streaming.** Correct. Skipped: the formula last token ≈ first + (n−1) × per-token time; the 6.7 ms of unexplained delay; that 40 blocking handlers would hold 40 streams; the first-byte-has-left aside.

**7 Containers.** Correct. Skipped: the digest pin's purpose; the layer sizes (88, 46.2, 61.5 MB, 148 kB); the exec form against the shell form as JSON list against string; the correction that a container is not a VM. Added: "exceeding the memory limit gets it killed" is in the lesson (OOM killer), so it is fine.

**8 Shutdown.** Correct but skips the variants. Missing: the new message at 1.3 s got a reset connection (graceful), a 200 (shell), or Connection refused (SIGKILL); `sh -c` with one command still leaves the shell as PID 1; `exec uvicorn` in a start-up script is the fix; the SIGKILL-at-once variant; the token counts (1,131 and 633); the shell variant's replies survived only because they were short. The explanation says "killed at 11 s" for the shell case, which is right (11.2 s).

**Summary.** Correct and complete against the summary.

## Added beyond the lesson
Nothing contradicts the lesson. The only mild additions are paraphrases ("never letting one request's wait hold up the others" is the puzzle answer's wording; "the data lives in the process" restates the closing section).

## Where the lesson itself is probably unclear
1. **Opening setup.** The reader stopped on "Poisson arrivals" (a lesson 5 term), on why timing "from when it was due" stops a server hiding that it fell behind, and on the "Finished per second" definition. The opening also says "the slowest wait 39.2 s" while the table calls the same figure p99 (99 in 100 beat it). That is a real inconsistency, not just a reader gap. Fix: say "99 in 100 took under 39.2 s", or define "slowest" as p99.
2. **Section 1.** The reader's explanation is the shortest and has the fewest numbers. It is the densest section (validation, errors, auth, OWASP). The 401 against 404 against 402 logic was kept, but the limits and the 4xx/5xx retry rule were lost.
3. **Section 5.** Why four processes give 2.8x and not 4x was kept only as "connections stuck unevenly". The mechanism (a connection stays with the worker that accepted it) is probably too condensed.
4. **Section 8.** The six-variant table was reduced to the three variants the reader could narrate. The reset against 200 against refused outcomes are hard to follow without the figure.
5. **Section 6.** The unexplained 6.7 ms and the stream-over-threads point were both dropped. They may be too buried.
