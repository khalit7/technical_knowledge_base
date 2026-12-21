# Lesson 1 plan: Building a backend API: requests, handlers and concurrency

Course plan row 1 (`../../src/course.md`). Question: how does a program answer requests from many users at once?
Slogan: "A server is a loop that turns requests into responses without blocking the next one."
Running world: the app v1 (`src/world/app/v1_memory/app.py`, one file, data in memory), the model stub, Docker on this machine.
Numbers: every measured number on the page is a token `@KEY@` filled by `code/l1_numbers.py` from `lab/out/*.json` (this
lesson's runs) and the world's `numbers.json`; one canonical value per quantity.

## Opening
- Last lesson (0): one message traced through the app: a read 0.44 ms, a message's first token 41.2 ms and the whole
  reply 2.53 s, nearly all of it waiting on the model. It took the app as given, and measured one user at a time.
- This lesson: build the app's API (v1) and make it answer many users at once.
- The puzzle, measured: the same handler (wait 100 ms for the model, then answer) under 50 requests a second.
  Written one way, the server finishes 10 a second and the slowest wait tens of seconds; written another way, on the same
  core, it finishes all 50 and every one takes about 100 ms. Why, and which way is right for which work?
- You will be able to: write a small HTTP API with routes, validation, errors and auth; say how many requests a server
  can hold at once and why; choose threads, async or worker processes for a given kind of work; stream a reply; stop a
  server without dropping requests; ship it in a container.
- Core ideas (8; first drafted as 10, routes, validation and auth then merged into one section on review, since the brief
  asks for them "in one clause each"): routes and handlers (with validation, errors and auth); concurrency (one at a time
  against threads); the event loop (async and await); blocking the event loop; worker processes and the GIL; streaming
  responses; containers; graceful shutdown.
- You need: lesson 0; Protocols' HTTP page (prereq) for HTTP's details.

## Sections (as built; each: definition box, worked instance, measured result, wrong idea, optional check, recap, sources)
1. Routes and handlers: v1's four routes; route, handler, validation (422), auth (401), ownership (404), rules (402) one
   clause each, with v1's code; security in one paragraph (OWASP API Top 10 2023, BOLA, API4, secrets from the
   environment); the captured exchanges in a closed aside; At scale: Stripe's 429 at 100 requests/s. Figure: the
   stages of one request with their early answers.
2. Concurrency: one at a time against threads. The wall measured (one thread at 50/s); the holding rule named and
   stated once (places / seconds each holds one); threads: 50/s fine, 600/s short of 400 (thrcap run decides the
   wording). Stepper: setup, one thread, forty threads (first ten requests). Interview box.
3. The event loop: async and await, at 50/s and 600/s; the CUDA analogy; "Why not thousands of threads" aside; the
   real-call aside (httpx under load). At scale: nginx's 10,000 idle connections in about 2.5 MB.
4. Blocking the event loop: async def + time.sleep measured, the health-check probe (the loop is the thing stuck), the
   fix (a thread) measured at 50/s and 600/s; FastAPI's quote; interview box (asyncio debug mode).
5. Worker processes and the GIL: CPU table (loop, threads, 4 workers on 4 cores, on 1 core); uneven spread across workers
   explained; waiting work with workers; the rule box (which concurrency for which work); GIL aside; interview box.
6. Streaming responses: v1's SSE handler; captured stream; streamed first token against the whole reply, same total;
   lesson 0's streaming-time rule reused; At scale: Anthropic's SSE events.
7. Containers: the course Dockerfile; layers and sizes; start to first answer; idle memory; limits; exec form and PID 1.
8. Graceful shutdown: SIGTERM and SIGKILL; five measured variants as a stepper (graceful, long replies cut at Docker's
   10 s, bounded drain, shell wrapper, SIGKILL), a sixth (sh -c with one command) in the text; At scale: Kubernetes' 30 s;
   interview box.

## Summary for later
Numbered core ideas with one line each; the rules (the holding rule; which handler for which work); the growing diagram
(the app as one box with workers); terms table (closed); what is still broken: data in memory (lost on restart, one copy
only): lesson 2 puts it in Postgres.

## Advanced (t-adv)
A1 Inside FastAPI: ASGI, scope, middleware order, dependencies (old recorded run, labelled); A2 Validation in depth (parse
don't validate, extra=forbid, problem details, JSON rules); A3 Security for a service (OWASP API Top 10 2023 one line each,
what the token leaves out, API keys, secrets, settings precedence as documented (the old recorded run agrees), SQL injection pointer); A4 Concurrency details
(thread limiter, per-worker spread, the real-call aside: httpx at 600/s, why the CPU work is a loop count, Gunicorn);
A5 Streaming details (SSE format, proxies, disconnect, errors after the status line); A6 Health checks, lifespan and the
stop sequence (livez/readyz, preStop, checklist); A7 Background work (table); A8 The message handler in production (order,
stuck key); A9 Before real users; A10 Run details and corrections (Stripe webhooks 5 minutes, not 52).

## Terms and symbols (shown, named, defined)
API, route, handler, endpoint, request/response, status code, JSON, FastAPI, uvicorn, pydantic, validation, 422,
authentication, authorization, token, HMAC, secret, BOLA, OWASP, concurrency, thread, thread pool, process, event loop,
coroutine, async/await, blocking call, worker process, GIL, core, CPU-bound, I/O-bound (waiting work), throughput, p50,
p99, open loop, streaming, SSE, time to first byte, container, image, PID 1, signal, SIGTERM, SIGKILL, graceful shutdown,
grace period. Letters: none used as variables except in the holding rule, written in words.
