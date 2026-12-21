# Cold read, lesson 1 (text_v2), as a newcomer learner

Reader: ML engineer (PyTorch, transformers, has served a model once behind a script), never built a backend; knows only the lesson 0 summary (swe0.txt).

---

## Where we are (intro, puzzle table, setup, objectives)

1. LOST AT: None that stops me. Nearest stumble (main line): "A small lab version of the app's server (FastAPI on uvicorn, the app's own framework and versions, run by Docker) on four CPU cores reserved for it". FastAPI and uvicorn are only named here, defined in section 1; I can guess "a web framework", so I go on.
2. UNEXPLAINED: "FastAPI on uvicorn" (until section 1); "Poisson arrivals in lesson 5's words" (lesson 5 not read yet; "random gaps" carries it, so harmless); "the Advanced tab"; "49.0" finished a second when 50 were offered (why not 50?).
3. EXPLAIN BACK: Lesson 0 traced one message at a time; a real product has many users at once while each message waits seconds on the model. The lesson's test is a handler that just waits 100 ms, sent 50 requests a second at random moments for 10 s. Written one way the server finishes 10 a second and the p99 is 39.2 s; written as an event loop it finishes 49.0 a second at a p99 of 103.5 ms, with the same work per request. The load generator times each request from when it was due, so a server that falls behind cannot hide it.
4. QUESTIONS:
   - "Event loop ... 49.0" finished per second at 50 offered: is the missing 1 a second lost requests, or an artefact of random arrivals and of dividing by the time until the last answer?
   - "1 request in 100 waits longer than 39.2 s": the run lasts 10 s; how can a request wait 39 s, and would it keep growing in a longer run?
   - "on the same cores": does the number of cores matter at all for this puzzle?
5. MISCONCEPTION: that the one-at-a-time server is slow because its handler is slow, rather than because it holds only one request at a time.
6. FOLLOW: 4

## Figure: The app in this lesson

