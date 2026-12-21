# Expert review, lesson 1, v1

Scripts: ~/kb_data/swe/review_work/expert_l1/; Docker under the lock, nothing left running.

## Errors

1. **Workers: real uvicorn behaviour, misexplained.** "Four processes on four cores finish 532, 2.8 times as many ... because the work did not spread evenly." A4: "the loaded numbers in section 5 are not affected by it in any way we could see."
   - **Cause of the 46 ms.** With --workers, uvicorn 0.37 binds `socket.socket(family=family)` (proto 0; config.py bind_socket), so asyncio's `_set_nodelay` never sets TCP_NODELAY; h11 writes headers and body separately: Nagle plus delayed ACK, about 40 ms.
   - **Reproduced:** /healthz 0.08 ms with one process, 41 ms with --workers 2, 0.08 ms with TCP_NODELAY patched in.
   - **It drives the loaded numbers:** workers4 loaded p50 is 47.0 ms in every repeat, capping each connection near 21/s, so a worker with few connections idles; the uneven split is a symptom.
   - **32 users, 4 workers, locally:** 591/s, split 2551/2505/669/222; with TCP_NODELAY 1003/s (4.0 times one core), even.
   - It also makes workers4_async's p99 143 ms, 40 ms worse than one loop, not "no better". Fix section 5, the summary and A4; rerun with nodelay patched (my conc_app_nd.py).
2. "256 MB in all as docker image ls counts it (unpacked), of which 180 MB is the slim Python image."
   With the containerd snapshotter, 256 MB is DISK USAGE: unpacked (about 196 MB, the layers summed) plus compressed content (60.2 MB); 180 = 134 + 45.5. Unpacked: about 196 MB, base about 134 MB.
3. "A 4xx tells the client not to send the same request again unchanged." Too strong. 429 (this section's own Stripe box) and 408 invite a retry unchanged (RFC 6585 section 4; RFC 9110 section 15.5.9).
4. **read_messages:** `limit: int = 20` is unbounded; limit=0 returns the whole history (8 of 8 in my run), a negative one all but the first k. Contradicts "The limits matter as much as the types" and A3's API4 row. Use `Query(20, ge=1, le=100)`.
5. "A container that goes over its memory limit is stopped by the kernel's out-of-memory killer, not slowed down." Too strong: by default it "can use as much swap as the --memory setting" (Docker, "Resource constraints"; this host has swap), so it slows first; the OOM killer "kills processes in a container", ending it only if PID 1 dies.

## The flagged unknowns

- **Threads at 600/s finishing 210/s: a lab fault.** The container's soft open-file limit is 1024 (host: 1,048,576). In Docker (published port, container IP, host network, with or without memory cap and seccomp): 205--225/s at about 0.3 cores. Same server and cores outside Docker: 391--394/s (no uvloop or httptools either side); with `ulimit -n 1024`: 253/s and 537,167 "Too many open files" log lines. Name this in the aside and rerun with `ulimits: nofile: 65536`; a good production lesson too.
- **httpx async at 47/s: client confirmed.** Outside Docker, stub at 100 ms, 600/s: httpx 126/s, p50 7.7 s; aiohttp on the same route 583/s, p99 103 ms. The 47/s and failures are probably worsened by the same 1024 limit (two connections per call); untested.
- **46 ms:** explained in error 1.

## Doubtful but defensible

- AnyIO's pool is a limit of 40, not "a fixed set of threads made once" (lazy, retired after 10 s idle).
- need_user: `Bearer ².x` gives 500, not 401; "needs no lookup" though it checks `users`.
- The Dockerfile excerpt drops `COPY app/schema.sql app/seed.sql ./`; the code is five layers, so "rebuilds only that layer" is loose.
- A6: one graceful timeout wraps both the connection waits and the background-task waits.
- Anthropic's event list omits content_block_start/stop and message_delta.

## Checked and correct

All 13 captured exchanges and the stream (replayed on v1, identical); all arithmetic; every median and spread against its JSON; the first-ten timeline; lesson 0's numbers (numbers.json); exit codes and shutdown order (uvicorn server.py); dash as PID 1; pinned versions; Stripe 100/25; slow_callback_duration 0.1 s; fetched today: OWASP 2023, nginx 2.5 MB, Kubernetes 30 s and KILL, docker stop 10 s, FastAPI quotes. Not re-fetched: RFCs, PEP 703.
