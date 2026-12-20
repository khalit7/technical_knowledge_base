# Cold read, lesson 0 (text_v2), as the newcomer described

## Opening (Lesson 0: start here, the problem, the 8 core ideas, how to read)

1. LOST AT: None in the main line. One small pause: "Advanced keeps the topic's old map whole while the course is built". I don't know what "the old map" is, but I can skip it.
2. UNEXPLAINED: "the topic's old map"; "Scale simulator, Numbers to know and Case files" (named only); "a dozen boxes" (it is not yet clear what a box is: a program? a machine?).
3. EXPLAIN BACK: The course runs one real chat backend, called the app: a user sends a message and a model writes the reply piece by piece. On the course's machine the first piece arrives after 41.2 ms and the whole reply after 2,528.5 ms. The lesson asks where that time goes (the app, its database, the model), how much a distant user adds, and why real systems have many boxes. Numbers are measured on one shared machine, and when repeats disagree a "spread" is given: (largest − smallest) ÷ median.
4. QUESTIONS:
   - "On the machine the course measures everything on, a user sends one message": is that machine anything like what a real product runs on, so do these numbers carry over?
   - "why does a real chat product's architecture drawing have a dozen boxes, when this one works with four?": what are the four boxes? (Answered in section 1, but here it is a puzzle.)
5. MISCONCEPTION: That 41.2 ms is what a real user waits for the first word. Section 2 later shows it is much more over the internet.
6. FOLLOW: 5

## 1 Client and server: who talks to whom?

