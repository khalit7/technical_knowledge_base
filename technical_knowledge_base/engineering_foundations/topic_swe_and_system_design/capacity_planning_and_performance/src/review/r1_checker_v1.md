# Checker v1, lesson 6

## Per section (explanation against lesson)

**Opening.** Correct. Skips the setup paragraph (run co, 4 ms vs 4.4 ms). Nothing added.

**1 Coordinated omission.** Correct; all numbers match (40 vs 60 reads, 150 per stall, 1,421 ms, pacing does not help). Skipped: where the closed loop's 51.9 ms comes from (the late users' burst after each stall), the 11.1% over 0.5 s, the dropped_iterations condition. Nothing added.

**2 Load testing.** Correct (228.2, 95% with even starts, about 182 with random). Skipped: the 100%/110% rows, Little's law. Nothing added.

**3 Profiling.** Correct (17%, 15%, 11%, 12%, 16%; +16% vs Amdahl 1.19; waits invisible). Loose: "removing the JSON encoder's walk" omits that the handler then calls json.dumps itself, which is why 1.16 is under 1.19. Skipped: the 257 µs vs lesson 0's 0.44 ms, the 1.21 bound for an instant handler. Nothing added.

**4 Load balancing.** Correct (random about 3 times worse with equal work; only looking policies hold mixed work; slow copy gets 2.0 times what it can serve; looking policies send it about 12%). Skipped: the p99 numbers, the 31% idle-snapshot strip, 1,926 of 4,789 unanswered. Nothing added.

**5 Caching.** Correct on (1 - h) × λ, weighted-sum mean, p99 at the miss cost until more than 99% hit, cold cache. Incomplete on the stampede: "a Redis lock or single-flight turns that into one" drops the lesson's distinction that single-flight works only inside one copy (four copies, up to four queries) and the lock covers all. Skips 1,568 / 184 / 146 ms. Nothing added.

**6 Peak factors.** Correct (1.92, 1.24, 25 times, 115.7 to 222). Skipped: the quietest-hour and month-peak columns. Nothing added.

**7 Capacity planning.** Correct: 889 reads, 3.19 cores, 5 copies, 9 with zones, 90 of 200 connections, 46/69/99 GPUs, $96.36 an hour, 99.5%, $0.000231, 123 GPUs. Skipped: the Z ÷ (Z - 1) rule and the 7.5 to 9 rounding, N+1 vs N+2, the per-message split. Nothing added.

**Summary.** Matches the lesson, but passes on the lesson's own inconsistencies (below) without noticing them.

## Where the lesson itself is probably unclear

1. **Section 7's GPU tier.** The lesson says the tier has "no headroom", then keeps 69 and builds cost, growth and the summary on it, so the plan's answer is a guess. The "Which capacity is which" table lists 217 reads/s as usable, against section 2's own conclusion of about 182.
2. **Section 3's flame graph paragraph.** uvicorn, Starlette, middleware and three function names arrive at once; "stack" means a call stack and then a set of containers ("fresh stacks"); "tracing" means two things; 257 µs here vs 0.281 ms per read in section 7 is never reconciled.
3. **Opening setup and section 1's table.** "app v3", "pinned", "warm-up", "left out of the statistics" come before the idea; the row "open, timed from its send" looks contradictory until two paragraphs later.
4. **Section 2.** "mean of 6.7 ms" is not in the table; why a closed loop is fine for the maximum is never said; 257 dropped starts with maxVUs 2000 in the shown code and 456 VUs in use.
5. **Section 4.** "sidecar proxy" and how the generator is the balancer; 89 ms for the other copies vs lesson 5's 33.3 ms at 70%; 20 ms (text) vs 40 ms (caption) snapshots; the check aside's "12.0% instead of 25%" for eight copies should be 12.5%.
6. **Smaller.** Pool of 20 (stampede) vs 10 per copy; "failover" unexplained; lesson 7 has two titles; "median day" and "average day" defined only in a note and a caption.
