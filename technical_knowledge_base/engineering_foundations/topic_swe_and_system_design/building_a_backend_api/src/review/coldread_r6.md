# Cold read, lesson 1 (text_v6), as a newcomer who has read lesson 0's summary only

## Opening (Where we are, the question, the setup, the app in this lesson)

1. LOST AT: None in a way that stops me. The nearest stumble (main line): "A small lab version of the app's server (FastAPI on uvicorn, the app's own framework and versions, run by Docker)": "uvicorn" is not glossed until section 1, so I do not know which of the two is the framework and what the other is. Guessable and resolved in section 1.
2. UNEXPLAINED: "uvicorn" (until section 1); "FastAPI" is glossed only as "the app's own framework"; "Poisson arrivals in lesson 5's words" (glossed as random gaps, fine, but the name is from a lesson I have not read); "the Advanced tab" (I do not know what it holds yet); "v1" in the diagram caption is used before section 1 says it is the app's first version (the caption says "this lesson's version of the app, v1", so it is fine).
3. EXPLAIN BACK: Lesson 0 sent one request at a time; a real product has many users, and each message makes the app wait seconds for the model. The lesson's test is a handler that waits 100 ms, sent 50 requests a second at random moments for 10 s by a generator that keeps sending whether answers come back or not, and times each request from when it was due. Written one way the server finishes 10 a second and the p99 is 39.2 s; written as an event loop it finishes everything at a p99 of 103.5 ms, on the same cores with the same work. In this lesson the app (v1) keeps its data in Python dictionaries, not Postgres.
4. QUESTIONS:
   - "Written one way, the server finishes only 10.0 requests a second ... written another way, on the same cores, it finishes every request it gets": what is the difference between the two ways? (The intended puzzle; answered in sections 2 and 3.)
   - "keeps sending on schedule whether or not the answers come back (an open-loop generator)": is that how real users behave? Lesson 0 used a closed loop; which one tells me the truth about my product?
   - "'Finished per second' is the requests answered divided by the time until the last answer": until the last answer from what start, the first send? (So a server that falls behind gets a lower number because the span stretches; I had to work that out.)
5. MISCONCEPTION: That "one request at a time" is slow because the 100 ms handler is slow, so a faster machine would fix it.
6. FOLLOW: 5

## 1. Routes and handlers

