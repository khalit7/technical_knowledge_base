# Cold read, lesson 0 (text_v4), as the learner described

Reader: ML engineer (PyTorch, training, one served model behind a script), no backend knowledge, no earlier lesson summaries (this is lesson 0).

---

## Opening: "Lesson 0: start here"

1. LOST AT: None. The puzzle (41.2 ms, 2,528.5 ms, "where do those milliseconds go", "why a dozen boxes") is concrete and the promise is clear. "Advanced keeps the topic's old map whole while the course is built" is course housekeeping, not a block.
2. UNEXPLAINED: "walls" is defined in the outcomes; "the topic's old map" (what map?); "Scale simulator, Numbers to know and Case files" (named only). "database" gets a clause. Nothing that blocks.
3. EXPLAIN BACK: The course runs one small product, the backend of a chat assistant ("the app"), and measures it on one machine. One message gets its first piece of reply after 41.2 ms and the whole reply after 2,528.5 ms; the lesson asks how that time splits between the app, its database and the model, how much a distant user adds, and why real systems have many boxes. By the end I should trace one message, split its latency from measurements, tell latency from throughput, and name the walls a growing app hits with the block and price for each. Spreads of repeated measurements are given as (largest - smallest) / median.
4. QUESTIONS:
   - "On the machine the course measures everything on, a user sends one message." Is one desktop machine representative of a real deployment, or will the numbers mislead me about production?
   - "why does a real chat product's architecture drawing have a dozen boxes, when this one works with four?" Are those dozen boxes the same for every product, or specific to chat?
5. MISCONCEPTION: That the 41.2 ms and 2,528.5 ms are what a real user experiences (they are on one machine, with no internet in between; section 2 fixes this).
6. FOLLOW: 5

---

## 1. Client and server: who talks to whom?

1. LOST AT (main line, minor): "503: something the app depends on is unavailable: the model, or the database while the app has decided to stop calling it for a moment." Why would an app decide to stop calling its database? This is a circuit breaker, named only in section 7. A smaller stumble in the same paragraph: "a retried message still in progress, 409": what is a retried message and how does the app know it is a retry (idempotency keys appear only in a sources aside of section 3)? Both can be guessed past; nothing else stops me.
2. UNEXPLAINED:
   - "signature" / "a signature of it that only the app can make" (what makes it unforgeable; HMAC only in a closed aside, itself unexplained)
   - "HTTP/1.1" (the version; what other versions exist is only in section 2's aside)
   - "Docker" (named as the starter of containers; fine as a name)
   - "201", "409", "422" (named in one line each, fine), and "the database while the app has decided to stop calling it" (circuit breaker idea)
   - "504: the database failed or took too long on a read" (why only on a read? what does a message return when the database fails?)
   - In the sources aside: "HMAC", "core 14", "asyncpg", "GiB", "Compose"
3. EXPLAIN BACK: A server is a program waiting at an address and port that answers requests with responses; a client sends requests. The app is four programs, each in its own Docker container on one machine: the client (a measuring script here), the app (FastAPI on uvicorn, holding no data between requests), Postgres (the database) and a model stub that streams replies at a real 7B model's measured speed; the app is a client of Postgres and the stub. A request is HTTP text: method and path, headers (Host, Authorization with an access token that is the user's id plus a signature, Content-Type), a blank line, and a body; the response has a status code, headers and body. "Adding a server" means adding a copy of a program, not a machine.
4. QUESTIONS:
   - "Here the app is held to one CPU core ... so the measurements do not change with whatever else the machine is doing." Is one core realistic for a real app, or just for clean measurement? Could the app use more cores if allowed?
   - "Here the part before the dot, 5, is the user's id, and the rest is a signature of it that only the app can make." If anyone who copies the token is "let in" (Bearer), what stops someone who steals it? Does the token ever expire?
   - "504: the database failed or took too long on a read." What does sending a message return when the database fails, since 504 is only for reads?
5. MISCONCEPTION: That a container is a separate virtual machine or computer ("given its own limits", "four boxes"), so the "network" between them is a real network. Or, relatedly, that the token's user id is hidden: in fact it is in plain view and only the signature protects it.
6. FOLLOW: 4

