# Checker v5: explanations against the lesson

## Per section

**Where we are:** correct and complete (puzzle rows, 24 tests, nine ideas).

**1 Unit tests:** correct, thin. Skipped HMAC, the circuit breaker and retry budget. The reader's "regression test" contradiction is real: section 1 says "a test written for a bug" (mostly before the fix), the summary table says "a test written for a fixed bug".

**2 Test doubles:** correct (exactly 10 on the plain fake, 50 charged with the pause). Skipped the correction that an await yields only on something not ready, and the contrast with a Postgres round trip. The lesson never explains why the pausing fake ends at exactly 9.

**3 Integration tests:** correct (800 of 800, 40 to 50 charged, 1.3 s, 0.09 s, 3.1 s, the CHECK backstop). Skipped the 10-connection pool as the reason spends overlap, and the "refused only if its read saw 0" mechanism.

**4 Property-based testing:** correct and complete (input 88, '²' shrink, 9 and 41 of 50, three crashes, the ASCII and 18-digit fix, @example). The "found nothing in 50 seeds at both budgets" result appears only as a question.

**5 Fault injection:** correct (0.313 s with 503 and refund, 3.0 s empty reply kept, xfail until lesson 11, points A and B). Skipped the error row, the two-links explanation, and the non-streaming network cut (500, credit kept, untested). Whether FastAPI's test client also buffers is not answered by the lesson.

**6 End to end and pyramid:** correct. Skipped the levels table numbers. Slip in a question only: "about 1.5 s apart" is really about 2 s (4.9 s against 6.87 s).

**7 Coverage and mutation:** correct (77%, 60%, 100%, 0%, 16 and 23 of 23). Skipped the lab and crash against value mutants. The lesson counts "4 arcs: two ifs" and ignores the ternary in user_from_token without saying so.

**8 Flaky tests:** correct (4.7% of 12,000, 5% predicted, "the assert, not the seed", 100 of 200 orders, monkeypatch). Skipped why jitter exists.

**9 CI:** correct (two jobs, three versions, 12 s revert run, CI profile, CI alone passes the revert without pins). Skipped that fault and end-to-end tests sit in the slower tier.

**Summary:** correct (nine ideas, puzzle answers, lesson 4 hand-off). Skipped the terms table.

No explanation states anything wrong against the lesson. Nothing was added beyond the reader's own questions and small inferences ("reference app").

## Where the lesson itself is probably unclear

1. Section 9 "What runs where": one long paragraph; who enables Hypothesis's CI profile is unsaid; the key finding is one short sentence. The reader dropped the slower tier from the explain-back.
2. Section 9 against section 6: test_model_call.py is listed as Integration in the levels table, yet fault tests are "slower tier" and absent from the integration job, with no reason given.
3. Section 3: "does not need to be lucky" then "still a race" reads as contradictory; how the balance reaches 0 to 9 is not walked through.
4. Section 5: the deadline definition ("per attempt; these tests make one") and the one-sentence two-links paragraph.
5. Section 2: one_statement is never shown; the balance of 9 is unexplained.
6. "Regression test" is defined differently in section 1 and the summary.
7. Section 7: the arc count ignores the ternary.
