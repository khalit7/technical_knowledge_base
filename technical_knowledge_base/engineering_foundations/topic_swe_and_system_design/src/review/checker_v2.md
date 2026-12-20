# Checker v2: reader's explanations against lesson 0 (text_v2)

## Per section: correct and complete?

Opening: correct. Nothing wrong, nothing added.

1 Client and server: correct. Skipped: the Bearer token detail (id before the dot plus a signature), the container limits (app 1 core, Postgres 2, stub 1), what each of 401/402/404/503/504 means, and the Check-yourself answer (404 so a stranger learns nothing). Added: nothing.

2 Network path: correct (78 ms; 59 ms from light; 275 ms new, 119 ms reused). Skipped: the 234-of-275 and 78-of-119 network shares, that later pieces keep their spacing, and the TLS 1.2 and London aside. Added: nothing.

3 Handler and database: correct. Skipped: the SELECT/UPDATE statements themselves, rollback on 404/402, the closing "last event", and the lost-update aside. Added: nothing.

4 Latency and percentiles: correct (0.44 / 0.71 ms; 0.331 / 0.092 / 0.017; 63%). Skipped: the 0.043 ms direct-to-Postgres comparison, p99 being 1.6 times p50, and the 2% / 10% check answer. Added: nothing.

5 Streaming: correct (35.1, 9.73, 41.2, 6.1, 2,528.5, 99.6%, 8.2, under 0.4%). Skipped: the schedule arithmetic 35.1 + 255 x 9.73 = 2,516.25, the 12.3 ms gap, the two-clock caveat, about 103 tokens a second, the Server-Sent Events format, and the 6.1 ms simplification in the figure. Added: nothing.

6 Throughput: correct (3,769 / 3,712, 17.2 ms, 0.257 ms, about 3,900, Little's law). Wrong or loose: "8 users ... 2.1 ms" is correct only as 8 / 3,769, which is the whole mean read, and the lesson shows it only in the figure caption. Skipped: the event loop, Postgres at 12% against the app at 99.5%, and the two runs (3,769 against 3,881). Added: nothing.

7 Walls: correct and complete as a list of ten walls with their blocks; the two numbers quoted (66% to 14%; 0.72 to 5.8 ms) are right. Skipped: all other numbers (3,700; 15.5 vs 131.6 ms; 0.4 vs 6.0 ms; 999 of 1,000; 50 reprocessed; 1.6 s) .

8 Trade-offs: correct. Skipped: the load-balancer row. the SRE 70% aside. Added: nothing.

Summary: correct. "Dozen walls" does contradict section 7's ten, as the reader says (lesson fault, not reader's).

The reader added nothing the lesson does not say. Its "Questions" go beyond the lesson but are not asserted as facts.

## Where the lesson itself is probably unclear

1. Section 7 (the strongest signal; reader FOLLOW 3): ten walls in one list, several tools, numbers whose setups are in the aside. "Slow before full" is not reconciled with section 6's "when a part is full, more users only means more waiting" (random arrivals against a closed loop).
2. Section 6: the main line mixes two runs (3,769 against 3,881); it never says how many messages, as opposed to reads, one copy handles, though the title asks "how many users".
3. Section 5: no example of the Server-Sent Events text; many close numbers on two clocks.
4. Section 4: the 0.043 ms direct measurement is run from a container boundary the reader cannot place; 0.71 ms (section 4) against 0.72 ms (tracing "off") looks like a mismatch, and the lesson does not say they are different runs.
5. Section 1: one sentence carries six status codes and two forward references (503 "the database while the app has stopped calling it"); why one core is deferred to lesson 1.
6. Section 3: "the tables themselves are updated later" with no hint how the next read sees the message.
7. Summary: "a dozen walls" against ten in section 7; the terms table omits 504.
