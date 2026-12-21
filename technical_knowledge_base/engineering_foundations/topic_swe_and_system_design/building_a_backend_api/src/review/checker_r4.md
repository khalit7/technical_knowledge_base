# Checker v4: explanations against lesson 1 (text_v4)

Verdict: the EXPLAIN BACK answers are correct in every section. I found no wrong number or claim, and no statement the lesson does not make. The only added material is mild paraphrase (for example "because a waiting coroutine costs a little memory and no CPU" in section 3, which the lesson does say). The gaps are omissions, and all of them are details the lesson puts in asides or secondary paragraphs.

## Section by section

- **Where we are:** correct and complete in its main points (open-loop generator, timing from the due time, 10.0 a second and p99 39.2 s against p99 103.5 ms, the same 100 ms of work). It skips the four-core setup and the 49.0 a second figure.
- **1 Routes:** correct. Skipped: the four routes and their status codes, the 94 lines, limits on content and max_tokens (OWASP's fourth entry), the 405 and 422 cases, and that need_user still looks the user up. It adds nothing.
- **2 Concurrency:** correct (10 a second, 400 a second, 50 a second held at p99 102.8 ms, 393 at 600 offered). Skipped: the pool was set to one thread on purpose for the first run, the 5.2 s p99 at 600, the tests for what holds a place, and the "more CPU" misconception.
- **3 Event loop:** correct (593 of 600 a second, p99 102.3 ms, threads 393, the libraries caveat). Skipped: the CUDA analogy, the "switches only at an await" guarantee, and the httpx figure (97.3 a second against 385 for threads). The explanation keeps the caveat only as a general statement.
- **4 Blocking:** correct (10.0 a second, p99 39.3 s, health check stuck, three fixes). Skipped: the table's numbers (402.7 ms, 6,937 ms), only 8 or 9 checks sent, the debug-mode tip, and the "write everything async def" misconception.
- **5 Workers and GIL:** correct (192, 183, 740, 188). Skipped: 3.9 times scaling, the p50 of 167 ms as queueing (Little's law), the 40 ms Nagle effect, the 32.8 a second for four one-thread workers and why it falls short of 40, and the decision list.
- **6 Streaming:** correct (0.8, 41.8 and 2,522 ms, 60 times sooner). Skipped: the formula 35.1 + 255 × 9.73, the 6.7 ms gap, what changes once the first byte has gone, and the line `event: done`.
- **7 Containers:** correct. Skipped: memory limits, swap and the out-of-memory killer, the "small virtual machine" misconception, the Dockerfile's other lines, and the 196 MB total.
- **8 Shutdown:** correct (docker stop 10 s, exit 0, 137, a 5 s bound, a shell as PID 1). Skipped: the new message getting a reset connection, the SIGKILL-at-once row, the table's sh -c variant, `exec` in start-up scripts, that a drain finishes only requests already inside (a deploy stops traffic first), and the course image's own 30 s violation.
- **Summary:** correct and complete.

## Where the lesson is probably unclear (judged from the explanations)

1. **Section 4, "the loop cannot even read the next one" against "already read but not yet run".** The reader read these as contradictory. The pass-based explanation is only in a closed aside. This is a real wording tension in the main line, and the sharpest unclear spot.
2. **Section 4 table, "Event loop, await: 50.2" finished a second.** This is above the 50 offered. It is a different run (probe) from the 49.0 elsewhere, with nothing explaining either figure. The same confusion appears in the opening, where 49.0 against 50 is never explained.
3. **Section 3, httpx.** The main line says the loop lost to threads with the app's real client but gives no reason. The reader is left unsure the event loop works for the app, and for the claim that v1 "can stream many replies at once".
4. **Section 8, reset against refused.** Both are used in the table and the difference is sent to Advanced.
5. **Section 1, body models.** The lesson never shows a handler parameter typed with NewMessage, so how FastAPI pairs a model with a route is not visible. `uvicorn app:app` is not decoded.
6. **Summary table, "391 to 400 measured".** The body says only 391 was measured; 400 is the rule's figure. This is a small inconsistency in the lesson.
7. **Terms used before they are defined or never defined:** the event loop in section 2 before section 3, a proxy (sections 3 and 6), Kubernetes (section 5), swap and pages (section 7), and a listening port shared by workers (section 5).
8. **Sections 6 and 8, credit and half-reply questions.** The reader asks what happens to the credit and to the half-stored reply when a reply is cut. The lesson does not say in the main line.
