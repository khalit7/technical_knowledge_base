# Cold read, lesson 1 (text_v5): a newcomer's pass

Reader: ML engineer, knows only lesson 0's summary (swe0.txt) about this subject. Figure headings are read with their section.

## Where we are (with the puzzle table, the setup, and the figure "The app in this lesson")

1. LOST AT: None in the main line. Two small guesses: "FastAPI on uvicorn, the app's own framework and versions, run by Docker": both names are new here and only explained in section 1. And with 50 a second offered, why the event loop row shows 49.0 and not 50 is only explained in section 4. "Poisson arrivals in lesson 5's words" is glossed ("random gaps"), so it does not block.
2. UNEXPLAINED: "FastAPI", "uvicorn" (forward); "Poisson arrivals" (glossed); "four CPU cores reserved for it" (how is not said until section 7); "the Advanced tab"; "49.0" against 50 offered; "v1" in the figure caption ("this lesson's version of the app, v1") is clear, but the reader may wonder how it relates to the app lesson 0 measured.
3. EXPLAIN BACK: Lesson 0 sent one request at a time; a real app has many users, and a message makes the app wait seconds on the model. The lab handler just waits 100 ms, and 50 requests a second arrive at random. Written one way the server finishes 10 a second and the waits grow to tens of seconds; written another way it finishes them all in about 100 ms. The load generator keeps sending on schedule and times from the due moment, so falling behind shows up.
4. QUESTIONS:
   - "Written one way ... written another way, on the same cores": is the difference the code, the server settings, or both? (Answered later, but this is the hook.)
   - "keeps sending on schedule whether or not the answers come back (an open-loop generator)": is that what real users do? Lesson 0 described a closed loop of users who wait for their answers.
   - "1 request in 100 waits longer than 39.2 s": would a real client have given up long before (a timeout)? Does that change the numbers?
5. MISCONCEPTION: That the slow version needs more CPU or faster code. (Section 2 corrects this, but the table invites it.)
6. FOLLOW: 4

## 1 Routes and handlers (with the figure "One request through v1")