1. LOST AT (main line): "503, the model is unavailable, or the database while the app has stopped calling it for a moment (section 7)". I can't tell why an app would stop calling its database, or what "for a moment" means; I have to guess until section 7's circuit breaker. The status-code sentence as a whole (six codes, two forward references, in one sentence) is the hardest part of the section. Smaller: "a server is a program that waits at a network address": what is a network address (an IP? a port? both?).
2. UNEXPLAINED: "network address"; "Docker" (only "started by Docker"); "HTTP/1.1" (the version); "application/json" (I know JSON as a Python user, so this is fine); "a signature of it that only the app can make" (how a signature works; HMAC is only in the aside); "timed out" (504); "the app has stopped calling it for a moment"; "the inference course" (a source I have not read); figure: "The sub-labels say what each runs on" (fine). In the asides: "HMAC", "asyncpg", "Compose", "pinned to core 14".
3. EXPLAIN BACK: A server is a program that waits for requests and answers each with a response; a client sends requests. The app is made of four programs, each in its own container: the client (here a measuring script), the app (FastAPI run by uvicorn, keeping no data between requests), Postgres (the database), and a model stub that streams replies at a real 7B model's speed. A request has a first line (method, path, HTTP version), headers (for example the access token in Authorization), a blank line and a body. A response has a status code, headers and a body, and the app really returns 200, 401, 402, 404, 503 and 504. "Server" means a program, not a machine, and "adding a server" means another copy of the program.
4. QUESTIONS:
   - "Here the app is held to one CPU core": why one core? Is that how it would run in production, or only to make the measurements stable? (Answered only at the very end, deferred to lesson 1.)
   - "it has four parts (the first line, headers, a blank line, the body)": how does the server know where the body ends, or when the whole request has arrived?
   - "Here the part before the dot, 5, is the user's id": anyone can read the id, so what stops someone from writing 6 instead? (The answer is "the signature", but the page doesn't say why a changed id breaks the signature.)
5. MISCONCEPTION: That a container is a separate machine or a virtual machine. The four containers are "four boxes" on one computer, and the text never says how a container differs from a VM.
6. FOLLOW: 4

## 2 The network path: DNS, TCP, TLS and HTTP

1. LOST AT: Essentially none in the main line. The first slight pause is the figure setup, "One bar per way of connecting": how many ways, and which ones (new, reused, TLS 1.2?)? I have to wait for the steps to find out. In an aside: "a resumed session, or the False Start shortcut" (in the TLS 1.2 aside), where I am lost and must skip.
2. UNEXPLAINED: "protocols ... run in layers" and HTTP traveling "inside" TLS (what "inside" means concretely); "TLS 1.3" (the version is explained only in the aside); "exchange keys" (what an encryption key is, guessable); "an authority the browser trusts" (certificate authority); "CDN" (the acronym is never expanded, though the clause explains what it does); "edge proxy"; "the end of the encrypted connection". In the asides: "QUIC", "False Start", "resumed session", "P50" (capital, in Sources), "RFC 9293", "great-circle distance".
3. EXPLAIN BACK: Network time is counted in round trips, the time for a message to reach the other side and an answer to come back, set mostly by distance (London to Virginia: 78 ms, of which light in fibre needs about 59). Before a request can leave, DNS turns the name into an address (usually cached, so free), TCP opens a connection (one round trip) and TLS 1.3 agrees on keys and checks the certificate (another). The request plus the first piece back is one more round trip plus the app's 41.2 ms, so the first word arrives after about 275 ms on a new connection and about 119 ms on a reused one (keep-alive). Bandwidth barely matters for small messages; the number of round trips and the distance do, which is why companies reuse connections and put a CDN or edge proxy near users.
4. QUESTIONS:
   - "Browsers keep a connection open and send the next request on it": for how long? If a million users keep connections open, what does that cost the server?
   - "a CDN or edge proxy near the user that does the TCP and TLS setup over a short round trip and passes requests to the app over connections it keeps open": the request still has to cross the Atlantic, so is the saving exactly the two setup round trips? Is the hop from the proxy to the app encrypted?
   - "Microsoft publishes the measured round trip between its data centres": a user sits at home, not in a data centre; how far off is this for a real user? ("this lesson leaves it out", but by how much?)
5. MISCONCEPTION: That an edge proxy or CDN removes the distance entirely, so a user in London would then wait about as long as one next to Virginia. In fact the request and the first piece still cross the ocean once.
6. FOLLOW: 4

## 3 The handler and the database: what does the app do with the message?

1. LOST AT (main line): "Postgres makes all of the transaction's changes permanent at once by writing them to its log on disk (the write-ahead log; the tables themselves are updated later)". If the tables are updated later, how does the next request (or the SELECT of the last 10 messages) see the new message, and what happens if Postgres crashes before the tables are updated? I can accept "it works", but I am guessing. Next is "then sends the client a last event that closes the response": "event" is not defined until section 5.
2. UNEXPLAINED: "write-ahead log"; "the tables themselves are updated later"; "begins a transaction" (how: a statement? a driver call?); "If no row matches" (how the handler learns that no row matched); "a last event" (SSE events come in section 5); "starts a new process inside Postgres" (process is known from general computing, fine). In the asides: "Cassandra", "ScyllaDB", "nodes", "idempotency key" (Sources), "lost update" (defined in the aside, fine).
3. EXPLAIN BACK: The app keeps nothing between requests, so users, credits, conversations and messages live in Postgres tables, read and changed with SQL. The handler for sending a message checks the access token without the database, borrows one of 10 pooled connections, and in one transaction checks that the conversation belongs to the user (404 if not), spends one credit in a single UPDATE (402 if none), stores the message and reads the last 10 messages, then commits. It calls the model outside any transaction, holding no connection, streams the pieces to the client, and stores the reply in a second short transaction. Holding a connection for the whole 2.5 s reply would cap the app at about four messages a second with a pool of 10.
4. QUESTIONS:
   - "10 connections opened in advance and shared by all requests": why 10 and not 1,000? What does each open connection cost Postgres? (The reason for pooling is given; the reason for the size is not.)
   - "the tables themselves are updated later": how can a change be "permanent" if it is only in a log, and when do the tables catch up?
   - From the check's answer, "the status leaves first, with the first piece": why send 200 before knowing the reply will finish? Could the app wait, or send an error code at the end?
5. MISCONCEPTION: That the pool size caps how many requests the app can serve at once (10 users at a time). The wrong-idea paragraph says that is true only if connections are held across the model call; a newcomer may keep "pool of 10 = 10 users" in mind anyway.
6. FOLLOW: 4

## 4 Latency and percentiles: where does one request's time go?

1. LOST AT (main line): "The same SQL statement sent straight to Postgres, without the app, takes 0.043 ms." Sent by what, and from where? The next sentence then puts asyncpg's work and "the trip between the app's container and Postgres's" inside the other half. But the Sources aside says the 0.043 ms was measured "from the host with asyncpg", which also crosses into Postgres's container and also runs asyncpg. So I can't tell what the subtraction isolates. A smaller issue: "one more round trip in which asyncpg resets it": why reset a connection, and what is reset?
2. UNEXPLAINED: "Server-Timing" (defined in a clause, fine); "the operating system's networking code"; "database driver" (defined, fine); "resets it"; "services promise percentiles" (promise to whom? no SLO has been introduced); "p90" (defined in parentheses, fine); "1 − 0.99^100" (assumes each request is independently slow; not stated).
3. EXPLAIN BACK: Latency is the time from sending a request to receiving the whole response, as the client sees it, and it is described by percentiles: p50 (half finish within it) and p99 (99 in 100 do). A read of 20 messages, sent 2,000 times one after another, took 0.44 ms at the median and 0.71 ms at the p99. Using the app's Server-Timing header, the median splits into 0.331 ms network and framework, 0.092 ms database and 0.017 ms app code, so three quarters of a fast request is not the database: measure the parts before guessing. Users meet the tail often (a page of 100 requests hits a beyond-p99 request 63% of the time), which is why percentiles matter more than averages.
4. QUESTIONS:
   - "That is why services promise percentiles, not averages": promise to whom, and how? Is that a contract?
   - "The tempting wrong idea is that the average describes what users feel": no average is given for this read, so how far is the mean from the p50 here? Why exactly is the average misleading (outliers pulling it up, or hiding the tail)?
   - "99 in 100 within 0.71 ms" here, but section 7 says "tracing every read raised its p99 from 0.72": is that the same measurement? Which is right?
5. MISCONCEPTION: That the p99 is the worst case ("what the unluckiest of every hundred requests feels" in So far reinforces it). In fact 1 in 100 is slower than the p99, by an unknown amount.
6. FOLLOW: 4

## 5 Streaming and time to first token: why does the first word come so long before the last?

1. LOST AT (main line): "as Server-Sent Events: one HTTP response that stays open, carrying one small data: line per token, then a last event: done line". I have to guess what the stream looks like as text (no example is shown, unlike the request in section 1) and how the client knows the response is not finished. After that the arithmetic is followable but tiring: several close numbers on two clocks (41.2, 35.1, 6.1, 12.3, 2,516.25, 2,519.3, 8.2, 9.2, 2.1).
2. UNEXPLAINED: "Server-Sent Events" (described but not shown); "data: line", "event: done line"; "lesson 9's run" (cited for the 2.1 ms commit; I haven't seen it); "vLLM", "RTX 5090" (known to me as an ML engineer, fine); "WebSocket" (interview aside); "llama.cpp" (aside, fine for me).
3. EXPLAIN BACK: Streaming sends a response in pieces as they are made; for a model each piece is a token, and the time to first token is the wait for the first one. The stub waits 35.1 ms and then sends one token every 9.73 ms (a real 7B model's measured pace), 256 tokens per reply. At the client the first token arrives at 41.2 ms (6.1 ms of it the app's work and hops) and the reply completes at 2,528.5 ms, 99.6% of it waiting on the model; the database is 8.2 ms, about half of it the two commits waiting for the disk. So the app's job is to start the model call fast and stay out of its way; making everything else infinitely fast would save under 0.4%.
4. QUESTIONS:
   - "35.1 ms before the first token and 9.73 ms for each token after it": the handler sends the last 10 messages as the prompt, and a real model's first-token time grows with prompt length. Does the stub ignore the prompt's length? ("whatever the length" in the check refers to the reply.)
   - "Without streaming the user would stare at nothing for 2.5 s": if the user closes the tab midway, does the model keep generating, and is the credit still spent?
   - "What the stub leaves out is a real server slowing down as more streams share it": with many users, which grows, the 35.1 ms or the 9.73 ms, and by how much? (Deferred to lesson 13.)
5. MISCONCEPTION: That 35.1 ms and 9.73 ms are what a real product's model delivers. They are one user alone on one GPU; a shared server is slower, and over the internet the user adds section 2's round trips on top of the 41.2 ms.
6. FOLLOW: 4

## 6 Throughput and capacity: how many users can one copy of the app serve?

1. LOST AT (main line): "The app runs an event loop: one thread that, whenever a request is waiting (on the database, on the network), switches to another request that can make progress." I don't know how Python code can be paused partway through a request and resumed later; I take it on trust (lesson 1 builds it). This is mild. A bigger stumble: the main line mixes two runs (3,769 and 3,712 from run (a); 3,881 and 0.257 ms from "this lesson's own run"). I had to reread the paragraph to see why 3,881 appears after 3,769.
2. UNEXPLAINED: "k6" (defined as a load-testing tool, fine); "thread" (outside my knowledge, used without definition); "CPU time each container used" / "read, from Linux" (how it is read; cgroup and cpu.stat only in the aside); "headroom" (interview aside, roughly defined); "Little's law" (named, fine).
3. EXPLAIN BACK: Throughput is requests finished per second; a part's capacity is the most it can give, and a saturated part only makes its queue longer. In a closed loop, 8 users got about 3,769 reads a second and 64 users about the same, but each read took 17.2 ms on average instead of 2.1. The app's single core was the full part: 0.257 ms of CPU per read caps it at about 3,900 reads a second. That is more than 1 ÷ 0.44 ms suggests, because the core does not work for all of a read's latency and other reads fill the gaps. With a fixed number of users, each waits about users ÷ throughput (Little's law), so latency and throughput are different questions.
4. QUESTIONS:
   - The title asks "how many users can one copy of the app serve?", but the answer is in reads. How many messages a second can one copy handle, when each holds the model for 2.5 s and barely uses the core? What saturates then?
   - "With 8 users there is always another read ready, so the core never waits": at how many users does the core first become full: 2, 3, 4?
   - "Here the app is held to one CPU core" (section 1) and "at most 1,000 ÷ 0.257": why can't one copy just use the other 15 cores? (Raised again at the end and deferred to lesson 1.)
5. MISCONCEPTION: That one copy of the app serves about 3,800 users (or messages) a second. That number is for 20-message reads; a message is model-bound and the page never says one copy's capacity for messages.
6. FOLLOW: 4

## 7 Walls and building blocks: why does a real system have so many boxes?

1. LOST AT (main line): "As a part gets busier, requests wait in line for it more and more, long before it is busy all the time." Section 6 just taught "When a part is full, more users only means more waiting", and at 8 users the core was full and waiting was small. Now waiting grows before full, and the reason (arrivals at random moments, so requests bunch up) is only half-given, in the closed aside. Right after it: "With each read made to cost 4 ms of work": why make a read artificially slower, and what does "busy 30% of the time" mean in a setup I haven't seen?
2. UNEXPLAINED: "queueing theory" (named, defined as the mathematics of waiting lines); "made to cost 4 ms of work" / "made to cost 5 ms" / "Postgres made slow" (artificial setups, explained only in the aside); "Redis", "Kafka", "etcd", "Prometheus", "Jaeger" (each glossed in a clause); "leader" (in charge of what?); "they cannot trust their clocks" (why not?); "majority vote", "consensus"; "processed twice" (the main line says a reader can "start again from where it stopped", which suggests no repeats; the "last recorded its place" reason is only in the aside); "150 reads a second" (against what capacity?). In the asides: "partitions", "session timeout", "Poisson", "read-your-writes", "stampede", "lock", "DynamoDB", "EC2", "a race".
3. EXPLAIN BACK: A wall is a limit a growing system hits, and a building block is the standard part added to get past it; every box on a real drawing answers a wall that system hit. The walls, in roughly the order a product meets them: one copy is full (more copies behind a load balancer), many requests change one row (transactions), slowing before full (keep spare capacity), repeated reads (a Redis cache), slow work (a job queue), several services agreeing (a Kafka log), one database machine not enough (a replica), choosing a leader (etcd and consensus), a slow dependency (timeouts, limited retries, circuit breakers), and not seeing inside (metrics and traces). Each comes with one measurement on the app, for example retries cut successes from 66% to 14% under load, and tracing raised the p99 from 0.72 to 5.8 ms. Adding boxes before their wall is a mistake.
4. QUESTIONS:
   - "if the first dies the replica can take over": who decides it takes over, and is that the leader election of the next step (etcd)? How do the replica and etcd fit together?
   - "they cannot trust their clocks; they need a majority vote": why can't machines trust their clocks, and why does a system need one leader at all?
   - "The order above is roughly the order the walls arrive in": lessons 3 and 4 (testing, code design) are not on the list of walls. Are they walls, and where do they fit?
5. MISCONCEPTION: That a replica is a safe backup that keeps every write. The main line says only that it is "a little behind" and "can take over"; that 500 of 500 confirmed writes were lost in a takeover appears only in the aside and in section 8's table.
6. FOLLOW: 3 (ten walls in one step list, five new named tools, and numbers whose setups live in the aside)

## 8 Trade-offs: what does each box cost?

1. LOST AT: None in the main line. Small guess: in the table, "one more server to run" for copies of the app: which server, the load balancer? And "a commit waits as long as the replica is away": "away" means unreachable, which I can guess.
2. UNEXPLAINED: "asynchronous" / "synchronous" replica (defined in parentheses, fine); "Lambda" (the cloud company, easy to confuse with AWS Lambda); "error budgets", "deploys, rollbacks" (SRE aside); "complexity" has no measured row in the table.
3. EXPLAIN BACK: Every block buys throughput, safety, speed or visibility and pays in latency, money, complexity or consistency. On the app: a cache gives 0.4 ms hits but stale answers and a slow p99 until about 99% of reads hit; an asynchronous replica gives stale reads and lost writes on takeover; a synchronous one loses no confirmed write but slows every commit (3.2 against 2.1 ms); retries help with brief failures and collapse under load; tracing costs tail latency. Money doesn't show on one machine but is real (an H100 at $4.59 an hour). The working rule: add a block only when its wall has arrived, and measure before and after.
4. QUESTIONS:
   - "add a block only when its wall has arrived ... Before the wall, you pay the price and buy nothing": some walls, like a database machine dying, arrive as an outage. Does that mean waiting for the outage? How do you see a wall coming?
   - "some trade one wall for another": how do I tell in advance which blocks do that?
   - "Every box buys something with latency, money, complexity or consistency": is there a way to measure complexity, or is it only judgement?
5. MISCONCEPTION: That "add a block only when its wall has arrived" means waiting until users suffer an outage, rather than adding it when measurements show the wall approaching.
6. FOLLOW: 4

## Summary for later (and the course list)

1. LOST AT: None.
2. UNEXPLAINED: Nothing new. Two small inconsistencies: the puzzle says the product "has hit a dozen walls", while section 7 counts ten. The terms table's status codes leave out 504, which section 1 lists.
3. EXPLAIN BACK: The summary restates the puzzle's answer: 41.2 ms to the first token (35.1 model, 6.1 app), 2,528.5 ms to the last (99.6% model, 8.2 ms database), about 275 ms (new connection) or 119 ms (reused) from London, and a dozen boxes because of a dozen walls, each with a price. Four rules of thumb: round trips × RTT + server time; client latency as a sum of parts; last token ≈ TTFT + (tokens − 1) × time per token; waiting ≈ users ÷ throughput. What is still broken is how one program serves many users without blocking, and why one copy can't use more than one core; that is lesson 1.
4. QUESTIONS:
   - "and why could one copy of the app not use more than one core?": is this Python-specific?
   - "Fifteen lessons and a page to read last": the "being rebuilt" lessons "do not yet read like this one". Should I wait, or read them now?
5. MISCONCEPTION: That "a dozen boxes" means a fixed set every system ends up with, instead of whichever walls that system has hit.
6. FOLLOW: 5

## The three places most likely to make a newcomer give up

1. Section 7's step list: ten walls in a row, each with a new tool (Redis, Kafka, etcd, Prometheus, Jaeger), a "why it works" clause and a number. The setups behind those numbers ("made to cost 4 ms", "Postgres made slow", "150 reads a second") live only in the closed aside. And "slows down long before it is full" contradicts section 6's "when a part is full, more users only means more waiting", with the reason (random arrivals) only in the aside.
2. Section 5's arithmetic on two clocks: 41.2, 35.1, 6.1, 12.3, 2,516.25, 2,519.3, 8.2, 9.2 and 2.1 ms, partly from the client's clock and partly from the app's. Each step is correct, but holding them all is where attention runs out.
3. Section 6's capacity paragraph: it mixes two runs in the main line (3,769 and 3,712 from run (a); 3,881 and 0.257 ms from this lesson's run, then a reconciliation of 3%). It also leaves open how many messages, not reads, one copy can serve, which is the question the section title asks.

## The single change that would help most

Lighten section 7's steps to wall, block and why it works, and keep a number in the main line only when its setup fits in the same sentence; the rest of the numbers go to the aside. Also give the "slow before full" step one main-line sentence reconciling it with section 6: in section 6's closed loop the users wait for each answer, so requests can't bunch up, while real users arrive at random moments, so requests sometimes arrive in bunches and queue even when the part is idle on average.
