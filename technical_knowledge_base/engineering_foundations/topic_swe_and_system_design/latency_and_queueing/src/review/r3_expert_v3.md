# Lesson 5 expert review v3 (round 3: changes only)

My scripts are in (outside the repo) md4_v3.py and md1_wait_v3.py.

## Errors

1. **Section 6 aside:** "average is 55.7 ms with a standard error of about 0.4 ms".
   - The page's four seeds happen to cluster.
   - Over 16 fresh seeds of 4M arrivals, the per-seed SD is 1.53 ms (mean 55.4, range 52.8 to 57.6). So a four-seed mean's error is about **0.8 ms**.
   - **Fix:** "about 0.8 ms". The "7% below" still holds.
2. **Section 2 aside:** "Together, about 1 ms. A read that never waits therefore takes about 5.2 ms".
   - On means, 4.39 + 0.42 + 0.6 = 5.4 ms.
   - 5.2 is a median: the client p50 4.64 plus a lag of about 0.56. The cited even-arrival p50s are medians too.
   - **Fix:** "about 5.2 ms at the median, 5.4 on average".
3. **Section 3, Kendall:** "M for random (... or work spread at random, many short and a few long)".
   - M is exponential work (c_s = 1). Other random work is G.
   - As written, section 4's c_s ≥ 2 work would count as M.
   - **Fix:** "M: exponentially spread work (c_s = 1)". Sources: Kendall (1953); Harchol-Balter (2013), M/G/1 chapter.

## Doubtful but defensible

- **Run (a), "one request traced":** it is a Server-Timing split over 2,000 sequential reads, not a trace. The word clashes with OpenTelemetry tracing. Suggest "one read's time split into parts".
- **Opening, "cannot hide its own line by delaying the next send":** this is true where the generator has limited connections. For this open-loop generator, timing from the schedule mainly adds its own send lag, and section 2 discloses that.
- **Crommelin:** add the pages, 41-50.
  - The Franx reference matches Crossref (ORL 29(5):221-229, DOI 10.1016/S0167-6377(01)00108-0).

## Checked and correct

- **Fixed part (knee.json):**
  - Lone client means are 5.00, 4.79 and 4.815. Minus S that is 0.62, 0.40 and 0.42 (median 0.42).
  - The 0.45 offset is the median of per-repeat p50s (0.676, 0.444, 0.45).
  - Lag means are 0.56 to 0.71. The lines sit 0.42 + 0.6 - 0.45 = 0.57 ms low.
  - 14.2 ms = 4.39 + 8.8 + about 1.
- **Timer:** 4.27 to 4.33 ms. 222/s is 97.5% busy. Uvicorn is now marked as inferred.
- **Mean against p99 (my mpmath):**
  - The M/D/1 wait p99 is 14.65, 45.49 and 197.38 ms at 50%, 80% and 95%: a ratio of 3.10.
  - The latency p99 ratios are 2.58 and 4.02. The measured ratio is 6.2.
  - P(wait > 0) = rho.
  - The mechanism is sound.
- **even_lindley.py:** it reproduces p50 5.25, p90 6.16 and p99 9.46 ms.
  - Its service tail (base 4.32 + 2.8 to 5.2 ms for 1%) is wider than the measured app p99 of 6.62, so the argument is conservative.
  - 22.8 ms and the p90s of 15.3 to 16.2 match.
- **Section 6:**
  - At 80%, P(wait) is 0.596 against 0.8, and the conditional wait is 4x shorter. The second effect is the larger, as stated.
  - 1.96S and 1.03S are correct, and so are 914/868 and 4.61 against 4.38 ms.
- **Run (a):** 3,712.3 x 17.18 ms = 63.8. "About 60 others" checks.
- **Kingman:** both changed sentences are correct.
