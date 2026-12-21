# Expert review, lesson 1, round 2

Changes only. Scripts: ~/kb_data/swe/review_work/expert_l1/r2/. No Docker; one run outside Docker, stopped.

## Errors

1. **Section 4:** "the health check waits behind about 4 sleeping requests at the median ... the ones queued before it in that pass." The wait grows; it is not stable.
   - probe.json async_blocking, repeat 1: 101, 1.2, 1.2, 56, 858, 804, 3,715, 6,937 ms; repeat 3 reaches 13.2 s. Only 8 or 9 checks were sent, each delaying the next.
   - My rerun (hcapp.py, same load, uvicorn 0.37): blocking handlers run during each check were 0, 23, 62, 211; live tasks on the loop grew to 362.
   - Why: requests already read wait on the loop as tasks, in order, and the check queues behind all of them.
   - Fix: "behind every request the loop has read and not yet run, a line that grows with the load (none to about 70, 6.9 s, in 10 s)".
2. **Section 7 caption:** "A code change rebuilds only the top layer" contradicts the new text (5 COPY layers, "from the changed one onwards"); in parts/20_read_g.html.

## Doubtful but defensible

- **Open-file aside.** On EMFILE, asyncio 3.12 (selector_events._accept_connection) stops accepting for ACCEPT_RETRY_DELAY = 1 s. It also logs up to `backlog` (2,048) tracebacks per event, hence the 537,167. Add "stops accepting for a second at a time".
- **A10:** "Every run was made on 2026-12-20", but call_* ran 2026-12-21 00:02. probe, stubdirect, stream, shutdown, container and capture predate the raised limit; they stay under 1,024 connections, so they stand; say so.
- **"1 ÷ 0.0053 s, roughly 188":** it is 188.7; 188 needs 5.333 ms.
- **Section 8 port forwarding** "accepts ... opens its own connection": true of docker-proxy for 127.0.0.1, which is on here. Outside traffic goes through NAT; add "here".
- **World compose files** set no `ulimits`; suggest nofile 65536.

## Checked and correct

- **Numbers against the JSONs:** 392.97, 394, 390.5, p99 112.5 and 5.18 s; call_* 385.2 and 97.25 (85.6 to 121.9, none failed); cpu 191.8, 183.2, 740 (3.86x), 188, nagle 529 (2.76x); Little's 32 ÷ 191.8 = 167; worker splits 1,868/1,859/1,858/1,849 and 1,898/1,894/855/643; 32.8 (154/494, 15.47 s, giving 31.9); p99 103.4, 103.0 and 142.8; 0.14 against 41.0 ms; A10 spreads.
- **Nagle mechanism:** uvicorn's bind_socket uses `socket.socket(family=)`; asyncio's `_set_nodelay` needs proto TCP; the lab patch is sound.
- **Image:** 88 + 4.79 + 41.4 = 134, + 61.5 + 0.15 = 196, + 60.2 = 256. The Dockerfile excerpt matches the world's file exactly.
- **4xx wording:** RFC 6585, RFC 9110 15.5.9.
- **Limit:** `[-0:]` and `[3:]`; Query bounds; A3 API4 row updated.
- **Swap and OOM:** per Docker docs; this host has swap.
- **Section 2 drawing:** one loop, AnyIO's limit of 40.
- **Section 8:** exit-code box reconciled (0; 143 through `raise_signal`, server.py:331; 128 + n); init and pod defined; one timeout covers both waits.
