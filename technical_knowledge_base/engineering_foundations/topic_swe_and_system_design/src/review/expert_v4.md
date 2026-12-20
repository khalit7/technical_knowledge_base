# Expert review v4: SWE lesson 0 (round 4, changes only)

Arithmetic: expert_l0/r4_check.py. No Docker run. Read the diff, the parts, main.py, stub.py and runs request/replica/kafka.json.

## Errors

None in the changed text.

## Doubtful but defensible

1. Section 7 and the summary: "lessons 1, 2 and 5 to 12 each make the app hit one wall". The map names lesson 6 under three walls (copies, slow before full, cache), and lesson 1 shares its wall with 6. Say "at least one wall" (or "a wall") in both places.
2. Section 1: "The codes a read or a message can return in this app (... 409; ... 422):" then lists 200/401/402/404/503/504. But a message can also return 409 (main.py l.223) and 422, so the heading and the parenthesis disagree. Say "usually returns", or move 409 into the list. The listed codes match main.py (401 l.83, 402 l.226, 404, 503 l.192/256, 504 l.196; 201 l.136/144).
3. Section 8: "every commit waits until it is back or is taken off the list of synchronous replicas". Cancelling the session also ends the wait, with a warning that the commit is already local (PG 17 26.2.8). This is optional. The run matches: still blocked at 10 s in every repeat despite statement_timeout 3 s, returned about 25 ms after the unpause.
4. Section 5's 3 ms: matches main.py (t_model l.240, added in save() after the event loop). The stub schedules by absolute due times (stub.py l.110), so it does not drift. The gap also includes the stub's handling before its clock starts. Fine as written.

## Checked and correct

- Section 1's definition is restored in 20_read_a.html and index.html. No other doubled splice (8-word repeat scan). No entity names left without their "&" in any part or the built page. No em-dashes in the Reading or Advanced parts.
- Section 7's new cases (billing and search services; an old primary coming back still believing it leads) are concrete and use no numbers.
- Kafka: "another takes over its parts from the last place it recorded" matches run (e): 1,050 processed, commits every 100, 50 duplicates, 0 lost, 45.0 s.
- Replica: asynchronous replication is Postgres's default (empty synchronous_standby_names), and 500 of 500 were lost.
- "Spare capacity on average" and "Fix: no new box but spare capacity" both read correctly. The aside now follows run (b).
- Section 3: a transaction alone at Read Committed does not stop a double spend (PG 17 13.2.1). Pages are 8 KB (default BLCKSZ). Crash recovery replays the WAL.
- Section 5: 35.1 + 255 × 9.73 = 2,516.25; the gap is 3.05 ms; 2,528.5 − 2,519.3 − 8.2 = 1.0. The streaming sentence is correct.
- Section 8: sync commit p50 3.225 against async 2.08.
- Section 4's baseline caveat (0.034, 0.043, 0.043, spread 0.21), the p90 wording and the 63% are correct.
- Section 2: 78 ms is marked as published, not measured; CDN and port forwarding are defined. Section 6 is softened correctly.
