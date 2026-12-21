# Expert review, lesson 1, round 4

Only the round 3 changes. No Docker used; checks read the run JSONs, requirements.txt and the page.

## Errors

None.

## Doubtful but defensible

- **Summary:** "finished 593 of 600 waits a second". In conc.json async@600, every request was answered (ok = sent in all three repeats, e.g. 5,996 of 5,996). 593 is the lesson's measure, and the gap is the last reply's 100 ms in the 10.1 s span, not lost requests. "of 600" reads as 7 a second unfinished. Suggest "answered all 600 a second (593 by the lesson's measure)", or drop "of 600".
- **Section 5:** "235 ms against the loop's 170; why was not measured". This matches cpu.json (234.5 against 169.8) and is honest. The thread p99 spread is 14.5% (224 to 258) against the loop's 1.1%. A likely but unmeasured cause: the GIL's 5 ms switch interval hands the core between threads unevenly.
- **Section 4 aside:** "the check waits behind all of them". Within one pass, tasks run in the order the selector returns them, not strictly in arrival order. A Starlette request also takes more than one pass. As a picture it is right, and it fits probe.json (8 to 9 checks, 13.2 s maximum).

## Checked and correct

- **Section 4 aside:** the pass model matches Python 3.12's `_run_once`: one select, then the ready callbacks and due timers are queued, then `ntodo = len(_ready)` callbacks run; anything they schedule waits for the next pass.
  - 100 ms x N at 50/s gives 5N arrivals. The counts 1, 5, 33, 168 grow about 5x per pass.
  - There is no uvloop or httptools in requirements.txt, so the loop is plain asyncio.
  - The r2 and r3 script folders exist.
- **Health-check clause:** correct as a general statement. A failed readiness check means no traffic; a failed liveness check means a restart.
- **Drain sentence (opening, section 8):** in shutdown.json, the new message at 1,301 ms was turned away (connection reset) in all 9 graceful, long-reply and bounded runs, and answered 200 in the shell runs.
- **Summary httpx clause:** the loop reached 97.25/s against 593 (conc_call_threads_call_async.json, ok = sent). The earlier 47 is 46.65 in conc_r0_nofile1024.json, with failures.
- **Section 6:** the snippet starts at `async for line in r.aiter_lines()`, so the explanation of r is needed, and it is right. `event: done` is a named SSE event type, so EventSource sends it to a "done" listener, not to onmessage.
- **Section 7:** requirements.txt has 39 pinned packages and 151 sha256 hashes, checked with --require-hashes.
- **Section 8 aside:** "the same 30 s as the image" matches the cmd in shutdown.json.
- **Nagle rerun:** nagle.json (2026-12-21 00:29) records nofile 65,536 for the app and the stub in every repeat. Its medians are 0.139, 41.622, 41.002 and 0.138 ms, matching the page's 0.14 / 41.6 / 41.0 / 0.14. A10's claim is now backed.
- **Opening split:** the meaning is unchanged and correct.
