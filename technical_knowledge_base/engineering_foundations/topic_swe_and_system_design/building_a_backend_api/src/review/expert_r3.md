# Expert review, lesson 1, round 3

Changes only. Script: ~/kb_data/swe/review_work/expert_l1/r3/poll_batches.py. No Docker used.

## Error

1. **Section 4 aside:** "Each time the blocking handler's 100 ms ends, the loop gets the thread back for a moment and reads whatever has arrived meanwhile: about five new requests".
   - asyncio's `_run_once` runs every callback ready when the pass began, then polls once. With N handlers queued, the next poll comes after N x 100 ms and reads about 5N requests.
   - My script (plain asyncio, as in the image: no uvloop; 50/s, 100 ms blocking handlers) counted 1, 5, 33, 168 handlers between polls, the same growth as round 2's 0, 23, 62, 211.
   - Fix: "the loop checks its sockets only after running every task that was ready when it last checked; while N requests sleep in turn, about 5N more arrive, so each pass is longer than the last." The growth of about 40 a second and the conclusion stand.

## Doubtful but defensible

- **Section 8 aside:** "The first two runs above used the image's 30 s". shutdown.json ran v1 with its own command carrying the same 30 s, not the image's CMD. Say "the same 30 s as the image".
- **A10:** says nagle ran with the raised limit. That is plausible, and harmless either way (one request at a time), but no JSON records nofile. Record it.
- **World image:** recommend the world Dockerfile drop to about 25 s.

## Checked and correct

- **Section 4:** probe.json repeat 1: 101.3, 1.2, 1.2, 55.8, 858.2, 804.4, 3,715.4, 6,936.6 ms. The maximum is 13,162.6 ms; 8, 8 and 9 checks.
- **Section 7:** the caption matches the text. Five code COPY layers. WORKDIR, ENV, EXPOSE and --require-hashes match the world Dockerfile; the 0.0.0.0 explanation is right. 381 and 198 ms are the medians of container.json.
- **Section 2:** the six steps are correct.
- **asyncio's 1 s pause:** EMFILE leads to `_remove_reader` and then `call_later(ACCEPT_RETRY_DELAY)`, logged.
- **A10 dates:** call_* ran 2026-12-21 00:02. probe, stubdirect, stream, shutdown, container and capture (22:15 to 22:35) ran before conc (23:40), cpu and thrcap. All stayed under 1,024 connections (async_blocking@50 peaks near 400).
- **Intro and section 1:** the 39.2 s explanation, the token wording and "OWASP ... first" are correct.
- **Section 8:** the PID 1 explanation matches pid_namespaces(7): only handled signals reach init, even from an ancestor namespace. The dash single-command run is 137 x3 with the new message answered 200. Kubernetes's grace period defaults to 30 s.
- **SSE capture:** blank lines are shown (pre-wrap) and match capture.json.
- **Section 5:** 1 / 0.00533 = 187.6, so 188. Connection reuse matches run_lab.py's keep-alive connector.
