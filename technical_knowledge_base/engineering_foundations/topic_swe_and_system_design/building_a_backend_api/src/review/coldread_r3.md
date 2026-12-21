# Cold read, lesson 1 (text_v3), as the ML-engineer newcomer

Knowledge used: lesson 0's summary (swe0.txt) only.

## Opening ("Where we are", the puzzle, the setup, core ideas)

1. LOST AT: main line, the setup paragraph: "A load generator on two other cores sends requests at random moments (on average 50 a second with random gaps, Poisson arrivals in lesson 5's words) ... (an open-loop generator: it keeps sending on schedule whether or not the answers come back)." Nothing is truly missing (each term is glossed in a clause), but it is one sentence carrying five ideas (random gaps, Poisson, timing from the due moment, requests after the 10 s, open loop) before I know why any of them matters. I re-read it twice. Also "FastAPI on uvicorn" is used here and only explained in section 1.
2. UNEXPLAINED: "FastAPI on uvicorn" (until section 1); "Poisson arrivals" (named for lesson 5, glossed as random gaps, acceptable); "the Advanced tab"; why the event loop finishes "49.0" when 50 are offered (the "finished per second" definition implies it, but I had to work it out).
3. EXPLAIN BACK: The app must serve many users while each message waits seconds on the model. The lab gives a handler a 100 ms wait and offers it 50 requests a second for 10 s. Written one way it finishes 10 a second and the slowest requests wait 39 s; written another way it keeps up with every request near 100 ms. The work per request is the same, so the difference is in how the server holds requests, which the lesson will explain over eight ideas.
4. QUESTIONS:
   - "written another way, on the same cores, it finishes every request it gets" : how can the same code with the same cores be 5 times faster; is it using more threads, more cores, or something else? (Answered later; the hook works.)
   - "times each one from the moment it was due to be sent until its answer arrives" : why not from when it was actually sent? (The reason, "so a server that falls behind cannot hide it", is given; fine, but a newcomer does not know what "hiding" would look like.)
   - "the median of three repeats" : how far apart were the repeats? (Deferred to Advanced.)
5. MISCONCEPTION: that the 39.2 s means each request is slow to process, rather than that it waited in a line.
6. FOLLOW: 4

## Figure: "The app in this lesson"

Clear: v1 keeps data in dictionaries, lesson 2 moves it to Postgres, the wall is one request at a time. No issues.

## 1. Routes and handlers

1. LOST AT: main line, "You start the app with uvicorn app:app, and the running program is a server in lesson 0's sense". The "app:app" syntax (module name, then the variable inside it) is not explained, and the split of roles between FastAPI (framework) and uvicorn (server) is given in one sentence each: I can repeat it but could not say where one stops and the other starts (which one runs my handler? which one has the event loop?). Minor; section 2 answers the event-loop part.
2. UNEXPLAINED: "app:app"; "Header(None)" only in effect ("because Header(None) says so"), not how the name authorization maps to the Authorization header; "HTTPException"; "Field(... ge=1, le=4096)" (ge/le guessable as >= and <=); "FastAPI's router" (named in the errors paragraph, defined only in the figure caption after); "405", "429", "408" (each glossed briefly, fine); "OAuth" (pointer only); "revoked"; in the aside, "hmac.compare_digest" (why not ==?), "non-ASCII"; in AT SCALE "live mode" and "test sandbox"; "environment variable" (known to me from ML work).
3. EXPLAIN BACK: An API is the set of requests a service accepts; a route pairs a method and path with a handler function, declared in FastAPI with a decorator, and uvicorn is the program that owns the port and moves the bytes. Before the handler runs, FastAPI checks the body against a pydantic model and answers 422 if it does not fit, with limits on lengths so nobody can send huge or costly input. Inside the handler, the token (user id plus an HMAC only the server can make) authenticates the caller (401 if missing or forged), then authorization checks the object belongs to them (404, same as not existing, so nobody can probe), then the business rule (402 no credits). OWASP ranks a missing ownership check as the top API risk; a valid token proves who you are, not what you may touch.
4. QUESTIONS:
   - "a conversation that is not yours, 404": why not a code that says "forbidden"? The reason (no probing) is given, but is there a code for "you may not" and when would one use it?
   - "The limits matter as much as the types: an unlimited content field is how one request sends you 2 GB": does max_length=8000 stop the server from receiving the 2 GB, or only from passing it to the handler after it has been read into memory?
   - "A 4xx says the request itself was the problem, so most of them fail again if sent unchanged": is 402 one of them? After the user buys credits the same request would succeed.
   - "v1's need_user still looks the user up": if every request looks the user up anyway, what did the HMAC buy over a random token stored in a table?
