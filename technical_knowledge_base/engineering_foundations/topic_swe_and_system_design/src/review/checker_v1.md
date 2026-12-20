# Checker v1: Lesson 0 against the cold reader's explain-back answers

Overall: every EXPLAIN BACK is correct, with no wrong statement, and I found no invented content. I checked the numbers (275 = 3x78+41.2; 119; 3/4 of 0.44; 99.6%; 4 msgs/s; 4.3 ms) and the reader's figures match the lesson. The weaknesses are omissions and a few places where the lesson itself is unclear.

## Per section

- **Opening:** correct and complete. Skipped only the list of eight core ideas' content (it named them).
- **1 Client and server:** correct. Skipped: the three core limits (1/2/1) and why (repeatability); the 404-vs-"not yours" aside. Added nothing. The reader quotes "one server runs as many copies on many machines" as odd. It is odd in the lesson: "while one server runs as many copies on many machines" is garbled.
- **2 Network path:** correct. Skipped: TLS certificate proof; "a miss costs one more RT, not counted"; the split "234 of 275 / 78 of 119"; the bandwidth argument is covered. Added nothing.
- **3 Handler and database:** correct (four msgs/s, 404/402, pool of 10, two transactions). Skipped: why one UPDATE statement spends the credit (lost update); the refund after a committed failure; the closing "done" event.
- **4 Latency:** correct (0.44 / 0.71; 0.092 + 0.017 + 0.331; 0.043 direct). Skipped: how the split is obtained (Server-Timing subtraction), the "other half of the 0.092 is container trip, pool, driver" explanation, p99 = 1.6 x p50, the 63% figure and the 30%-to-90% example. The reader's phrase "tails matter because many requests per user" is only the 63% argument; fine.
- **5 Streaming:** correct. Skipped: the 255 x 9.73 schedule arithmetic (2,516.25), the 12.3 ms gap to the client's whole reply, 103 tokens/s, and the "under 0.4%" argument. "Two commits ~ half of 8.2 ms" is the lesson's own claim (2.1 ms per commit).
- **6 Throughput:** correct. Skipped: Postgres at 12% of a core; the lesson's own 3,881 vs run (a) 3,769 (the reader mixes them without saying which run, harmless); p99 6.0 and 38.3 ms; the closed-loop 16-user prediction.
- **7 Walls:** correct on all ten walls and blocks, and on 999/1,000 and 500 lost. Skipped: the "stateless app makes copies work" link, the stampede/lock numbers, Kafka's 45 s, etcd's 1.6 s, the 66% to 14% retries figure, lessons 13 and 14 adding no box. The reader gave no measured number except the replica's; acceptable given the section's job.
- **8 Trade-offs:** correct. Skipped: the synchronous replica "waits as long as the replica is away"; the cache's 6.0 ms vs 0.4 ms miss/hit numbers appear only partly.
- **Summary:** correct; the lesson's "What is still broken" is covered.

## Where the lesson itself is probably unclear (from the explanations)

1. **Section 3, "the aside says why"** points at an aside that does not say why. The reason is in the "tempting wrong idea" paragraph. Confirmed in the text: this is a real defect.
2. **Section 5, two clocks.** 6.1, 12.3, 9.2 and 8.2 ms come from the client's clock and the app's own timing; the lesson never says which is which. The figure's approximation note forces the reader to stop.
3. **Section 7, undefined vocabulary in measurements:** "spread", "hit/miss", "lock", "share of the log", "consensus". The terms table claims blocks are "each defined there in a clause", but Kafka (and hit/miss) are not really defined. The step "pool of connections" listed against lost updates is also misleading: a pool does not prevent a lost update.
4. **Section 4, the lesson 5 forward reference** ("30% to 90% busy", "users arrive at random", "4 ms of work per read") uses utilisation and random arrivals before they exist for the reader.
5. **Section 6, concurrency mechanism:** nothing says how one core holds 64 requests in progress ("waiting in line"). Deferred to lesson 1 only at the very end.
6. **Section 8 table, "A replica that confirms writes later":** it is the primary that confirms; wording reads as if the replica confirms.
7. **Section 2, "the end of the encrypted connection"** near the user is never explained; and what later tokens cost over the network is not said.
8. **Opening:** "spread" used before it is defined (its formula is only in a closed aside in section 4).