1. LOST AT: Main line, validation paragraph: "v1 declares what a valid body looks like as a pydantic model ..., and A handler parameter typed with the model ... tells FastAPI to read the JSON body into it". The sentence has a stray capital "A" in the middle, and `Field(default=256, ge=1, le=4096)` uses `ge` and `le` without saying they mean "at least" and "at most" (guessable from the aside's `Query(20, ge=1, le=100)`, but only after the fact). A smaller stop just before it: why there are two programs, uvicorn ("the web server") and FastAPI ("the web framework"), and how one calls the other (ASGI is sent to Advanced, and not named in the main line).
2. UNEXPLAINED: "decorator" (Python, probably known); "HTTPException"; "need_user" (what it does is only made clear in the authentication paragraph); "BaseModel", "Field", "ge", "le"; "422" (its meaning is given, but not why 422 and not 400); "the edge" ("check ... once, at the edge"); "OWASP" (never expanded; described only as a list); "environment variable" (known to the reader); "Auth owns tokens, keys and OAuth" ("OAuth" is a bare name); in the figure, "FastAPI's router" (used, never defined beyond "finds the route"). It is also not said how the token goes into the Authorization header: the raw token, or "Bearer <token>"?
3. EXPLAIN BACK: A route pairs one HTTP method and path with a handler, a Python function; FastAPI calls the handler, filling its arguments from the path, the query string, headers and the JSON body, and uvicorn owns the port and reads and writes the bytes. Before the handler runs, pydantic checks the body's types and limits and answers 422 if it does not fit; the router answers 404 or 405 for unknown paths or methods. In the handler, the token (user id, a dot, an HMAC of the id) authenticates the caller (401 if missing or forged); then the handler checks that the object is theirs (404, the same as "does not exist") and applies rules such as credits (402). Every handler that takes an id must check ownership: that is OWASP's first API risk.
4. QUESTIONS:
   - "Below FastAPI sits uvicorn, the web server": why are these two separate programs, and could another server run the same FastAPI app?
   - "v1's need_user still looks the user up": if the server looks the user up anyway, why sign the token at all, and not just send the user id? (The answer, that a lookup alone cannot stop someone sending another user's id, is implied but never said.)
   - "it never expires and cannot be revoked" (sent to Advanced): what does a user do when a token leaks, if the token cannot be revoked?
5. MISCONCEPTION: That pydantic validation covers everything the handler receives. The aside shows that the query parameter `limit` was not validated, but in the main line the reader may assume that typed parameters are checked the way the body is.
6. FOLLOW: 4 (a lot of new vocabulary in one section, but each item is glossed).

## 2 Concurrency (with the figures "How the server is built" and "The first ten requests")

1. LOST AT: Main line, the build list: "A request that finds all 40 busy waits, as an open connection the loop has already read, until a thread is free." The event loop has not been taught yet (section 3). The reader knows lesson 0's one-line definition, but here it is unclear whether this is a "threads server" or an "event-loop server": it turns out to be both (a loop that hands def handlers to threads). That point is easy to miss, and the rest of the lesson relies on it.
2. UNEXPLAINED: "AnyIO" (named as "the library under FastAPI", but not what it does); "the loop" (forward); "run thrcap" and the other run names in the asides; "asyncio" (in the open-file aside, before section 3); "ulimit -n"; "load shedding, lesson 11"; "a slot in a model server's batch" (guessable for this reader); "one instance" in the interview box; in the figure, "hatched" against "solid" is explained.
3. EXPLAIN BACK: A server is concurrent when it has several requests in progress at once. uvicorn runs def handlers on a pool of at most 40 threads; with the pool set to one thread, each request holds the only place for 100 ms, so at most 10 a second finish, and the line grows by about 40 a second. The holding rule: the most a server can finish per second is its places divided by how long each request holds one (Little's law turned around). With 40 threads, 50 a second fit easily (about 5 in progress), but 600 a second exceed the 400 limit, and the p99 grows to 5.2 s.
4. QUESTIONS:
   - "the limit of 40 is AnyIO's": why 40? Can it be raised to 1,000, and what would that cost? (Section 3's aside answers part of this, later.)
   - "they wait in line inside uvicorn": where exactly is that line (the kernel, uvicorn's memory), and does anything ever throw a request out of it? (The open-file aside hints at a limit; the main line does not say.)
   - "the other 200 a second joined the line": a real client would time out. Does the server keep working on requests whose client has already gone?
5. MISCONCEPTION: That 40 threads is tied to the 4 cores, or that more threads always means more requests finished. Section 5 shows that threads do not add computing, but here "places" could easily be read as cores.
6. FOLLOW: 4

## 3 The event loop (with the figure "One thread, many requests")

1. LOST AT: Main line, the long paragraph after the 600-a-second result: "v3 makes its model calls through one shared httpx client (up to 1,000 connections), so at hundreds of calls a second that client needs its own load test, and another client if it falls short." "v3" is not defined until section 6's aside and section 7; "load test" is never defined; and the reason httpx's pool slows down with many calls in flight is never given, only that "the course world found" it. This paragraph also takes the reader, mid-section, from a clean result into a side story about two client libraries, measured partly in a separate review outside Docker.
2. UNEXPLAINED: "v3"; "load test"; "httpx", "aiohttp" (named as HTTP clients, but "HTTP client library" as opposed to "client" is new); "connection pool" for HTTP (lesson 0 defined it only for the database); "the model stub" is glossed; "the course's expert review ... run outside Docker"; "the limit of section 5"; in the aside, "stack" and "locks" (probably known); "proxy" is glossed; the figure's "ticks" are explained.
3. EXPLAIN BACK: An event loop is one thread running many coroutines (async def functions that can pause); at each await a handler hands the thread back, and the loop runs another handler that is ready. With await asyncio.sleep, one process answered 600 waits a second at about 101 ms, holding about 60 at once, because a waiting coroutine costs a little memory and no CPU. So the limit becomes the CPU each request needs between waits, since only one piece of Python runs at a time. The loop is only as concurrent as the library it awaits: with httpx calling the stub at 600 a second it managed about 97 a second.
4. QUESTIONS:
   - "held back by httpx's connection pool with hundreds of calls in flight": why does a pool slow down, and why does the app keep a library that does?
   - "await asyncio.sleep(0.1) tells the loop 'wake me in 100 ms'": if one handler awaits two calls one after the other, do they overlap? (How to run several awaits at once within one request is never shown.)
   - "only one piece of Python runs on the loop at any instant": then why do the async benchmarks have four cores reserved? Is three quarters of the machine idle?
5. MISCONCEPTION: That writing `await` makes the awaited work run concurrently with the rest of the same handler. In fact two awaits in a row in one handler run one after the other; the overlap is between different requests. The "Tempting" box covers "parallel" and "faster", but not this.
6. FOLLOW: 3 (the core idea is clear; the httpx paragraph and the forward reference to v3 break the line).

## 4 Blocking the event loop (with the figure "The health check waits behind the blocked loop")

1. LOST AT: Main line, a minor stop: "a health check (GET /healthz, ...; the platform or load balancer polls it, and after a few failed checks stops sending that copy traffic or restarts it)". Lesson 0's summary names "load balancer" but gives it no definition, and "the platform" and "that copy" are undefined here (a load balancer is defined only in section 8's interview box). Otherwise the main line holds.
2. UNEXPLAINED: "the platform"; "load balancer" (no definition yet); "copy" (of the app); "run probe"; in the aside, "uvloop", "task" (an asyncio task, as distinct from a coroutine), "passes", "expert_scripts/r2 and r3"; "path operation functions" in the FastAPI quote (FastAPI's word for a handler); "anyio.to_thread.run_sync"; "asyncpg"; "asyncio debug mode". In the figure, "Log scale" is clear.
3. EXPLAIN BACK: A blocking call waits without handing the thread back; inside an async def handler it freezes the whole loop, so every request waits, and the server behaves exactly like the one-thread server (10 a second). Worse than the one-thread server, even a do-nothing health check waits seconds, because the loop itself is stuck, so the platform may think the server is dead while its CPU is idle. Fix it with a plain def handler, by handing the call to a thread with anyio.to_thread.run_sync (which shares the 40-thread limit), or with an async library.
4. QUESTIONS:
   - "in the first repeat the checks took 101 ms, 1.2 ms, 1.2 ms, 56 ms, 858 ms ...": why were the second and third checks fast if the loop was blocked the whole time?
   - "nothing warns": can a tool find blocking calls before production? (Debug mode is given for after the fact.)
   - "an async def handler with one blocking call inside is the worst of the three": if I wrap the blocking call in my own `async def` helper and await it, is that fixed?
5. MISCONCEPTION: That calling a blocking library through an async wrapper (`async def fetch(): return requests.get(url)`, then `await fetch()`) stops it blocking. The section says what blocks, but not that `await` on a function that never awaits anything inside does not help.
6. FOLLOW: 4

## 5 Worker processes and the GIL (with the figure "Computing: only processes on more cores finish more")

1. LOST AT: Main line, the definition: "They share one listening socket: uvicorn's parent process opens it and starts each worker with it, and the operating system hands each new connection to whichever worker accepts it first." "Listening socket" and "accepts" are defined only in section 8, and "parent process" not at all. Larger: the paragraph after the table carries the holding rule with cores, Little's law, a measured-but-unexplained p99, a parenthesis on a 40 ms socket setting, and the one-core result all at once. A newcomer has to read it twice.
2. UNEXPLAINED: "listening socket", "parent process", "accepts"; "uvicorn app:app --workers 4" (the flag itself is clear); "a socket setting that uvicorn's multi-worker mode leaves off" (sent to the aside); "the load generator reuses a few connections" (how open-loop sending at 50 a second fits on "a few" connections, if a connection carries one request at a time, is unclear); "Advanced, A4"; in the Nagle aside, "acknowledgement", "delayed ACK", "protocol number"; "reference count" and "switch interval" in the GIL aside (fine for this reader); "Kubernetes" is glossed; "a queue, lesson 7".
3. EXPLAIN BACK: The GIL lets only one thread of a Python process run Python at a time, so threads help with waiting but not with computing. With 5.3 ms of pure-Python work per request, one process (loop or 40 threads) finishes about 190 a second whatever the concurrency style; its latency under 32 users is queueing, by Little's law. Four worker processes on four cores finish 740 a second, because each has its own interpreter and core, but on one core they are back to 188. Workers do not share memory, so v1, with its data in dictionaries, cannot simply run four of them; for waiting work they multiply what one process does.
4. QUESTIONS:
   - "v1's dictionaries would exist four times over": is this the same as PyTorch DataLoader workers, each with its own copy of the dataset?
   - "the operating system hands each new connection to whichever worker accepts it first": if connections stay with one worker, can one worker get all the slow users while others sit idle at a large company's scale? (The A4 note suggests yes.)
   - "or into a library that releases the GIL": does a PyTorch call in a handler (say a small model on CPU) release the GIL, and so run in parallel on threads? (The aside says kernels do, but not what that means for choosing def against async def.)
5. MISCONCEPTION: That the earlier single-process runs used all four "reserved" cores. A newcomer may take "four cores reserved" in the setup to mean the async server's 593 a second came from four cores, when one process computes on one.
6. FOLLOW: 3

## 6 Streaming responses (with the figure "The same reply, streamed and whole")

1. LOST AT: None in the main line. The snippet starts mid-function (where `r` comes from is described only in words, and `events()` is named but not shown), which is acceptable given the prose.
2. UNEXPLAINED: "StreamingResponse"; "generator" (Python, known); "text/event-stream"; "OpenAI's streaming format" (explained); how the browser reads an SSE stream (the client side is never shown); how the client knows the body has ended (the done event? the connection closing?); "a proxy ... that buffers responses" (aside); "Streaming and real-time" (a page name); "Advanced tab (A5)".
3. EXPLAIN BACK: A streaming response sends its body in pieces over the same open connection as they are made; for model replies the usual format is server-sent events, lines `data: ...` followed by a blank line. v1's message handler reads the stub's stream line by line, forwards each token as its own event, stores the full reply at the end, and sends a named `done` event. Measured, the first token arrived after 41.8 ms instead of 2,520 ms, with the total the same, about first token plus (tokens minus 1) times time per token. Streaming needs the event loop, since with threads each stream would hold one of the 40 threads for its whole length.
4. QUESTIONS:
   - "It spends the credit, stores the message, and returns a StreamingResponse": if the model fails half way, is the credit refunded? Is the partial reply stored?
   - "The status line (200) is sent before the reply exists" (aside): how does the client know a reply was cut, rather than short?
   - "Streaming needs the event loop": many streams of 2.5 s each at a large company's scale: what runs out first, connections, memory, or the model?
5. MISCONCEPTION: That the 200 status means the whole reply succeeded. The correction is only in a closed aside, so a main-line reader keeps the wrong idea.
6. FOLLOW: 4

## 7 Containers (with the figure "The image's layers")

1. LOST AT: Main line: "so a code change rebuilds only the COPY layers from the changed one onwards, and the 61.5 MB of libraries come from the cache." The reader knows "cache" from lesson 0 only as the hit or miss block in front of a database; Docker's build cache is a different thing and is not named as such. Also the Dockerfile lines WORKDIR, ENV, EXPOSE and `--host 0.0.0.0` are explained only in the closed aside, so the main-line reader reads the recipe partly unexplained.
2. UNEXPLAINED: "the cache" (Docker's build cache); "WORKDIR", "ENV", "EXPOSE", "--host 0.0.0.0" (aside only); "--timeout-graceful-shutdown 30" (section 8); "Debian" (in the figure and aside: what an OS layer is, if the container has no kernel of its own); how layers from FROM fit "one per instruction of a Dockerfile"; "cgroups"; "containerd" (aside); "MiB" against "MB" (known).
3. EXPLAIN BACK: An image is a read-only package built in layers, one per Dockerfile instruction; a container runs it on the host's kernel in an isolated view, with limits on CPU and memory. The course's Dockerfile pins the base image by digest and the libraries by hash, then copies the code last, so a code change rebuilds only the thin code layers. The CPU limit is why four workers on one core did no better; at the memory limit the container first swaps, then the out-of-memory killer kills a process. The program in CMD, written in exec form, becomes PID 1 and alone receives the stop signal; a shell-form CMD puts a shell there instead.
4. QUESTIONS:
   - "a minimal Debian, 88 MB" (figure and aside) against "A container is an ordinary process on the host's own kernel": if there is no kernel inside, what are the 88 MB of Debian?
   - "Docker starts a shell that starts uvicorn, and the shell does not pass the signal on": why would a shell not pass on a stop signal? (Section 8 answers it.)
   - "The limits are part of the package": does uvicorn with `--workers 4` know the container has only one core, or does it start four anyway?
5. MISCONCEPTION: That the image contains an operating system with its own kernel, because of the Debian layer, which half undoes the "not a small virtual machine" box.
6. FOLLOW: 4

## 8 Graceful shutdown (with the figure "Stopping the app with four replies in flight")

1. LOST AT: Main line, minor: "so a deploy first stops sending the copy traffic, then drains it (the interview box at the end)". "Deploy", "copy", and who stops sending traffic (the load balancer) are defined only in the interview box at the end; the forward pointer helps. Otherwise the main line is clear; the table is dense, but the steps explain each row.
2. UNEXPLAINED: "deploy"; "a reset" against "a refusal" is defined, but why a reset happens is sent to "Advanced, A6"; "dash"; "init" (glossed in the "Tempting" box); "readiness check" and "the shutdown hook" (interview box; "hook" is not explained); "pod" (glossed); "grace period" (used in the aside before the AT SCALE box gives Kubernetes's 30 s).
3. EXPLAIN BACK: Graceful shutdown: on SIGTERM the server stops accepting new connections, lets requests in flight finish, cleans up and exits; SIGKILL cannot be handled. docker stop sends SIGTERM to PID 1, waits 10 s, then SIGKILL. With uvicorn as PID 1, short replies all finished and the container exited 0; long ones were cut by SIGKILL at about 11 s (exit 137), and a 5 s bounded drain cancelled them itself and exited 0. With a shell as PID 1, uvicorn never got the signal, kept answering new requests, and was killed at 11 s. So the server must be the process that gets the signal, and the drain must be bounded below the platform's deadline.
4. QUESTIONS:
   - "After 5 s uvicorn stopped waiting, cancelled the replies ... and exited by itself with code 0": what did the clients see at the cut, and could they tell it from a finished reply?
   - "the shell sets no handler for SIGTERM, and the kernel does not apply a signal's default action ... to a PID 1 that has none": why does the kernel treat PID 1 specially?
   - "replies longer than that are cut at the deadline either way" (check): what does "resume" mean for a model reply? Is the model call restarted and paid for again?
5. MISCONCEPTION: That exit code 0 means no requests were cut. The "Tempting" box addresses it, but the table invites it (the bounded drain is 0 with every reply cut).
6. FOLLOW: 4

## Summary for later (and "The growing diagram")

1. LOST AT: In the "Measured" table: "(391 measured with 40 steady users, 400 with 200, 393 when overloaded)". "400 with 200" (200 steady users?) appears nowhere in the lesson; section 2's aside gives only 40 users and 391.
2. UNEXPLAINED: "400 with 200"; "path and query parameters" (the term "path parameter" was not used in the text, but {cid} makes it clear); "(593 by the lesson's measure, whose span includes the last reply's 100 ms)", which is a fair explanation, but the first time it is given this way.
3. EXPLAIN BACK: A server answers many users by not letting one request's waiting hold up the others: an event loop or threads for waiting, processes per core for Python computing, and a thread for a library that only blocks. The holding rule bounds what any of these can finish. Replies stream to cut the wait for the first word, and the app is packaged as a container whose PID 1 must handle SIGTERM and drain within the platform's deadline. Lesson 2 moves the data out of the process into Postgres, because workers and containers each have their own copy.
4. QUESTIONS:
   - "Python computing: processes, one per core": for a real chat app, which is the limit first: the model, the loop's CPU, or the database?
   - "two workers or two containers each have their own copy": is there a way to keep in-memory data and still share it (the lesson 0 cache)?
5. MISCONCEPTION: That "event loop" and "worker processes" are alternatives. They combine: each worker has its own loop, and the summary's "Which concurrency" row can read like a choice of one.
6. FOLLOW: 4

## The three places most likely to make a newcomer give up

1. Section 3, the httpx and aiohttp paragraph in the main line: right after the clean result (one thread holds 60 waiting requests), it brings in two client libraries, an unexplained pool slowdown, the course's expert review outside Docker, "v3" before it is defined, and "load test" never defined. The reader loses the thread of the section's one idea.
2. Section 5, the paragraph after the CPU table: cores as places, Little's law, a measured-but-unexplained threads p99, a 40 ms socket parenthesis, and the one-core result, followed by the paragraph on four one-thread workers whose shortfall depends on connection stickiness and an open-loop generator that "reuses a few connections". Too much at once, with two side effects mixed into the main result.
3. Section 2's build list: the server's structure (a loop plus a 40-thread pool) is taught before the event loop is (section 3), with "waits on the loop" and "uvicorn is one process with one event loop" as forward references. A newcomer forms the wrong model (a "threads server" against a "loop server") and has to revise it later.

## The single change that would help most

Move section 3's real-client paragraph (httpx at 97.3 a second, aiohttp at 583, v3's shared client and its load test) into the existing closed aside "The real call to the model", leaving one main-line sentence: "The loop is only as concurrent as the library it awaits: an HTTP client that handles many calls in flight badly brings the 600 a second down to about 100 (the aside)." When v3 is first named anywhere, define it in a clause.