5. MISCONCEPTION: that authentication and authorization are done by the framework once, like validation, rather than by code the developer must call in every handler that takes an id.
6. FOLLOW: 4

## Figures: one request through v1; how the server is built

The stage diagram is clear. "How the server is built" uses "the pool (at most 40 at once)" and "the loop" before section 2 and 3 define them (lesson 0's glossary gives event loop; the pool is new). Fine since the section's list walks through it.

## 2. Concurrency: holding many requests at once

1. LOST AT: main line, "uvicorn is one process with one event loop (section 3), which reads every request from its sockets and writes every answer back." Then "A plain def handler is handed to one of at most 40 threads". I had to hold a model I did not yet have: a loop on one thread plus a separate pool of threads, in the same process. Lesson 0's glossary line for event loop got me through, but "where does the queued request sit" ("as an open connection the loop has already read") stayed fuzzy: has the request been read and parsed, or is it a connection not yet read?
2. UNEXPLAINED: "AnyIO" (named only as "the library under FastAPI"); "places" (an informal unit, understood from use); "a slot in a model server's batch" (I know batching from training, guessable); in the aside "ulimit -n", "asyncio", "traceback", "compose file", "load shedding" (pointer to lesson 11); in sources "cpuset", "aiohttp".
3. EXPLAIN BACK: A server is concurrent when it holds several requests in progress at once, not necessarily computing at the same instant. FastAPI runs a plain def handler on a pool of up to 40 threads, and a waiting thread uses no CPU. With a pool of one, each request holds the thread 100 ms, so at most 10 finish a second; at 50 offered, the line grows by 40 a second without end. The holding rule: at most places ÷ seconds each holds one; 40 threads give 400 a second, so 50 a second is easy but 600 a second gives 393 finished and a growing line.
4. QUESTIONS:
   - "the limit of 40 is AnyIO's": why 40? If 40 threads give 400 a second, why not set 4,000? (Section 3's aside answers partly, but here the reason for the default is not given.)
   - "The extra 1 to 3 ms over the 100 ms of waiting is the server's own work per request ... plus the network": lesson 0 said one whole read took 0.44 ms. Why is the overhead here 2 to 7 times that?
   - "they wait in line inside uvicorn": is that line bounded? What happens to memory, or to the client, if the load lasts an hour? (The open-file aside hints; the main line does not say.)
5. MISCONCEPTION: that 40 threads means 40 handlers computing at once on the cores (the lesson corrects it only in section 5).
6. FOLLOW: 4

## 3. The event loop: async and await

1. LOST AT: main line, "The loop pays off only if what each handler awaits also copes with many requests at once: with the app's real HTTP client, httpx, calling the model stub ..., the loop finished fewer requests than the threads did (the aside below)." Right after "One thread held about 60 waiting requests at a time without effort", the main line tells me the app's real setup does worse than threads and sends the reason to a closed aside. "Copes with many requests at once" is not explained in the main line; I could not say what a client library does that would make it not cope.
2. UNEXPLAINED: "copes with many requests at once" (for a client library); "the operating system watches the timers and network connections and tells the loop which one is ready" (how, not explained; fine at this level); in the asides "stack", "address space", "locks", "connection limit" of an HTTP client, "aiohttp"; in AT SCALE "proxy" (nginx is "the web server and proxy": proxy not defined).
3. EXPLAIN BACK: An event loop is one thread that runs many async def handlers (coroutines) by turns; at each await the handler gives the thread back and the loop runs another that is ready. A waiting coroutine costs a little memory and no CPU, so the loop has no fixed number of places; at 600 a second it finished 593 with a p99 near 102 ms, where threads gave 393. Its limit becomes the CPU each request needs between waits, since only one piece of Python runs at a time. Unlike CUDA launches, nothing computes in the background: the waits overlap. It only helps if the awaited library also handles many calls at once.
4. QUESTIONS:
   - "with the app's real HTTP client, httpx, ... the loop finished fewer requests than the threads did": so does the app's own message handler have this problem in production? Lesson 0 measured v3 with httpx; is v3 limited to about 100 messages a second?
   - "One thread held about 60 waiting requests at a time without effort": what is the ceiling, 10,000? 1 million? What runs out first (memory, open files from section 2's aside)?
   - "At each await the handler hands the thread back": does writing await in front of any call do this, or only for certain functions? (Section 4 answers.)
5. MISCONCEPTION: that declaring a handler async def is what makes it non-blocking (section 4 corrects it).
6. FOLLOW: 4

## 4. Blocking the event loop

1. LOST AT: main line, "In production this is how a whole fleet fails its health checks while its CPUs are nearly idle." What sends health checks, what happens when one fails (is the copy removed, restarted?) and "fleet" are not explained. The health check was introduced as just "an async def route that does no work at all", so I see the numbers but not why failing it is a disaster.
2. UNEXPLAINED: "health check" (its purpose and who calls it); "fleet"; "/healthz"; in the aside "task queued on the loop"; "anyio.to_thread.run_sync" (explained by effect, fine); "asyncpg" (named); FastAPI's quote "path operation functions" (FastAPI's term for handler, never introduced); "the worst of the three" (which three: I inferred the table's three rows); the table says the slowest check was 6,937 ms while the text says "the slowest in any repeat 13.2 s" (the table is repeat 1? the median? not said in the table).
3. EXPLAIN BACK: A blocking call waits without handing the thread back (time.sleep, requests, a sync database driver, a big file, a long computation). Inside async def it freezes the whole loop: the same server fell back to 10 a second, exactly the one-thread server, and even a no-work health check waited seconds behind the queue of requests the loop had read. In the one-thread server the loop stays free, so health checks are answered at once. The fix is a plain def, handing the one call to a thread (which brings back the 40-place limit), or a library built for the loop.
4. QUESTIONS:
   - "The code still says async def, and nothing warns": is there a way to find out before production which of my libraries block? (The interview box gives debug mode for after the fact.)
   - "or a long computation": how long is long? The hmac in need_user and json.loads of a normal body also run without await; at what size does it matter? (Section 5's check answers it with arithmetic, but not here.)
   - "It borrows from the same pool of 40 threads, so at 600 a second it falls behind": then why not raise the pool for to_thread calls?
5. MISCONCEPTION: that only network and sleep calls block, not ordinary CPU work such as parsing (the check says otherwise, but only in a closed aside).
6. FOLLOW: 4

## 5. Worker processes and the GIL

1. LOST AT: main line, "(A socket setting that uvicorn's multi-worker mode leaves off adds about 40 ms to every reply; the lab sets it, and the aside below explains it.)" It interrupts the main result with an unexplained defect I must take on faith. The next lost point is "Fewer than 40, because the work did not spread evenly: the load generator reuses a few connections, each connection stays with the worker that accepted it, so a worker's share follows its connections, and the busiest worker sets when the run ends": understandable after two reads, but it is a measurement artefact explained in the main line while the main claim (workers multiply what one process does) is simple.
2. UNEXPLAINED: "listening port" shared by processes (how several processes share one port is not said; "listening socket" is only defined in section 8); "a little more under load, when the network part of one request overlaps the computing of the next" (on one core, what does the network part run on?); why 40 threads have a worse p99 (235 ms) than the loop (170 ms); "Kubernetes" in the interview box (defined only in section 8's AT SCALE); "a queue, lesson 7"; in the asides "Nagle's algorithm", "delayed ACK", "TCP_NODELAY", "protocol number is 0", "reference count", "free-threaded build", "PEP 703".
3. EXPLAIN BACK: The GIL lets only one thread of a Python process run Python at a time, so threads help waiting but not computing; worker processes are copies of the server, each with its own memory and loop, sharing a port. With 5.3 ms of pure Python per request, one process finishes about 190 a second whether it uses a loop or 40 threads, while four workers on four cores finish 740; squeezed onto one core they are back to 188. The holding rule applies with cores as places. Workers do not change the kind of work: four one-thread workers still hold only four waiting requests. v1 cannot use workers yet because each would have its own dictionaries.
4. QUESTIONS:
   - "Each worker is a separate process with its own memory": if the app held something large in memory (in my world, a model), four workers means four copies. How is that handled? Is that why the model runs in a separate server?
   - "work that computes in Python: more processes ... one per core": real handlers both wait (2.5 s on the model) and compute (2 ms). Do I then run workers each with an event loop? (The check aside answers this with numbers; the main line rule list does not combine them.)
   - "(NumPy's big array operations, PyTorch's kernels)" release the GIL (aside): so would threads be enough for a handler that runs a small torch model on CPU?
5. MISCONCEPTION: that worker processes share memory the way threads do (the warning addresses it, but an ML engineer used to DataLoader workers or shared tensors will assume shared state).
6. FOLLOW: 4

## 6. Streaming responses

1. LOST AT: main line, the code: "async for line in r.aiter_lines():". The snippet starts mid-function, deeply indented; r (the streamed httpx response) is never shown being created, and "async for" and an async generator (a generator whose loop awaits) are not explained; section 3 taught await, not async for. I followed the intent from the prose, not the code.
2. UNEXPLAINED: "r", "aiter_lines", "async for", "StreamingResponse" (named, effect clear), "event: done" (an event with a name: the SSE definition only showed data: lines); "OpenAI's streaming format" (described, fine); in the aside "proxy" and "buffers responses"; "the response's status line" (lesson 0 gave status code; the "status line" is new but guessable).
3. EXPLAIN BACK: A streaming response sends its body in pieces over the one open connection as they are made; for model replies the usual format is SSE, a text/event-stream of "data:" lines separated by blank lines. v1's message handler reads the stub's OpenAI-style events, takes each text piece, and passes it on in its own small event, ending with event: done and the token count. Measured, the first token arrives after 41.8 ms instead of nothing for 2,520 ms, with the same total. Each open stream is a coroutine waiting at an await, so one process can hold many streams; with threads it would be 40.
4. QUESTIONS:
   - "It spends the credit, stores the message, and returns a StreamingResponse": if the model fails half way or the user closes the tab, is the credit refunded, and is the half reply stored (the append happens only after the loop ends)?
   - "The handler takes out that piece and sends it on in the app's own, smaller event": why not pass the model's events through unchanged?
   - "the usual format is server-sent events": why SSE rather than any other way of sending pieces? Is there an alternative for two-way traffic?
5. MISCONCEPTION: that the 200 status arriving at 0.8 ms means the reply succeeded (the aside covers it, closed by default).
6. FOLLOW: 4

## 7. Containers

1. LOST AT: main line, "installs the exact library versions of a lock file, then copies the code". What makes requirements.txt a "lock file" (versions pinned with hashes) is only clear from the aside on --require-hashes. A smaller stop: "every run in this lesson replaced it with its own command" (how a run replaces CMD is not shown).
2. UNEXPLAINED: "lock file"; "digest" (glossed, fine); how the layer cache decides what to rebuild (the rule is given, not why each layer depends on the one before); "swap", "pages" (I roughly know); "kernel's out-of-memory killer" (known from GPU boxes); "cgroups" (pointer); in the aside "containerd's store", "interface", "-p".
3. EXPLAIN BACK: An image is a read-only package built in layers, one per Dockerfile line; a container is a process on the host's kernel started from it, with its own view of files, processes and network, and limits on cores and memory. The course image pins Python by digest and libraries by hash, then copies the code last so a code change rebuilds only the small code layers. The limits are part of the package: one core means four workers act like one. The program in CMD is PID 1 and alone receives the stop signal; in exec form that is uvicorn, in shell form it is a shell that does not pass the signal on.
4. QUESTIONS:
   - "Started with docker run ... the app answered its first request 381 ms after the command was typed": is that fast or slow, and when does start-up time matter (scaling up, deploys)?
   - "the app's three versions and the stub, one COPY each": why put the stub and all versions in one image rather than one image per program?
   - "the container ends only if that process is the main one": if a worker process is killed for memory, does the container keep running with fewer workers, silently?
5. MISCONCEPTION: that giving the container four cores makes the app use four cores (it does only with workers, section 5).
6. FOLLOW: 4

## 8. Graceful shutdown

1. LOST AT: main line, the table, column "The new message at 1.3 s": "a reset connection" against "Connection refused". The difference is deferred to Advanced A6, and in the main line I could not tell whether the user sees two different errors or the same one.
2. UNEXPLAINED: "reset connection" vs "Connection refused"; "Kubernetes's whole grace period" in the aside (Kubernetes is only introduced in the AT SCALE box after it); "clean-up" and "shutdown hook" (what clean-up v1 runs); "readiness check" (glossed in the interview box); "rolling deploys" (pointer); "dash" (glossed).
3. EXPLAIN BACK: On SIGTERM a graceful server stops accepting connections, lets in-flight requests finish, cleans up and exits; SIGKILL cannot be handled. docker stop sends SIGTERM to PID 1 and SIGKILL after 10 s. Short replies finished and the server exited 0; long replies were cut by SIGKILL at about 11 s (exit 137 = 128 + 9); a 5 s drain bound let uvicorn cut them itself and exit 0 before SIGKILL; with a shell as PID 1 uvicorn never got the signal and kept taking new messages until killed. So the server must be PID 1 (exec form) and its drain bounded below the platform's deadline, and what is longer than the deadline is cut anyway.
4. QUESTIONS:
   - "The new message at 1.3 s got a reset connection": in every graceful row a new message fails. The opening promised to "stop it without dropping a request". Is the new message dropped? (The interview box answers: stop sending traffic first; that is the real answer and sits in a box.)
   - "uvicorn stopped waiting, cancelled the replies": what does the client see when a stream is cancelled, a clean end, an error event, or a cut connection? And is the cut reply stored, the credit kept?
   - "docker stop sends SIGTERM ... waits (10 s by default on Linux)": why 10 s for Docker and 30 s for Kubernetes, and why is the image's 30 s bound chosen if it breaks the rule?
5. MISCONCEPTION: that graceful shutdown alone means no request is lost, when new requests arriving during the drain are refused unless traffic is moved away first.
6. FOLLOW: 4

## Summary for later

Clear and consistent with the sections. Small points: "one process took 600 waits a second" (it finished 593); "Threads give more places (FastAPI's pool: 40)" is fine. The puzzle answer is satisfying. The summary does not mention that the event loop only helps if the awaited library copes (section 3's caveat), which matters because the app's real client was the one that did not.

## The three places most likely to make a newcomer give up

1. Section 5's main line: after a clean result (740 against 192), two measurement detours in the main text, the 40 ms socket setting taken on faith and the uneven spread across workers by connections, plus the Nagle aside, make the simple rule (cores for computing, places for waiting) feel buried under lab defects.
2. Section 3's httpx caveat in the main line: right after "one thread held 60 waiting requests without effort", the reader learns the app's real client made the loop worse than threads, with the reason closed away. It undercuts the section's lesson and leaves the doubt whether the app itself works.
3. The opening setup paragraph and section 2's construction list: Poisson, open loop, timing from the due moment, finished-per-second definition, then process, thread, socket, loop, pool and queued connections, all before the first result. Dense for someone who has never seen a server's insides.

## The single change that would help most

Keep the main line to the idea and its clean measurement, and move every lab artefact (the 40 ms socket setting, the uneven spread across workers, httpx's pool) into the asides or Advanced, leaving one plain sentence in the main line for the transferable rule ("the loop is only as concurrent as the library it awaits; load-test the client side") with a one-clause reason. Second, give the health check one clause saying who sends it and what happens when it fails, since section 4's stakes rest on it.
