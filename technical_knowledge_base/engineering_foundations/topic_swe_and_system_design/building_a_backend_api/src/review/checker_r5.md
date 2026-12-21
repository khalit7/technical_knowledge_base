# Checker v5: explanations against lesson 1 (text_v5)

## Per section

**Where we are.** Correct and complete in gist (many users, 100 ms handler, 50 a second at random, 10 a second against all finished, open-loop timing from the due moment). Skips the p50/p99 figures only. Nothing added.

**1 Routes and handlers.** Correct. Covers route, argument sources, uvicorn/FastAPI split, pydantic 422, router 404/405, token (id, dot, HMAC), 401/404/402, OWASP first risk. Skipped: the token is signed, not encrypted; limits matter as much as types; 4xx versus 5xx retry rules. One slip in the reader's notes: "defined only in section 8" for "listening socket" is partly wrong, since section 2 defines socket (only the listening kind waits for section 8).

**2 Concurrency.** Correct. Skipped: the 393 a second finished at 600 offered (the explanation gives only the 400 limit and the p99 of 5.2 s); the 49.0, p50 101.3 and p99 102.8 result. "uvicorn runs def handlers on a pool" is how the lesson words the figure caption, but section 4 says FastAPI does it (see unclear list).

**3 Event loop.** Correct. "600 waits a second at about 101 ms" is loose against 593 a second, p50 101.2. Skipped: the aiohttp 583 comparison, v3's shared client, the CUDA analogy. Nothing added.

**4 Blocking.** Correct. Skipped: the health-check table (402.7 ms p50, 6,937 ms slowest), the 49.0 and p99 102.8 ms after the fix, the aside on why the line grows. Quote to check: "the platform may think the server is dead while its CPU is idle" is supported by the "fleet fails its health checks" sentence.

**5 Workers and GIL.** Correct. Skipped: the 40 ms Nagle effect, the 32.8 a second result for four one-thread workers and its cause (connection stickiness), the 3.9 times factor. "about 190 a second whatever the concurrency style" blurs 192 (loop) and 183 (threads), which is minor.

**6 Streaming.** Correct and complete. Skipped: the stub's OpenAI format, the 0.8 ms headers time, the closed asides. Nothing added.

**7 Containers.** Mostly correct. Overstatement: "at the memory limit the container first swaps, then the out-of-memory killer kills a process" drops the lesson's conditions (swap only on a host that has swap; the container ends only if the killed process is PID 1). Skipped: the 381 ms start, 31 MiB, `--cpuset-cpus`, the "not a small virtual machine" point.

**8 Graceful shutdown.** Correct. Skipped: what the new message at 1.3 s got in each variant, SIGKILL at once, `sh -c` with one command, the 143 under an init.

**Summary.** Correct.

## Wrong or missing in the reader's own account
- None of the reader's EXPLAIN BACK statements contradicts the lesson outright. The only inaccuracies are the memory-limit sentence in 7 and the loose figures in 3 and 5.
- The reader correctly caught the genuine lesson errors below.

## Lesson problems confirmed
- Summary table: "400 with 200" appears nowhere in the sections (section 2 gives 300 a second: 294, 40 users: 391, 600 a second: 393).
- Stray "A" in section 1: "pydantic model ..., and A handler parameter typed with the model".

## Where the lesson itself is probably unclear (from the explanations)
1. **Section 3, httpx/aiohttp paragraph.** v3 undefined there, "load test" undefined, and the reason for the httpx slowdown is not given. The reader's explanation drops it.
2. **Section 2, build list.** A loop plus a 40-thread pool is taught before the loop. Who owns the pool is inconsistent (uvicorn in the caption and in 2, FastAPI in 4). The explanation attributes it to uvicorn.
3. **Section 5, paragraph after the table.** Cores as places, Little's law, the p99 and the Nagle parenthesis arrive together. The explanation retains only the headline numbers.
4. **Section 4, the checks' timings.** Fast second and third checks (1.2 ms) are unexplained in the main line.
5. **Section 7, the Debian layer.** The lesson never says what 88 MB of Debian is if a container has no kernel of its own.
6. **Sections 4 and 8.** "load balancer", "copy" and "deploy" are used before the interview boxes define them.
7. **Section 1.** `ge`/`le` are unexplained; why the token is signed when the user is looked up anyway is only implied.
