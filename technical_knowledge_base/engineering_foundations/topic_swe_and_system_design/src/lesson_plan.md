# Lesson 0 plan: one message through the app, and why real systems have so many boxes (2026-12-20)

As built (differences from the plan below): section 3's visual is a sequence diagram stepper (four lifelines, the two transactions as bands), not a requestTimeline; its wrong idea is "one big transaction around the whole message" (the pool of 10 would cap the app at about 4 messages a second), and "the database is the slow part" moved to section 4. Section 6 uses this lesson's own CPU run (`lesson0/r_l0_cpu.py`). The credential is called an access token throughout, so "token" alone means a model token.

Course plan row 0 (`course.md`): "What happens when a user sends a message, and why does a real system have so many boxes?"
Slogan: "Every box exists because something broke without it." Running world: the app (`world/README.md`).
Numbers: `world/numbers.json` by key (medians of 3 repeats, spreads quoted where large); `lesson0/l0_cpu.json` (this
lesson's own run: CPU per read); network times calculated from a published round trip (Numbers to know tab, Azure);
`lesson0/l0_numbers.py` derives every number the page shows and checks the page against them.

## The reader
Khalid: trains models daily, has served a model, has not built a backend API, used SQL in depth or run a service in
production. Lesson 0 assumes nothing about backends: what a server, a request, a response, a database, a transaction,
a container and a percentile are, each in a clause where first used.

## Opening
- Where we are: the start of the course; you know Python and have called a model API.
- The puzzle, on the app: you type a message and press Send. 41.2 ms later the first word of the reply is on the screen
  of a client on the same machine, and 2.53 s later the last. Where do those 41 ms go, which part is the database, which
  the model, and how much more does a real user far away wait? And why does a real chat product's architecture diagram
  have a dozen boxes when this one has four?
- At the end: trace a request through the four boxes and the network, say where its time goes from measurements, tell
  latency from throughput, and name the walls a growing app hits and the block that fixes each, with its price.
- Core ideas (8): client and server; the network path (DNS, TCP, TLS, HTTP); the handler and the database; latency and
  percentiles; streaming and time to first token; throughput and capacity; walls and building blocks; trade-offs.

## Sections
1. **Client and server: who talks to whom?** Def: a server is a program that waits at a network address and answers
   each request with a response; the client sends requests. Worked instance: the app, the browser, Postgres, the model
   stub; the four boxes; the actual request (method POST, path, headers: Authorization token, body JSON) and the
   response (status 200, a stream of events). Container in a clause (Docker). Visual: systemDiagram (client, the app,
   Postgres, the model stub). Wrong idea: "a server is a machine" (here it is a program; four run on one machine).
   Check: which status code for a message to someone else's conversation (404, the app says so). Recap.
2. **The network path: DNS, TCP, TLS and HTTP.** Def: four protocols in a stack. Worked instance: a user in London,
   the app in Virginia, round trip 78 ms (Azure P50 East US to UK South, from the Numbers to know tab). New connection:
   DNS (often cached), TCP 1 round trip, TLS 1.3 1 round trip, then the request and the first bytes back 1 round trip:
   156 ms before the request leaves, first token at about 275 ms (156 + 78 + 41.2); a reused connection 119 ms.
   Calculated, not measured (the world runs on one machine). Stepper: requestTimeline. Slogan for the section: count
   round trips. Wrong idea: bandwidth decides (it is round trips for small messages). Interview box: "what happens when
   you type a URL". Check: TLS 1.2 (2 round trips) cost. Protocols linked.
3. **The handler and the database: what does the app do with the message?** Def: a handler is the function the server
   runs for one kind of request; a database keeps data that must outlive a request; a transaction groups statements so
   all or none happen. Worked instance: the send path in order (check token, one transaction: owner, spend credit in one
   statement, store message, read history, commit; call the model outside any transaction; stream; second transaction
   stores the reply). Visual: stepper on a requestTimeline of the send's parts (static order). Why the model call is
   outside the transaction (aside: a held connection for 2.5 s; pool of 10). Wrong idea: "the database is the slow part"
   (next section shows the read: 0.092 of 0.44 ms). Check: what if two messages spend the last credit at once (the
   single statement; the app's test, 50 against 10). At scale: Discord's message store. Recap.
4. **Latency and percentiles: where does one request's time go?** Def: latency is the time from sending a request to
   the full response; p50, p99 = the time under which 50%, 99% of requests finish. Worked instance: the read path,
   2,000 sequential reads x 3: 0.44 ms p50, p99 0.71; Server-Timing split: network and framework 0.331, database 0.092,
   app code 0.017 (sum 0.44); Postgres alone 0.043. Visual: requestTimeline of the split. Slogan: measure the parts.
   Wrong idea: an average describes the user (the p99 is 1.6 times the p50 here, and lesson 5 shows it grow). Check.
   Recap.
5. **Streaming and time to first token: why the first word comes long before the last.** Def: streaming sends the
   response in pieces as they are made (Server-Sent Events); time to first token. Worked instance: first token 41.2 ms,
   stub's set delay 35.1, the rest 6.1 ms (app's first transaction, call, hops); whole reply 2,528.5 ms; the stub's
   schedule 35.1 + 255 x 9.73 = 2,516.3 ms; the database 8.2 ms of it over two transactions. Visual: requestTimeline,
   two scales (the first 45 ms, then the whole 2.5 s). Wrong idea: a reply is slow because the app is slow (the model
   is 99.6% of it: 2,519.3 of 2,528.5 server-side). Interview box: what to promise for a chat API (time to first token,
   then pace). Stub honesty in an aside (the guest: 202 vs 206 ms first token). Recap.
6. **Throughput and capacity: how many messages can one copy of the app answer?** Def: throughput is requests finished
   per second; capacity is the most throughput a part can give. Worked instance: closed loop, 8 users 3,769 reads/s,
   64 users 3,712: the same, so something is full; this lesson's run: the app's CPU work per read (l0_cpu.json), which
   explains 1/0.44 is not the throughput; with 64 users each waits about 64 / 3,712 s = 17.2 ms (measured 17.2 mean):
   waiting, not work (Little's law named, lesson 5). Visual: requestTimeline of 8 vs 64 users sharing one core, or a
   bar pair. Wrong idea: latency and throughput are inverses. At scale: Twitter 2013 reads/s. Interview box: how many
   servers. Recap.
7. **Walls and building blocks: why a real system has so many boxes.** Def: a wall is a limit the app hits as it
   grows; a building block is a standard part added to get past one. Hero figure: systemDiagram growing, one step per
   wall: the wall in red, the block in accent, one measured number with its setup (numbers.json), its lesson. Walls
   without a canonical number name the lesson only. Slogan: every box exists because something broke without it.
   At scale: AWS us-east-1 October 2025 (14.5 hours). Recap.
8. **Trade-offs: what each box costs.** Def: every block buys something with latency, money, complexity or
   consistency. Worked instance: tracing (p99 0.72 to 5.8 ms), a synchronous replica (+1.1 ms per commit), a replica's
   stale reads (999 of 1,000), retries without a budget (0.66 to 0.14 success at 150 reads/s). Rule: add a block only
   when its wall has arrived. At scale: Google SRE, 70% of outages from changes. Interview box: design a chat app.

## Summary for later, the course
Core ideas table (8), formulas (round trips, latency split, throughput = users / wait), terms table, what is still
broken (one process answering many users: lesson 1), the course list (16 pages), owners.

## Advanced
The old Reading tab whole (map, six steps, estimate, senior habits, child cards), each section with "Where this goes";
Step 5 shrunk to links with its old text closed; the estimate's 70B model and 10 s stream declared.

## Terms and symbols (where defined)
server, client, request, response, method, path, header, body, status code, container (s1); round trip, DNS, TCP,
TLS, HTTP, connection reuse (s2); handler, database, SQL, table, row, transaction, commit, connection pool (s3);
latency, p50, p99, percentile, Server-Timing, framework (s4); streaming, Server-Sent Events, token, time to first
token, the model stub (s5, token first in s1); throughput, capacity, closed loop, saturated, user (load) (s6); wall,
building block, load balancer, cache, replica, job queue, Kafka, consensus, circuit breaker, metrics and traces (s7,
each in a clause); trade-off (s8). No single-letter symbols on this page.
