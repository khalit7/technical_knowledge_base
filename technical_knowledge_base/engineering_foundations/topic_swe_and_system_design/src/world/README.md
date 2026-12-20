# The running world of the SWE and system design course: the app

Every lesson author reads this first. The course plan is [../course.md](../course.md); this folder holds the app itself (three versions), the model stub, the blocks as Docker Compose stacks, the measurement harness, the canonical run files, the canonical numbers (`numbers.json`, `published.json`) and the figure code every lesson reuses (`world_draw.js`). Progress of the world's build: [PROGRESS.md](PROGRESS.md).

## The story
**One app, grown wall by wall.** The app is a chat product's backend: users with credits, conversations, messages, and a reply from a language model for every message, streamed back token by token. Lesson 0 traces one message through it; each later lesson meets one wall on the running app, measures it, and adds the block that fixes it, with that block's cost. The diagram that grows (`world_draw.js` `systemDiagram`): lesson 0 draws the client, the app, Postgres and the model; every summary adds its block (replica, cache, job queue, Kafka, metrics and traces, etcd) and marks the wall it fixed in red.

| Wall (what broke, measured here) | Block that fixes it | Lessons |
|---|---|---|
| one process answers one request at a time | async handlers, workers, more copies of the app behind a balancer | 1, 6 |
| many requests change one row at once | transactions, a single-statement update, a pool | 2 |
| the server slows down long before it is full | queueing theory, capacity planning, shedding | 5, 6, 11 |
| the same reads hit the database again and again | a cache (Redis), with a stampede defence | 6 |
| work slower than a user will wait (the model reply) | a job queue, idempotency keys | 7 |
| several services must agree on what happened | Kafka, the outbox | 8 |
| one database machine is not enough or may die | a replica, failover, consistency choices | 9 |
| machines must agree on one leader | consensus (etcd, Raft) | 10 |
| a slow dependency takes everything down | timeouts, retry budgets, circuit breakers | 11 |
| nobody can see what the app is doing | metrics, traces, logs | 12 |

