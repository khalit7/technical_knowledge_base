# Expert review v5: SWE lesson 0 (round 5, changes only)

Arithmetic: expert_l0/r5_check.py. No Docker run.

## Errors

1. Section 5, the SSE intro: "...are left out, its times are the run's medians". The block now shows `"db": ..., "model": ...`, so it has no times. Say "and so are its times (in the aside)".

## Doubtful but defensible

1. Section 6, "The rest of the 0.44 ms is spent outside the app's core". The 0.257 ms is CPU per read under the 8-user loop; the 0.44 ms is one read at a time. Say "roughly the rest".
2. Section 6 aside, 99.6%. Per repeat: 99.54, 99.72, 99.57, median 99.57, so it is correct, and 99.7% from the rounded medians is correct too. But the same method gives 100.2% at 64 users, and CPU s / k6 wall gives 95.7%. "About 99%" is safer than one decimal.
3. Section 8, retries row. 66%, 14% and 3.8 match the medians (3.775). The 66% spans 46--73% (spread 0.42), so "about two thirds" is better. The pool cause is inferred: the run has no pool-wait metric. It is consistent: wait_for wraps the acquire, and 566 attempts/s needs far more than 10 connections. Better: "queued for the pool of 10 and timed out there".
4. Section 7: "each machine can believe its own timestamp is newer". Two machines comparing the same timestamps agree; the real failure is a lease that one drifting clock thinks has ended. Suggest: "a lease one machine's clock says has ended can still be running on another's, so both act as leader."
5. Section 5's summary and the puzzle answer still quote "database 8.2 ms, about half of it the two commits", which only the closed aside now gives.
6. Course list: "each meet one wall". Align with section 7's "at least one wall".
7. "By the app's own clock, 99.6% of it": the ratio is the app's 2,519.3 over the client's 2,528.5. Drop "by the app's own clock" in the main line.

## Checked and correct

- 143 ms: 2 x 8 + 8 + 78 + 41.2 = 143.2. It is labelled an estimate.
- Section 3: under Read Committed both transactions can read balance 1. The UPDATE waits for the row lock and re-evaluates WHERE on the new row version (PG 17 sec. 13.2.1), so the second finds 0.
- Section 1: 503 matches main.py (reads on BreakerOpen; messages on model failure, with a refund). 409 matches l.223. "Usually on another machine" is in the main line.
- Cancelled sync commit: PG's WARNING/DETAIL ("already committed locally, but might not have been replicated") matches the page.
- Section 5: 41.2, 35.1, about 6, 2,528.5, 99.6% (99.64). Aside arithmetic correct.
- Section 7: no products or numbers in the main line. Queue against log and async default are right.
- Section 8: stampede is defined in-row. The cache row's 5 ms setup, 0.4 and 6.0 match run (d). Postgres 11.8% of a core.
