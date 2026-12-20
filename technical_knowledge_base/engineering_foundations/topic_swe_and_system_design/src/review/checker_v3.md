# Checker v3: explanations against the lesson

Method: each EXPLAIN BACK compared with text_v3.txt, numbers rechecked (3x78+41.2=275.2; 78+41.2=119.2; 0.71/0.44=1.6; 1-0.99^100=63%; 10/2.53=3.95; 64/3,712=17.2 ms).

## Opening: correct, complete. Nothing added.

## 1 Client and server: correct, complete enough.
Skipped: one program can be a server to some and a client to others. Added: nothing wrong.

## 2 Network path: correct.
Skipped: the 156 ms before the request leaves; later tokens keep their spacing (the reader's own misconception note shows this one sentence is thin). "measured" for the 78 ms: the lesson says Microsoft publishes it (a median), not that the course measured it. Minor.

## 3 Handler and database: correct, complete on the main line.
Skipped: the 404 branch is covered; the table sizes are not needed. The reader's misconception (a transaction alone stops a double spend) is real: the main line is silent, section 7 says "a transaction alone is not enough" only later.

## 4 Latency: correct on all numbers.
Skipped: the other half of the database part (pool borrow, rows to dicts, the reset round trip); the three repeats and random conversations. Added: nothing.

## 5 Streaming: correct, but incomplete at the exact spot that confuses.
Skipped: the 103 tokens a second pace; the two clocks (the reader never states which clock each number is on); the stub's 2,516.25 ms schedule. Added: nothing wrong.

## 6 Throughput: correct.
Skipped: why 3,769 beats 1,000 / 0.44 = 2,273 ("Why not 1 / 0.44 ms?" step); Postgres at about an eighth of a core. The explanation states the conclusion without that step.

## 7 Walls: one error, two weak spots.
Wrong: "spare capacity from queueing theory" is listed as a block. The lesson says "Block: none; queueing theory says how much spare capacity to keep."
Skipped: the lesson numbers per wall; "the order is roughly the order the walls arrive in"; the closed-aside measurements.
Weak: the explanation lists blocks (Kafka, etcd) with no reason for them. It does not say what "several services agree" or "one leader" means, which suggests the reader never grasped those two walls.

## 8 Trade-offs: correct.
Skipped: the load balancer row; "some blocks trade one wall for another". The "collapse" example is accurate (66% to 14%).

## Summary and The course: correct.

## Sections where the lesson is probably unclear (from the explanations)
1. Section 7, walls 6 and 8 (services agreeing, leader): the explanation names blocks without the problem. Confirmed by the cold reader's own LOST AT.
2. Section 7 internal contradictions the reader hit and the lesson really has: "lessons 1 to 14 each make the app hit one wall" and "The course: each meeting one wall" against lessons 13 and 14 adding no box and lessons 3 and 4 missing from the map; "Block: none" against "each wall has a block".
3. Section 5: the 2,516.25 / 2,519.3 / 2,528.5 / 12.3 / 9.2 / 8.2 reconciliation. The reader notes a 3 ms gap (app's wait 2,519.3 vs stub's schedule 2,516.25) and the lesson never explains it. Real gap, not just reader confusion.
4. Section 1, line 38: the first definition on the page is garbled in text_v3.txt ("a machineserver is a program that waits at a network address and answersrsquo;s number ..."). Confirmed present in the text. If the page carries it, fix first.
5. Section 5: that streaming does not shorten the total is only implied.
6. Section 3: that a committed message survives a crash although table files are written later (the log replay is never said).
