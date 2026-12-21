# Expert review, round 6 (lesson 4): changes since round 5, final scores

No file under src/lab changed after round 5, so the run JSONs stand and no Docker run was needed. I checked fix_r5 items 1 to 16 against the step, rewrite, fix and test sources (script: expert_l4/r6_check.py).

## Errors
None that block a newcomer.

## Doubtful but defensible
1. "The five lines of the token loop in section 3's skeleton move up into the try": the skeleton shows the loop in 3 lines (`async for p in rest: ...`). Fix: "the token loop (5 lines in the code)".
2. The skeleton's `async def open(cls, ...)` has no `@classmethod`.
3. "asyncio.TimeoutError ... is [in the list]: that is why test 10's deadline is refunded". True, but on the run's Python 3.12, asyncio.TimeoutError is the built-in TimeoutError, an OSError (an alias since 3.11), so OSError catches it anyway.
4. "the 503 body, which names the exception class ... but nothing tells them apart from a real outage": the class name does tell them apart (UnsupportedProtocol is not ConnectError). Fix: "no status or metric tells them apart".
5. "a test that needs no server at all would change it": model_transport already allows a test with no model server (lesson 3 did that). Fix: "with no database or network".
6. "three [seams], and every test in this lesson goes through them": no test swaps the user. Fix: "every test runs through them; they swap the first two".

## Checked, correct
- The step 10 skeleton matches step10.py: names, parameters, R.call, the except leading to cancel and then the error event, the loop after the try, the handler. Fix A is +7/-6 (import, MODEL_ERRORS, 5 moved lines). Fix B relies on first_token giving "" on StopAsyncIteration.
- At step 9 Event is token and done only. The try is in the handler and the loop in reply_events.
- Section 5: main.py passes transport=app.state.model_transport, test_app.py injects ASGITransport, and Turn reads state["model"]. Ports and adapters is in the final order.
- Step 0 skeleton: outbox (if S.outbox), then cache.invalidate.
- A replay is a JSONResponse with Idempotent-Replayed. A retry without a key is charged again.
- In the rewrite, spend_credits runs before the ownership check and the claim. Test 08 checks the header (line 97) before the balance (line 98), so the header failure masks the charge.
- The 503 body is "model unavailable: <class>", and the counter is MODEL_CALLS{failed}.
- Also correct: the status-line clause; "not a refactoring"; "behaviour, not correctness"; "deep does not mean big"; "not AI-specific"; the Scientist trim; the hunk-header caption.

## Scores (out of 5)
Where we are 5. S1 5. S2 5. S3 4.5 (2). S4 4.5 (1). S5 4.5 (4 to 6). S6 5. S7 5. Summary 5. Advanced 5. Nothing still blocks a newcomer.
