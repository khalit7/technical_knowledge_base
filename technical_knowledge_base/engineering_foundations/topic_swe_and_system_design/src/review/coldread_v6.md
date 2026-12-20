# Cold read, lesson 0 (text v6), as the newcomer ML engineer

## Opening (before section 1)

1. LOST AT: None in the main line. Small hesitation (main line, the paragraph about tabs): "Advanced keeps the topic's old map whole while the course is built, and Scale simulator, Numbers to know and Case files are reference tools that move to the course's last page." This is about the site, not the subject; I don't know what "the topic's old map" is, but I can skip it.
2. UNEXPLAINED: "the topic's old map"; "Scale simulator", "Numbers to know", "Case files" (named, not described); "architecture drawing" (I can guess); "DNS, TCP, TLS and HTTP" in the list of ideas (fine as headings, defined later).
3. EXPLAIN BACK: The course runs one small chat backend, called the app, where a user sends a message and a model streams the reply. On the course's machine the first piece of the reply arrives after 41.2 ms and the whole reply after 2,528.5 ms. The lesson asks where those milliseconds go, how much longer a user in another country waits, and why real products have many more boxes than the app's four. Measured numbers come with their setup, and where three repeats disagree the spread ((largest - smallest) / median) is given.
4. QUESTIONS:
   - "And why does a real chat product's architecture drawing have a dozen boxes, when this one works with four?" Is "works" true at any load, or only for one user?
   - "timings are rough (one shared machine)": how rough? Should I trust a difference of 10%?
5. MISCONCEPTION: That 41.2 ms and 2,528.5 ms are what a real user sees (they are on one machine, with no network).
6. FOLLOW: 5

## 1. Client and server

1. LOST AT (main line): "The codes a read or a message usually returns in this app (also: 201, created, for a new user or conversation; 409 when a retried message arrives while the first copy is still being answered (the client may attach a unique key to each message, so a retry is recognised); 422 for a body FastAPI cannot read):" Nested parentheses, and "a retried message" assumes I know why a client would send the same message twice (nothing has said messages can fail or be retried). Second stop in the list itself: "503: ... the app has paused calls to a failing database (section 7)": why would an app pause calls, and how does it know a database is failing? Forward reference only.
2. UNEXPLAINED: "process" and "thread" in "runs as one process with one thread" (thread is defined only in section 6); "a signature of it that only the app can make" (what makes it unforgeable; HMAC only in the sources aside); "HTTP/1.1" (the version, why it matters); "application/json" (I know JSON, but "Content-Type" as a mechanism is only "how to read the body"); "a retried message", "unique key"; "paused calls to a failing database"; the difference between 503 and 504 (both look like "a dependency failed"); "Host ... (HTTP/1.1 requires it)" (why is it needed if the request already reached the machine?); "port" is defined, "network address" is defined. In the aside: "HMAC".
3. EXPLAIN BACK: A server is a program waiting at an address and port that answers each request with a response; a client sends requests and waits. The app is made of four programs in containers on one desktop: the client (a measuring script), the app (FastAPI on uvicorn, holding no data between requests, held to one core and one thread), Postgres (a database) and a model stub that streams at a measured 7B model's speed. A request has a first line (method, path, version), headers (such as Authorization with an access token made of the user id and a signature), a blank line and a body; a response has a status code, headers and a body. A server is a program, not a machine: "add a server" means another copy of the program.
4. QUESTIONS:
   - "It holds no data of its own between requests." Why is that a design choice rather than an accident? (Section 3 gives one reason later; here it is unexplained.)
   - "Here the part before the dot, 5, is the user's id, and the rest is a signature of it that only the app can make." Anyone can read the 5, so can a token be copied and reused forever? Does it expire? (The aside defers to lesson 1.)
   - "the app as written runs as one process with one thread, so more cores would not help it until lesson 1 changes that": why was it written that way, and what does a thread have to do with cores?
5. MISCONCEPTION: That the access token is encrypted or secret-looking, so it hides who the user is; in fact the user id is in plain view and the signature only proves it was issued by the app.
6. FOLLOW: 4

## 2. The network path: DNS, TCP, TLS and HTTP

