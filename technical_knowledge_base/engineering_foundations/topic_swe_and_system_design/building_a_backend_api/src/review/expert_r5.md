# Expert review, lesson 1, round 5

Round 4 changes only; no Docker; recomputed with `expert_l1/r5_check.py`, uvicorn 0.37.0 and httpcore 1.0.9 source.

## Errors

1. **Section 2:** "...pydantic model (...), and A handler parameter typed with the model ... tells FastAPI to read the JSON body into it, and FastAPI checks every body..." This is a broken splice: a capital A and three "and" clauses. Correction: "...pydantic model (...). A handler parameter typed with the model (body: NewMessage, in the last two lines) tells FastAPI to read the JSON body into it and check it before the handler runs; ..."

## Doubtful but defensible

- **Section 3:** "held back by httpx's connection pool with hundreds of calls in flight".
  - The lab's pool had no size limit (`max_connections=None`). So the cost is the pool's bookkeeping, not its size: httpcore's `_assign_requests_to_connections` rescans every connection and every queued request each time a request is added or removed. Unprofiled.
  - By Little's law, about 1,400 requests were in the app (97.25/s x 14.3 s), not "hundreds".
  - 583 for aiohttp was measured outside Docker, where httpx made 126. Quote "126 against 583, outside Docker", not 97.3 (in Docker, repeats 86 to 122) against 583.
- **Section 8:** "the number a process leaves ... 128 plus the signal's number when a signal ended it". A process killed by a signal leaves no number. Docker and shells report 128+n. Suggest "the number Docker reports".

## The reader's question: "400 with 200 users"

The run exists: thrcap.json, `closed/threads@200`, 399.7/s, p50 501.4 ms. Little's law gives 200/399.7 = 500.4 ms, which matches.

The page never describes it. It appears only in the summary row and in the Advanced tab's run list ("held by 40 and 200 steady users"). The closed aside reports the 40-user run alone (391). The same run's loop at 200 users (1,965/s, p50 101.5 ms) is unused.

Add to the aside: "With 200 such users the threads finished 399.7 a second, the rule's 400, each request taking 501 ms, about 400 of them waiting for a thread; the loop finished 1,965 at 101 ms (run thrcap)." Or drop it from the summary.

## Checked and correct

- **Section 4:** 50.2 = 507/10.1 s (probe.json). 49.0 = 494/10.07 (conc async@50).
- **Summary:**
  - async@600 had ok = sent in every repeat. 593.7 = 5,996/10.1 against 599.6 offered.
  - 391 is 390.5; 393 is 392.97.
- **Section 8:** shutdown.json shows sigkill refused; graceful, long-reply and bounded reset; the shells 200. Exit codes 0 and 137.
- **Section 5 workers:** uvicorn 0.37 binds the socket in the parent (`config.bind_socket()`) and passes it to every spawned worker. It sets no SO_REUSEPORT, so whichever worker accepts first gets the connection.
- **Threads' p99 224.2 to 258.3:** matches cpu.json; switch interval 0.005 s.
- **v3 client:** `httpx.Limits(max_connections=1000)`, as stated.
- **New clauses:**
  - app:app: correct.
  - Docker's default swap allowance (equal to the limit when --memory-swap is unset, on a host with swap): correct.
  - Pages, kernel, OOM killer, proxy, Kubernetes, downstream service and driver: correct.
- **Code block:** the two added lines match v1_memory/app.py:70 (an excerpt, not runnable).
