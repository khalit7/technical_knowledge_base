# Expert review v6: SWE lesson 0 (round 6, changes only)

Arithmetic: expert_l0/r6_check.py. No Docker run.

## Errors

1. Section 5: "(why is owned by the inference course, in its lesson 1, now being written)". This is out of date. The inference course's lesson 0 is now published, and it is the root page this sentence links to. Its section 3, "Prefill and time to first token: why does the first token come first?", owns this. Correction: "(the inference course's lesson 0 owns why)".

2. Section 3: "so a second message spending at the same time waits, then sees the new balance and finds no credit left". The "last credit" framing is gone, so a reader takes away that any message sent at the same moment is refused. With a balance of 5, the second waits, re-checks on 4 and spends. Correction: "so a second message spending the last credit at the same time waits, then sees the new balance, 0, and is refused". Source: PG 17 sec. 13.2.1 (the second UPDATE waits for the first to commit, then re-evaluates WHERE) and sec. 13.3.2.

## Could be misread

3. Section 2: "The proxy usually opens its own encrypted connection to the app, so messages are decrypted at the proxy". The "so" gives the wrong cause: messages are decrypted there because the user's TLS connection ends at the proxy. Suggest: "The user's encrypted connection ends at the proxy, so whoever runs it (a CDN company, for instance) can read the messages; it usually opens its own encrypted connection to the app."

## Doubtful but defensible

- Section 1, "one process with one thread". Uvicorn's default is one worker: no --workers flag, and WEB_CONCURRENCY is not set. But `GET /metrics` is a plain `def` (main.py l.124), so it runs in anyio's thread pool. "Handles requests on one thread" is exact; the conclusion about cores holds anyway (the GIL).
- Crash aside, "written later, at checkpoints". The background writer, and backends evicting pages, also write pages. Replay starts from the last checkpoint. "At the latest at the next checkpoint" would be exact.

## Checked and correct

- Row locks last until the transaction ends and do not block plain reads (PG 17 sec. 13.3). The commit waits for the WAL flush: the stack keeps synchronous_commit and fsync at their defaults.
- Section 7: the definitions of services, takeover, leader and lease, and the lease clock reason, are right.
- etcd: 1.231, 1.894 and 1.618 round to 1.23, 1.89 and 1.62. Spread 0.663/1.618 = 0.41 (0.407 from the rounded repeats).
- Section 6: per repeat, 99.54, 99.72 and 99.57% at 8 users and 100.2% at 64; 95.7% against k6 wall time. "About 99%" is right.
- Retries: "about two thirds" (repeats 46--73%), 14% and 3.8 are right, and the pool cause is correctly marked as inferred.
- Section 8's glosses, the summary rule (Little's law with no think time), section 5's closing paragraph, the puzzle answer and "at least one wall" are aligned.