1. LOST AT: None that stops me in the main line. Hesitation (main line, wrong-idea paragraph): "place servers close to their users, or at least the end of the encrypted connection": "the end of" a connection is a new idea, made clear only by the following sentences about the proxy. In the TLS step I accept "exchange keys" on trust without knowing how two parties can agree on a secret over an open line.
2. UNEXPLAINED: "encryption keys" (what is exchanged and why it takes a round trip); "an authority the browser trusts" (who these authorities are); "East US to UK South" (I guess these are Azure region names; "Azure" first appears in the figure caption and the check answer, never said to be Microsoft's cloud); "bandwidth" is defined; in asides: "False Start", "a resumed session", "QUIC" (described only as replacing TCP).
3. EXPLAIN BACK: A request across the internet uses four layered protocols: DNS turns a name into an address (usually cached), TCP opens a reliable connection in one round trip, TLS 1.3 agrees on keys and proves the server's identity with a certificate in another round trip, and HTTP carries the request and response. With a 78 ms London to Virginia round trip, a new connection reaches the first word after about 275 ms (two setup round trips, one round trip for the request, plus the app's 41.2 ms); a reused connection (keep-alive) after about 119 ms. Bandwidth barely matters for small messages; round trips and distance do, so companies reuse connections and end TCP and TLS at a nearby CDN or edge proxy (about 143 ms in the example), at the price that the proxy's operator can read the messages.
4. QUESTIONS:
   - "TCP: open a connection, one round trip." Why does TCP need a handshake before any data at all, and why can't TLS's key exchange ride along in it? (The HTTP/3 aside says QUIC merges them, but not why TCP did not.)
   - "Microsoft publishes the round trip it measures between its data centres in those two places": is a data-centre-to-data-centre figure close to what a user at home sees? The page says the home connection is left out but not how big it usually is.
   - "The proxy usually opens its own encrypted connection to the app, so messages are decrypted at the proxy": is that acceptable for a chat product with private messages? Do companies run their own proxies to avoid this?
5. MISCONCEPTION: That each later token also pays the full 78 ms round trip, so a long reply over the Atlantic takes 256 x 78 ms longer; the page says they keep their spacing, but only in one sentence.
6. FOLLOW: 4

## 3. The handler and the database

1. LOST AT (main line, step "One credit is spent, in one statement"): "The check and the spend must be this one statement." The reason that follows ("A transaction makes its own statements all-or-nothing; it does not stop another request reading the same row at the same moment") requires me to imagine the race myself; the race is spelled out only in the closed aside. Then "The conditional update locks the row until the transaction ends": "locks" is new, and it is not said why the earlier SELECT does not also lock.
2. UNEXPLAINED: "locks the row" (and "row lock" later); "starts a new process inside Postgres" (process); "the commit waits for the write to reach the disk" (understood, but why a write would not otherwise reach the disk is only in the aside); "several round trips" to open a connection; "SELECT user_id FROM conversations WHERE id = 42" is readable; "the pool has 10" (why 10). In asides: "write-ahead log" (defined), "checkpoints", "Cassandra", "ScyllaDB", "nodes" (glossed as database machines), "idempotency key" (sources), "rolled back" (synonym of "undone"), "asyncpg" (in sources; defined in section 4).
3. EXPLAIN BACK: The app keeps nothing between requests, so users, credits, conversations and messages live in Postgres tables, queried in SQL. To send a message the handler checks the token, borrows a pooled connection, and in one transaction checks the conversation belongs to the user (else 404), spends a credit with one conditional UPDATE (else 402 and undo), inserts the message and reads the last 10 messages, then commits, which waits for the disk. It then calls the model holding no connection, streams the reply to the client, and stores the whole reply in a second transaction. Holding a connection during the 2.5 s model call would cap the app at about 10 / 2.53 s, four messages a second, with Postgres idle.
4. QUESTIONS:
   - "A transaction makes its own statements all-or-nothing; it does not stop another request reading the same row at the same moment." Then what does stop it in general? Is the row lock something every UPDATE does, and what about two SELECTs then two UPDATEs in two transactions?
   - "A second transaction stores the reply." What if the app crashes between the two transactions: the credit is spent and the message is stored with no reply. Is that acceptable, and does anyone clean it up? (The check aside covers a model failure, not an app crash.)
   - "10 connections opened in advance and shared by all requests": how is 10 chosen, and what happens to the 11th request that wants one?
