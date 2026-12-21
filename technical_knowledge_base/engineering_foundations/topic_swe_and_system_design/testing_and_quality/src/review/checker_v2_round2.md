# Checker v2: lesson 3 against the reader's EXPLAIN BACK answers

Verdict: every explanation is correct against the lesson. I found no contradicted statement, only omissions, two loose phrasings and a few additions.

## Sections

- **Where we are, Figure, Summary:** correct. The table's pass/fail preview is skipped.
- **1 Unit tests:** correct. Skips the arrange/act/assert names and the breaker's monkeypatched clock test.
- **2 Test doubles:** correct (10/0 pass; with the pause 50 charged, balance 9; mock point). Skips the mock-use exceptions and the app's own seams.
- **3 Integration tests:** correct (49 or 50, 200 of 200, 1.3 s, 3.1 s). Skips the digest pin, the DSN, the app's 10 integration tests (0.5 s) and the 0-of-200 row.
- **4 Property tests:** correct (input 88, shrunk to '²', three crashes, 9/50 against 41/50, 18-digit fix). Skips the shrink path and the 36/5 ValueError/TypeError split. Slip in the reader's LOST AT: "figure caption ... input number 54". The caption says 88; 54 is the table's median.
- **5 Fault injection:** correct. Loose: "waited the full 3.0 s and was charged" omits that a 200 reply was also stored. Skips the first two table rows.
- **6 End-to-end tests:** correct. Loose: "three such tests confirmed the crash and found the cut" leaves out that the first journey passed (200, 99 credits). Skips the 6.5 s and 0.37 s costs.
- **7 Coverage and mutation:** correct (77%, 60%, cache 0%, 7 of 23, 7 tests kill all). Addition: "51 ifs, 20 both ways, 10 never reached" is the reader's own arithmetic. It is consistent with 61 of 102 arcs but not stated.
- **8 Flaky tests:** correct (4.7% of 12,000; the assert is the fix, the seed only repeats; 100 of 200 orders).
- **9 CI:** correct. Skips the YAML details (concurrency, service env, ports, health check) and caching.

## Where the lesson itself is probably unclear

1. **Section 5, the cut.** The handler's branches ("catches OSError and refunds", "no refund") are never shown, and neither is `app_client`. ASGI is never expanded. A short handler sketch would fix it.
2. **Section 8, the fixed jitter test.** "7,000 draws" and "second draw at attempt 3" refer to code that is not shown, so the seed-against-assert logic cannot be rebuilt.
3. **Section 9, the repository switch.** Sections 1 to 8 say the app is "unchanged". Section 9 uses a repository with the fix and split test folders, and never says where it comes from.
4. **"None of these bugs" in section 6.** It reads as contradicting section 3, where the app's own `test_concurrent_spending_never_overdraws` makes the spend claim. The test name says "overdraws" but the claim is min(n, b) charged, and the balance never went negative.
5. **49 or 50 against lesson 2's "all 50."** The lesson does not reconcile them.
6. **The opening table.** All three rows are "run on the app", but only two are real v3 bugs. The spend rewrite is a teammate's hypothetical change, and the table does not say so.
7. **Section 3's definition paragraph.** Ryuk, the digest, `driver=None` and the DSN arrive together, and Ryuk is never explained.
8. **Section 2's "stub".** The model stub streams timed replies like a working fake, which clashes with the section's own definitions.
9. **Section 4, "Median input at the first failure."** It reads as the failing string, not an index.
10. **Section 1 timing.** "Microseconds" and a heading saying "milliseconds" sit beside 0.07 s for 14 tests, about 5 ms each.
11. **Section 8, quarantine.** It is not told apart from section 5's xfail.
