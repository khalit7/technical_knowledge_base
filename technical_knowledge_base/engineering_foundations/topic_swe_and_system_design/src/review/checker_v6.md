# Checker v6: lesson 0 against the cold-read explanations

Verdict: every explanation is correct. I found no wrong statement and no invented content. The gaps are omissions, listed below.

## Opening
Correct. The explanation says nothing of the stated goals (trace a message, latency vs throughput, walls and trade-offs), but those are an outline, not content. Nothing added.

## 1. Client and server
Correct. Skipped:
- The tempting-wrong-idea reasoning about "add a server".
- The check question (conversation 43 gives 404 so a stranger learns nothing).
- The 401/402/503/504 meanings.
- Containers and Docker, and the per-program core limits (app 1 core, Postgres 2, stub 1).

The explanation says "held to one core and one thread". The lesson gives two separate facts: the container limit is 1 core, and the app runs as one process with one thread. Minor merge, not wrong.

## 2. The network path
Correct. Every figure matches: 78 ms, 275 ms, 119 ms and 143 ms. Skipped:
- The 59 ms light-in-fibre floor.
- That the 78 ms is a published figure and none of these times were measured.
- The 234-of-275 versus 78-of-119 network shares.
- That later tokens keep their spacing, which is the reader's own named misconception.

## 3. The handler and the database
Correct and nearly complete. Skipped:
- Why the credit check and spend must be one statement (the row lock and the lost-update race).
- Why a pool exists (opening a connection costs several round trips).
- The "reply sent, then closing event" step.

## 4. Latency and percentiles
Correct. Figures match: 0.44 ms, 0.71 ms, the 0.092 / 0.017 / 0.331 split and 0.043 ms for Postgres alone. Skipped:
- The 63% (1 − 0.99^100) argument.
- The p99 being 1.6 times the p50.
- That "network" here is Docker forwarding, not a cable.

The explanation does say "percentiles matter because many requests per page make the tail likely to be met". That is the lesson's claim.

## 5. Streaming and time to first token
Correct. Figures match: 35.1 and 9.73 ms, 256 tokens, 41.2 ms, 2,528.5 ms, 99.6%. Skipped:
- The SSE line format.
- "Streaming does not shorten the whole reply."

## 6. Throughput and capacity
Correct. Skipped:
- The 6.0 ms p99 at 8 users.
- Postgres using about an eighth of its core.
- The reconciliation of 0.257 ms CPU with section 4's 0.017 ms of app code.
- The event-loop explanation of how 64 reads are in progress on one core.
- The "tempting wrong idea" that throughput and latency are one number.

## 7. Walls and building blocks
Correct, with a count of ten matching the list. Skipped:
- That lessons 13 and 14 add no box.
- The mechanisms for the event log (an event is read at each service's own pace, processed twice but not lost).
- The mechanisms for the leader wall (leases and clocks).
- The "tempting wrong idea" that a good design starts with all the boxes.

Added: "the order the walls arrive" is not claimed. Nothing invented.

## 8. Trade-offs
Correct. The four currencies match. Skipped:
- The synchronous-replica numbers (3.2 ms against 2.1 ms).
- The retries numbers (93% to 100% at 40 reads a second; 14% at 150).
- The 4.59 dollars an hour GPU price.
- "Some blocks trade one wall for another."

## Summary and course list
The reader finds it clear. The drift they noted is real: section 1 says 503 is "model unavailable, or app paused calls to failing database", while the terms table says "a dependency is unavailable".

## Where the lesson itself is probably unclear, judged from the explanations
1. **Section 7, the leader wall and the event-log wall.** The reader's explanation drops the mechanism for both (lease and clocks, "processed twice"). The reader's questions confirm the gap: how does a vote stop a stale leader that still believes it leads? The lesson names the problem and the fix, but not the link between them.
2. **Section 7, no wall for "the model is full".** The reader asks where the model's capacity wall goes. Section 6 says the model limits messages, but it is not in the list of ten.
3. **Section 3, why one statement.** The race is only in the aside. The reader had to imagine it from "a transaction does not stop another request reading the same row".
4. **Section 1, status-code sentence.** Nested parentheses, plus retries (409) and "paused calls" (503) arrive before any such idea exists.
5. **Section 4, the average is never given.** The wrong-idea paragraph argues about the tail, not about the average being wrong. "A page that makes a hundred requests" is unmotivated for a chat page.
6. **Section 6, two cuts of one read.** The reader had to reconcile the network / database / app split with the on-core / off-core split. Also, the number of users needed to fill the core is not stated.
7. **Section 8, synchronous-replica cell.** It is too long, and "2.1 on one machine" is ambiguous.
8. **Section 2, "the end of the encrypted connection"** is a new idea until the proxy sentences that follow.
9. **Opening.** The sentence about the Advanced tab, Scale simulator, Numbers to know and Case files is site-navigation detail a newcomer cannot use.
