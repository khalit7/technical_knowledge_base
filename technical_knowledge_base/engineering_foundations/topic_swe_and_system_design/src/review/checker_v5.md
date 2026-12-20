# Checker v5: explanations against the lesson (text_v5)

Overall: no explanation states anything the lesson contradicts. Numbers all match. The faults are omissions, two small overstatements, and places that show the lesson is unclear.

## Per section

**Intro.** Correct, complete. Nothing added.

**1 Client and server.** Correct. Skipped: the status-code list beyond the Authorization header, the container limits (app 1 core, Postgres 2, stub 1) and why (repeatable measurements), the 404-not-403 reasoning in the check. Nothing wrong or added.

**2 Network path.** Correct. Skipped: the 78 ms is published, not measured, so every network time is arithmetic; the 234 of 275 ms split; "the request itself still crosses the Atlantic once". Reader says "(published)" but not "not measured here". Nothing wrong.

**3 Handler and database.** Correct but the least complete. Skipped entirely: why the credit check and spend are ONE statement (lost update, row lock, the 50-against-10 test), why a pool exists (opening a connection is costly), the 402 undoing the transaction, the pages-in-memory versus log-on-disk detail, and the refund/503 path. The reader's own questions show the credit step was not absorbed. Added: nothing.

**4 Latency.** Correct. Skipped: three repeats, p90, the 63% (1 - 0.99^100) figure, p99 being 1.6 times p50, "three quarters is not the database". Reader's "rest of the database part is pool, dicts, reset round trip" matches.

**5 Streaming.** Correct. Skipped: the app's own part is about 6 ms; the 12.3 ms gap; the stub-honesty aside. Fine.

**6 Throughput.** Correct except one overstatement: "messages are limited by the model, not the core". The lesson says only that the model is what "usually limits" messages and that the app's per-message work "was not measured here". Skipped: the event loop's role, the p99 values, the 16-user prediction. Postgres "12%" matches the aside (the main text says an eighth).

**7 Walls.** Correct: ten walls, blocks and order match. Skipped: the stated purpose ("this section proves nothing, a map"), the red-bar/highlighted-box convention, each wall's lesson number, the "no new box" fix for slow-before-full. Reader's summary of the retry block ("retry limits") is fine.

**8 Trade-offs.** Correct. Skipped: the load-balancer row, the H100 price, that money cannot show on one machine (the reader did get this), the tracing median (0.44 to 0.61). Reader's "can hang them" for the synchronous replica is a fair compression.

**Summary.** Correct. Skipped the "ten walls" count and the 8.2 ms database figure is present. Nothing added.

## Statements to quote as wrong or added

- "messages are limited by the model, not the core" (section 6): stronger than the lesson's "usually" and unmeasured claim.
- No other statement is wrong; the reader adds only gloss (for example "confirms to the client") that the lesson does not contradict.

## Where the lesson itself is probably unclear (judged from the explanations)

1. **Section 3, isolation and the row lock.** The explanation drops the whole "why one statement" step. The lesson uses "default isolation" and "the row's lock" undefined, right after defining a transaction as all-or-nothing. This is the clearest fault.
2. **Section 6 versus section 1, one core.** Section 1 says the app is "held to one CPU core" as a setup choice; section 6 and the last paragraph say one copy cannot use more than one core. The reader cannot tell pinning from the single-thread event loop. The "What is still broken" question reads as contradicting section 1.
3. **Section 6 CPU accounting.** Mapping section 4's three parts (database, app code, network and framework) onto which core runs them needs a re-read.
4. **Section 7, walls 6 to 8.** "Services" (billing, search), "leader", "takeover" and "confirmed" appear without setup. The reader's explanation stays at the list level.
5. **Summary rule of thumb.** "Waiting when full: each waits ≈ users ÷ throughput" is the whole time per request (work included, 17.2 ms), while the section 6 figure calls only the remainder "waiting". The wording is loose.
6. **Section 1, the 409 and the "key".** No message key has been introduced; the idempotency key appears only in a Sources aside.
7. **Section 5.** The lesson states the first-token-then-steady shape but gives no reason the first token costs more; accepted on trust.

## Number check

The etcd aside gives repeats 1.2, 1.9 and 1.6 s with spread 0.41, but (1.9 - 1.2) ÷ 1.6 = 0.44. It is probably unrounded repeats, but a reader cannot reproduce it from the page.