## Names (they must not read as notation)
Standard symbols in this subject, kept free: **N** (replicas, or nodes), **R** and **W** (read and write quorum sizes), **L** (Little's law: requests in the system), **lambda** (arrival rate), **mu** (service rate), **rho** (utilisation), **S** (service time), **W** also waiting time in queueing (say which), **c** (servers in M/M/c), **p** (a percentile, or a probability), **T** (time; the timeout), **k** (retries).

So:
- The product's backend is **the app** (never "the API" alone, never "service A"). Its versions are **v1**, **v2** and **v3** (folders `app/v1_memory`, `app/v2_postgres`, `app/v3`).
- The model behind it is **the model stub**; the real small model run once beside it is **the guest** (Qwen2.5-0.5B-Instruct on llama.cpp).
- Every block by its product name: **Postgres** (the primary) and **the replica**, **Redis**, **Kafka**, **Toxiproxy**, **Prometheus**, **Jaeger**, **etcd**, **k6**. The world's own load generator is **the generator**.
- Cluster members are **node 1**, **node 2**, **node 3** (etcd's e1 to e3 in commands only), Kafka's are **broker 1** to **broker 3**, consumers are **consumer 1** to **consumer 3**. Never "N1", "R1", "L".
- Load is written as "150 requests per second" and utilisation as "80% busy"; the symbols lambda and rho appear only in formulas, after they are defined.
- Destination systems by their company and product names (Stripe's API, Discord's message store, Twitter's timelines, AWS us-east-1, Google SRE), each number with its date from `published.json`.
- Each page says once which letters are names and which are variables.

## The machine
| Spec | Value |
|---|---|
| CPU | AMD Ryzen 9 9950X, 16 cores / 32 threads on two 8-core dies (logical CPUs 0 to 15 are the cores, 16 to 31 their SMT siblings: core 14's sibling is 30) |
| Memory | 60 GiB |
| OS | Ubuntu 22.04, kernel 6.8 |
| Docker | 29.1.3, Compose 2.40.3; this login predates the docker group, so every docker command runs as `sg docker -c "..."` |
| GPUs | two RTX 5090s: **never used by this course** (the inference course runs on them under its own lock). No stack file asks for a device; `check_world.py` checks it |

**Cores** (pinning, because the probe found that a CPU quota makes queueing curves erratic while a pinned core keeps them smooth): the app alone on core 14 (its sibling 30 left idle), Postgres on 8 and 9, the stub on 10, Redis on 11, the replica on 12, Toxiproxy on 13, Prometheus on 6, Jaeger on 7, k6 on 4 and 5; the harness and the generator run on the host on 2 and 3. Kafka nodes get 1 CPU each and etcd nodes 0.5 each (quotas, not pinned; no curve is plotted on them). Every container has a memory cap; any one stack stays under 6 CPUs and 4 GiB.

## The app (`app/`)
Python 3.12, FastAPI 0.118 on uvicorn 0.37, asyncpg 0.30, Postgres 17.6. All dependencies are pinned in the world's uv lock (`../world/uv.lock`, from `pyproject.toml`); the image installs exactly the same versions with hashes (`app/requirements.txt`). **Versions are folders**, each runnable alone, so a lesson starts from a known state without git:

| Version | Folder | What it is | Lessons |
|---|---|---|---|
| v1 | `app/v1_memory/app.py` | the whole backend in one file, data in memory (lost on restart); the model call streamed | 1 |
| v2 | `app/v2_postgres/app.py` | v1 with its data in Postgres (`app/schema.sql`), one pool, credits spent in one transaction | 2 |
| v3 | `app/v3/chatapp/` | the app from lesson 3 on: modules (config, auth, db, model client, cache, resilience, timing, metrics, telemetry), tests, Prometheus metrics, idempotency keys, the outbox, every later block switched on by an environment variable | 3 to 14 |

**Routes (v3)**: `POST /v1/users` (100 credits, returns a token), `POST /v1/conversations`, `GET /v1/conversations/{id}/messages` (the latest 20: **the read path every load test uses**), `POST /v1/conversations/{id}/messages` (spend 1 credit, store the message, stream the reply; `stream=false` for a whole reply; an `Idempotency-Key` header makes a retry safe), `GET /v1/me/credits`, `GET /healthz`, `GET /readyz` (the database answers), `GET /metrics`, `POST /lab/reset` (breakers and budgets back to new). Auth: a token is the user id plus an HMAC of it (`chatapp/auth.py`), so checking one needs no query; lesson 1 says what that leaves out.

**Sending a message** (v3, `chatapp/main.py`): one transaction checks the conversation is the caller's, claims the idempotency key, spends the credit (`UPDATE ... SET balance = balance - 1 WHERE balance >= 1`, one statement, so two requests cannot both spend the last credit), stores the message (and its outbox event when `OUTBOX=1`) and reads the history; then the model is called **outside any transaction**; the first token is awaited under the resilience policy (retrying is only safe before a token reached the user); if the model fails, the credit is refunded and the key released; the reply is stored in a second transaction.

**Server-Timing**: every response of the read path carries `Server-Timing: app;dur=..., db;dur=..., cache;dur=...` (milliseconds), so a client splits its own latency into network and framework (client total minus the server's total), app code, database and cache. A streamed reply's headers leave before the model finishes, so its split (`app`, `db`, `model`, `model_first_token`, `total`) rides in the stream's last event (`event: done`). A whole reply (`stream=false`) has it in the header.

**Environment variables**: `DSN`, `READ_DSN` (a replica), `POOL` (default 10), `MODEL_URL`, `MAX_TOKENS` (default 256), `HISTORY` (messages sent to the model, 10), `COST` (credits per message, 1), `REDIS_URL` (a cache), `OUTBOX`, `OTEL_EXPORTER_OTLP_ENDPOINT` (tracing), `LAB_KNOBS` (default 1), `LOG_REQUESTS` (one JSON line per request).

**Lab knobs** (query string on the read path, only while `LAB_KNOBS=1`): `burn_ms` (busy work holding the only event loop after the read: makes the app one first-come first-served server with a chosen service time), `db_slow_ms` (a `pg_sleep` inside the query), `cache=1`, `cache_mode` (`none`, `lock`, `singleflight`), `ttl`, `timeout_ms`, `retries`, `backoff_ms` (full jitter), `budget=1` (retry budget, 10% of first attempts), `breaker=1` (opens after 5 failures in a row, for 2 s, then one trial), `read_from=replica`. On sending: `model_timeout_ms` (first-token deadline), `model_retries`, `model_breaker`.

**The seeded world** (`app/seed.sql`, loaded on every fresh stack): 10,000 users with 1,000 credits each; 100,000 conversations, **conversation c belongs to user (c - 1) / 10 + 1** (integer division), so a load generator picks a conversation and computes its owner's token without asking the database; 600,000 messages (6 per conversation). The secret is `world-secret-not-for-production`.

**Tests** (`app/v3/tests`, `sh app/v3/run_tests.sh`): 14 unit tests (tokens, the breaker's states, the retry budget, the timeout per attempt) and 10 integration tests against the core stack's seeded Postgres with the stub in-process (reads, 401 and 404 and 422, a whole and a streamed reply, an idempotency key charging once, a model failure refunding, 402 at zero credits, 50 concurrent spends against a balance of 10 succeeding exactly 10 times). All pass (2026-12-20).

**The image**: `swe-world-app:1`, built from `python:3.12-slim@sha256:d3483490...` by `app/Dockerfile` (context: this folder), holds all three versions and the stub; the stacks pick the command. On SIGTERM uvicorn stops accepting and lets requests in flight finish for up to 30 s (`--timeout-graceful-shutdown 30`).

## The model stub (`model_stub/stub.py`)
An OpenAI-style `POST /v1/chat/completions` (streamed as Server-Sent Events, or whole), which waits a first-token delay and then sends one token every per-token interval, scheduled from the start (no drift). **Default timings from the inference course's measured desk** (Qwen2.5-7B-Instruct in vLLM on one RTX 5090, one user, a 512-token prompt and 256 output tokens; `topic_inference_and_serving/src/world/numbers.json`, read 2026-12-20, that file uncommitted at the time): **first token 35.1 ms** (`vllm.one.ttft_ms.median`) and **9.73 ms per output token** (`vllm.one.tpot_ms.median`); a default reply of 256 tokens therefore takes about 2.5 s. With `CURVE=vllm7b` the timings follow that desk's closed-loop sweep instead (`vllm.sweep.c{1,4,16,64,256}`: first token 35.1, 136, 306, 398, 637 ms and 9.71, 9.92, 11.67, 18.33, 60.19 ms per token at 1, 4, 16, 64, 256 streams in flight, interpolated). Variables `TTFT_MS`, `TPOT_MS`, `MAX_TOKENS`, `CURVE`.

**Failure modes**, set with `POST /admin/mode {"mode": ...}`: `slow` (timings x `slow_factor`, default 10), `hang` (accepts, then sends nothing for `hang_s`, default 600), `fail` (500 at once; `fail_rate` below 1 fails only that share), `cut` (drops the connection after `after_tokens`, default 20). `GET /admin/mode` shows the state; `/metrics` counts requests, tokens and streams in flight.

**Is its shape honest?** See "The guest" under the canonical numbers.

## The blocks (`stacks/`)
One command each: `sh stacks/stack.sh up <stack>` takes the docker lock (owner `swe-world`, or `OWNER=...`), starts the stack and waits until every service is healthy; `sh stacks/stack.sh down <stack>` stops it, deletes its volumes and releases the lock; `sh stacks/stack.sh k6 <stack> <script.js>` runs k6 on the stack's network. Ports on 127.0.0.1 only. Images pulled once (2026-12-20, one at a time under the download lock) and pinned by tag and digest in the compose files:

| Block | Image | Digest | In stacks |
|---|---|---|---|
| Postgres 17 (primary, replica) | `postgres:17.6` | `sha256:00bc86618629af00d2937fdc5a5d63db3ff8450acf52f0636ec813c7f4902929` | core and all app stacks; replica |
| Redis | `redis:7.4.6` | `sha256:a9cc41d6d01da2aa26c219e4f99ecbeead955a7b656c1c499cce8922311b2514` | cache |
| Kafka (KRaft, 3 nodes) | `apache/kafka:4.1.0` | `sha256:bff074a5d0051dbc0bbbcd25b045bb1fe84833ec0d3c7c965d1797dd289ec88f` | kafka |
| Toxiproxy | `ghcr.io/shopify/toxiproxy:2.12.0` | `sha256:9378ed52a28bc50edc1350f936f518f31fa95f0d15917d6eb40b8e376d1a214e` | faults |
| Prometheus | `prom/prometheus:v3.6.0` | `sha256:76947e7ef22f8a698fc638f706685909be425dbe09bd7a2cd7aca849f79b5f64` | observe |
| Jaeger (OTLP) | `jaegertracing/jaeger:2.10.0` | `sha256:8c593d8048d86334eb52dba26633b6c846b8ecbe5c22905702c932ae97baeb42` | observe |
| etcd (3 nodes) | `quay.io/coreos/etcd:v3.6.5` | `sha256:3397341272b9e0a6f44d7e3fc7c321c6efe6cbe82ce866b9b01d0c704bfc5bf3` | etcd |
| k6 | `grafana/k6:1.3.0` | `sha256:3ddc8b1a33a2c3d8edc6e99b6a762ae36cba08788463458f5e6a7703e14eb77d` | every app stack (profile `load`) |
| Python base | `python:3.12-slim` | `sha256:d348349087e79cfc52b4a3eda389c62ff9cee8f71f01cafb9e0f4e3e7eb70c14` | the app image |
| The app and the stub | `swe-world-app:1` (built here) | recorded per run (its image id) | every app stack |

| Stack | Files | What runs | Ports (127.0.0.1) |
|---|---|---|---|
| core | `base.yaml` | the app v3 (core 14, 512 MiB, pool 10), Postgres (cores 8 and 9, 1 GiB), the stub (core 10) | app 58080, Postgres 55432, stub 58090 |
| cache | `base.yaml` + `cache.yaml` | + Redis (no persistence, LRU at 256 MiB); the app's pool becomes 20 | Redis 56379 |
| faults | `base.yaml` + `faults.yaml` | + Toxiproxy: the app reaches Postgres through proxy `pg` and the stub through proxy `model` | Toxiproxy API 58474 |
| observe | `base.yaml` + `observe.yaml` | + Prometheus (scrapes the app and the stub every 2 s) and Jaeger; tracing on (`APP_OTEL_ENDPOINT=` empty turns it off) | Prometheus 59090, Jaeger 56686 |
| replica | `base.yaml` + `replica.yaml` | + a streaming replica (pg_basebackup on first start, `application_name=replica1`); the app gets `READ_DSN` | replica 55433 |
| kafka | `kafka.yaml` | three Kafka nodes, each broker and controller (KRaft, no ZooKeeper), 384 MiB heap | 59091, 59092, 59093 |
| etcd | `etcd.yaml` | three etcd nodes, heartbeat 100 ms, election timeout 1,000 ms | 52371, 52372, 52373 |

Pitfalls the probe and the world hit (each worth a sentence on a page): set `synchronous_standby_names` with `ALTER SYSTEM` after init (on the command line it hangs the init); a data-loss demo must cut the replica's network, because `docker pause` keeps receiving WAL into the socket buffer and loses nothing; inside a container cut off the network, address etcd as 127.0.0.1 (the others' names no longer resolve); Postgres' readiness check must use TCP, since the init's temporary server answers on the socket before the seed is in; a WAL position passed to asyncpg as a parameter needs `$1::text::pg_lsn`; a confluent-kafka AdminClient garbage-collected before its future resolves fails with `_DESTROY` (keep it in a variable); a consumer's synchronous commit can be refused during a cooperative rebalance (`ILLEGAL_GENERATION`), so catch it or the consumer dies; a load generator on httpx with hundreds of requests in flight measures its own pool (above).

## The harness (`harness/`)
`harness/world.py` (imported by every run script; venv `~/kb_data/swe/venv`, made by `UV_PROJECT_ENVIRONMENT=~/kb_data/swe/venv uv sync` in this folder):
- `Lab(stack, env)`: takes the docker lock, starts the stack (`compose up --wait`), records every container's image, digest, CPU cap, pinning and memory cap, and **always** stops it (`down -v`) and releases the lock, also on an error.
- `run_open(rate, duration, arrivals)`: the generator. **Open loop**: requests are sent at their scheduled times whatever the server does, `arrivals="poisson"` (exponential gaps, seeded) or `"even"` (equal gaps); **latency is measured from each request's scheduled arrival time**, so a stalled server cannot hide its queue (no coordinated omission); a warm-up at the same rate is not recorded; the send lag (actual send minus scheduled time) is recorded to show the generator keeps up.
- The generator's HTTP client is **aiohttp**, not httpx: httpx's connection pool slowed down with many requests in flight (measured here: 60 concurrent 100 ms requests took 244 ms with httpx after a warm-up against 103 ms with aiohttp; 300 took 4.7 s against 0.12 s), which would have added client time to exactly the queued requests. The first knee and cache runs were made with httpx and discarded.
- `burst(n, path, headers)`: n connections opened first, then every request written at once on raw HTTP/1.1: a really simultaneous arrival (the stampede).
- `run_closed(users, duration)` and k6 (`harness/k6/read.js`, `constant-vus` or `constant-arrival-rate`): closed loops, for throughput. k6 times from the send, so it is never used for a queueing curve.
- `run_sequential(n)`: one request at a time on one keep-alive connection: the latency split from Server-Timing.
- `counters()` and `delta()`: Prometheus text from `/metrics` before and after a run.
- `summarize()`: n, mean, p50, p90, p99, p99.9, max (numpy linear interpolation); `med_spread()`: the median of the repeats and their spread, (max - min) / median.
- `write_run(name, data)`: `runs/<name>.json` with the machine (CPU, cores, memory, kernel, Docker and Compose versions, load), the date, the **app hash** (a git-free sha256 over `app/` and `model_stub/`; `check_world.py` refuses a run made from an older app) and the stacks hash.

**The measurement protocol**: CPU only; one heavy lab at a time under the lock named `docker` (`KB_SCRATCH=~/kb_data/swe/scratch`); the server under test pinned to a core whenever a curve is measured, the generator pinned away from it and its SMT sibling; open-loop load for every latency-against-load figure, latency from the scheduled arrival; a warm-up before every measured point; **three repeats** of every run, each number the median of the repeats with their spread; bounded waits only (`wait_until`), never a sleep loop; every stack stopped with `down -v` when its run ends. Timings are rough (a shared machine: the inference course uses the GPUs and some host CPU at the same time); counts (stale reads, lost writes, duplicates, queries) are exact for the run.

## The canonical runs and numbers
Every number below is the **median of three repeats** with its **spread** ((max - min) / median) in brackets where it matters; the run files in `runs/` keep every repeat, the setup text (`setup`), the containers (image, digest, cores, memory) and the machine. `numbers.json` holds them flat (`"<run>.<key>"`: value, unit, spread, repeats, source); a page quotes from there, never retyped from a log. Measured 2026-12-20 on the machine above; app hash in every run file.

### (a) One request, split (`runs/request.json`, `harness/r_request.py`, core stack)
- **One read** (the latest 20 messages, sequential, one keep-alive connection, 3,000 reads): client total **0.44 ms** p50 (0.03), p99 0.71 ms. Split by Server-Timing: **network and framework 0.33 ms**, **database 0.092 ms**, **app code 0.017 ms**. The same query in Postgres alone (`EXPLAIN ANALYZE`): 0.043 ms. So a fast read is mostly not the database.
- **One message sent** (a streamed reply of 256 tokens): **first token 41.2 ms** (0.01; the stub's 35.1 ms plus about 6 ms of the app's transaction and call), the whole reply **2,529 ms**; the server's database time 8.2 ms (two transactions).
- **Throughput, closed loop (k6)**: 8 users **3,769 reads/s** (0.02), p99 6.0 ms; 64 users 3,712 reads/s, mean 17.2 ms, p99 38.3 ms: the same throughput, eight times the users, so the wait grows instead. **Little's law** check: 3,712 x 0.01718 s = **63.8 users** in the system against the 64 set.

### (b) The knee (`runs/knee.json`, `harness/r_knee.py`, core stack, app on one pinned core)
Every read made to cost about 4 ms of CPU (`burn_ms=4`), so the app is one server with one queue. Its **capacity**: **227.7 requests/s** (0.005) from a saturated closed loop, so the **service time S = 4.39 ms**. Open-loop load at 30% to 100% of that capacity, 30 s a point after a warm-up, Poisson and even arrivals; latency from the scheduled arrival:

| Load (share of capacity) | Poisson p50 | Poisson p99 (spread) | Even p50 | Even p99 | M/M/1 p99 (calculated) | M/D/1 p99 (calculated) |
|---|---|---|---|---|---|---|
| 30% | 5.7 ms | 15.5 ms (0.10) | 5.8 ms | 10.1 ms | 29.3 ms | 13.1 ms |
| 50% | 6.3 ms | 22.0 ms (0.12) | 5.2 ms | 9.7 ms | 40.9 ms | 19.5 ms |
| 70% | 9.0 ms | 33.3 ms (0.13) | 5.2 ms | 16.1 ms | 67.9 ms | 33.4 ms |
| 80% | 11.6 ms | 48.7 ms (0.60) | 5.2 ms | 18.9 ms | 101.6 ms | 50.4 ms |
| 90% | 18.6 ms | 131.6 ms (0.41) | 5.2 ms | 22.8 ms | 202.7 ms | 103.2 ms |
| 95% | 42.9 ms | 303.4 ms (0.66) | 5.1 ms | 26.1 ms | 405.0 ms | 210.2 ms |
| 100% | 242 ms | 649 ms (0.19) | 60 ms | 78 ms | none (unstable) | none |

Theory: M/M/1 from its closed form (the p-quantile of the time in system is -ln(1 - p) x S / (1 - load)), M/D/1 from a seeded simulation of two million arrivals (its mean checked against the Pollaczek-Khinchine formula within 3%), both with S = 4.39 ms plus the measured client offset 0.45 ms. **What it shows**: the measured Poisson p99 tracks M/D/1 through 80% (the work per request is nearly constant: 33.3 against 33.4 ms at 70%, 48.7 against 50.4 ms at 80%), then lies between M/D/1 and M/M/1, climbs past the knee near 80 to 90% and is several hundred ms by 95%; the same server with evenly spaced arrivals barely queues until 95%. Spreads grow near the knee: quote them. The generator's send lag p99 stayed 1 to 2 ms at every point.

### (c) Replica (`runs/replica.json`, `harness/r_replica.py`, replica stack)
- **Replication lag** (insert on the primary, poll the replica): p50 **3.2 ms** (0.02), p99 7.1 ms (0.52), worst 21 ms (one repeat 115 ms: a shared machine).
- **Stale reads**: read on the replica right after a write: **999 of 1,000 stale** in every repeat. With **read-your-writes** (wait until the replica has replayed the write's WAL position): **0 stale**, at a wait of 1.0 ms p50.
- **Commit cost** (one-row commits, p50): synchronous_commit off 0.03 ms, local (flush to the primary's disk) 2.1 ms; with the replica made synchronous: remote_write 3.1 ms, on 3.2 ms, remote_apply 3.3 ms. So waiting for the replica adds about 1 ms on one machine; over a real network it adds the round trip.
- **The sync block**: with the synchronous replica paused, a commit **waits the full 10 s watched**, even with statement_timeout 3 s (a commit's wait for the standby is not cancelled by the timeout); it returns as soon as the replica comes back: 28 ms after the unpause command started, which is the time of the `docker unpause` command itself (23 to 28 ms).
- **Failover loss** (asynchronous replication, the replica cut off, 500 writes acknowledged by the primary, the primary killed, the replica promoted in 0.1 to 0.2 s): **all 500 acknowledged writes lost**, in all three repeats.
- A burst of 300,000 rows in one statement (1.1 s) left the replica a few hundred bytes behind at the end: it keeps pace on this machine; its catch-up time (0.1 to 236 ms) is a race, kept in the run file but left out of `numbers.json`.

### (d) Cache (`runs/cache.json`, `harness/r_cache.py`, cache stack)
The read made to cost 5 ms in the database (`db_slow_ms=5`), one request at a time:

| Hit rate | mean | p50 | p99 |
|---|---|---|---|
| 0% | 6.1 ms | 6.0 ms | 8.1 ms |
| 50% | 3.3 ms | 4.9 ms (0.15) | 6.8 ms |
| 80% | 1.55 ms | 0.44 ms | 6.2 ms |
| 90% | 0.98 ms | 0.40 ms | 6.0 ms |
| 95% | 0.70 ms | 0.39 ms | 5.9 ms |
| 99% | 0.47 ms | 0.38 ms | 4.0 ms (0.14) |

A hit costs about 0.4 ms, a miss about 6 ms; the mean falls with the hit rate (mean = hit x hit cost + miss x miss cost, checked within 10%) but **the p99 stays at the miss cost until more than 99% of reads hit**.

**The stampede** (300 requests for one missing hot key at the same instant, the rebuild costing 100 ms): no defence **300 database queries**, all answered after **1.57 s** (the pool of 20 serialises them); a Redis lock **1 query**, 184 ms; single-flight in the app **1 query**, 146 ms (spreads under 0.08).

### (e) Kafka (`runs/kafka.json`, `harness/r_kafka.py`, kafka stack)
Topics of 6 partitions, replication factor 3, min.insync.replicas 2; confluent-kafka 2.11.1 (librdkafka) from the host; consumers commit every 100 messages (at-least-once).
- **Producing** 200,000 small messages: acks=all with idempotence **153,000 messages/s** (0.07); acks=1 **1.05 million/s** (0.07).
- **A consumer crashes** (no commit, no goodbye) after processing 1,050 messages: its replacement gets its first message after **45.0 s** (the default session.timeout.ms of 45 s; spread 0.0002) and **50 duplicates** (processed since the last commit), **nothing missing**, in all three repeats.
- **The group** (500 messages a second; consumer 2 joins at 6 s, consumer 3 at 12 s, consumer 2 killed at 20 s):

| Variant | Partitions revoked when consumer 2 joins / consumer 3 joins | Duplicates (spread) | Worst delay after the kill |
|---|---|---|---|
| eager (range assignor) | 6 / 6 (stop the world) | 314 (0.36) | 46.6 s |
| cooperative-sticky | 3 / 2 (only the moved ones) | 105 (0.36) | 46.6 s |
| static membership | 3 / 2 | 158 (0.30) | 46.9 s |
| static, consumer 2 restarted with its id after 5 s | 3 / 2 | 106 (0.49) | **5.5 s** |
| group.protocol=consumer (KIP-848) | 3 / 2 | 116 (0.27) | 45.3 s |

Nothing missing in any variant. A dead member's partitions stall for the session timeout (about 45 s) whatever the assignor; cooperative assignment shrinks what each join stops, and a static member that comes back with its id within the timeout gets its partitions back with no rebalance. Duplicates are rebalance replays (counts vary run to run; a few commits are refused during cooperative rebalances and logged as `commit_failed`).
- **A partition leader killed** (docker kill, an idempotent acks=all producer at 500 messages a second): partition 0 gets no acknowledgement for **11.4 s** (0.32; repeats 8.5, 11.4, 12.1; our reading, not measured here: a killed broker is only fenced when its session with the controllers times out, broker.session.timeout.ms, 9 s by default), the worst acknowledgement wait 11.4 s, **no errors, nothing lost, no duplicates** (idempotence), in all three repeats.

### (f) Faults (`runs/faults.json`, `harness/r_faults.py`, faults stack)
Postgres made slow through Toxiproxy (each reply delayed 0 to 60 ms), Poisson load, a 100 ms timeout per attempt; share of reads that succeed:

| Load | timeout only | + 3 retries | + 3 retries within a 10% budget | timeout + breaker |
|---|---|---|---|---|
| 40/s | 0.93 | 1.00 (1.07 attempts per read) | 1.00 | 0.94 |
| 100/s | 0.94 | 1.00 (1.07) | 0.99 | 0.94 |
| 150/s | 0.66 (0.42) | **0.14** (**3.8 attempts per read**: the retry storm) | 0.43 (0.54; 1.10 attempts) | 0.63 (0.32) |

At 150/s the pool of 10 and the slow database are already near their limit; retries multiply the load almost four times and success collapses from 0.66 to 0.14; a retry budget keeps attempts at 1.1 per read. Spreads at 150/s are large: quote them.
- **Postgres stops answering** (20 reads/s for 10 s): a 500 ms timeout with 2 retries answers every read with a 504 after **1.50 s** (3.0 attempts each); with the breaker, most reads fail in **1.4 ms** p50 (0.11 attempts each).
- **The model hangs**: a message with no model deadline holds the user until the client gives up (10 s) and **the credit stays spent**; with a 2 s first-token deadline the app answers 503 at **2.02 s** and **refunds the credit**.

### (g) Observability (`runs/observe.json`, `harness/r_observe.py`, observe stack)
- **Tracing cost**, every read traced and exported to Jaeger: p50 **0.44 ms off, 0.61 ms on**; p99 **0.72 ms off, 5.8 ms on** (spreads under 0.06). Two database spans per read.
- **PromQL p99** (`histogram_quantile` over the last 15 s, 150 reads/s with 3 ms of work): **28 ms** (0.41) against the server's own p99 of **21 ms** (0.32) for the same requests: the estimate interpolates inside a histogram bucket, so it is only as precise as the bucket bounds. Rate seen by Prometheus 139/s against 150 sent (the 15 s window and the scrape every 2 s).

### (h) etcd (`runs/etcd.json`, `harness/r_etcd.py`, etcd stack)
Three nodes, heartbeat 100 ms, election timeout 1,000 ms:
- **Leader killed**: a new leader in **1.6 s** (0.41; repeats 1.2, 1.9, 1.6), the first write accepted 10 ms later.
- **Leader cut off in a minority** (network disconnect): the majority elects a new leader in **1.1 s** (0.38); on the cut-off node a **write is refused** and a **linearizable read is refused**, in all three repeats, while a **serializable read answers with the old value**; healed, the node rejoins (healthy after about 6.4 s) and serves the majority's value.

### The guest (`runs/guest.json`, `harness/r_guest.py`)
Qwen2.5-0.5B-Instruct on llama.cpp, CPU only (4 threads), a 200-token prompt and 64 output tokens: first token **202 ms** p50 (0.01), **19.6 ms between tokens** (p99 22.0), variation between gaps 3.6%. The stub set to those medians: first token 206 ms, 19.2 ms between tokens, variation 2.7%; whole reply 1,440 against 1,438 ms. So a fixed first-token delay plus a steady interval is the right shape for one stream; what the stub leaves out is a real server's slowing down with many streams at once (`CURVE=vllm7b`).

### Published numbers (`published.json`)
The destination systems and the blocks' defaults, each with its quote, URL, source date, the date read (2026-12-20) and a status (`verified`: read on the primary source; `secondary`: a write-up of it). In short:
- **Stripe's API**: idempotency keys kept at least 24 hours, up to 255 characters, a replay returns the first result (500s included); rate limits 100 requests per second per account in live mode and 25 in the sandbox (one global limit, not split by read and write), 25 per second per endpoint by default, 429 when over; the 2017 post on its four limiters (request rate, concurrent requests, fleet usage load shedder keeping 20% for critical requests, worker utilisation shedder); webhooks retried for up to 3 days in live mode, signatures checked within 5 minutes.
- **Discord's message store**: 2017, 12 Cassandra nodes and billions of messages (over 120 million a day, 10-day buckets, partitions under 100 MB); early 2022, 177 Cassandra nodes and trillions of messages; moved to 72 ScyllaDB nodes, p99 reads from 40 to 125 ms down to 15 ms (2023 post). The World Cup peak quoted in older notes is **unverified** and kept out.
- **Twitter's timelines** (2012 and 2013, `secondary`): 300,000 timeline reads per second, about 5,000 tweets written per second on average, fan-out on write of 30 billion deliveries a day, up to 5 minutes for an account with tens of millions of followers; the 143,199 tweets per second record of August 2013.
- **AWS us-east-1, 19 and 20 October 2025**: a race in DynamoDB's DNS management left an empty record (DynamoDB down 23:48 to 02:40 PDT), then EC2's lease manager in congestive collapse and failed launches until 10:36, load balancers until 14:09; the whole event 23:48 to 14:20 PDT, about 14.5 hours.
- **Google SRE**: about 70% of outages come from changes; error budget = 1 - availability target (99.99% allows 52.6 minutes a year, 99.9% 43.2 minutes a month); the burn-rate alert table.
- **Kafka and etcd defaults**: session.timeout.ms 45 s since Kafka 3.0 (10 s before), which is exactly the 45 s a crashed consumer's partitions wait in run (e); Kafka 4.0 made the new consumer group protocol (KIP-848) generally available, but the client's default group.protocol is still classic; etcd's heartbeat 100 ms and election timeout 1,000 ms, the settings of run (h).
Read the file for each exact number, quote and URL.

## Rerun everything
```sh
cd technical_knowledge_base/engineering_foundations/topic_swe_and_system_design/src/world
UV_PROJECT_ENVIRONMENT=~/kb_data/swe/venv uv sync              # once
sg docker -c "docker build -t swe-world-app:1 -f app/Dockerfile ."   # after any app change
sh app/v3/run_tests.sh                                          # the app's tests (starts and stops the core stack)
nohup sh run_all.sh > ~/kb_data/swe/world_big/run_all.log 2>&1 &   # every canonical run, about 90 minutes; or: sh run_all.sh knee cache
P=~/kb_data/swe/venv/bin/python; $P build_numbers.py && $P check_world.py
```
Big artefacts (Kafka consumer logs, llama.cpp's log, screenshots) go to `~/kb_data/swe/world_big/`, never into the repo.

## Figures (`world_draw.js`)
`SWWD.draw(el, kind, options)` with kind `systemDiagram`, `requestTimeline`, `latencyLoad` or `clusterView`; data from `figdata.js` (`window.SWW_FIG`, written by `build_numbers.py`). Light and dark through the page theme's CSS variables; at 390 px nothing scrolls sideways (the system diagram switches to a stacked layout with a trunk line). Options are documented at the top of each function. `demo.html` shows every figure on the measured numbers; `node check_draw.mjs` checks them in node and in Chromium (light and dark, 390 and 1400 px, no console errors, no sideways scroll, no label that reads as notation), screenshots to `~/kb_data/swe/world_big/shots/`.
