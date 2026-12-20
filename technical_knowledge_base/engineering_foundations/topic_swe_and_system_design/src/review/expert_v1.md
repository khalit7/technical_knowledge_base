# Expert review v1: SWE course lesson 0

Arithmetic: (review workspace) (output in recheck_out.txt). No Docker run.

## Errors

1. Section 4: "the app's own code (the handler and turning rows into JSON) 0.017 ms". Rows become dicts inside `db.recent_messages`, which runs inside `timer.part("db")`. FastAPI encodes the JSON after the handler returns, so that time lands in "network and framework". The "other half" of the 0.092 ms database figure also contains that dict building and asyncpg's reset on release (an extra round trip, per db.py's own docstring). Fix: "app code (the handler's own logic) 0.017 ms"; list the release reset and row conversion in the database part; put JSON encoding under the framework.
2. Section 3 At scale: "in 2023 it moved them to 72 ScyllaDB nodes". Discord: "We switched our messages database over in May 2022" (write-up 2023-03-06).
3. Advanced, Step 5: "lesson 1 (prefill, decode and the KV cache) and lesson 3 (batching) are being written". Inference lesson 3 is published (`topic_inference_and_serving/continuous_batching/`). Fix: link it; only lesson 1 is still being written.
4. Section 3 check answer: "The handler must run a new transaction that gives the credit back ... then answer 503. That is what the app does". This holds only when the stub fails before its first token. If the stream breaks midway, `events()` neither refunds the credit nor stores a reply. Fix: "...when the model fails before its first token; a failure mid-stream is not refunded (lesson 11)".
5. Section 3: "Postgres makes all of the transaction's changes permanent at once, writes them to disk and returns the connection to the pool." The app's asyncpg pool takes the connection back, not Postgres. Commit flushes the WAL, not the tables. Fix: "...flushes them to its log on disk; the app then returns the connection to its pool."
6. Section 1: the request example is called "text in a fixed format" and has no `HTTP/1.1` and no `Host`. RFC 9112 §3.2 says a client MUST send Host in every HTTP/1.1 request; without it the server answers 400. Fix: add `HTTP/1.1` and a `Host` line.

## Doubtful but defensible

- "The database is 8.2 ms, mostly two commits waiting for the disk" (Summary). Two commits are 2 × 2.09 = 4.18 ms, 51% of 8.22, which section 5 correctly calls "about half". The 2.1 ms also comes from run (c), not run (a). Say "about half" in the Summary too.
- 402: RFC 9110 §15.5.3 says this code is "reserved for future use".
- 503: the read path returns 504 when Postgres fails or times out, and 503 only when the breaker is open. The status list implies 503 covers every dependency failure.
- Cache "fell to 4.0 ms only at 99%". With exactly 1% misses, the p99 falls on the hit/miss boundary, so 4.0 is an interpolation between 0.4 and 6 ms, not a stable level.
- Sources aside: "page dated 2026-07-30". That is the Azure dataset's date. The 78 ms and 8 ms figures are correct.
- TLS 1.2 takes two round trips only for a full handshake; False Start and resumption take one.
- Section 5: "each next token takes about the same time again" reads as "as long as the first".

## Checked and correct

- I recomputed every worked number in both tabs: round trips, the read split, the stub schedule, Little's law, the CPU ceiling, cores, the GPU, stream and byte estimates, the SLO, 3^5, and the upload wait. All of them match.
- Every measured number matches numbers.json, request.json, l0_cpu.json and guest.json, including spreads and repeats.
- The stub's defaults match the inference numbers.json (35.104 ms, 9.728 ms).
- The code matches the page: seed counts, the pool, the history length, the HMAC token, the status codes, SSE, Server-Timing.
- The pins and core pinning match. So do the setups of the replica, faults, Kafka and etcd runs.
- Published sources check out: Azure, Discord 2017, Twitter, AWS 101925, Google SRE 70%, Alex Xu, H100 bandwidth.
- Postgres READ COMMITTED re-checks the UPDATE's WHERE after the row lock (docs 13.2.1). RFC 9110 §15.5.5 allows 404 to hide a resource. RFC 9293 and RFC 8446 give the handshake round trips.