5. MISCONCEPTION: That wrapping statements in a transaction makes concurrent requests run one at a time, so any read-then-write inside a transaction is safe. The page says otherwise, but briefly in the main line.
6. FOLLOW: 4

## 4. Latency and percentiles

1. LOST AT: None in the main line. Small hesitation (wrong-idea paragraph): "a page that makes a hundred requests meets at least one request beyond the p99 63% of the time": why would one page make a hundred requests? A chat page sends one message. Also, the paragraph's claim is about the average, but the section never gives the average read time, so I cannot see the average misleading me.
2. UNEXPLAINED: "a page that makes a hundred requests" (images, scripts, API calls are not mentioned); "promise" in "services promise percentiles" (to whom, how?); "Docker's port forwarding" is defined; "the operating system's networking code" (fine); "session settings" in the asyncpg reset (what settings?); "driver"; in asides: "interpolating between neighbours" (fine), "published port", "Docker's internal network".
3. EXPLAIN BACK: Latency is the time from sending a request to receiving the whole response, at the client, and since requests vary it is described by percentiles: p50 (median) and p99. 2,000 sequential reads on an open connection gave 0.44 ms at the median and 0.71 ms at the p99; the app's Server-Timing header split the median into database 0.092 ms, app code 0.017 ms and network and framework 0.331 ms. The same query sent to Postgres directly took 0.043 ms; the rest of the database part is the pool, converting rows, and resetting the connection. So measure the parts first; percentiles matter because many requests per page make the tail likely to be met.
4. QUESTIONS:
   - "The tempting wrong idea is that the average describes what users feel." What was the average here, and how far was it from the p50 and the p99? The argument given is about meeting the tail, not about the average being wrong.
   - "three quarters of this read is moving bytes and parsing HTTP": what in "framework" costs 20 times the handler's own code? Is that true of FastAPI in general or of Python?
   - "So a fast request is mostly not the database": does that hold with a real query on a big table, or over a real network where the network part would be far larger? I worry about generalising.
5. MISCONCEPTION: That databases are rarely the slow part, generalised from a tiny indexed query on cached data; or that "network" here means a real cable (the page warns about the second).
6. FOLLOW: 4

## 5. Streaming and time to first token

1. LOST AT: None in the main line. Hesitation in the sentence introducing the example: "(the stub always writes the same text; the closing event's ids (of the stored message and of the stored reply) are left out, and so are its times (the aside below has the run's medians))": three levels of parentheses before the example I want to read.
2. UNEXPLAINED: "vLLM" (I know it as an ML engineer, but the page does not say what it is); "the hops between the containers"; the "data:" and "event: done" line format and the blank lines between events (what marks the end of an event?); "Hatched" in the caption is defined there; in asides: "llama.cpp", "WebSocket" (only "when the client also sends while the reply runs"); "world run (c)", "flushed".
3. EXPLAIN BACK: Streaming sends the reply in pieces as they are made; for a model each piece is a token, and the time to first token is the wait for the first. The stub copies a measured 7B model: 35.1 ms before the first token, then 9.73 ms per token, 256 tokens, sent as Server-Sent Events on one open HTTP response ending with a closing event that carries the app's timing. The first token reaches the client at 41.2 ms (about 6 ms of app work), the whole reply at 2,528.5 ms, 99.6% of it waiting for the model. Streaming shortens only the wait for the first words; the app's job is to start the model call fast and handle a slow or failing model.
4. QUESTIONS:
   - "it must read the whole prompt before it can produce the first token, so the first costs the most": the prompt here is the last 10 messages, which grows with the conversation, but the stub's wait is fixed at 35.1 ms. Does the time to first token grow with history length in the real model? The page does not say.
   - "35.1 ms before the first token and 9.73 ms for each token after it ... one user": what happens to both numbers when 100 users stream at once? (The stub aside says lesson 13; the main line implies fixed numbers.)
   - "The app passes each token on to the client the moment it arrives": if the user closes the tab mid-reply, does the app keep calling the model and spending GPU time, and is the credit still spent?
