# Cold read, lesson 0 (text_v3)

Reader: an ML engineer who has never built a backend. Only this page is known (first lesson, no earlier summaries).

Note before the sections: line 38 of the text, the very first definition on the page, is garbled: "a server is a program that waits at a network address (a machineserver is a program that waits at a network address and answersrsquo;s number on the network plus a port, ...)". It reads as a copy of the definition pasted into the middle of "a machine's number", with an unescaped `&rsquo;` entity. If this is on the page and not only in the text extraction, it is the first sentence a newcomer reads and must be fixed.

---

## Opening (Lesson 0: start here)

1. LOST AT: Main line: "Advanced keeps the topic's old map whole while the course is built, and Scale simulator, Numbers to know and Case files are reference tools that move to the course's last page." "The topic's old map" means nothing to a first-time reader (which topic? which map?), and the three tool names are not described. Small: it is navigation, not content.
2. UNEXPLAINED: "the topic's old map"; "Scale simulator", "Numbers to know", "Case files"; "the machine the course measures everything on" (what machine, why one); "the inference course" is not mentioned yet but "the model" timings are (41.2 ms, 2,528.5 ms) with no hint they come from a stand-in. "architecture drawing" is fine. "spread" is defined well.
3. EXPLAIN BACK: The course builds and measures one product, the backend of a chat assistant called the app. A user's message gets its first piece of reply after 41.2 ms and the whole reply after 2,528.5 ms on the course's machine, and the lesson asks where that time goes, how distance adds to it, and why real products have many boxes. It will teach eight ideas, from client and server to trade-offs. Measured numbers come with their setup, and noisy ones with a spread, (largest minus smallest) divided by the median of three repeats.
4. QUESTIONS:
   - "On the machine the course measures everything on, a user sends one message." Is that machine like a production server, and do numbers from one desktop transfer to a real deployment?
   - "a dozen boxes, when this one works with four" Which four? (Answered in section 1, fine.)
   - "where three repeats disagreed a lot the spread is given" What counts as "a lot"?
5. MISCONCEPTION: That 41.2 ms is what a real user sees for the first word (it is on one machine, no internet; section 2 corrects it).
6. FOLLOW: 4

## 1. Client and server: who talks to whom?

1. LOST AT: Main line, the first sentence (garbled, see the note above): "a server is a program that waits at a network address (a machineserver is a program that waits at a network address and answersrsquo;s number ...". A reader cannot parse what a network address is until they reconstruct "a machine's number on the network plus a port". Second, smaller: "503: something the app depends on is unavailable: the model, or the database while the app has decided to stop calling it for a moment." Why would an app decide to stop calling its database? (That is the circuit breaker, defined only in section 7.)
2. UNEXPLAINED: "Docker" (container is defined as "started by Docker", Docker itself not); "uvicorn ... listens on the network" (what listening means); "HTTP/1.1" (version, only "section 2"); "Host ... HTTP/1.1 requires it"; "application/json" (JSON assumed, fine for this reader); "signature of it that only the app can make" (how a signature works: the aside says HMAC, also unexplained); "decided to stop calling it for a moment"; "a 7-billion-parameter model on a GPU" measured by "the inference course" (that course is not introduced); in the Sources aside: "asyncpg", "Compose", "HMAC", "pinned to core 14".
3. EXPLAIN BACK: A server is a program that waits at a network address and answers requests; a client sends requests and waits. The chat product is four programs, the client, the app (FastAPI on uvicorn, keeping no data between requests), Postgres and a model stub, each in its own Docker container with fixed CPU limits so measurements are repeatable. A request is HTTP text with a first line (method, path, version), headers, a blank line and a body; the Authorization header carries a signed access token naming the user. The response has a status code, headers and body, and the app uses 200, 401, 402, 404, 503 and 504. "Server" means a program, and "adding a server" means another copy of it.
4. QUESTIONS:
   - "Here the app is held to one CPU core, Postgres to two and the stub to one" Why only one core for the app, when the machine has 16? (The page defers this to lesson 1 at the very end; nothing says so here.)
   - "504: the database failed or took too long on a read." What does the app return when a write fails or is slow? Why only reads?
   - "a signature of it that only the app can make" If anyone can see the token, what stops them from copying it? Can a token ever be withdrawn?