1. LOST AT: None in the main line that forces a lookup. The sentence I had to read three times (main line): "The token is not encrypted: anyone holding it can read the user id; the HMAC only stops anyone from forging a token for another id, which is why it is signed even though the user is looked up anyway: the signature proves the server issued it, so the id in it cannot be swapped for another user's." It is three clauses chained by colons; the point (a signature stops forging, not reading) is there but buried. In an aside: "makes Python's hmac.compare_digest raise an error": compare_digest was never shown (need_user's body is not in the page), so I have to guess it is the comparison inside need_user.
2. UNEXPLAINED:
   - "need_user(authorization)": used in the snippet, its body never shown (its behaviour is described two paragraphs later).
   - "HTTPException": inferable from its use.
   - "hexdigest()[:24]": why the fingerprint is cut to 24 characters.
   - "201 Created": lesson 0's summary listed only 200 (covered by "2xx: it worked").
   - "429", "408": defined in passing; fine.
   - "Stripe ... live mode ... test sandbox": Stripe's terms, not explained.
   - "Auth owns tokens, keys and OAuth": "OAuth" is not explained (a pointer only).
   - "A3" (the Advanced tab's numbering) is not explained.
   - "an environment variable": not explained, but I know it from Python.
3. EXPLAIN BACK: A route pairs a method and path with a handler function; in FastAPI it is a decorator, the handler returns a dict that becomes JSON, and uvicorn is the web server that owns the port and reads and writes the bytes. Before the handler runs, FastAPI validates the body against a pydantic model with types and limits and answers 422 if it does not fit; inside the handler v1 checks the token (401), that the conversation is the caller's (404, the same as for one that does not exist, so nobody can probe), and the credits (402). The token is the user id plus an HMAC of it with a server secret: anyone can read it, nobody can forge one for another id. Status codes tell the client what to do: most 4xx fail again unchanged, a 5xx may work on retry.
4. QUESTIONS:
   - "v1 gives each user an access token when the user is created: the user's id, a dot, and an HMAC of the id": why sign the id instead of handing out a random token and storing it in a dictionary? The page says checking "needs no stored list of tokens", but v1 then looks the user up anyway, so what does the signature buy v1 that a random stored token would not?
   - "FastAPI checks every body against the model before the handler runs": since validation runs before the token check, an anonymous caller with a bad body gets 422, not 401. Does that leak anything, and is that order a choice or fixed by FastAPI?
   - "the exceptions say when to retry (429, too many requests: slow down, then retry ...)": how long should a client wait, and does the server tell it?
5. MISCONCEPTION: That the token is secret content (encrypted), so a leaked token only reveals nothing; the page says the id is readable, but a newcomer may still miss that anyone holding the token is that user forever (it never expires, said only in a pointer to the Advanced tab).
6. FOLLOW: 4

## 2. Concurrency: holding many requests at once

1. LOST AT: Main line, a small stop: "For this first run we set the pool to one thread": how (a setting of AnyIO? of FastAPI? of uvicorn?) is not said; I only need it if I want to repeat the run. Also "A request that finds all 40 busy waits, as an open connection the loop has already read, until a thread is free": "already read" by a loop I have only met as a word from lesson 0; I accept it on faith. In an aside: "(200 ÷ 400 a second = 500.4 ms)": 200 ÷ 400 is exactly 500 ms, so the .4 looks like an error unless the measured throughput (not shown) was used.
2. UNEXPLAINED:
   - "out(t0, "def")" and "WAIT": helper and constant not shown (obvious enough).
   - "Starlette and AnyIO": named as libraries under FastAPI, otherwise unexplained (fine as names).
   - "a slot in a model server's batch": what a model server's batch slot is (I know batching from training, not serving).
   - In asides: "ulimit -n", "Python's asyncio" (not yet introduced: section 3), "traceback", "load shedding, lesson 11", "run thrcap", "conc, cpu, thrcap, nagle" (run names).
   - "500.4 ms" (above).
3. EXPLAIN BACK: A server is concurrent when several requests are in progress at once, overlapping in time. A thread is a line of execution in a process; FastAPI runs plain def handlers on a pool of at most 40 threads, while uvicorn's one event loop reads and writes. The holding rule: a server finishes at most places ÷ seconds each request holds a place, so one thread holding each request 100 ms gives 10 a second, and at 50 offered the line grows without end (p99 39.2 s); 40 threads give 400 a second, so 50 a second is easy (p99 102.8 ms) and 600 a second finishes 393 with the rest queueing. What ran out was places, not CPU.
4. QUESTIONS:
   - "most requests finished per second = places ÷ seconds each request holds a place ... it holds for any resource a request must hold": when a request holds several at once (a thread and a database connection), is the cap the smallest of the per-resource answers?
   - "they wait in line inside uvicorn": is that line unbounded, and where does it live? (The open-file aside answers part: it is bounded by open connections, and lesson 11 refuses the excess.)
   - "at most 40 threads ... the limit of 40 is AnyIO's": why 40, and should I raise it to 400 instead of using an event loop? (Partly answered in section 3's aside on thousands of threads.)
5. MISCONCEPTION: That concurrency means requests run at the same instant on separate cores; the page says they only overlap in time, but a newcomer may still read "40 threads" as "40 things computing in parallel" (section 5 corrects it).
6. FOLLOW: 5

## 3. The event loop: async and await

1. LOST AT: Main line: "The loop is only as concurrent as the library it awaits: with the app's HTTP client, httpx, calling the model stub (the course's stand-in for the model), many calls in flight slowed the client's own bookkeeping, and the loop finished about 100 a second where threads finished 385 (the aside measures it)." What "the client's own bookkeeping" is, and why it grows with calls in flight, is not said in the main line; worse, it reverses the section's result (the loop beat threads; now threads beat the loop by almost 4 times on the app's real call), and I do not know which to believe for the app. The aside gives a "likely cause, not profiled".
2. UNEXPLAINED:
   - "the client's own bookkeeping" (main line).
   - "httpx": named as the app's HTTP client, fine; "aiohttp", "httpcore 1.0.9", "max_connections=None" (aside).
   - "a load test" (aside, glossed).
   - "v3 (the course's complete version of the app)": glossed in the aside.
   - "locks" (aside on threads): not explained.
   - "8 MiB of address space ... of which only the touched part uses real memory": address space versus real memory is not explained (aside).
   - "Operating systems: concurrency", "Python's concurrency page": pointers.
   - "proxy" is glossed; "keep-alive" known from lesson 0.
3. EXPLAIN BACK: A coroutine (an async def function) can pause at each await and hand the thread back, so the event loop, one thread, runs whichever handler is ready. The 100 ms wait written with await asyncio.sleep lets one loop hold about 60 waiting requests at 600 a second with p99 102.3 ms, where 40 threads managed 393. A waiting coroutine costs a little memory and no CPU, so the loop's limit is the CPU used between waits, not a number of places. But the loop is only as good as the library it awaits: with httpx calling the stub it finished about 100 a second against threads' 385. Async does not make one request faster or run handlers in parallel; it lets waits overlap.
4. QUESTIONS:
   - "the loop finished about 100 a second where threads finished 385": so for v1's real model call, should I write the message handler with threads instead? The page keeps v1 async and says v3 needs a load test; it does not say what v1 should do now.
   - "the loop runs whichever other handler is ready to go on": in what order, and can one handler that is ready often starve the others? (Section 4's aside answers the order.)
   - "Mapped to what you know. It is like launching CUDA kernels from PyTorch": when the loop has thousands of waiting coroutines, is there still something like a GPU's limit on outstanding work (memory, sockets, open files), or is it really free? (The open-file aside of section 2 hints at sockets.)
5. MISCONCEPTION: That writing a handler as async def is what makes it non-blocking; the section stresses async def and await together, and a newcomer may think the keyword alone hands the thread back (section 4 corrects it).
6. FOLLOW: 4

## 4. Blocking the event loop: one call that stops every request

1. LOST AT: Main line: "in the first repeat the checks took 101 ms, 1.2 ms, 1.2 ms, 56 ms, 858 ms, 804 ms, 3.7 s, 6.9 s in turn (no blocking handler ran while the second and third waited, by the expert's count; why the loop reached them first so early in the run was not worked out), and the slowest in any repeat 13.2 s." "The expert" has only appeared in closed asides ("the course's expert review"), the parenthetical reports an anomaly the page says it cannot explain, and "the slowest in any repeat 13.2 s" does not match the table's "Health check, slowest: 6,937 ms" unless the table is repeat 1 only, which the table does not say. I would stop here to reconcile numbers rather than learn the idea.
2. UNEXPLAINED:
   - "by the expert's count" (main line; who the expert is).
   - The table: whether its numbers are repeat 1 or medians over repeats. "6,937 ms" matches repeat 1's 6.9 s, but repeat 1's eight checks have a median of about 450 ms, not the table's "402.7 ms".
   - "path operation functions" in the FastAPI quote: FastAPI's name for handlers, not glossed.
   - "the worst of the three": three what (def, async def with await, async def with a blocking call: inferable).
   - "anyio.to_thread.run_sync": glossed by use.
   - "asyncpg": glossed.
   - "asyncio debug mode": glossed by what it does.
   - "uvloop", "tasks", "passes" (aside): uvloop not explained.
3. EXPLAIN BACK: A blocking call waits without handing the thread back (time.sleep, requests, a non-async database driver, a big file, a long computation); inside an async def handler it stops the whole loop. Changing await asyncio.sleep to time.sleep in an async def handler gives exactly the one-at-a-time server: 10 a second, p99 39.3 s. Worse than the one-thread server, a health check that does no work also waits, for seconds, because the loop itself is stuck, while in the one-thread server the loop was free and answered checks in under a millisecond. The fix is a plain def handler, handing just the blocking call to a thread with anyio.to_thread.run_sync (back to 49 a second, but limited by the 40 threads again), or a library made for the loop.
4. QUESTIONS:
   - "The code still says async def, and nothing warns.": how do I know, before production, whether a library call blocks? The interview box gives debug mode after the fact; is there a way to tell from the library?
   - "A blocking call waits without handing the thread back: ... reading a big file, or a long computation": how long must a call be to matter, 1 ms? Debug mode's 100 ms suggests a threshold, but a 5 ms call on every request (section 5's work) blocks too.
   - "after a few failed checks stops sending that copy traffic or restarts it": if the platform restarts a copy whose loop is blocked, does that cut the requests it had in flight (section 8's question), and does the restart help at all?
5. MISCONCEPTION: That FastAPI's 40-thread pool protects an async def handler with a blocking call inside; the pool is only used for plain def handlers (said in section 2), but a newcomer who just learned "FastAPI has 40 threads" may assume it covers every handler.
6. FOLLOW: 3 (the idea is clear; the health-check paragraph's numbers and unexplained anomaly make me stop)

## 5. Worker processes and the GIL: work that computes

1. LOST AT: Main line: "A socket setting that uvicorn's multi-worker mode leaves off added 40 ms to every reply; the lab turns it on; the aside below explains." Which setting, why off, and whether the table's numbers include the 40 ms are left to the aside; in the main line it is a loose fact with no consequence I can use. (Reading on, I infer the table is with the setting on.)
2. UNEXPLAINED:
   - "A socket setting ... added 40 ms" (main line, above).
   - "p50 167 ms" against "one request takes 5.3 ms": the 30 times is explained only in an aside (I can derive it from lesson 0's "users ÷ throughput", so not a block).
   - In asides: "Nagle's algorithm", "delayed ACK", "unacknowledged", "TCP_NODELAY", "protocol number is 0", "reference count", "Python's switch interval", "free-threaded build", "PEP 703", "Advanced, A4".
   - "Kubernetes" (glossed in the interview box), "a queue, lesson 7" (lesson 0's job queue, fine).
3. EXPLAIN BACK: The GIL lets only one thread of a Python process run Python at a time, so threads overlap waiting but not computing; a worker process is a separate copy of the server with its own memory and loop, sharing the listening socket, and processes can compute on different cores. With 5.3 ms of pure Python per request and 32 steady users, one loop finishes 192 a second, 40 threads 183, four workers on four cores 740, and four workers squeezed onto one core 188: cores are the places now. So: waiting needs an event loop, a blocking library needs a thread, Python computing needs one process per core. v1 cannot run with workers yet, because each would have its own copy of the dictionaries.
4. QUESTIONS:
   - "work that computes in Python: more processes (workers, or more copies of the app), one per core": my real handlers mix both (await the model 2.5 s, then compute); should I count cores or waits? (The check answers one case: CPU limits first; good.)
   - "the GIL is released ... by many C libraries while they compute (NumPy's big array operations, PyTorch's kernels)" (aside): if my handler runs a PyTorch model itself, are 40 threads enough, or do I still need processes? The aside implies threads help, but does not say how much.
   - "Four worker processes, four cores: 740, p50 48 ms": does workers = cores still hold inside a container whose CPU limit is set by --cpus (a share of time) instead of named cores (section 7)?
5. MISCONCEPTION: That more workers help any slow server; the page says workers only multiply what one process does, and for waiting one loop was already enough, but a newcomer may reach for --workers first whenever latency is high (including for v1, which breaks it).
6. FOLLOW: 4

## 6. Streaming responses: the first word before the last

1. LOST AT: None that stops me. Small guess (main line): "a response of type text/event-stream": the "type" of a response (the Content-Type header) is not explained; lesson 0 only named headers in general.
2. UNEXPLAINED:
   - "of type text/event-stream" (Content-Type, above).
   - "StreamingResponse": glossed by use.
   - "a generator, events()": the snippet does not show events() being defined or where r comes from (the text says r is "the stub's streamed response"); the indentation shows it is inside other blocks I cannot see (the aside later mentions "async with httpx.AsyncClient(...) inside the handler").
   - "OpenAI's streaming format": glossed.
   - "a proxy ... that buffers responses" (aside): buffering is not explained.
   - "Streaming and real-time": pointer; "A5": Advanced.
3. EXPLAIN BACK: A streaming response sends its body in pieces over one open connection as they are made; for model replies the usual format is SSE, a series of "data: ..." lines each followed by a blank line. v1's message handler reads the stub's stream line by line with async for, takes out each piece of text and sends it on as its own small event, then stores the whole reply and sends a named "done" event. Measured, the first token reached the client after 41.8 ms against 2,520 ms for the whole reply sent at once, with the same total; lesson 0's rule gives the total. Streaming needs the event loop, because with threads each stream would hold one of the 40 for its whole length.
4. QUESTIONS:
   - "messages[cid].append({"role": "assistant", "content": "".join(pieces)})": this runs after the stream ends; if the user closes the tab mid-way, is the partial reply stored, and is the credit kept? (The aside says the model call should be stopped, not what is stored.)
   - "The handler takes out that piece and sends it on in the app's own, smaller event.": why re-wrap at all instead of passing the stub's events through? Is it only size, or also to hide the model provider from the client?
   - "the closing event: done line gives that last event a name ... so the client can tell it from the tokens": what does the browser need to read SSE; is it a special API, and what happens when the connection drops in the middle?
5. MISCONCEPTION: That the 200 status means the whole reply succeeded; it is sent before the reply exists (said only in an aside), so a newcomer reading the main line would trust the status for a stream.
6. FOLLOW: 5

## 7. Containers: the app, packaged with its limits

1. LOST AT: Main line, a small stop at the Dockerfile itself: WORKDIR, ENV PYTHONUNBUFFERED=1, EXPOSE 8000 and "--host 0.0.0.0" are explained only in the closed aside; the main line explains FROM, the lock file, COPY and CMD. And "every run in this lesson replaced it with its own command": how a run replaces CMD (a command after the image name in docker run) is not said.
2. UNEXPLAINED:
   - "WORKDIR", "ENV PYTHONUNBUFFERED=1", "EXPOSE 8000", "--host 0.0.0.0", "--log-level warning" (main line; all but the last explained in the aside).
   - "replaced it with its own command" (how).
   - "containerd", "docker history", "docker image ls" sizes (aside).
   - "cgroups" (named in a pointer).
   - "memory pages", "swap", "kernel", "out-of-memory killer": all glossed in a clause, good.
   - "61.5 MB" and "196 MB" against "256 MB": the difference is explained only in the aside.
3. EXPLAIN BACK: An image is a read-only package built in layers, one per Dockerfile instruction; a container is the program run from it by Docker on the host's own kernel with a restricted view and limits on CPU and memory. The course's image pins the Python base by digest, installs exact library versions with hashes, then copies the code last, so a code change rebuilds only the thin code layers. Limits are set per run (cores with --cpuset-cpus, a time share with --cpus, memory with --memory); past the memory limit the container swaps, then the kernel kills a process. The program in CMD is PID 1 and alone gets the stop signal, so CMD must be in the exec form, not through a shell.
4. QUESTIONS:
   - "copies the code: the database's schema and seed data ..., the app's three versions and the stub, one COPY each": why one image holding three app versions and the stub, rather than one image per program? Is that a course convenience or a practice?
   - "the server's secret (the HMAC key) is read from an environment variable" (section 1): the Dockerfile sets no such variable; how does the secret reach the container without being written into the image?
   - "The limits are part of the package. Every run in this lesson set them": are they in the image, or only in the docker run command? The examples are all run flags, so what does "part of the package" mean?
5. MISCONCEPTION: That the image itself carries the CPU and memory limits ("The limits are part of the package"), when every example sets them at docker run; a newcomer may look for them in the Dockerfile.
6. FOLLOW: 4

## 8. Graceful shutdown: finishing the replies already started

1. LOST AT: Main line: "The new message at 1.3 s got a reset connection: uvicorn had already closed its listening socket (the one socket on which a server accepts new connections; each accepted connection gets its own). (A reset rather than a refusal: Advanced, A6.)" The run's own definitions say a refusal means "nothing is listening on the port" and a reset means "something accepted the connection, then closed it". If uvicorn had closed its listening socket, nothing was listening, so I expect a refusal; the page sends the explanation to the Advanced tab. Second stop, same section: "Graceful, long replies ... Docker's 10 s ran out": why uvicorn did not stop by its own bound is only explained in the closed aside ("The first two runs above used the same 30 s as the image"); the main line never says which drain bound the first two variants used, and section 7 said every run replaced the image's CMD.
2. UNEXPLAINED:
   - "a reset connection" for a closed listening socket (above).
   - The drain bound of the first two variants (above).
   - "an init ... cleans up finished child processes": what cleaning up a finished child means (misconception box).
   - "the shutdown hook", "flush logs" (interview box).
   - "readiness check": glossed.
   - "Rolling deploys" (lesson 11 pointer).
   - "dash" (glossed as Debian's sh).
3. EXPLAIN BACK: On SIGTERM a graceful server stops accepting, lets requests in flight finish, cleans up and exits; SIGKILL cannot be handled and ends the process at once, and docker stop sends SIGTERM, waits 10 s, then SIGKILL. Measured with four streams in flight: uvicorn as PID 1 finishes short replies and exits 0; long replies are cut by SIGKILL at about 11 s (exit 137) unless uvicorn's own drain is bounded (5 s: replies cut at 633 tokens, clean exit 0); with a shell as PID 1 the signal never reaches uvicorn, which keeps taking new work until SIGKILL. So the server must be the process that gets the signal, the drain must be bounded below the platform's deadline, and anything longer than the deadline is cut either way; a deploy must also stop sending traffic first, because new requests after the signal are turned away.
4. QUESTIONS:
   - "After 5 s uvicorn stopped waiting, cancelled the replies (about 633 tokens each)": what did those four clients see: an error event, or a stream that just ends? Can the client tell a cut reply from a finished one without the "done" event, and what happens to the user's spent credit?
   - "Stop sending new traffic to the old copy (its readiness check ... starts failing, so the load balancer ... stops sending it new ones)": the load balancer polls; what happens to requests that arrive between the readiness check failing and the load balancer noticing, and between SIGTERM and that moment?
   - "make clients able to resume or retry": resume from where, if v1 stores the reply only at the end of the stream?
5. MISCONCEPTION: That once uvicorn is PID 1 with a bounded drain, a deploy drops nothing; the page shows new requests after the signal are reset and long replies are cut, so traffic must be moved first, but the clean exit code 0 invites the newcomer to think the stop was harmless.
6. FOLLOW: 3

## Summary for later

No new section content; it restates the sections faithfully. One point a careful reader would notice: "one process answered every one of 600 waits a second (593 by the lesson's measure, whose span includes the last reply's 100 ms)" is clear, and the table's "At 600 a second: the loop 593, 40 threads 393" matches section 3. The summary's event-loop line repeats the httpx caveat ("the app's httpx client managed far fewer") without saying what the app should do about it, so the open question from section 3 is carried into the summary.

## The three places most likely to make a newcomer give up

1. Section 4, the health-check paragraph: the list of eight times with an unexplained anomaly ("why the loop reached them first ... was not worked out"), "the expert's count" with no expert introduced in the main line, and the table's slowest (6,937 ms) and p50 (402.7 ms) that cannot be reconciled with "the slowest in any repeat 13.2 s" and with repeat 1's listed times. The idea is simple (a blocked loop delays everything); the numbers make me stop and audit instead of learn.
2. Section 3, the httpx sentence in the main line: it reverses the section's result (threads 385 against the loop's 100 on the app's real call), gives only "the client's own bookkeeping" as the reason, and never says what v1 should do, so I leave the section unsure whether the event loop is the right choice for the app at all.
3. Section 8, the reset versus refusal contradiction and the hidden drain bound: the run defines a reset as "something accepted the connection", then says uvicorn had closed its listening socket and got a reset, and defers why; and the long-reply row only makes sense once the closed aside says the first two runs used a 30 s bound.

## The single change that would help most

Take the unresolved measurement forensics out of the main line and leave one plain sentence in each place with the explanation or the takeaway: in section 4, say which repeat the table shows, cut the anomaly parenthetical and the "expert's count" to the aside; in section 3, replace the httpx sentence by one line that says what it means for the app (for example: "with v1's client the loop managed fewer calls than threads; v3 must be load-tested, the aside measures why"); in section 8, say in the main line why a closed listening socket gave a reset, and which drain bound the first two variants used. Each fact stays on the page, in its aside, but the main line would teach the idea without making me reconcile numbers.
