# Cold read: Lesson 0, start here (text_v1)

Reader: an ML engineer who knows PyTorch, training, the transformer, and has served a model once behind a script; no backend knowledge; no earlier summaries (this is the first lesson).

## Opening (before section 1)

1. LOST AT: None in the main line. One small snag: "where three repeats disagreed a lot the spread is given" uses "spread" without saying what it is (the formula, (largest - smallest) / median, appears only in section 4's closed Sources aside).
2. UNEXPLAINED: "spread"; "Advanced keeps the topic's old map whole while the course is built" (what old map? harmless).
3. EXPLAIN BACK: The course runs one chat-assistant backend, "the app", and measures it on one machine. One message gets its first piece of reply after 41.2 ms and is complete after 2,528.5 ms, and the lesson promises to say where that time goes, how much longer a distant user waits, and why real systems have many more boxes than this one's four. It names eight core ideas, from client and server to trade-offs, and defines latency (how long one user waits), throughput (users served per second) and walls (limits a growing app hits).
4. QUESTIONS:
   - "The first piece of the reply arrives 41.2 ms later, and the reply is complete 2,528.5 ms later." Is 41.2 ms good or bad for a chat product? What would a user notice?
   - "why does a real chat product's architecture drawing have a dozen boxes, when this one works with four?" Is the four-box version something that could actually serve real users, or only a lab toy?
5. MISCONCEPTION: That the 41.2 ms and 2.5 s are what a real user would see; they are measured with the client on the same machine (said only later, in section 2).
6. FOLLOW: 5

## 1. Client and server: who talks to whom?

1. LOST AT: Main line, mild: "Authorization: Bearer 5.f3a9... # a header: who is asking (an access token)". "Bearer" is never explained, and the main line never says that "5" is the user's id and the rest a signature (that is only in the closed Sources aside, which also names the HMAC). The reader is told the token is "a signed string that proves who the user is" but not how a string can prove anything. Guessable, not blocking.
2. UNEXPLAINED: "network address" (what kind of address? the section 2 IP address idea is not yet there, and ports never appear); "listens on the network"; "/v1" in the path; "Bearer"; "signed string"; "Docker" (named as the thing that starts containers, never described further, which is fine); "given its own limits"; "one server runs as many copies on many machines" (the sentence reads oddly: one server runs as many copies?).
3. EXPLAIN BACK: A server is a program that waits at a network address and answers requests with responses; a client sends requests and waits. The app is made of four programs, each in its own container on one 16-core machine: the client (here a measuring script), the app (Python, FastAPI, run by uvicorn), Postgres (the database) and a model stub that streams replies at a real 7B model's measured speed; the app is a server to the client and a client of Postgres and the stub. A request has a method, a path, headers and a body; a response has a status code, headers and a body, and the app really returns 200, 401, 402, 404 and 503. "A server" in this course is a program, not a machine.
4. QUESTIONS:
   - "Here the app is held to one CPU core, Postgres to two and the stub to one". Why these numbers? Is one core what a real app would get, or chosen to make limits show up sooner?
   - "The client sends one request per message". The request shown names conversation 42 and carries a token, but nothing in it names the server (chat.example.com). How does the request know where to go?
   - "it says 'no such conversation' rather than 'not yours'" (aside). Is there a status code for "not yours" that a real API would use instead, and why is hiding it standard?
5. MISCONCEPTION: That the access token is checked against the database on every request (the main line does not say it is not until section 3).
6. FOLLOW: 4

## 2. The network path: DNS, TCP, TLS and HTTP

1. LOST AT: Main line: "That is why companies reuse connections, and place servers, or at least the end of the encrypted connection, close to their users." What is "the end of the encrypted connection", how can it be somewhere other than the server, and why would moving only it help if the app is still in Virginia? The idea that TLS can end at a nearby proxy is never explained (CDN and edge proxy appear only in the interview aside, undefined).
2. UNEXPLAINED: "certificate" ("the server proves, with its certificate, that it really is chat.example.com": how a certificate proves anything is not said); "numeric address"; "data centre" (fine); "East US to UK South" (region names, fine); "at the median" (used before percentiles are defined in section 4; an ML reader knows the median, so harmless); "the end of the encrypted connection"; in asides: "QUIC", "CDN", "edge proxy". Figure: the bars' segments are clear from the caption.
3. EXPLAIN BACK: Across the internet a request passes four layers: DNS turns a name into an address (usually cached, so free), TCP opens a reliable connection in one round trip, TLS 1.3 agrees on encryption in one more, and HTTP sends the request and brings back the first piece of the reply in a third round trip plus the app's time. A round trip is set mostly by distance; London to Virginia is 78 ms (Microsoft's published median). So a new connection gets its first word after about 275 ms (three round trips plus the app's 41.2 ms), and a reused (keep-alive) connection after about 119 ms. Bandwidth barely matters for small messages; the number of round trips and distance do.
4. QUESTIONS:
   - "light in glass fibre covers about 200,000 km a second, so no network is faster than distance allows." The page gives the speed but not the London to Virginia distance, so I cannot tell how close 78 ms is to the physical limit. Is most of the 78 ms the light's travel, or routers along the way?
   - "HTTP: the request out and the first piece of the reply back, one round trip plus the app." What about the remaining 255 tokens? Does each one pay another round trip, or does the stream just arrive 39 ms later at the same pace?
   - "Browsers keep a connection open and send the next request on it (HTTP keep-alive)". For how long? If the user pauses a minute between messages, is the connection still there?
5. MISCONCEPTION: That every request pays all three round trips (or that a reused connection makes the network nearly free; it still costs one full round trip, 78 of the 119 ms).
6. FOLLOW: 4

## 3. The handler and the database: what does the app do with the message?

1. LOST AT: Main line: "No database connection is held while it waits (the aside says why)." None of the three asides in this section says why (they cover the single-statement credit spend, a check question on refunds, and Discord). The reason is in the main line, in the "tempting wrong idea" paragraph a few lines further down. A reader who opens the asides looking for it finds nothing and is confused.
2. UNEXPLAINED: "a signature check, no database needed" (how a signature can be checked without looking anything up; the aside in section 1's Sources says HMAC with a secret, but only there); "starts a new process inside Postgres" (process: an ML engineer half knows it); "commit ... writes them to disk and returns the connection to the pool" (fine); "the transaction is undone" (rollback, named only in an aside); in asides: "lost update" (defined there), "Cassandra nodes", "ScyllaDB", "idempotency key" (Sources aside, pointing to lesson 7). Figure: "the dashed band is the first transaction, the solid one the second" is clear.
3. EXPLAIN BACK: The app keeps nothing between requests, so everything that must survive (users, credits, conversations, messages) lives in Postgres tables, queried with SQL. The handler for sending a message checks the token, borrows one of 10 pre-opened pooled connections, and in one transaction checks the conversation belongs to the user (else 404), spends one credit in a single UPDATE (else 402), stores the message and reads the last 10 messages, then commits. It then calls the model with no database connection held, streams the reply to the client, and in a second short transaction stores the reply. Holding a connection during the 2.5 s model call would cap the app at about four messages a second with a pool of 10.
4. QUESTIONS:
   - "When the last piece has arrived, the handler inserts the whole reply as a new row and commits". What if the user closes the browser halfway through the reply, or the stub dies at token 100? Is the partial reply stored, is the credit refunded? (The check aside covers only a failure before streaming starts.)
   - "10 connections opened in advance and shared by all requests". What happens to the 11th request that needs a connection while all 10 are borrowed: does it wait, fail, or open a new one?
   - "If it is not user 5's, the handler answers 404 and nothing has changed." Why start a transaction before a read-only check; would it be different if the check ran outside the transaction?
5. MISCONCEPTION: That the model call is part of the database work (or that "outside any transaction" means the message is not safely stored until the reply is done); the message and the credit are committed before the model is even called.
6. FOLLOW: 4

## 4. Latency and percentiles: where does one request's time go?

1. LOST AT: Main line: "Lesson 5 shows the tail growing far faster than the middle when users arrive at random: with the app made to do 4 ms of work per read, going from 30% to 90% busy took the p50 from 5.7 to 18.6 ms and the p99 from 15.5 to 131.6 ms." "30% busy" (utilisation) is not defined yet (busy cores first appear in section 6), "users arrive at random" contrasts with nothing the reader has seen, and "made to do 4 ms of work" is a lab setup not described. The numbers cannot be interpreted here. A smaller earlier snag: "the trip through the machine's network" when all four programs are on one machine: what network?
2. UNEXPLAINED: "the machine's network" (containers talking over a virtual network is never said); "the HTTP framework" (fine, explained in the same clause); "the database driver's work in the app" (driver undefined; asyncpg only in Sources); "p90" (only p50 and p99 are defined; generalisable); "a page that makes a hundred requests" (why would one page make a hundred requests? a newcomer has no picture of a web page loading many resources); "30% to 90% busy"; "users arrive at random"; "services promise percentiles" (promise to whom? SLOs are not named). Asides: "interpolating between neighbours" fine.
3. EXPLAIN BACK: Latency is the time from sending a request to receiving the whole response, seen by the client, and is described by percentiles: p50 (half finish within it) and p99 (99 in 100). One read of a conversation's latest 20 messages takes 0.44 ms at the median and 0.71 ms at the p99; the app's Server-Timing header splits the median into 0.092 ms of database, 0.017 ms of app code and 0.331 ms of network and framework. The same SQL alone in Postgres is 0.043 ms. So a fast request is mostly not the database, and the rule is to measure the parts before guessing; tails matter because many requests per user make the p99 common.
4. QUESTIONS:
   - "the network and framework the rest, 0.331 ms." How much of that is the network between containers and how much is uvicorn and FastAPI parsing? They are lumped together, and they would be fixed in different ways.
   - "The tempting wrong idea is that the average describes what users feel." The section never shows the average read, or a case where the mean misleads; the argument given (many requests per page) is about tails compounding. Why not report the mean and the standard deviation, as I would for a training metric?
   - "So a fast request is mostly not the database". On the London user's 78 ms round trip, this whole 0.44 ms read disappears. Does the split matter at all for a real user, or only for the server's capacity?
5. MISCONCEPTION: That "network" in the split is internet time (it is the trip inside one machine between containers plus the framework), or that the database is never the slow part (true here only for this one indexed read).
6. FOLLOW: 4

## 5. Streaming and time to first token: why does the first word come so long before the last?

1. LOST AT: Main line: "(The bar starts 6.1 ms after Send, as if all of the app's time before the first token came before the call; part of it comes after, while the first token is passed on.)" The reader has to stop and work out what is approximate about the figure and why it matters. A smaller earlier ambiguity: "then each next token takes about the same time again" can be read as "each next token takes about as long as the first one" (35 ms), until the 9.73 ms appears two sentences later.
2. UNEXPLAINED: "vLLM" (named, fine as a name); "Server-Sent Events: ... one small data: line per token, then a last event: done line" (the format is described in prose only; what "data:" and "event: done" look like on the wire is left to imagination); "the hops between the containers"; "the app's own timing split" in the done event; "measured in lesson 9's run" (lesson 9 is not written; the reader cannot look); the bookkeeping numbers 6.1, 12.3, 9.2 and 8.2 ms come from two different clocks (the client and the app's own timing), which is not said plainly. Asides: "llama.cpp", "WebSocket".
3. EXPLAIN BACK: A language model writes one token at a time: a wait before the first token, then a steady interval per token; the stub copies a real 7B model's measured numbers, 35.1 ms to the first token and 9.73 ms per token after, for 256-token replies. The app passes each token on immediately as Server-Sent Events, one HTTP response that stays open. At the client the first token arrives after 41.2 ms (35.1 of it the model, 6.1 the app's work and hops) and the whole reply after 2,528.5 ms; by the app's timing 99.6% of that is waiting for the model and 8.2 ms is the database, about half of it two commits waiting for the disk. So the app's job is to start the model fast and stay out of its way; streaming turns a 2.5 s blank wait into reading after 41 ms.
4. QUESTIONS:
   - "one HTTP response that stays open". Section 1 says a response starts with a status code. If 200 has already gone out with the first token and the model fails at token 100, how does the client learn about the failure, and what about the 503 promised in section 3?
   - "one token every 9.73 ms, about 103 a second". Is that faster than anyone reads? If so, why does the pace after the first token matter to the user at all?
   - "35.1 ms before the first token". The inference course figure is for a 512-token prompt and one user. Does a longer conversation history (the 10 messages the handler reads) make the first token slower?
5. MISCONCEPTION: That time to first token is a property of the app (or of the network); here it is almost all the model's prefill wait, and the app's share is 6.1 ms.
6. FOLLOW: 4

## 6. Throughput and capacity: how many users can one copy of the app serve?

1. LOST AT: Main line: "The work per read did not change (the figure); the rest is waiting in line for the one core." Where is this line, and how can one program running on one core have 64 requests in progress at once? The reader has never been told how a server handles more than one request at a time (threads, async, workers are unknown to them); section 3's shared pool already hinted at concurrency, and the lesson only names the question at its very end ("Lesson 1 ... answers"). The arithmetic is followable; the mechanism is a black box.
2. UNEXPLAINED: "k6" (defined as a load-testing tool, fine); "read, from Linux, how much CPU time each container used" (CPU time versus elapsed time is not spelled out, though an ML engineer can guess); "Postgres used 12% of one core (it has two)" (12% of one core, or of its two?); "waiting in line" (where?); "Little's law" (named, deferred to lesson 5, fine); in asides: "headroom".
3. EXPLAIN BACK: Throughput is requests finished per second; a part's capacity is the most it can give, and a saturated part only makes the line in front of it longer. In a closed loop (each simulated user sends its next read as soon as its last returns), 8 users got about 3,769 reads a second and 64 users about 3,712, with 64 users waiting 17.2 ms on average. The app's one core was 99.5% busy at 0.257 ms of CPU per read, which caps it at about 3,900 reads a second; throughput beats 1 / 0.44 ms because the core is not busy for the whole of each read's latency. With a fixed number of users, each waits about users / throughput (Little's law).
4. QUESTIONS:
   - "The app's core is the full part, and it sets the app's capacity". Why not just give the app a second core? Would two cores mean 7,800 reads a second?
   - "the rest is waiting in line for the one core." Who keeps the line, and in what order are the 64 users served? Could one slow request block all the others?
   - "8 users: 3,769 reads a second". These are cheap reads. What is one copy's capacity for messages, which mostly wait 2.5 s on the model and use almost no CPU? Is the limit then something else, such as the number of open streams?
5. MISCONCEPTION: That adding users to a saturated server gets more work done, or that the 17.2 ms means the reads themselves got slower (the work per read is unchanged; only the wait grew).
6. FOLLOW: 4

## 7. Walls and building blocks: why does a real system have so many boxes?

1. LOST AT: Main line: "With the app made to do 4 ms of work per read and users arriving at random, the p99 was 15.5 ms at 30% busy and 131.6 ms at 90% (repeats spread 0.41)." "Spread 0.41" is not defined in the main line, and random arrivals (as opposed to section 6's closed loop) are new. From here on, almost every step carries a measurement in vocabulary the page has not defined: "a miss's cost", "90% hits", "one missing key", "with a lock"; "share of the log", "a reader crashed without saying goodbye", "processed twice"; "a majority vote, not a clock"; "spread 0.42". The sentence "You do not need to understand each block yet" helps, but the numbers still ask to be understood and cannot be.
2. UNEXPLAINED: "spread 0.41", "spread 0.42"; "users arriving at random"; "queueing theory", "capacity planning"; "a pool of connections" listed as a block against concurrent row changes (how does a pool prevent a lost update? it does not seem to); "hit", "miss", "key", "lock" (and so "stampede" in section 8); "keys that make doing a job twice harmless" (why would a job run twice?); "one ordered log of events", "its share of the log", "without saying goodbye", "processed twice, none lost"; "confirmed 500 more writes" (confirmed to whom?); "a majority vote, not a clock" (why would anyone use a clock to pick a leader?); "consensus"; "timeout", "retry budgets", "circuit breakers" (the last defined in a parenthesis); "Prometheus counts and timings", "Jaeger"; "congestive collapse" (aside, defined there). Figure: red bar and highlighted box are explained in the setup.
3. EXPLAIN BACK: A wall is a limit a growing system hits, and a building block is the standard part added to get past it; every box on a real architecture drawing answers a wall that system has already hit. The course grows the app one wall per lesson in roughly the order walls arrive: one copy full (copies behind a load balancer), concurrent changes to one row (transactions), slowing before full (headroom planning), repeated reads (a Redis cache), slow work (a job queue), several services agreeing (Kafka), one database machine not enough (a replica), agreeing on a leader (etcd), a slow dependency (timeouts, retries, circuit breakers), and not seeing inside (metrics and traces). Each wall is measured on the app, for example a replica missing 999 of 1,000 just-written rows and losing 500 confirmed writes in a takeover. Starting with all the boxes is wrong because each costs something.
4. QUESTIONS:
   - "adding three retries per read made 3.8 attempts per read and dropped success to 14%." Why would retrying make more reads fail? The reason ("extra load at the worst moment") only arrives in section 8's table.
   - "tracing every read raised the read's p99 from 0.72 to 5.8 ms". Why does recording a request cost eight times the request? Is that normal, or this setup?
   - "The order above is roughly the order the walls arrive in as a product grows". For a model-backed chat app, where 99.6% of a message is the model, would the walls not arrive in a different order (the model's capacity and cost first)?
5. MISCONCEPTION: That each wall has exactly one fixed block, applied in this fixed order, or that the measured numbers (for example 999 of 1,000 stale reads) are the normal behaviour of a production replica rather than a worst case read immediately after a write on one machine.
6. FOLLOW: 3

## 8. Trade-offs: what does each box cost?

1. LOST AT: Main line, in the table: "A replica that confirms writes later (asynchronous)". It is the first database, not the replica, that confirms the write to the app; "a replica that confirms writes later" reads as if the replica talks to the client. Combined with "hit" and "miss" still undefined in the cache row, the table is half readable.
2. UNEXPLAINED: "hit", "miss", "stampede on a missing key"; "confirms writes later / first"; "a commit waits as long as the replica is away" (striking, but no explanation of why a synchronous setup must block rather than give up); "money" (named as a currency, but no row has a money number); "error budgets", "deploys, rollbacks" (Google SRE aside).
3. EXPLAIN BACK: Every block buys something (throughput, safety, speed, visibility) and pays in latency, money, complexity or consistency. On the app: copies need a load balancer and stateless code; a cache makes hits about 0.4 ms but can serve stale answers and keeps a slow p99 until 99% hit; an asynchronous replica gives stale reads and can lose confirmed writes, a synchronous one loses none but slows every commit from 2.1 to 3.2 ms; retries rescue reads at light load but collapse success at heavy load; tracing raises the p99 from 0.72 to 5.8 ms. So the working rule: add a block only when its wall has arrived, and measure before and after.
4. QUESTIONS:
   - "every building block ... pays for it in one or more of four currencies: latency, money, complexity, and consistency". How is complexity measured, so that one could compare it with milliseconds and money?
   - "at 40 reads a second against slow Postgres, 93% of reads succeeded with a timeout alone and 100% with three retries". How does one know in advance which regime (40 or 150 a second) one is in, so as to decide whether retries help or hurt?
   - "add a block only when its wall has arrived". Some walls (losing data when a machine dies) arrive all at once and cannot be measured beforehand. Is waiting for those walls also the rule?
5. MISCONCEPTION: That an asynchronous replica is a backup that protects every confirmed write (the table shows it does not), or that retries are always safe.
6. FOLLOW: 4

## Summary for later, Rules of thumb, Terms table, The course

1. LOST AT: None. The summary reads cleanly and answers the opening puzzle.
2. UNEXPLAINED: The terms table says the blocks of section 7 are "each defined there in a clause", but Kafka and the cache's hit and miss are not really defined there; "spread" and "busy" (utilisation) are not in the table.
3. EXPLAIN BACK: The summary restates the puzzle's answer: 41.2 ms to the first token (35.1 model, 6.1 app), 2,528.5 ms to the end (99.6% model), database 8.2 ms mostly commits; a London user waits about 275 ms on a new connection and 119 ms on a reused one; a dozen boxes means a dozen walls, each block with a price. Four rules of thumb: first byte from round trips, latency as a sum of parts, last token from first token plus per-token time, and wait = users / throughput. Lesson 1 picks up how one program serves many users at once.
4. QUESTIONS:
   - "why could one copy of the app not use more than one core?" This is the question section 6 made me ask; good that it is named, but I would have liked to know it was coming while reading section 6.
5. MISCONCEPTION: None new.
6. FOLLOW: 5

## Where a newcomer is most likely to give up

1. Section 7's wall list. Ten steps, each with a measurement written in words the page has not defined (hit, miss, key, lock, share of the log, consensus, spread, timeouts and retries). The "you do not need to understand each block yet" line does not stop the numbers from feeling like a test the reader is failing.
2. Section 4's tail paragraph. It jumps to a lesson 5 result ("30% to 90% busy", "users arrive at random", "the app made to do 4 ms of work") before utilisation or arrivals exist in the reader's head, plus "p90" and "a page that makes a hundred requests" with no picture of why.
3. Section 5's time bookkeeping. 41.2, 35.1, 6.1, 2,516.25, 2,528.5, 12.3, 2,519.3, 9.2 and 8.2 ms come from two clocks (the client and the app's own timing) and a figure with an acknowledged approximation; the reader has to reconcile them without being told which clock each number is from. (Close fourth: section 6's "waiting in line for the one core" with no mechanism for how one core holds 64 requests.)

Also fix: section 3's "No database connection is held while it waits (the aside says why)" points to an aside that does not say why; the reason is the main-line "tempting wrong idea" paragraph.

## The single change that would help most

In section 7, make each step's main line only the wall, the block (defined in a clause in words the reader has) and one sentence of why the block gets past it; keep at most one number per wall, stated only in terms already defined (and define "spread", "hit" and "miss" where they first appear), and move the remaining measurements into one closed "What the course measured at each wall" aside per step or for the section. The section's job here is the map, not the evidence; the evidence belongs to each lesson.
