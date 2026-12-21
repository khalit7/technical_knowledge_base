# Cold read, lesson 1 (text_v4), as a newcomer who knows only swe0's summary

## Where we are (opening, puzzle, setup)

1. LOST AT: main line, a small stop only: "A small lab version of the app's server (FastAPI on uvicorn, the app's own framework and versions, run by Docker)". FastAPI and uvicorn are names I have not met (lesson 0's summary never names them); I can carry on because section 1 defines them, but here they are opaque. "Poisson arrivals in lesson 5's words" is fine for me (I know the Poisson distribution from probability).
2. UNEXPLAINED: "FastAPI", "uvicorn" (defined in section 1); "Poisson arrivals" (named, not explained, by design); "49.0" finished a second when 50 were offered (why not 50?); "Advanced tab" (fine).
3. EXPLAIN BACK: Lesson 0 traced one message at a time; a real app has many users and each message waits seconds on the model. The lesson's experiment: a handler that only waits 100 ms, sent 50 requests a second at random for 10 s by a generator that keeps to its schedule and times each request from when it was due. Written one way it finishes 10 a second and its p99 is 39.2 s; written another way (an event loop) it finishes everything with a p99 of 103.5 ms, though the work per request is the same. The question is how a program answers many users at once.
4. QUESTIONS:
   - "Finished per second ... 49.0": why not 50.0 when 50 a second were sent and all were answered? (I can work out that 500 answers divided by about 10.2 s gives 49, but the page leaves me to.)
   - "keeps sending on schedule whether or not the answers come back (an open-loop generator)": why is this the right way to load-test? Do real users behave like this, or do they wait for their answer like lesson 0's closed loop?
   - "on the same cores": does the number of cores matter at all for a handler that only waits?
5. MISCONCEPTION: that the event loop makes the 100 ms itself shorter (the table's two rows might read as "fast code vs slow code").
6. FOLLOW: 4

## 1 Routes and handlers

1. LOST AT: main line: "v1 declares what a valid body looks like as a pydantic model ..., and FastAPI checks every body against it before the handler runs". The code shows the classes NewUser and NewMessage, and the only handler shown (read_messages) takes no body, so I cannot see how FastAPI knows which model goes with which route (the handler parameter typed as NewMessage is never shown). A smaller earlier stop: "You start the app with uvicorn app:app": what the two "app"s mean (file and variable) is not said.
2. UNEXPLAINED: "uvicorn app:app"; "decorator" (assumed Python knowledge, fine); "Field(..., ge=1, le=4096)" (ge, le not spelled out, guessable); "BaseModel"; "need_user" (its body not shown, described later in prose); "hexdigest()[:24]" (why 24 characters); "OWASP" (the organisation is never said); "environment variable" (assumed, fine); in the aside: "hmac.compare_digest" (not in the shown code), "non-ASCII"; "Query(20, ge=1, le=100)"; "live mode", "test sandbox" (Stripe box); "201 Created" vs "200 OK" difference (both 2xx, fine).
3. EXPLAIN BACK: An API is the set of requests a service accepts and the answers it gives; a route pairs a method and a path with a handler function, declared in FastAPI by a decorator, while uvicorn underneath owns the port and the bytes. Before the handler runs, FastAPI validates the body against a pydantic model and answers 422 if it does not fit; inside, the handler checks the token (401), that the object belongs to the caller (404, the same as "does not exist" so nobody can probe), and business rules such as credits (402). v1's token is the user id plus an HMAC of it made with a server secret, so it can be checked without a stored list but not forged; it is readable, not encrypted. Every handler that takes an id must check ownership, which is OWASP's first API risk.
4. QUESTIONS:
   - "a body that does not fit is answered 422 ... and the handler never sees it" together with the Check aside: so a request with no token and a bad body gets 422, not 401. Is it a problem that an anonymous caller learns my validation rules before being authenticated? Why is validation ordered before authentication?
   - "v1's token ... never expires and cannot be revoked" (sent to Advanced): if someone steals a token, what can v1 do? How do real services avoid this?
   - "most of them fail again if sent unchanged; ... A 5xx says the server failed and a retry may work": who does the retrying, the browser, my client code, or something in between?
5. MISCONCEPTION: that authentication runs first and guards everything after it, so a request without a token can never reach any other check (the order is router, validation, then token inside the handler).
6. FOLLOW: 4

## 2 Concurrency: holding many requests at once

1. LOST AT: main line, minor: "A request that finds all 40 busy waits, as an open connection the loop has already read, until a thread is free." I follow the idea, but "the loop" here is uvicorn's event loop, which section 3 only defines later; I am asked to accept that a thread-pool server also has an event loop in front of it. Also "For this first run we set the pool to one thread": how is it set is not shown (fine to skip).
2. UNEXPLAINED: "AnyIO"; "the event loop (section 3)" used before its section; "Little's law turned around" (lesson 0's summary gives only "users ÷ throughput", the "requests in progress = arrival rate × time" form is new here but stated); "a slot in a model server's batch"; in asides: "ulimit -n" (explained), "asyncio" (named before section 3), "traceback", "load shedding" (forward ref), "run thrcap", "conc", "nagle" (run names); interview box: "downstream service", "instance" (not defined: I guess a service my service calls, and one copy).
3. EXPLAIN BACK: A server is concurrent when several requests are in progress at once, overlapping in time. A uvicorn process has one loop that reads requests; plain def handlers run on a pool of at most 40 threads. With one thread and a 100 ms wait, the server can finish at most 10 a second, so at 50 a second the line grows without end (p99 39.2 s). The holding rule: most finished per second = places ÷ seconds each request holds a place; with 40 threads that is 400 a second, which held at 50 a second (all finished, p99 102.8 ms) and capped it at 393 when 600 were offered.
4. QUESTIONS:
   - "The rule ... holds for any resource a request must hold": is this the same thing as lesson 0's "capacity: the most the busiest part can give"? Is the number of places the busiest part?
   - "the limit of 40 is AnyIO's": why 40? Why not set it to 1,000 and be done? (Answered later in section 3's aside, but not here.)
   - "the other 200 a second joined the line, so the p99 grew to 5.2 s": is there any limit on how long that line inside uvicorn can grow, other than the open-file limit the aside found?
5. MISCONCEPTION: that more threads help any slow handler, including one that is slow because it computes (section 2 says CPU did nothing here, but at this point a reader can easily generalise "more places" to all work; section 5 corrects it).
6. FOLLOW: 4

## 3 The event loop: async and await

1. LOST AT: main line: "with the app's real HTTP client, httpx, calling the model stub ..., the loop finished fewer requests than the threads did (the aside below)." The main line states that the loop can lose to threads on the app's own client, but gives no reason; the aside measures it ("httpx's connection pool slowing down with many requests in flight") yet never says why a connection pool would slow down. I am left unsure whether the lesson's main answer (the event loop) works for the app at all.
2. UNEXPLAINED: "coroutine" (defined, fine); "httpx", "aiohttp" (aiohttp first named in the aside; the setup never said what the generator is written with); "connection pool" of an HTTP client (lesson 0 knew only the database's); "uvloop" is in section 4; aside: "stack", "8 MiB of address space ... only the touched part uses real memory" (virtual memory not explained), "locks"; AT SCALE: "proxy" (never defined), "inactive keep-alive connections" (keep-alive known).
3. EXPLAIN BACK: An event loop is one thread that runs many async def handlers (coroutines) by turns; at each await a handler hands the thread back and the loop runs another that is ready, while the operating system watches timers and connections. The same 100 ms wait written with await asyncio.sleep finished everything at 50 a second and 593 of 600 a second with a p99 of 102.3 ms, where 40 threads managed 393, because a waiting coroutine costs a little memory and no CPU. The limit becomes the CPU each request needs between waits, since only one piece of Python runs at a time. The loop is only as concurrent as the libraries it awaits.
4. QUESTIONS:
   - "in v1 every handler is async def, and the message handler awaits the model's reply line by line, so one process can stream many replies at once" vs the aside's "the event loop only 97.3 [a second]" with httpx: which is true for the app? Does the app switch to aiohttp later, or does it not matter at the model's real rates?
   - "The event loop's rule, 'switches only at an await', is also a guarantee" (Check aside): so if there were an await between reading len(users) and storing, two users could get the same id on the loop too? Where does that bite the real app?
   - "One thread held about 60 waiting requests at a time without effort": how high does that go before something else gives out (memory, open files, the CPU)?
5. MISCONCEPTION: that an event loop always beats threads for waiting work, whatever is awaited (the main line's 593 vs 393 is memorable; the httpx counterexample sits in an aside with no reason given).
6. FOLLOW: 3

## 4 Blocking the event loop

1. LOST AT: main line: "the check waits behind every request the loop has already read but not yet run, a line that grows with the load". Two paragraphs earlier the page said "While one request sleeps, the loop cannot even read the next one". These seem to contradict each other: if the loop cannot read while blocked, how did it read requests it has not run? The aside (the loop works in passes, reading every ready request at once between passes) resolves it, but the main line does not. Also the health check row "Event loop, await: 50.2" finished per second when 50 were offered looks impossible and is not explained.
2. UNEXPLAINED: "a query through a database driver without await" ("driver" never defined); "the platform" (what platform?); "50.2" (more than offered); the first checks' "101 ms, 1.2 ms, 1.2 ms, 56 ms" (why fast at first); aside: "uvloop", "task" (introduced in passing), "tasks waiting on the loop grew to 362"; "fleet"; "anyio.to_thread.run_sync" (explained); "asyncpg" (named); "asyncio debug mode" (explained).
3. EXPLAIN BACK: A blocking call waits without handing the thread back; inside an async def handler it stops the whole loop, so every request waits. Changing await asyncio.sleep to time.sleep gave exactly the one-at-a-time server (10.0 a second, p99 39.3 s), with nothing warning. Worse than the one-thread server, a health check that does no work waited hundreds of milliseconds to seconds, because the loop itself was stuck, while with one thread and a def handler the loop stayed free and answered it at once. The fix is a plain def handler, handing only the blocking call to a thread (which brings back the 40-thread limit), or an async library.
4. QUESTIONS:
   - "An async def handler with one blocking call inside is the worst of the three": how do I tell, for a library I did not write, whether a call blocks? Is "it has no await" enough?
   - "or a long computation": would handing a CPU-heavy call to a thread with to_thread fix it, or does the GIL (not yet introduced) make that useless too?
   - "In production this is how a whole fleet fails its health checks while its CPUs are nearly idle": then the platform restarts copies; does that make things better or worse for the users already waiting?
5. MISCONCEPTION: that a function declared async def is non-blocking by being async (the page warns against it, but the more likely leftover is "await makes anything non-blocking", e.g. awaiting a wrapper around a blocking call).
6. FOLLOW: 3

## 5 Worker processes and the GIL

1. LOST AT: main line, minor: "They share one listening port, and the operating system hands each new connection to one of them." How several processes can listen on one port is not said (the "listening socket" is only defined in section 8). The parenthetical "(A socket setting that uvicorn's multi-worker mode leaves off adds about 40 ms to every reply; the lab sets it ...)" is a surprise in the middle of the main line that I must take on trust unless I open a dense aside.
2. UNEXPLAINED: "listening port"; "Little's law" applied as "32 ÷ 192 a second" (works with lesson 0's rule of thumb); "the network part of one request overlaps the computing of the next"; "why was not measured" (threads' worse p99); "Kubernetes" (first use in the interview box; defined only in section 8's AT SCALE); "a queue, lesson 7"; aside on Nagle: "unacknowledged", "acknowledgement", "packets", "delayed ACK", "socket option", "protocol number"; GIL aside: "reference count", "free-threaded build", "PEP 703"; "the load generator reuses a few connections, each connection stays with the worker that accepted it" (follows from keep-alive, fine).
3. EXPLAIN BACK: A worker process is a separate copy of the server with its own memory and loop; the GIL lets only one thread per Python process run Python at a time, so threads overlap waiting but not computing. With 5.3 ms of pure Python per request and 32 steady users, one loop finished 192 a second, 40 threads 183 (no better despite four free cores), four workers on four cores 740, and four workers squeezed onto one core 188: the holding rule with cores as places. Workers do not share memory, so v1's dictionaries cannot be split across them. For waiting work, workers only multiply what one process does.
4. QUESTIONS:
   - "which FastAPI recommends under Kubernetes: one uvicorn process per copy": why one process per container rather than one container with four workers?
   - "Each worker is a separate process with its own memory": for an ML service, does that mean four copies of a model's weights in memory? Is that why model servers are built differently?
   - "Fewer than 40, because the work did not spread evenly": in production with real users and many connections, does the spread even out, or does a load balancer need to do it?
5. MISCONCEPTION: from "threads use all the cores ... not for Python code": that threads are useless in Python (the page says they help waiting and C code that releases the GIL, but the punchy table invites the over-generalisation).
6. FOLLOW: 4

## 6 Streaming responses

1. LOST AT: main line, minor: the snippet starts deep in a function: "r is the stub's streamed response" but where r comes from (an httpx streaming request, opened per message) is only mentioned in an aside, and how StreamingResponse consumes a function that uses yield inside async code (an async generator) is not said. I can follow what it does, not quite how.
2. UNEXPLAINED: "StreamingResponse"; "generator" used with "yield" inside async code (async generator); "a response of type text/event-stream" (the Content-Type header is not named); "status line" (lesson 0 had status code, not status line); "OpenAI's streaming format", "choices[0]['delta']['content']" (shown, fine); aside: "proxy ... that buffers responses" (proxy never defined); "Streaming and real-time" (owner page).
3. EXPLAIN BACK: A streaming response sends its body in pieces over the open connection as they are made; for model replies the usual format is server-sent events, lines like data: {...} followed by a blank line. v1's message handler reads the stub's stream line by line with async for, takes out each piece of text and yields it in the app's own event, then sends a named event: done at the end. Measured, the headers came at 0.8 ms, the first token at 41.8 ms and the end at 2,522 ms, against nothing at all for 2,520 ms when the whole reply is sent at once: the same total, a first word 60 times sooner. Each open stream is a coroutine waiting at an await, so the event loop holds many; with blocking handlers only 40 at once.
4. QUESTIONS:
   - "It spends the credit, stores the message, and returns a StreamingResponse": the credit is spent before the model answers; if the model fails half way, is the credit lost? And the assistant message is appended only after the loop ends: if the client closes the tab, is the reply stored at all?
   - "the usual format is server-sent events (SSE)": why SSE and not something else (I have heard of WebSockets)? Is a stream one HTTP response that just does not end for 2.5 s?
   - "Streaming needs the event loop": given section 3's httpx result, how many streams can one v1 process really hold?
5. MISCONCEPTION: "streaming makes the reply faster" is addressed; the next most likely: that the status 200 at the start means the reply succeeded (the aside covers it, but it is closed).
6. FOLLOW: 4

## 7 Containers

1. LOST AT: main line: "by default Docker also lets it use as much swap as its limit (on a host that has swap), so pages move to disk. Past both, the kernel's out-of-memory killer kills a process inside the container". "swap", "pages" and "kernel" are not explained (kernel only appears in the misconception box after this); I can guess the gist (memory spills to disk and gets slow) but not the mechanism.
2. UNEXPLAINED: "swap", "pages", "kernel" (until the box), "cgroups" (named, owned elsewhere); "digest" (explained), "lock file" (explained); "CMD starts v3; every run in this lesson replaced it with its own command" (how a command is replaced at docker run is not shown); "docker run" flags "--cpuset-cpus", "--memory", "--cpus" (explained by purpose); aside: "network interface", "127.0.0.1", "containerd", "docker history"; "shell" (assumed known).
3. EXPLAIN BACK: A container is a program packaged with its files, Python and libraries, run by Docker in an isolated view of the machine with CPU and memory limits; it starts from an image built in layers, one per Dockerfile instruction. The course's image pins its base by digest and its libraries by hash, and copies the code last so that a code change rebuilds only the small code layers while the 61.5 MB of libraries come from cache; v1 answered its first request 381 ms after docker run and idled at 31 MiB. The CPU limit is why four workers on one core did no better than one. The program in CMD becomes PID 1 and alone receives the stop signal; the exec (JSON list) form makes uvicorn PID 1, the string form puts a shell there that does not pass the signal on.
4. QUESTIONS:
   - "Docker can also cap a share of CPU time instead of naming cores (--cpus)": with that kind of limit, how does the app know how many workers to start? Does it see all the host's cores?
   - "the container ends only if that process is the main one": so a container can keep running with a worker killed inside it? Who notices?
   - "Written as a plain string (the shell form ...)": if the shell form is this dangerous, why does Docker offer it, and why would anyone use it?
5. MISCONCEPTION: that a container which exceeds its memory limit is killed at once and cleanly (the page says it first slows by swapping, and the killer may take a process other than the main one, leaving the container up).
6. FOLLOW: 4

## 8 Graceful shutdown

1. LOST AT: main line: "The new message at 1.3 s got a reset connection: uvicorn had already closed its listening socket ... (A reset rather than a refusal: Advanced, A6.)" Together with the table's "a reset connection" vs "Connection refused", the page relies on a difference between a TCP reset and a refusal that I do not know and that the main line sends to the Advanced tab. From the client's side, I cannot tell whether these are the same failure.
2. UNEXPLAINED: "reset connection" vs "Connection refused"; "deploy" (assumed); "clean-up" / "shutdown hook" (what runs there: "close pools and flush logs" only in the interview box); "Kubernetes" in the aside before its AT SCALE definition; "Debian's dash"; "readiness check" (explained in the interview box); "rolling deploys" (forward ref); "resume or retry story" (what resuming a stream means is not said).
3. EXPLAIN BACK: Graceful shutdown means that on SIGTERM a server stops accepting new connections, lets requests in flight finish, cleans up and exits; SIGKILL cannot be handled and ends it at once, and docker stop sends SIGTERM, waits 10 s, then SIGKILL. With uvicorn as PID 1, four 2.5 s replies finished and it exited 0; with 20 s replies Docker's 10 s ran out and SIGKILL cut them (exit 137, 128 + 9); with a 5 s drain bound uvicorn cancelled the replies itself and exited 0. With a shell as PID 1 uvicorn never got the signal, even answered a new message, and was killed at 11 s. So: make the server PID 1, bound the drain below the platform's deadline, and decide what gets cut.
4. QUESTIONS:
   - "After 5 s uvicorn stopped waiting, cancelled the replies (about 633 tokens each)": what did the user see, and what happened to the spent credit and the half reply (v1 stores the assistant message only after the stream ends)?
   - "a deploy first stops sending the copy traffic, then drains it": if the load balancer already stopped sending traffic, why did the new message at 1.3 s reach the server at all in the run? Is the run simulating a deploy done wrong?
   - "uvicorn had already closed its listening socket": why close it rather than keep accepting and answer new requests with 503 so the client knows to retry elsewhere?
5. MISCONCEPTION: that docker stop (or the platform) waits for requests to finish; it only waits a fixed time, and only the server's own drain knows about requests.
6. FOLLOW: 3

## Summary for later

1. LOST AT: None. Everything recalled was taught above.
2. UNEXPLAINED: "391 to 400 measured when held by steady users" (391 measured; where 400 comes from as "measured" is unclear, it is the rule's figure); "throughput" in the term table (from lesson 0, fine).
3. EXPLAIN BACK: The summary restates the eight ideas with their numbers: routes and the checks before and inside a handler; the holding rule (places ÷ time held); the event loop holding many waits on one thread, limited by its libraries; blocking calls freezing the loop; the GIL and one worker per core for computing; streaming for a sooner first token at the same total; containers with layers, limits and PID 1; graceful shutdown bounded below the platform's deadline. The puzzle: a server answers many users by never letting one request's waiting hold up the others, and computes on as many cores as it has processes.
4. QUESTIONS:
   - "two workers or two containers each have their own copy": once the data is in Postgres, does every worker need its own database connections, and does the holding rule apply to those too? (Lesson 2 is promised.)
   - "Which concurrency: Waiting: an event loop": given section 3's httpx result, is the rule "an event loop, with a client library that copes with many requests in flight"?
5. MISCONCEPTION: that the event loop alone solves concurrency for the app (the summary's one caveat about httpx is easy to miss).
6. FOLLOW: 5

## The three places most likely to make a newcomer give up

1. Section 4, the health-check paragraph: "the loop cannot even read the next one" followed by "waits behind every request the loop has already read but not yet run", which reads as a contradiction until the closed aside on passes is opened; plus the unexplained "50.2" finished a second against 50 offered.
2. Section 3, the httpx result: the main line says the loop finished fewer requests than threads with the app's own client and gives no reason; the aside measures it but never explains why a connection pool slows down, which leaves the lesson's central answer (and the claim that v1 "can stream many replies at once") in doubt.
3. Section 8, the six-variant table: reset connection vs Connection refused (sent to Advanced), exit codes 0, 137 and (in a box) 143, and a bounded drain that exits 0 after cutting every reply; a lot of new signal and TCP vocabulary at the end of a long lesson.

## The single change that would help most

In section 3's main line, replace "the loop finished fewer requests than the threads did (the aside below)" with two sentences that say what limited it (httpx's pool handling of many requests in flight, while a different client, aiohttp, kept up at 583 a second) and what that means for the app (the loop's gain depends on the awaited library; how the course's app deals with it, or why it does not matter at the model's real rates). That keeps the lesson's main answer intact and turns a puzzling exception into a rule the reader can use.