5. MISCONCEPTION: That the access token is checked against the database on every request (the aside says it is not, but the main line only says "a signature check"), or that the four programs need four machines.
6. FOLLOW: 3 (would be 4 with the first sentence repaired)

## 2. The network path: DNS, TCP, TLS and HTTP

1. LOST AT: None in the main line that stops the reader; the arithmetic is all given. Nearest stumble: "place servers close to their users, or at least the end of the encrypted connection: a CDN or edge proxy near the user that does the TCP and TLS setup over a short round trip and passes requests to the app over connections it keeps open." "The end of the encrypted connection" needs a second read, and "CDN" is never expanded. In the aside: "a resumed session, or the False Start shortcut" and "QUIC" are named without explanation.
2. UNEXPLAINED: "protocols ... run in layers" (what "layers" means beyond nesting); "CDN" (acronym); "edge proxy" ("proxy" never defined); "an authority the browser trusts" (who these are); "exchange keys" (how exchanging keys in the open keeps them secret); "a nearby DNS server"; aside: "resumed session", "False Start", "QUIC"; Sources aside: "three-way handshake" (the main line says TCP costs one round trip; "three-way" invites "isn't that 1.5 round trips?"), "P50 between regions", "great-circle distance".
3. EXPLAIN BACK: Before a request crosses the internet, DNS turns the name into an address (usually cached), TCP opens a connection in one round trip, and TLS 1.3 agrees encryption keys and checks the server's certificate in one more; then HTTP sends the request and gets the first piece back in one round trip plus the app's time. A round trip is set mostly by distance: London to Virginia is 78 ms measured, of which light in fibre needs about 59. So a new connection shows the first word after about 275 ms (3 x 78 + 41.2) and a reused one (keep-alive) after about 119 ms. Bandwidth does not help small messages; fewer round trips and shorter distance do, which is why connections are reused and edge proxies sit near users.
4. QUESTIONS:
   - "TCP: open a connection, one round trip." The sources say TCP's handshake is three-way; why does it cost only one round trip before data flows?
   - "the server proves, with its certificate ..., that it really is chat.example.com" A certificate is public; what stops another server from sending the same certificate?
   - "A user's home connection adds to that; this lesson leaves it out." How much does it typically add? Is it small next to 78 ms or comparable?
5. MISCONCEPTION: That the 78 ms round trip is paid once per message, or that all of a reply's tokens each pay a full round trip (the page says they keep their spacing, but only in one sentence).
6. FOLLOW: 5

## 3. The handler and the database: what does the app do with the message?