---

## 2. The network path: DNS, TCP, TLS and HTTP

1. LOST AT (main line, wrong-idea paragraph): "place servers close to their users, or at least the end of the encrypted connection: a CDN ... or another edge proxy near the user that does the TCP and TLS setup over a short round trip and passes requests to the app over connections it keeps open." "Proxy" is not defined, and "move the end of the encrypted connection" is a new idea in one clause: is the connection decrypted at the proxy, and is that safe? The page also does not compute what the London user would then wait (the request itself must still cross the Atlantic once). Everything before this paragraph I followed.
2. UNEXPLAINED:
   - "edge proxy", "proxy"
   - "an authority the browser trusts" (who these authorities are, how the browser trusts them)
   - "encryption keys" / "exchange keys" (how they can be exchanged in the open; fine to leave, but unexplained)
   - "HTTP keep-alive" (defined in a clause; fine)
   - "East US to UK South" (Azure region names; fine as labels)
   - In the aside: "False Start", "resumed session", "QUIC"
3. EXPLAIN BACK: Before a request crosses the internet, DNS turns a name into an address (usually cached), TCP opens a connection in one round trip, TLS 1.3 agrees on keys and proves the server's identity with a certificate in one more, and then HTTP sends the request and the first piece of the reply comes back in a third round trip plus the app's time. With London to Virginia at a published 78 ms round trip (light in fibre alone would need about 59 ms), a new connection gives the first word after about 275 ms, of which the app is 41.2; a reused connection skips both setups and needs about 119 ms. Bandwidth barely matters for small messages: the number of round trips and the distance decide, which is why connections are reused and servers or connection ends are placed near users.
4. QUESTIONS:
   - "an edge proxy near the user that does the TCP and TLS setup over a short round trip and passes requests to the app over connections it keeps open." With such a proxy in London, what would the first word cost? Only the request's own 78 ms plus the app, about 125 ms?
   - "TCP then delivers bytes in order and resends any that the network loses" What happens to the stream of tokens when a packet is lost: does everything behind it wait?
   - "A user's home connection adds to that; this lesson leaves it out." How big is it usually: could it be larger than the transatlantic part for a user on mobile?
5. MISCONCEPTION: That a CDN or edge proxy makes the whole request as fast as the short local round trip, when it only removes the setup round trips over the long distance; the request still travels to Virginia.
6. FOLLOW: 4

---

## 3. The handler and the database: what does the app do with the message?

1. LOST AT (main line): "a transaction alone does not stop two messages at once from both spending the last credit (the aside below; section 7's second wall)." The section has just defined a transaction as statements that "happen all together or not at all", which sounds exactly like protection against this. The aside shows the interleaving (both read 1, both write 0) but never says why being inside a transaction does not prevent it (isolation is not mentioned), so I have to accept it without seeing the mechanism. Secondary density point: the commit step (write-ahead log, 8 KB pages changed in memory, files written later, replay at restart) is followed, but it is a lot of new machinery in one step for a fact the lesson does not use again except "commit waits for the disk".
2. UNEXPLAINED:
   - Why a transaction does not isolate two concurrent requests (isolation, the lock that the UPDATE takes)
   - "If no row matches" (how the handler learns that zero rows changed)
   - "the transaction is undone" (rollback; plain words, fine)
   - "starts a new process inside Postgres" (process is roughly known; fine)
   - "write-ahead log" (defined by a clause), "pages ... 8 KB" (defined)
   - In the aside: "lost update" (named, explained by the story), "Cassandra", "ScyllaDB", "nodes" (glossed as database machines), "idempotency key" (sources aside, "lesson 7")