1. LOST AT: None.
2. UNEXPLAINED: None (the "mark on the arrow" is stated as this lesson's wall).
3. EXPLAIN BACK: This lesson's app, v1, is lesson 0's app without Postgres: its data lives in Python dictionaries. The wall it meets is a server that answers one request at a time. Lesson 2 moves the data into Postgres.
4. QUESTIONS:
   - "keeps its data in Python dictionaries": what happens to the data when the program restarts? (answered only at the very end of the lesson)
   - Is v1 what a real service would ever run, or only a teaching step?
5. MISCONCEPTION: none likely.
6. FOLLOW: 5

## 1 Routes and handlers

1. LOST AT (main line, minor): "Below FastAPI sits uvicorn, the web server: the program that owns the network port, reads the bytes of each request and writes the bytes of each response." "Network port" is never defined (lesson 0's summary has DNS, TCP and TLS, not ports). I can guess it is a number that identifies the program on the machine, but it comes back in sections 5, 7 and 8 ("listening port", "Docker's forwarded port", "nothing listens on that port"). Also the first code block is `async def read_messages(...)` with no word about `async` until section 3.
2. UNEXPLAINED: "network port"; "async def" in the first code sample; "decorator" (I know it from Python, fine); "ge=1, le=100" (I guess greater-or-equal and less-or-equal, never said); "need_user" (said later in the paragraph, fine); "HTTPException"; "hexdigest()[:24]" (why 24 characters?); "hmac.compare_digest" (why not ==?); "non-ASCII"; "environment variable" (fine as a Python user); "OWASP" (only as "the list"); "Stripe", "live mode", "test sandbox"; "Auth owns tokens, keys and OAuth" ("OAuth" undefined, pointer only). Figure "One request through v1": none.
3. EXPLAIN BACK: An API is the set of requests a service accepts and the answers it gives; a route pairs one method and path with a handler, in FastAPI a decorator on a Python function, with uvicorn underneath owning the network. Before the handler runs, FastAPI's router rejects unknown paths (404) and methods (405) and pydantic validates the body against declared types and limits (422). The handler then checks the token, an id plus an HMAC computed with a server secret (401 if missing or forged), checks that the object belongs to the caller (404, the same as "does not exist", so nobody can probe), and applies the rules (402 when out of credits). Each kind of failure has its own status code so the client knows whether a retry can help, and the most common API break-in is skipping the ownership check.
4. QUESTIONS:
   - "makes Python's hmac.compare_digest raise an error": why use compare_digest at all instead of ==, if it brings this pitfall?
   - "validation runs before the handler" (the check aside): so a caller with no token at all still learns from 422s what a valid body looks like; is checking the shape before the identity the right order?
   - "v1's token ... never expires and cannot be revoked" (pointer to Advanced): if a token leaks, what can I do short of changing the secret, and what does changing the secret do to every user?
5. MISCONCEPTION: that the token is encrypted or hides something. It carries the user id in plain text ("1.204aa..."); the HMAC only makes it unforgeable. A newcomer may also think the HMAC "fingerprint" can be reversed to get the secret.
6. FOLLOW: 4

## 2 Concurrency: holding many requests at once

1. LOST AT (main line): "A request that finds all 40 busy waits on the loop for one to come free." The paragraph before it introduces, in one breath, thread, process, event loop ("section 3's subject"), thread pool and AnyIO. I do not yet know what "waiting on the loop" means physically, and the next paragraph says the excess "wait in line inside uvicorn": where is that line, in memory, in the operating system, and is it bounded? (Partly answered by the open-file aside: each waiting request is an open connection.)
2. UNEXPLAINED: "WAIT", "out(t0, "def")" in the code (guessable); "AnyIO"; "waits on the loop"; "in line inside uvicorn"; "a slot in a model server's batch" (I know batching from training, fine); in the aside "ulimit -n", "compose file", the run names "conc, cpu, thrcap, nagle", "load shedding"; in the interview box "downstream service", "instance"; figure "hatched" vs "solid" (explained in the caption, fine).
3. EXPLAIN BACK: A server is concurrent when several requests are in progress at once, overlapping in time without necessarily running at the same instant. FastAPI runs a plain def handler on a thread from a pool of at most 40; with the pool set to one thread, each 100 ms request holds the only place, so at most 10 a second finish and the other 40 a second form a line that grows for as long as the load lasts. The holding rule: most requests finished per second = places ÷ seconds each request holds a place, which is Little's law turned around and applies to threads, database connections or batch slots. With 40 threads, 50 a second is easy (p99 102.8 ms); the cap is 400 a second, and at 600 offered the server finished 393 and the p99 grew to 5.2 s.
4. QUESTIONS:
   - "at most 40 running handlers at once unless you change the limit": why 40, and why not just set it to 10,000?
   - "a thread that is waiting (sleeping, or waiting for the network) uses no CPU at all": how does the operating system know to wake it at the right time?
   - "the other 200 a second joined the line": does that line ever end on its own (timeouts, clients giving up), or does it grow until the machine runs out of something, as the open-file aside suggests?
5. MISCONCEPTION: reading "forty threads: 400 per second" as what the server does rather than a ceiling, or thinking 40 threads need 40 cores. The "needs more CPU" box helps, but "places" vs "cores" is not separated until section 5.
6. FOLLOW: 3

## 3 The event loop: async and await

1. LOST AT (main line): "A caution before trusting that everywhere: when each request made a real call to the model stub through the app's HTTP client, httpx, the loop finished far fewer than the threads did, 97.3 a second against 385 (the aside below says why)." "Model stub" is not defined until section 6, and the result contradicts the section's message just after it was made; the reason ("httpx's connection pool slowing down") is in the aside but itself unexplained.
2. UNEXPLAINED: "model stub" (defined only in section 6); "awaits the model's reply line by line" (lines become clear only with SSE in section 6); in the threads aside "stack", "address space", "locks"; in the model-call aside "one shared async client with no connection limit", "a blocking client per thread", why httpx's pool slows down, "aiohttp" (named as the generator's library in section 2's sources only); "nginx ... proxy" ("proxy" undefined).
3. EXPLAIN BACK: An event loop is one thread that runs many async def handlers (coroutines) by turns; at each await a handler hands the thread back and the loop runs another that is ready. The same 100 ms wait written with await asyncio.sleep matched 40 threads at 50 a second and at 600 a second finished 593 with a p99 of 102.3 ms, holding about 60 waiting requests on one thread. A waiting coroutine costs a little memory and no CPU, so the limit moves from places to the CPU each request needs between its waits. It is like launching CUDA kernels, except nothing computes in the background: the waits overlap, and the operating system tells the loop which one is ready.
4. QUESTIONS:
   - "the loop finished far fewer than the threads did, 97.3 a second against 385": v1's message handler uses httpx; does that mean the real app tops out near 100 messages a second, and what does the course do about it?
   - "the operating system watches the timers and network connections and tells the loop which one is ready": how, and is that the same mechanism that wakes a sleeping thread?
   - "only one piece of Python runs on the loop at any instant": if one handler raises an exception, or loops forever, what happens to all the others?
5. MISCONCEPTION: that writing async def is what makes code non-blocking (rather than awaiting a library made for the loop). Section 4 corrects it, but at this point the reader has only seen async def and await together.
6. FOLLOW: 4

## 4 Blocking the event loop

1. LOST AT (main line): "Why that many, reasoned from how the loop works rather than measured: the loop reads the network only between handlers, and each time it does, it picks up every request whose bytes have arrived meanwhile, the health check among them, and runs their handlers in turn; ..." I cannot reconstruct why the answer is about 4 and not hundreds, given that section 2 told me the line grows by 40 a second; and the table's slowest check, 6,937 ms, is about 70 sleeping requests, not 4. The "reasoned, not measured" label makes me unsure what to believe.
2. UNEXPLAINED: "a query through a database driver without await" ("database driver"); "run probe"; "on its own connection" (why that matters); "fleet"; "anyio.to_thread.run_sync" (readable); "asyncpg"; FastAPI's quote "path operation functions" (FastAPI's own word for a handler, never given); "the worst of the three" (which three: guessable as def, async with await, async with a blocking call); "asyncio debug mode"; figure "Log scale", "repeat 1".
3. EXPLAIN BACK: A blocking call waits without handing the thread back (time.sleep, requests, a driver without await, a big file read, long computation); inside async def it stops the whole loop. Changing one line to time.sleep gave exactly the one-at-a-time server: 10.0 a second, p99 39.3 s. Worse, a trivial health check, answered in 0.5 ms by the one-thread def server (whose loop stayed free), took 402.7 ms at the median and up to 6.9 s, so a fleet can fail health checks with idle CPUs. The fix is a plain def handler, handing only the blocking call to a thread (which brings back the 40-place limit), or an async library.
4. QUESTIONS:
   - "In the one-at-a-time server ... the loop itself is free, so the health check is answered at once": is that because /healthz is async def and never needs the one thread? So routes on the same server can be limited by different things?
   - "await anyio.to_thread.run_sync(time.sleep, WAIT) ... It borrows from the same pool of 40 threads": what then is the advantage over simply writing def?
   - "Python's asyncio debug mode logs every step of the loop that runs longer than 100 ms": can I find blocking calls before production, and is debug mode safe to leave on?
5. MISCONCEPTION: that a blocking call only slows its own endpoint (the "slow route" is slow, others fine). The health-check table corrects it if the reader gets through the paragraph after it.
6. FOLLOW: 3

## 5 Worker processes and the GIL

1. LOST AT (main line): "run with --workers, uvicorn 0.37 leaves out a socket setting it makes in one process, TCP_NODELAY, and every answer then waits about 40 ms for nothing (the aside below)." "Socket" has never been defined, and this lab fault sits in the middle of the section's main result (4 workers, 740 a second). The aside explains it (Nagle, delayed ACK), but at a depth I cannot follow ("its protocol number is 0", "asyncio's check skips it").
2. UNEXPLAINED: "listening port" / "share one listening port" (port, and listening socket until section 8); "socket", "socket setting"; "each connection stays with the worker that accepted it" (relies on the generator reusing a few connections, never said how many); in the aside "unacknowledged", "delayed ACK", "socket option", "protocol number is 0"; in the GIL aside "reference count"; "Kubernetes" in the interview box (explained only in section 8); "a queue, lesson 7" (job queue from lesson 0's terms, fine).
3. EXPLAIN BACK: A worker process is one of several copies of the server, each with its own memory and event loop, sharing one port; the GIL lets only one thread of a process run Python at a time, so threads help waiting but not Python computing. With 5.3 ms of pure Python per request and 32 steady users, one loop finished 192 a second (one core's worth), 40 threads 183 despite four free cores, four workers on four cores 740, and four workers squeezed onto one core 188. The 167 ms p50 is queueing by Little's law (32 ÷ 192), not slower work. Workers have separate memory, so v1's dictionaries cannot run under --workers; and for waiting work workers only multiply what one process does. The rule: waiting, an event loop; a blocking-only library, a thread; Python computing, one process per core.
4. QUESTIONS:
   - "in Python they do for waiting and for C code that releases the GIL": so if my handler runs a PyTorch forward pass, do threads help after all, and how would I know whether a given library releases the GIL?
   - "Forty threads do no better (183)": why slightly worse than the loop (183 against 192), and why the much wider p99 (235 against 170 ms)?
   - "the operating system hands each new connection to one of them": how does it choose, and why can one worker end up with 154 of 494 requests?
5. MISCONCEPTION: over-generalising "threads do not use all cores in Python" to "threads are useless for model inference in Python", which the GIL aside says is false for C libraries like PyTorch; the main line does not say it.
6. FOLLOW: 3

## 6 Streaming responses

1. LOST AT (main line): "The connection alone is not the answer: v3 (...), which makes its client once and reuses it, measured a first token of 41.2 ms in lesson 0, with a database transaction in front." I have to work out the argument myself: v3 reuses its client but pays a database transaction and lands at 41.2 ms; v1 pays a new connection but no transaction and lands at 41.8 ms; so the two costs are about the same size? The conclusion is left implicit, and the paragraph ends on "not measured".
2. UNEXPLAINED: "a response of type text/event-stream" (Content-Type header not named); "r" in "r.aiter_lines()" (the stub's streamed response, guessable); "StreamingResponse"; "status line"; "OpenAI's streaming format" (readable from the description); the captured output shows the events run together on one line with no blank lines, while the text says each event is followed by a blank line (a figure element that contradicts the definition); in the aside "a proxy ... that buffers responses".
3. EXPLAIN BACK: A streaming response sends the body in pieces as they are made; for model replies the usual format is SSE, lines "data: ..." each followed by a blank line. v1's handler reads the stub's OpenAI-style stream, takes each piece of text, sends it on as its own small event, stores the whole reply and ends with "event: done". Measured: headers at 0.8 ms, first token at 41.8 ms, last at 2,522 ms, against nothing for 2,520 ms then everything when unstreamed: the same total, a first word 60 times sooner. Streams need the event loop, because each open stream waits 2.5 s at an await; with threads only 40 could stream at once.
4. QUESTIONS:
   - "v1 opens a new HTTP client and connection to the stub for every message": if that is a cost, why does v1 do it?
   - "a client that closes the tab should make the app stop the model call": in v1, does it? And is the credit already spent refunded when a stream fails half way?
   - "over the one open connection": what if the client reads more slowly than the model produces tokens?
5. MISCONCEPTION: that streaming sends one HTTP response per token (the captured events printed back to back encourage it), rather than one response whose body arrives in pieces.
6. FOLLOW: 4

## 7 Containers

1. LOST AT (main line): "(docker image ls showed 256 MB: on this machine Docker keeps images in containerd's store and counts the unpacked layers plus the compressed copy it downloaded or built, 60.2 MB.)" A detour I cannot evaluate ("containerd's store"), in a paragraph already carrying the Dockerfile, digests, hashes, network interfaces and layer sizes. Earlier in the same paragraph, "--host 0.0.0.0 makes uvicorn listen on every network interface of the container" needs "network interface" and "Docker's forwarded port", explained only in section 8.
2. UNEXPLAINED: Dockerfile instructions "WORKDIR", "ENV PYTHONUNBUFFERED=1", "EXPOSE 8000" (FROM, RUN, COPY and CMD are described); "lock file"; "network interface", "127.0.0.1"; "Docker's forwarded port"; "Debian"; "containerd"; "the cache" (the build cache, guessable); "kernel"; "swap", "pages move to disk"; "out-of-memory killer"; "cgroups" (pointer only); "signal" and "the signal Docker sends" (signals are defined only in section 8); "shell".
3. EXPLAIN BACK: A container is a program packaged with its files, Python and libraries, started by Docker in an isolated view of the machine with CPU and memory limits; it starts from an image built in read-only layers, one per Dockerfile instruction. The course image pins its base by digest, installs libraries with checked hashes, and copies the code last so a code change rebuilds only the thin code layers (148 kB on 61.5 MB of libraries). v1 started in about 381 ms and idled at 31 MiB; a container is a process on the host's kernel, not a virtual machine, which is why it starts fast and why --cpuset-cpus names real cores. The program in CMD becomes PID 1 and alone receives the stop signal, so CMD must be the exec form; a shell in front does not pass the signal on.
4. QUESTIONS:
   - "--memory, 1 GiB": with --workers 4, is that 1 GiB shared by all four processes, and which one does the out-of-memory killer pick?
   - "pinned by its digest (a hash of its content, so the same bytes every time)": why not just use the tag python:3.12-slim; what goes wrong otherwise?
   - "COPY app/v1_memory ... v2_postgres ... v3/chatapp": why ship all three versions in one image?
5. MISCONCEPTION: that limiting a container to four cores lets one Python process use four cores; it only allows it, and section 5 says one process still computes on one core.
6. FOLLOW: 3

## 8 Graceful shutdown

1. LOST AT: None that stops me. Nearest (main line): "Between the client and the container sits Docker's port forwarding, which accepts on the host's port and opens its own connection into the container. Why this one was a reset was not tested (a guess in Advanced, A6)." I follow the refused/reset distinction, but the paragraph then leaves the question it raised open. Also the table uses "Bounded drain", "a reset connection" and exit code 137 before they are explained (the step texts below explain them).
2. UNEXPLAINED: "deploy" (described as replacing every copy, fine); "the platform's deadline" (Docker's 10 s, Kubernetes's 30 s, fine); "dash"; "readiness check" (given in the box); "shutdown hook", "flush logs"; "Rolling deploys"; "clean up finished child processes" (zombie processes, not named).
3. EXPLAIN BACK: Graceful shutdown: on SIGTERM a server stops accepting, lets in-flight requests finish, cleans up and exits; SIGKILL cannot be handled. docker stop sends SIGTERM to PID 1, waits 10 s, then SIGKILL. With uvicorn as PID 1 short replies all finished and it exited 0; long replies were cut at about 11 s by SIGKILL (137 = 128 + 9); a 5 s bounded drain cut them earlier but exited 0 after its clean-up. A shell as PID 1 swallowed the signal, so uvicorn kept serving new messages until SIGKILL. The rules: the server must be the process that gets the signal (exec form, or exec in a script), its drain must be bounded below the platform's grace period, and work longer than the deadline is cut either way.
4. QUESTIONS:
   - "The drain must be bounded below the platform's deadline": the course's own Dockerfile (section 7) sets --timeout-graceful-shutdown 30, while docker stop waits 10 s and Kubernetes 30 s; is the course image breaking its own rule?
   - "The SIGTERM went to the shell, which ignored it and did not pass it on": why does a shell ignore SIGTERM as PID 1, when Ctrl-C in a terminal stops things fine?
   - "cancelled the replies (about 633 tokens each)": what does the client actually see, an error event as section 6's aside asks, or a stream that simply ends? And are those half replies stored and charged?
5. MISCONCEPTION: that "graceful" means no reply is ever cut. The bounded drain exits 0 and is called graceful while cutting every reply at 633 tokens.
6. FOLLOW: 4

## Summary for later

1. LOST AT: None.
2. UNEXPLAINED: "ASGI", "middleware, dependencies" (only in the Advanced tab pointer); "path and query parameters" (path parameter only shown implicitly with {cid}).
3. EXPLAIN BACK: A server answers many users by never letting one request's waiting hold up the others: it waits for many at once (threads or an event loop) and computes on as many cores as it has processes. The holding rule caps throughput at places ÷ time held; one blocking call on the loop brings a server back to one at a time; streaming moves the first word forward but not the last; containers package the app with limits, and CMD's program as PID 1 must drain under a bound when stopped. Next, the data moves into Postgres because dictionaries do not survive restarts or multiple workers.
4. QUESTIONS:
   - "for waiting, workers multiply what one process does": for the real app, which matters more in practice, the waiting (model calls) or the computing?
   - "40 threads or the event loop: all of them, p99 102.8 and 103.5 ms": if threads give the same latency at normal load, when should I pick threads over the loop in a new service?
5. MISCONCEPTION: that the event loop is always the right answer (the summary's tables favour it; the httpx caveat of section 3 is not carried into the summary).
6. FOLLOW: 5

---

## The three places most likely to make a newcomer give up

1. Section 2, the paragraph beginning "FastAPI runs a plain def handler on a thread": thread, process, event loop, thread pool, AnyIO and "waits on the loop" arrive together, with the event loop used before it is taught, in the section every later one builds on.
2. Section 4, the "about 4 sleeping requests" paragraph: reasoning labelled as not measured, hard to reconstruct, and at odds with the table's 6.9 s slowest check.
3. Section 5's TCP_NODELAY detour in the main line (an undefined "socket setting" in the middle of the main result), closely followed by section 7's Dockerfile and image-size paragraph (containerd, network interfaces, forwarded ports before they are explained).

## The single change that would help most

Rebuild section 2's architecture paragraph as a short sequence before any measurement: (a) a thread and a process in a sentence each; (b) "uvicorn has one part that reads requests off the network and writes answers (the event loop, section 3); a def handler is passed to one of up to 40 threads"; (c) "a request that arrives when all threads are busy stays as an open connection, waiting its turn". Define "port" (and "socket") once there, since sections 5, 7 and 8 rely on it. Runner-up: move the measurement faults (the httpx caveat, TCP_NODELAY, the containerd size note, the 6.7 ms and the reset-vs-refused guess) out of the main lines into their asides, leaving one result per main line.
