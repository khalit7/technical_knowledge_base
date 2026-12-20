# Expert review v3: SWE lesson 0 (round 3, changes only)

Arithmetic: expert_l0/r3_check.py. No Docker run.

## Errors

1. Section 1 is garbled, in index.html and src/parts/20_read_a.html: "waits at a network address (a machineserver is a program that waits at a network address and answersrsquo;s number on the network plus a port ..." (duplicated splice). Fix: "(a machine's number on the network plus a port, the number that picks one program on that machine)".
2. Section 7, Kafka: "a reader that crashes starts again from its last recorded place". In run (e) another reader took over the crashed reader's parts from the last committed offset; the crashed one never came back. Fix: "another reader takes over its parts from the last recorded place".
3. Section 7, replica: "always a little behind, so a takeover can lose writes the first machine had already confirmed". This holds only for asynchronous replication, Postgres's default. A synchronous standby makes the commit wait for it (PG 17 docs 26.2.8). Fix: "with asynchronous replication, Postgres's default, ...".
4. Section 7: "queue even when the app is idle on average". At 30% busy the app is not idle. Fix: "even when it has spare capacity on average".

## Doubtful but defensible

- Section 6: "the app's core is not what limits messages" is too strong. The app parses and re-sends 256 events per message, and that CPU cost is unmeasured. Better: "usually the model; lesson 13 measures".
- Section 1: "The codes this app really returns:" leaves out 201 and 409 (main.py) and FastAPI's 422. Say "a read or a message returns".
- Section 4: the 0.043 ms baseline runs host to port 55432, while the app reaches Postgres on Docker's internal network, so the subtraction mixes two paths. Its repeats spread 0.21.
- In the aside, "Why slow before full" sits after Faults, apart from run (b). Move it up.

## Checked and correct

- SSE excerpt: stub token k = TEXT[k] + " " ("Measure ", "first, "), passed through unchanged; main.py's `data:` lines and `event: done` (ids, tokens, timing) match, omissions declared; "254 more" right.
- Lost update: `UPDATE ... WHERE balance >= $2`, re-checked after the row lock (PG 17 13.2.1). Kafka order per partition, 45.0 s, 50 duplicates, 0 lost. Shared buffers and checkpoints (PG 17 28.3).
- Section 4: host client, published port, client HTTP work; asyncpg reset round trip real.
- Section 6 medians: 3,880.6/s × 0.2565 ms = 99.5%; Postgres 11.8%; capacity 3,899; 64 users 3,823, 0.262.
- Section 5: 35.1 + 255 × 9.73 = 2,516.25, +12.3 = 2,528.5; commits 2 × 2.1 about half of 8.2.
- etcd one leader per term (Raft 5.2), 1.618 s. Faults: wait_for covers pool acquire; about 60 ms held per read, so 150/s nearly fills 10 connections.
- Aside numbers match numbers.json (3,769/3,712; 15.5, 131.6, 303.4; 0.4, 6.0, 4.0; 0.715 against 0.711). Ten walls match the summary; $4.59 per GPU matches Numbers to know; 504 in terms.
