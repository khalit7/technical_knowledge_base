# Expert review, lesson 1, round 6

Round 5 changes only; `expert_l1/r6/r6_check.py`; one Docker test under the docker lock (`r6/probe_reset.py`, container removed).

## Errors

1. **Section 2 aside:** "it finished 400 a second, the rule's 400, with a p50 of 501 ms: each request waited for a thread, as Little's law says (200 ÷ 400 a second = 500.4 ms)."
   - 200 ÷ 400 is 500.0 ms. The 500.4 comes from the measured 399.7 (thrcap.json closed/threads@200; its mean latency, 501.5 ms, matches).
   - Little's law gives time in the server, not the wait.
   - Correction: "it finished 399.7 a second, the rule's 400, with a p50 of 501 ms, as Little's law predicts (200 ÷ 399.7 a second = 500.4 ms): about 400 ms waiting for a thread, then 100 ms holding one." The loop: 200/1,965 = 101.8 ms, p50 101.5, correct.

## Settled from the run files

**(1) Section 4's health-check table**
- Each cell is the median over the 3 repeats of that repeat's statistic. The Advanced tab says every Reading number is a median of repeats, but the table does not say so.
- p50: the repeats' p50s are 452.9, 352.3 and 402.7 ms, so the table shows 402.7, which is repeat 3's.
- Repeat 1 has 8 checks. Its "450" is the midpoint of its 4th and 5th values (101.3 and 804.4 ms), so no check actually took about 450 ms.
- Slowest: the repeats' slowest checks were 6,937, 6,338 and 13,163 ms. The table shows the median, 6,937 (repeat 1's). The "13.2 s in any repeat" is repeat 3's.
- Not a contradiction, but unlabelled: head the columns "median of 3 repeats", or show repeat 1 (453 ms, 6.9 s), the one the text and figure use.

**(2) Section 8: why a reset rather than a refusal**
- Tested: Docker 29.1.3 runs `docker-proxy` on the host port.
- With the container running and nothing listening inside, a request got `ConnectionResetError` (the proxy accepts, then its dial into the container is refused).
- After the container was removed, the same request got `ConnectionRefusedError`.
- This matches the runs. The graceful variants' containers were still alive at 1.3 s (gone at 2.8 s, 11.3 s and 6.4 s), so they got a reset. SIGKILL's container was gone at 1.171 s, before the message at 1.301 s, so it was refused.
- A6's "not tested" can become "tested".

**(2b) Section 8: the drain bound**
- Both "Graceful" variants ran `--timeout-graceful-shutdown 30`, the image's value (shutdown.json cmd).
- The aside says so, but the table row "Bounded drain (5 s)" implies the first two were unbounded. Add "(drain bound 30 s)" to those rows or to the run description.

**(3)** Section 2's wording: error 1.

## Doubtful but defensible

- **Section 3, main line:** "many calls in flight slowed the client's own bookkeeping" states as fact what the aside calls "likely, not profiled". "Probably slowed" would agree with the aside.
- **Aside:** "about 1,400 calls were in flight at once" is the average over each run's span (1,273 to 1,393). The peak was higher. Say "on average".
- The call JSON's setup text says 10 s; the call variants ran 5 s (run_lab.py:174). The page's "5 s" is right.
- **Section 5:** "added 40 ms to every reply" holds for a reply alone (run nagle: 41 ms against 0.14 ms). Under CPU load the p50 was 47.0 against 47.7 ms; the cost showed as throughput instead (529 against 740). Suggest "to a reply on an idle connection".

## Checked and correct

- Thread pool: FastAPI routing.py wraps a def endpoint in Starlette's `run_in_threadpool`, which calls `anyio.to_thread.run_sync`. Sections 2 and 4, the caption and the glossary agree.
- Section 3 aside: 97.3 (85.6 to 121.9), p50 14.3 s, no failures; 385.2; stub 595.8, p99 109.4; `max_connections=None` (conc_app.py:47); v3 1,000; 126 and 583 (expert_r1.md:22); 244 against 103 ms (world README:108).
- Section 5: 740/191.8 = 3.86; 1/5.33 ms = 188; 32/191.8 = 166.8 ms (p50 166.7); threads 183.2, p99 234.5; 593.4 at p99 103.0; 32.8 at p99 5.19 s.
- Section 8 times and exit codes match shutdown.json.
- New clauses are correct: ge/le, the signed token, the health-check pollers, Debian without a kernel, the build cache, the listening socket, the load balancer, copy and deploy.
