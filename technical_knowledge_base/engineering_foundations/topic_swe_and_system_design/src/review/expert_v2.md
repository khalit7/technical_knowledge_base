# Expert review v2: SWE course lesson 0 (round 2, changes only)

Arithmetic: expert_l0/r2_check.py. No Docker run.

## Errors

1. Section 4: "“network” means the path through the operating system’s networking code from one container to another, not a cable; “framework” is uvicorn and FastAPI ...". The client is httpx on the host (r_request.py), not a container. The 0.331 ms also includes the client's own HTTP work (r_request.py docstring). Fix: say host to container through Docker's port forwarding, and include the client's HTTP work.
2. Section 7, Kafka: "every reader sees the same events in the same order". Kafka orders events only within a partition, and the aside's own run uses 6 partitions. Fix: "in the same order within each part (partition)" (Kafka docs, Design).
3. Section 7, lost update: "The block is inside the database: transactions and single-statement updates ... They work because Postgres applies two changes to the same row one after the other". A transaction alone does not stop a lost update: at Postgres's default READ COMMITTED, a read-then-write inside a transaction still loses one (PG 17 docs 13.2.1; db.py's docstring). What works is the single-statement UPDATE ... WHERE balance >= $2 (re-checked after the row lock) or SELECT ... FOR UPDATE. Fix: name the single-statement update (or a row lock) as the block, with the transaction around it.
4. Section 3: "by writing them to its log on disk (the write-ahead log; the tables themselves are updated later)". Table pages change in memory (shared buffers) as statements run; only their write to disk comes later, at checkpoints (PG 17 docs 28.3). Fix: "the table files on disk are written later".

## Doubtful but defensible

- Section 8: "an H100 rents for $4.59 an hour from Lambda, read 2026-12-19". Re-read 2026-12-20: right only per GPU on the 8-GPU HGX instance. A 1x H100 SXM instance is $4.89; the page is undated; lambda.ai now redirects to lambda.com. Say "per GPU, on an 8-GPU machine".
- etcd: "two majorities ... always share a member, so they cannot pick two leaders". That holds for one term. A deposed leader can still think it leads briefly. Suggest "two leaders for the same term".
- Faults: "the retries added load to the part that was already slow". The queue is at the app's 10-connection pool before a fixed injected delay, not in Postgres; acceptable if "the part" means the slowed path.

## Checked and correct

- Spread definition (matches numbers.json). Every section 7 number (main line and aside) matches numbers.json, the harness and stack configs, and the 50-against-10 test.
- Round-1 fixes are correct: read split contents; Discord "May 2022" (post 2023-03-06, re-read); Step 5 links continuous_batching (PUBLISHED per STATUS); refund only before the first token (main.py events()); the pool takes the connection back; HTTP/1.1 and Host (RFC 9112 3.2).
- Definitions: Bearer (RFC 6750 1.2), token "5.<hmac>" (auth.py), certificate, edge proxy, p90, event loop, 504/503 (main.py), TLS 1.2 one-round-trip cases (RFC 5077, 7918).
- London-Ashburn 5,917 km, so 59.2 ms.