3. EXPLAIN BACK: The app keeps nothing between requests, so users, credits, conversations and messages live in Postgres tables, queried in SQL. For one message the handler checks the access token without the database, borrows one of 10 pooled connections, and in one transaction checks that the conversation belongs to the user (404 if not), spends a credit with a single conditional UPDATE (402 if none), inserts the message and reads the last 10 messages, then commits: the changes are made permanent by writing them to the write-ahead log on disk. It then calls the model with no connection held, streams the reply to the client, and stores the whole reply in a second short transaction. Holding a connection during the 2.5 s model call would cap the app at about 10 / 2.53 s, four messages a second.
4. QUESTIONS:
   - "a transaction alone does not stop two messages at once from both spending the last credit" If a transaction is all-or-nothing, why does it not also keep two transactions from seeing the same balance? What does it protect against, then?
   - "10 connections opened in advance and shared by all requests" Why 10, not 100? What happens to the 11th request that needs a connection while all 10 are borrowed?
   - "A second transaction stores the reply." If the user closes the browser midway through the stream, is the partial reply stored, and is the credit still spent? (The aside covers a broken model stream, not a client that leaves.)
5. MISCONCEPTION: That wrapping statements in a transaction makes concurrent requests safe ("transactions solve race conditions"); the page asserts the opposite, but without the reason a newcomer is likely to keep the wrong model and simply memorise "use one UPDATE".
6. FOLLOW: 4

---

## 4. Latency and percentiles: where does one request's time go?

1. LOST AT: None in the main line. The definitions, the Server-Timing subtraction and the meaning of "network" on one machine are all given. A small stumble: "when the connection goes back, one more round trip in which asyncpg resets it" (what is reset, and why it is needed).
2. UNEXPLAINED:
   - "asyncpg resets it" (what a reset is)
   - "Docker's port forwarding" (explained in a clause; fine), "the operating system's networking code" (fine)
   - "services promise percentiles" (promise to whom, in what form: SLOs are not named; plain words, fine)
   - The mean of the single read is never given, so "the average describes what users feel" cannot be checked against this run's own numbers
3. EXPLAIN BACK: Latency is the time from sending a request to receiving the whole response, at the client, described by percentiles because requests vary: p50 is the median, p99 the time 99 in 100 finish within. 2,000 sequential reads (one SQL statement, no model) took 0.44 ms at the median and 0.71 ms at the p99; the app's Server-Timing header splits the median into 0.092 ms database, 0.017 ms app code and 0.331 ms network and framework (Docker's forwarding, the OS, and HTTP parsing and writing at both ends). The same query sent straight to Postgres takes 0.043 ms; the rest of the database part is the app's pool, row conversion and connection reset. So measure the parts before guessing, and judge by the tail: a page making 100 requests meets one beyond the p99 63% of the time.
4. QUESTIONS:
   - "three quarters of this read is moving bytes and parsing HTTP." Would that still be true for a read whose query is slow (a big table without the right index), or is this specific to a tiny, fast query?
   - "Subtracting those from what the client measured leaves the rest, called network and framework here." Can it be split further: how much is Docker's forwarding and how much uvicorn and FastAPI?
   - "Here, with one request at a time, the p99 is already 1.6 times the p50" What makes one request out of a hundred slower when nothing else is running?
5. MISCONCEPTION: Over-generalising "a fast request is mostly not the database" into "the database is never the bottleneck", when here the query is trivial and the data warm.
6. FOLLOW: 4

---

## 5. Streaming and time to first token: why does the first word come so long before the last?

1. LOST AT (main line): "The model wait is about 3 ms longer than the stub's schedule because the app's clock runs from sending the request to the stub until the last token has been read and passed on, so it also holds the call itself and the app's handling of 256 events." Each number is explained, but by this point I am juggling six of them on two clocks (41.2, 35.1, 6.1, 2,516.25, 2,528.5, 2,519.3, 8.2) and the step that says the figure's bar is drawn wrongly on purpose ("Where the stub's bar starts"). It also means the app's own event handling (about 3 ms) is counted inside "the model's 99.6%", which makes "everything that is not the model is under 0.4%" a little softer than it reads.
2. UNEXPLAINED:
   - "Server-Sent Events" (defined in a clause; the "data:" and "event:" line format is shown but not explained, guessable)
   - "the closing event's ids (of the stored message and of the stored reply)" (fine)
   - "WebSocket" (interview aside, undefined)
   - "a 512-token prompt" (sources aside: the stub's 35.1 ms was measured with a 512-token prompt; the app's prompt here is 10 messages of history)
   - "how many streams it can run at once" relies on the inference course (batching), which this reader has not read