5. MISCONCEPTION: That the model's 35.1 ms and 9.73 ms are fixed costs, so capacity for messages can be computed from them alone; under load a real model server slows down.
6. FOLLOW: 4

## 6. Throughput and capacity

1. LOST AT (main line): "Roughly the rest of the 0.44 ms (measured one read at a time, while the 0.257 ms was measured with 8 users) is spent outside the app's core: in the client, in Docker's forwarding and in Postgres." Section 4 cut the read into network-and-framework / database / app code; here it is cut into on-the-app's-core / elsewhere, and I have to reconcile the two splits myself. Readable, but I had to stop and reread.
2. UNEXPLAINED: "k6" (named as a load-testing tool, fine); where the "line" physically is in "the line in front of it longer" and "waiting in line for the one core" (in the event loop? in the operating system?); how the event loop knows a request is waiting (deferred to lesson 1, acceptable); "how many streams it can run at once" (batching is not named); in asides: "cgroup" (defined), "headroom".
3. EXPLAIN BACK: Throughput is requests finished per second, capacity the most a part can give, and a saturated part only makes its queue longer. In a closed loop of 8 users the app did 3,769 reads a second; with 64 users 3,712, with the mean read at 17.2 ms. The app's one core was nearly 100% busy at 0.257 ms of CPU per read, so capacity is about 1,000 / 0.257, 3,900 reads a second, more than 1 / 0.44 ms because the core does not wait while a read crosses the network or Postgres works. Little's law (users = throughput x time each) gives 64 / 3,712 s = 17.2 ms, the rest being waiting; messages are limited mainly by the model.
4. QUESTIONS:
   - "8 users: 3,769 reads a second": how many users does it take to fill the core? With 0.44 ms per read and 0.257 ms of CPU, two users seem to be enough; is that right?
   - "How can one copy on one core have 64 reads in progress? The app runs an event loop": if one request does heavy computation instead of waiting, does every other request stop? (Lesson 1 is promised; the risk is not stated.)
   - "the app's core is the full part": a second core would double it, so why did the course pin it to one core? Is one core what production uses?
5. MISCONCEPTION: That adding users always adds throughput until "something breaks"; here the throughput was already flat at 8 users and only the waiting grew.
6. FOLLOW: 4

## 7. Walls and building blocks

1. LOST AT (main line, step "several services must agree"): "if the app calls each directly, one slow service delays or loses it for the others." I can guess "delays", but why would a slow billing service make search lose the message? I have to invent the scenario (the app times out before calling search). Deeper stop (main line, leader step): "Clocks cannot settle it: they drift and messages are delayed, so a lease (permission to lead until a set time) that one machine's clock says has ended can still be running on another's, and both act as leader." A lease is introduced as a failed fix I was never offered, and then "a small store ... that decides by majority vote" is given without saying how a vote stops the old machine, which still believes it leads, from accepting writes.
2. UNEXPLAINED: "row lock"; "work slower than a user will wait" (no example from the chat app); "services" (defined); "from its own place" in the log (an offset; understandable); "processed twice" (why, in the main line); "takeover"; "consensus" (glossed as majority vote only); "election term" and "heartbeat" (aside); "session timeout", "crashed without saying goodbye" (aside); "read-your-writes ... at a wait of 1.0 ms" (aside: wait for what?); "a query without an index" (check answer: index is never defined); "DynamoDB", "EC2", "congestive collapse" (aside, glossed); why capacity was 227.7 and not 1,000 / 4 = 250 (aside).
3. EXPLAIN BACK: A wall is a limit a growing system hits; a building block is the standard part that gets past it, and the boxes on a real drawing are blocks for walls already hit. The app meets ten in turn: one copy full (load balancer), two requests on one row (conditional update or row lock), slowing before full under random arrivals (spare capacity), repeated reads (cache), slow work (job queue), services agreeing (event log), one database machine (replica, which may lose confirmed writes on takeover), agreeing on a leader (an election service deciding by majority), slow dependencies (timeouts, retry limits, circuit breakers), and blindness (metrics and traces). Each is taught by a lesson; adding boxes before their walls pays costs for nothing.
4. QUESTIONS:
   - "Block: a leader election service, a small store on three or five machines that decides by majority vote (consensus)." How does a vote stop the returning old leader from accepting writes, when its clock is still wrong? (The aside says two majorities share a member, which stops two elected leaders, not a stale one.)
   - "the model is the request" (section 5) yet none of the ten walls is "the model is full": where does that wall go? Lesson 13 "adds no box".
   - "The order above is roughly the order the walls arrive in as a product grows": for a chat assistant wouldn't the model's capacity, or a slow dependency, arrive before needing etcd? Is the order the same for every product?
