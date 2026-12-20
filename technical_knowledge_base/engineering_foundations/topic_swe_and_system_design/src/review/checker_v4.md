# Checker v4: lesson 0 against the reader's EXPLAIN BACK answers

I re-did the lesson's arithmetic (275.2, 119.2, 353.2, 65.2, 2,516.25, 5,007.1, 12.25, 99.6%, 63%, 77 cores, 4.3 ms, 17.2 ms). All hold except one small item. The aside says the app core was busy 99.5%; 0.257 x 3,881 / 1,000 is 99.7%.

## Per section

- **Opening:** correct and complete.
- **1 Client and server:** correct, with one wrong statement.
  - Wrong: "'Adding a server' means adding a copy of a program, not a machine." The lesson says "another copy of the program, *usually on another machine*".
  - Added (inference): "the user's id is in plain view". The lesson never says this.
- **2 Network path:** correct and complete (78, 59, 275, 119 ms; bandwidth).
  - Added: "about 125 ms with an edge proxy" is the reader's own estimate. The lesson does not compute it.
- **3 Handler and database:** correct on the steps and on 10 / 2.53 s = about 4 messages a second.
  - Skipped: why the pool exists, the write-ahead-log, page and replay mechanics, and the closing message.
- **4 Latency:** correct and complete.
- **5 Streaming:** correct (41.2 = 35.1 + 6.1; 2,528.5 ms; 99.6%; 8.2 ms).
  - Skipped: the 255 x 9.73 schedule, 103 tokens a second, the simplified bar, and why the model wait is about 3 ms above the schedule.
  - The reader's "event handling counted inside the model's 99.6%" is accurate, and the lesson does say it.
- **6 Throughput:** correct (3,769 and 3,712, 17.2 ms, 0.257 ms, about 3,900, Little's law).
  - Slight overstatement: "messages are limited by the model" (the lesson says "usually").
- **7 Walls:** correct on all ten walls and their blocks.
  - Skipped: the Kafka crash and takeover detail, and that "slow before full" has no box.
- **8 Trade-offs:** correct on every table row.
- **Summary and course:** correct.

## Where the lesson itself is probably unclear

1. **Section 6, 0.257 ms of CPU against section 4's 0.017 ms.** The lesson never reconciles them, and the reader read them as contradictory. One sentence would fix it: the core also runs uvicorn, FastAPI, JSON and asyncpg work, which section 4 filed under "network and framework" and "database".
2. **Section 3, why a transaction alone does not stop the double spend.** The aside shows the interleaving but not why a transaction does not prevent it (no isolation or lock on a plain read). Lesson 2, which would explain it, is still "coming".
3. **Section 7.** Ten blocks and five product names appear in one list.
   - "Clocks cannot be trusted" has no reason.
   - A job queue and Kafka look alike, and the lesson does not say how they differ.
   - "Split into parts" is not motivated.
4. **Section 8 relies on section 7's closed aside.** "Stampede" and "the read made to cost 5 ms" are defined only there. The retry-collapse reason (retries queue at the pool of 10) is also only there. "Success 66% to 14%" reads like a range; it should say 66% with a timeout alone, 14% with retries.
5. **Section 2, edge proxy.** "Proxy" is undefined. The lesson does not say the request still crosses the Atlantic once, and the reader's misconception shows this is easy to get wrong.
6. **Section 1, status codes.** 503's "stop calling it" is the circuit breaker, which is named only in section 7. 504 is "on a read", with no answer for a message when the database fails. 409 "retried message" is never explained in the main line.