3. EXPLAIN BACK: A language model makes its reply one token at a time: a longer wait for the first token, then a steady time per token. The stub copies that with the inference course's measured 35.1 ms and 9.73 ms for a 7B model, and the app passes each token on as a Server-Sent Event in one open HTTP response, ending with a "done" event that carries the app's timing. At the client the first token arrives at 41.2 ms (35.1 the stub, 6.1 the app's handler, first transaction, call and hops) and the 256-token reply completes at 2,528.5 ms, 99.6% of it waiting on the model; the database is 8.2 ms, about half of it two commits waiting for disk. Streaming does not shorten the reply; it shortens the wait before reading starts, and the app's job is to start the model fast and stay out of its way.
4. QUESTIONS:
   - "35.1 ms before the first token and 9.73 ms for each token after it." Does a real model's first-token wait grow with the prompt length? The history sent is 10 messages; with a 100-message conversation would the first token come much later, and the stub not show it?
   - "the status leaves first, with the first piece" (section 3 aside) / "The app passes each token on to the client the moment it arrives" If the status 200 is sent with the first token, what does the client see if the model fails after 100 tokens: how does it know the reply is incomplete? (Section 3's aside says: no closing event, but is that something browsers handle?)
   - "Of the app's own work, the database is the largest part, about half of it the two commits waiting for the disk" Could the second commit be skipped or delayed so the closing event goes out sooner, and does the user even notice 4 ms?
5. MISCONCEPTION: That streaming makes the model faster or the reply shorter, or that the 41.2 ms time to first token is a property of the app rather than mostly the model's own first-token wait.
6. FOLLOW: 3

---

## 6. Throughput and capacity: how many users can one copy of the app serve?

1. LOST AT (main line): "the app used 0.257 ms of CPU per read and its one core was busy almost all the time". Section 4 said the app's own code was 0.017 ms of the read. Now the app uses fifteen times that per read. The page does not say where the 0.257 ms is spent; I have to work out myself that the app's core also does uvicorn's and FastAPI's HTTP work and the driver's work, which section 4 had filed under "network and framework" and "database". Until I reconcile this, section 4's split and section 6's CPU number look contradictory.
2. UNEXPLAINED:
   - How 0.257 ms of app CPU relates to section 4's 0.017 ms app code / 0.092 ms database / 0.331 ms network and framework
   - "k6" (defined as a load-testing tool; fine), "closed loop" (defined)
   - "event loop", "thread" (both given a clause; how the loop "knows" a request is waiting is deferred to lesson 1)
   - "how many streams it can run at once" (model server concurrency, from the inference course)
   - In asides: "cgroup" (glossed), "headroom" (plain words), "a secondary write-up"
3. EXPLAIN BACK: Throughput is requests finished per second; a part's capacity is the most it can give, and a saturated part only lengthens the line in front of it. In a closed loop, 8 users got about 3,769 reads a second and 64 users about 3,712, but each of the 64 waited 17.2 ms on average: the app's one core was full, at 0.257 ms of CPU per read, which caps it near 1,000 / 0.257, about 3,900 a second. Throughput is higher than 1 / 0.44 ms suggests because the core works only part of each read and other reads fill the gaps; with a fixed number of users each waits users / throughput (Little's law). Messages are limited by the model rather than the app's core, since a message holds no core while it waits.
4. QUESTIONS:
   - "the app used 0.257 ms of CPU per read" Where do those 0.257 ms go, given section 4's app code was 0.017 ms?
   - "The app runs an event loop: one thread" Why one thread on one core: would giving the container more cores raise the capacity, or does the program need to change? (The closing "What is still broken" raises this too, deferred to lesson 1.)
   - "how many a second one model server can stream depends on how many streams it can run at once." Roughly how many is that for the 7B model on one GPU, so I can compare it with 3,800 reads a second?
5. MISCONCEPTION: That the event loop runs the 64 requests in parallel (it does not: only one uses the core at a time), or that one copy's 3,700 to 3,900 "requests a second" also applies to messages.
6. FOLLOW: 3

---

## 7. Walls and building blocks: why does a real system have so many boxes?

1. LOST AT (main line): "Something must decide which one leads, and clocks cannot be trusted for this." A claim with no reason given, even in the aside; why could the machines not just compare timestamps? The step before it (Kafka) is also heavy for a newcomer: "a log of events (a list only ever added to, split into parts, each kept in order)": why split into parts, and why does an append-only list fix "a slow or broken one delays or loses the message for the others"? The page says I do not need to understand each block yet, which helps, but ten new blocks with five product names (Redis, Kafka, etcd, Prometheus, Jaeger) in one list is where my attention ran out.
2. UNEXPLAINED (main line):
   - "clocks cannot be trusted for this" (reason)
   - "split into parts" (why partitions exist)
   - "a takeover can lose writes the first machine had already confirmed" (confirmed to whom: the client got a success?)
   - "consensus", "majority vote" (named; fine as a preview)
   - "several services" (the app has no billing or search service; introduced as a hypothetical)
   - In the measurements aside: "heartbeat", "election term", "session timeout", "without saying goodbye", "failover", "Toxiproxy" (sources), "Poisson" (sources), "stampede" (defined only by its example), "read-your-writes" (glossed)
3. EXPLAIN BACK: As load grows or parts fail, the app hits walls in turn, and each has a standard block: more copies behind a load balancer when one copy is full; a single-statement update or a row lock when two requests change one row; spare capacity sized by queueing theory because random arrivals queue before the app is full; a cache (Redis) for repeated reads; a job queue for slow work; Kafka so several services each read events at their own pace; a replica when one database machine is not enough or dies; etcd to elect one leader by majority; timeouts, limited retries and circuit breakers for a slow dependency; metrics and traces to see the app. Each lesson makes the app hit one wall, adds the block and measures it. A real system's boxes are the walls it has already hit.
4. QUESTIONS:
   - "Something must decide which one leads, and clocks cannot be trusted for this." Why not? What goes wrong with clocks?
   - "Block: a job queue, a list of work that separate worker programs take from later" and "Block: Kafka, a log of events ... that each service reads at its own pace" Are these not both queues? What is the difference that makes them two blocks for two walls?
   - "The order above is roughly the order the walls arrive in as a product grows" Does it hold for every product? A product that must never lose data might need the replica before the cache.
5. MISCONCEPTION: That Kafka is just a bigger job queue (both are "lists of work read later"), or that the walls arrive in this exact order for every system.
6. FOLLOW: 3

---

## 8. Trade-offs: what does each box cost?

1. LOST AT (main line, the table): "answers that can be out of date; the p99 stays near a miss's cost until about 99% of reads hit; a stampede on a missing key". "Stampede" is defined only by an example inside section 7's closed measurements aside; a reader who skipped that aside (as the page allows) meets it cold. Similarly, "(the read made to cost 5 ms)" and the retry row's "at 150 reads a second, 3.8 attempts per read and success 66% to 14%" only make sense with that aside: the reason retries lowered success (they queued at the pool of 10) is not in the main line, and "success 66% to 14%" can read as a range rather than "from 66% without retries to 14% with".
2. UNEXPLAINED:
   - "stampede" (main line here; defined only in a closed aside)
   - "taken off the list of synchronous replicas" (by whom? automatically?)
   - "error budgets", "deploys, rollbacks" (SRE aside)
   - The load-balancer row lists no latency cost (an extra hop), though the column says "What it cost on the app"; that row and the cache's "answers that can be out of date" were not measured, unlike the others
3. EXPLAIN BACK: Every block buys something and pays in latency, money, complexity or consistency. On the app: copies cost another server and the rule that copies hold no data; a cache answers hits in about 0.4 ms against 6 ms but can be stale and its tail stays near a miss's cost until about 99% hits; an asynchronous replica gave stale reads (999 of 1,000) and lost 500 confirmed writes in a takeover, while a synchronous one lost none but slowed commits from 2.1 to 3.2 ms and stalls if the replica stops; retries saved brief failures at low load but collapsed success under heavy load; tracing raised the p99 from 0.72 to 5.8 ms. Money could not be measured on one machine. Hence the rule: add a block only when its wall arrives, and measure before and after.
4. QUESTIONS:
   - "add a block only when its wall has arrived, and measure before and after." For walls that arrive as a disaster (a database machine dying and losing data), do you really wait for it? How do you see a wall coming before it hits?
   - "the read's p99 from 0.72 to 5.8 ms" Why does tracing hurt the p99 eightfold but the p50 only from 0.44 to 0.61 ms?
   - "retries fix brief failures and cause a collapse under load" Then how many retries is right, and how does the app know which situation it is in?
5. MISCONCEPTION: That "add a block only when its wall has arrived" means never planning ahead, including for data safety, or reading "success 66% to 14%" as a range of outcomes rather than the drop retries caused.
6. FOLLOW: 4

---

## Summary for later

1. LOST AT: None. It restates the puzzle's answer with the numbers I met, the eight ideas and four rules of thumb.
2. UNEXPLAINED: Nothing new; the terms table matches the page. "the user's own access network" stays out, as stated.
3. EXPLAIN BACK: A message's first token takes 41.2 ms (35.1 the model, 6.1 the app) and the reply 2,528.5 ms, 99.6% the model; a London user waits about 275 ms on a new connection and 119 ms on a reused one. A request is a path through a few programs whose time can be measured part by part; latency and throughput are different questions; a full part only adds waiting; real systems' boxes are blocks added for walls they hit, each with a price. Lesson 1 will explain how one program serves many users at once and why one copy used only one core.
4. QUESTIONS:
   - "why could one copy of the app not use more than one core?" (left for lesson 1, which is the right hook)
   - "first byte back ≈ round trips × the round trip time + the server's time" Does this include the DNS lookup when the cache misses?
5. MISCONCEPTION: That "client latency = network and framework + app code + database" applies to a request across the internet with the same proportions as the local read.
6. FOLLOW: 5

## The course

1. LOST AT: None. "being rebuilt" and "coming" are explained.
2. UNEXPLAINED: "the outbox and sagas" (lesson 8 title), "error budgets" earlier; titles only, fine.
3. EXPLAIN BACK: Fourteen lessons follow, ten of them each meeting one wall, two keeping the app safe to change, two applying it to models and new designs, plus a final map page.
4. QUESTIONS: "Lesson 2: The database behind a service ... coming" Lesson 0 leans on lesson 2 for the credit race; until it exists, where do I learn why transactions do not prevent it?
5. MISCONCEPTION: None likely.
6. FOLLOW: 5

---

## The three places most likely to make a newcomer give up

1. Section 7's list of ten walls: ten new blocks and five product names in one list (Kafka with partitions and reprocessing, etcd with majorities and untrustworthy clocks), and the main line of section 8's table then relies on numbers and terms ("stampede", the 5 ms read, the retries queueing at the pool) that live only in section 7's closed aside.
2. Section 5's two-clock bookkeeping: 41.2, 35.1, 6.1, 2,516.25, 2,519.3, 2,528.5, 8.2, plus a step that explains the figure is drawn as a simplification and a 3 ms overrun that quietly puts the app's event handling inside "the model".
3. Section 6's "0.257 ms of CPU per read" against section 4's "app code 0.017 ms": the two numbers look contradictory, and the page never reconciles them, which undercuts the "measure the parts" lesson the reader has just learned.

## The single change that would help most

In section 6, right after "the app used 0.257 ms of CPU per read", add one sentence tying it to section 4's split: the app's core does not only run the handler's 0.017 ms; it also runs uvicorn and FastAPI reading and writing HTTP and JSON (part of section 4's "network and framework") and asyncpg's work around the query (part of section 4's "database"), so the core's 0.257 ms is most of the 0.44 ms read, and the rest is time on the client, in Docker's forwarding and in Postgres. That one link makes sections 4 and 6 one consistent picture instead of two puzzling ones.