1. LOST AT: Main line: "The tables' pages were already changed in memory as each statement ran, so the next read sees the message at once; their files on disk are written later." "Pages" is undefined (a reader who just met web pages and URLs will read it as that), and if the table files are written later, a reader must guess why a crash would not lose the message (the page never says the log is replayed after a crash). Also "starts a new process inside Postgres" assumes the OS notion of a process.
2. UNEXPLAINED: "pages" (of a table); "write-ahead log" (named, its purpose only implied); "the transaction is undone" (rollback, not named); "a new process inside Postgres"; "borrows a connection" (that a database connection is a TCP connection like section 2's is not said); "nothing has changed" when answering 404 inside an open transaction (is the transaction ended?); in the asides: "Cassandra", "ScyllaDB", "nodes (database machines)" ok, "idempotency key" (Sources aside, unexplained), "row" locking is implied in "runs the two updates of the same row one after the other" but no mechanism given.
3. EXPLAIN BACK: The app keeps nothing between requests, so users, credits, conversations and messages live in Postgres tables, queried with SQL. To send a message, the handler checks the token without the database, borrows a pooled connection, and in one transaction checks the conversation belongs to the user (else 404), spends a credit with a single conditional UPDATE (else 402 and undo), inserts the message, reads the last 10 messages and commits, which makes the changes permanent by writing them to the write-ahead log. It then calls the model holding no connection, streams each piece to the client, and stores the whole reply in a second transaction. Holding a connection across the 2.5 s model call would cap the app at about 4 messages a second with a pool of 10.
4. QUESTIONS:
   - "their files on disk are written later" If the machine dies after the commit but before those files are written, is the message lost?
   - "(10 connections opened in advance and shared by all requests ...)" Why 10? What happens to the 11th request when all 10 are borrowed?
   - "The model is called, outside any transaction." If the model fails after the commit, the credit is spent for nothing; is that acceptable? (The aside answers: a refund transaction; fine, but only in an aside.)
5. MISCONCEPTION: That wrapping the read-check-write in a transaction already stops two simultaneous spends of the last credit. The main line never says a transaction alone is not enough (only the "Why one statement?" aside and section 7 do), and the definition "happen all together or not at all" invites exactly that belief.
6. FOLLOW: 4

## 4. Latency and percentiles: where does one request's time go?

1. LOST AT: Main line: "A user who opens ten conversations meets the p90 (the time under which 90 in 100 requests finish) about once on average". "Meets the p90" is loose (it means meets a request slower than the p90), and a reader has to stop to translate. Next: "a page that makes a hundred requests" assumes a web page fires many requests, which was never said.
2. UNEXPLAINED: "Docker's port forwarding" (port forwarding never defined); "the operating system's networking code"; "turning the handler's result into JSON"; "asyncpg resets it" (why a connection needs resetting); "the driver"; "meets the p90"; "a page that makes a hundred requests"; "services promise percentiles" ("promise" to whom: SLOs are not named, fine); aside "interpolating between neighbours" (fine).
3. EXPLAIN BACK: Latency is the time from sending a request to receiving the whole response at the client, described by percentiles: the p50 (half finish under it) and the p99 (99 in 100 do). The course timed 2,000 reads of a conversation's latest 20 messages, one at a time on an open connection, and split each with the app's Server-Timing header: of the 0.44 ms median, 0.331 ms is network and framework, 0.092 ms database and 0.017 ms app code; the bare query from outside is 0.043 ms. So a fast request is mostly not the database, and you measure parts before guessing. Averages hide the tail: the p99 is already 1.6 times the p50, and a page with 100 requests hits a beyond-p99 request 63% of the time.
4. QUESTIONS:
   - "Here, with one request at a time, the p99 is already 1.6 times the p50" With nothing else running and every request identical, what makes some reads slower at all?
   - "Everything runs on one machine, so 'network' here is not a cable" Then how do these 0.44 ms relate to a real deployment, where client and app are on different machines?
   - "and, when the connection goes back, one more round trip in which asyncpg resets it" Why must a connection be reset, and is that round trip avoidable?
5. MISCONCEPTION: That "network and framework" (0.331 ms) is internet time and therefore would be the same 0.331 ms between real machines; or that making the database faster is the best first optimisation.
6. FOLLOW: 4

## 5. Streaming and time to first token

1. LOST AT: Main line: "By the app's own clock the wait for the model was 2,519.3 ms, 99.6% of the message, and the database, both transactions together, 8.2 ms." The stub's schedule was just computed as 2,516.25 ms; a reader stops to ask why the app waited 3 ms longer than the stub's schedule, and why the 99.6% divides one clock's number by the other clock's. The asides reconcile it with two more non-model figures (12.3 ms and 9.2 ms), which adds to the number load rather than settling it.
2. UNEXPLAINED: "Server-Sent Events" (described as one open response with events, acceptable); "the closing event's ids are left out" (which ids? never said); `"..."` in the timing object; "vLLM" (fine for this reader), "RTX 5090"; "the inference and serving course" (not introduced); why 2,519.3 vs 2,516.25; "a setting, not a measurement" (clear); aside: "llama.cpp", "4 threads", "WebSocket" (interview aside), "GPU time for every user".
3. EXPLAIN BACK: Streaming sends the reply in pieces as they are made; for a language model each piece is a token, and time to first token is the wait for the first one. The stub copies a real 7B model's shape: 35.1 ms before the first token, then 9.73 ms per token, 256 tokens a reply, passed on to the client as Server-Sent Events ending with a "done" event that carries the app's own timing. At the client the first token arrives at 41.2 ms (35.1 the stub, 6.1 the app's work and hops) and the reply ends at 2,528.5 ms; the model is 99.6% of it and the database 8.2 ms, about half of that the two commits. The app cannot make the model faster; it can start it quickly and not get in its way.
4. QUESTIONS:
   - "35.1 ms before the first token" The source says a 512-token prompt; the app sends the last 10 messages. Does the first-token wait grow with the history's length?
   - "Without streaming the user would stare at nothing for 2.5 s" Does streaming change when the reply finishes, or only when the user starts reading?
   - "What the stub leaves out is a real server slowing down as more streams share it" (aside) How large is that slow-down at, say, 100 users, i.e. how wrong is the stub under load?
5. MISCONCEPTION: That streaming makes the whole reply arrive sooner (it only moves the first word earlier; the page implies but never states that the total is unchanged).
6. FOLLOW: 4

## 6. Throughput and capacity: how many users can one copy of the app serve?

1. LOST AT: Main line: "The app runs an event loop: one thread (a single line of execution through the program) that, whenever a request is waiting (on the database, on the network), switches to another request that can make progress." A reader who has never seen async code has to accept "switches" on faith: how does a single thread "wait" and still switch? Deferred to lesson 1, which is acceptable, but this is the first point where a mechanism is asserted without being shown.
2. UNEXPLAINED: "k6" (named as a tool, fine); "closed loop" (defined); "mean" used next to percentiles without saying why the mean now; "read from Linux how much CPU time each container used" (how, only in aside: "cgroup"); "Little's law" (named, deferred); "streams it can run at once" (batching, not named, deferred); asides: "cgroup's cpu.stat", "headroom", "timeline reads" (Twitter's timeline not described), "secondary write-up".
3. EXPLAIN BACK: Throughput is requests finished per second; a part's capacity is the most it can give, and at that point it is saturated: more requests only lengthen its queue. With a closed loop of 8 simulated users the app did 3,769 reads a second; with 64 users, no more (3,712), but each read took 17.2 ms on average. The app's one core spends about 0.257 ms of CPU per read, so it can do at most about 3,900 a second; that, not one read's 0.44 ms latency, sets the capacity. With a fixed number of users, each waits about users divided by throughput (Little's law), and the extra is waiting in line for the core; messages are different because they wait on the model without holding the core.
4. QUESTIONS:
   - "8 users: 3,769 reads a second" How many users does it take to fill the core? One user gives about 2,273 a second; is 2 enough, or 4?
   - "The app's core is the full part" The machine has 16 cores and the app is held to one; why not give it more, and would 2 cores double the throughput? (Raised only in the lesson's last paragraph.)
   - "how many a second one model server can stream depends on how many streams it can run at once" So for the chat product, which part is the real limit on messages a second, and roughly how many?
5. MISCONCEPTION: That the event loop runs the 64 reads in parallel on the one core (the page says "only one uses the core at any instant", but "64 reads in progress" is the stronger image).
6. FOLLOW: 4

## 7. Walls and building blocks: why does a real system have so many boxes?

1. LOST AT: Main line: "Wall: several services must agree on what happened." The app is one service; the page has never said a system is split into several services, nor what "an event" is, so this wall has no picture to attach to. Then, more severely: "Wall: machines must agree on one leader. Clocks cannot be trusted for this." Why machines need a leader at all, what a leader does, and why clocks would be used for it are all missing; the block ("decides by majority vote (consensus)") answers a question the reader cannot yet ask.
2. UNEXPLAINED: "services" (as separate programs that each own a part); "event"; "a reader that crashes starts again from its last recorded place" (recorded where?); "leader"; "Clocks cannot be trusted"; "consensus" (glossed as majority vote only); "takeover" (failover); "Prometheus", "Jaeger" (named only); "Wall: the app slows down long before it is full ... Block: none" (breaks the section's own definition that each wall has a block); the figure's "red bar marks the link"; "a dependency with a bill attached" (lesson 13). In the measurements aside: "Poisson" (Sources), "session timeout", "partitions", "group", "heartbeat", "election term", "read-your-writes", "stampede" (glossed), "Toxiproxy", "spread 0.41", and the cache sentence "p99: 8.1 ms with no hits, still 6.0 ms with 90% hits (a hit alone took about 0.4 ms at the median, a miss 6.0 ms) (one read in ten is a miss, so the slowest 1% are all misses)" (two parentheses in a row; also why the no-hit p99 is 8.1 when a miss is 6.0). AWS aside: "a race", "DynamoDB", "EC2", "congestive collapse" (glossed).
3. EXPLAIN BACK: A wall is a limit a growing system hits; a building block is the standard part added to get past it, and every box on a real architecture drawing is a block for a wall that system hit. The section maps ten walls to blocks and lessons: more copies behind a load balancer, a single-statement update or row lock, spare capacity from queueing theory, a cache (Redis), a job queue, Kafka, a replica, etcd for choosing a leader, timeouts, retries and circuit breakers, and metrics and traces. Lessons 13 and 14 add no box. Big companies have all the boxes because they hit all the walls; an app that has not hit a wall pays a box's cost for nothing.
4. QUESTIONS:
   - "lessons 1 to 14 each make the app hit one wall" The list names lessons 1, 2, 5, 6, 7, 8, 9, 10, 11, 12 (and 13, 14 add no box). Which walls do lessons 3 (testing) and 4 (code design) meet? The course list says every lesson meets "one wall on the app", but they are not on this map.
   - "Wall: the app slows down long before it is full ... Block: none" If no block gets past it, is the fix simply buying more copies, i.e. the first wall again?
   - "it is always a little behind, so a takeover can lose writes the first machine had already confirmed" (and in the aside, 999 of 1,000 reads stale on one machine) Why is a replica on the same machine behind at all, and by how much?
5. MISCONCEPTION: That the ten walls arrive in this fixed order for every product and the list is a checklist to apply ("The order above is roughly the order the walls arrive in" is easy to read as a rule); or that a replica is a backup that cannot lose data.
6. FOLLOW: 3

## 8. Trade-offs: what does each box cost?

1. LOST AT: Main line, in the table: "every commit waits for it: 3.2 ms against 2.1 on one machine, plus a network round trip between real machines; a commit waits as long as the replica is away". "As long as the replica is away" reads as "forever if the replica dies", which a reader must guess at; the section does not say whether the app stops accepting messages then. Also the retries row, "success 66% to 14%", needs the aside from section 7 to decode (66% is timeout alone, 14% with retries).
2. UNEXPLAINED: "asynchronous"/"synchronous" (glossed in the table, fine); "a commit waits as long as the replica is away"; the load-balancer row's cost is not measured though the column says "What it cost on the app"; "H100" (fine for this reader), "Lambda's 8-GPU machines" (a cloud provider, easily confused with AWS Lambda); "consistency" (glossed); aside: "error budgets", "deploys, rollbacks".
3. EXPLAIN BACK: Every block buys something and pays in latency, money, complexity or consistency. On the app: a cache makes hits about 0.4 ms against 6.0 but can serve stale answers, keeps the p99 near a miss until about 99% hit, and can stampede; an asynchronous replica spreads reads but serves stale reads and lost all 500 confirmed writes in a takeover; a synchronous replica loses none but makes every commit slower (3.2 against 2.1 ms); retries help at light load and cause collapse at heavy load; tracing every request raised the read's p99 from 0.72 to 5.8 ms. Money does not show on one machine; GPUs are the largest bill. So add a block only when its wall has arrived, and measure before and after.
4. QUESTIONS:
   - "the read's p99 from 0.72 to 5.8 ms" Why does tracing cost eight times the tail, and is tracing every request necessary (can you trace only some)?
   - "retries fix brief failures and cause a collapse under load" Then how many retries should a service use, and how would it know it is under load?
   - "a commit waits as long as the replica is away" Does the app stop taking messages when the replica dies? If so, the synchronous replica lowers availability; is that the trade-off?
5. MISCONCEPTION: That "add a block only when its wall has arrived" means never plan ahead, i.e. wait for an outage before adding any block (the page does not say how to see a wall coming; lesson 12 implied).
6. FOLLOW: 4

## Summary for later and The course

1. LOST AT: None in the summary; it restates the lesson cleanly and the puzzle is answered with numbers already seen. In "The course": "Fifteen lessons and a page to read last, each meeting one wall on the app" conflicts with section 7's map (no wall for lessons 3 and 4) and with "Two lessons add no box".
2. UNEXPLAINED: "being rebuilt" / "coming" (explained); "fsync" (in the owners line); "Topic: operating-systems" etc. (names of other pages, fine).
3. EXPLAIN BACK: The lesson's eight ideas are restated with their numbers, and four rules of thumb are given: first byte back is round trips times the round trip plus server time; client latency splits into network and framework, app code, database and the model; a streamed reply's last token is time to first token plus (tokens minus 1) times time per token; and with a fixed number of waiting users each waits about users divided by throughput. Lesson 1 picks up the open questions of concurrency and one core.
4. QUESTIONS:
   - "why could one copy of the app not use more than one core?" This was the obvious question in sections 1 and 6; it is posed only here.
   - "this course meets ten of them" and "a dozen boxes" Which two boxes of a real drawing does the course not meet?
5. MISCONCEPTION: That "client latency = network and framework + app code + database (+ the model)" holds under load too (section 6 showed waiting in line is a separate, often dominant term not in the formula).
6. FOLLOW: 5

---

## The three places most likely to make a newcomer give up

1. Section 7's list of walls, the walls "several services must agree on what happened" and "machines must agree on one leader. Clocks cannot be trusted for this." These rest on ideas the reader has never met (several services, events, a leader, why clocks matter), so the blocks (Kafka, etcd, consensus) read as jargon. Right after, the measurements aside is the densest text on the page (partitions, session timeout, heartbeat, election term, read-your-writes, Toxiproxy, a cache sentence with two parentheses in a row).
2. Section 5's two clocks and their reconciling numbers: 41.2, 35.1, 6.1, 2,516.25, 2,519.3, 2,528.5, then 12.3 and 9.2 in the aside, and 8.2 for the database. A reader who tries to make them add up stops at the unexplained 3 ms between the stub's schedule (2,516.25) and the app's model wait (2,519.3).
3. The first sentence of section 1, garbled in this text ("a machineserver is a program ... answersrsquo;s number"). It is the first definition on the page and breaks the "each term defined where it is needed" promise in the first line a reader meets. If the page itself carries it, fix it before anything else.

## The single change that would help most

In section 7, ground each wall that refers to something the app has not yet shown in one concrete sentence about the app, before naming its block. For example: "When the app grows a separate billing program, the credit spend and the stored message live in two programs, and both must record the same message: that is several services agreeing." And: "With a replica, exactly one Postgres may accept writes; if both think they are in charge, two users could spend the same credit twice. Picking that one machine is choosing a leader, and timestamps cannot settle it because each machine's clock drifts." At the same time make the map match the course list: either place lessons 3 and 4 on it (for example, wall: "a change breaks something nobody noticed") or stop claiming that every lesson meets one wall.