5. MISCONCEPTION: That a replica is a safe backup, so adding one means no data can be lost; the page says the opposite in a clause, which is easy to skim past.
6. FOLLOW: 3 (it is honestly labelled a map, but ten new blocks with one-clause definitions, and the leader step, are a lot at once)

## 8. Trade-offs

1. LOST AT (main line, the table's synchronous replica row): "if the replica stops answering, every commit waits until it is back or is taken off the list of synchronous replicas (a setting naming the replicas a commit must wait for), or until the waiting session (the database connection whose commit is waiting) is cancelled, which ends the wait with a warning that the write may not be on the replica". The words are defined, but the cell is long enough that I lose the point (a synchronous replica can stall all writes).
2. UNEXPLAINED: "3.2 ms against 2.1 on one machine" ("on one machine" means without waiting for a replica? the 2.1 came from a run with an asynchronous replica); "session"; "Lambda" (a GPU cloud, easily confused with AWS Lambda); "H100" (I know it as an ML engineer); "error budgets" (aside); why tracing makes the p99 eight times larger.
3. EXPLAIN BACK: Every block buys something and pays in latency, money, complexity or consistency. On the app: copies need a load balancer and stateless code; a cache is fast on a hit but can be stale and its p99 stays at a miss's cost until about 99% hits, with stampedes; an asynchronous replica gives stale reads and can lose confirmed writes, a synchronous one slows every commit and can stall them; retries fix brief failures but collapse success under load; tracing raised the p99 from 0.72 to 5.8 ms. Money does not show on one machine. So add a block only when its wall has arrived, and measure before and after.
4. QUESTIONS:
   - "add a block only when its wall has arrived": how do I know a wall is about to arrive before users suffer, if the app "slows down long before it is full"?
   - "the read's p99 from 0.72 to 5.8 ms": why does tracing cost so much in the tail, and do companies trace only some requests?
   - Copies behind a load balancer: "one more server to run": does the load balancer add latency (one more hop) or become a wall itself? The table lists no measured latency cost.
5. MISCONCEPTION: That "add a block only when its wall has arrived" means never plan ahead and wait for outages; the page does not say how far before the wall to act (lesson 6's capacity planning is only named in the course list).
6. FOLLOW: 4

## Summary and course list

Clear. The puzzle is answered with the same numbers; the rules of thumb match the sections. One drift: section 1's 503 includes "paused calls to a failing database", while the terms table says "503 a dependency is unavailable"; fine, but the two descriptions differ. "dozen boxes" vs "this course meets ten of them" reads as intended.

## The three places most likely to make a newcomer give up

1. Section 7's list of ten walls, especially the leader step (lease, clocks, majority vote) and the event-log step: many new concepts each in one clause, with the mechanism half-explained, right after the most concrete part of the lesson.
2. Section 1's status-code sentence and list (nested parentheses, retries and "paused calls to a failing database" before any of those ideas exist), early enough to make the lesson feel harder than it is.
3. Section 6's reconciliation of 0.257 ms of CPU with section 4's 0.017 ms of app code and the 0.44 ms split (two different cuts of the same read), together with the dense clock-by-clock numbers around section 5.

## The single change that would help most

In section 7, give each wall one concrete line of what breaks for a chat user on the app (for example "billing is slow, so search never hears about the message"), and move the mechanism sentences (the lease and clock argument, why a takeover loses writes, why an event is processed twice) into closed asides, so the main line stays a map a newcomer can read in one pass; and say in the leader step, in one sentence, how the majority stops the old leader (or say plainly that lesson 10 answers it).
