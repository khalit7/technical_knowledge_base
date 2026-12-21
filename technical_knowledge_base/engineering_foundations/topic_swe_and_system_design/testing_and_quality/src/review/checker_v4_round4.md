# Checker v4: lesson 3 against the cold reader's explain-backs

## Per section

Every explanation is correct against the lesson: I found no wrong statement in any of them. Differences are omissions and two small additions.

- **Opening:** says the cut user "paid and got no stored reply" and omits "got 5 tokens". Skips 800 of 800 and 40 to 50.
- **1 Unit tests:** skips the HMAC detail and the breaker's numbers.
- **2 Test doubles:** "charges 50 ... as Postgres would" smooths over the table (pausing fake: 50 charged, balance 9; Postgres: 40 to 50). The pause position is the reader's correct guess; the lesson never shows that code or `one_statement`.
- **3 Integration:** correct. Added by the reader, not in the lesson: "5 waves of 10 connections would leave about 5" (a guess). Skips the CHECK-constraint point.
- **4 Property:** correct (input 88, '²', 9 of 50 against 41, the 18-digit fix). Skips the shrink path and the `@example` pin as a step.
- **5 Fault injection:** correct. Skips the normal and plain-error rows and the sketch's fourth outcome ("if not streaming: a cut here: 500, credit kept"), which is drawn but not in the table.
- **6 Pyramid:** correct. "0, 4.4, 6.5 s": 4.4 is the reader's sum of 1.3 + 3.1, right but not stated.
- **7 Coverage and mutation:** correct (77%, 60%, cache 0%, 16 of 23 against 23). Skips which 7 survived and why.
- **8 Flaky:** correct (4.7% of 12,000; 100 of 200 orders).
- **9 CI:** correct (three runs, outcomes, cheapest first). Skips the pinned '²' and '1.é', the point that CI replays a fixed search and finds nothing new, and the timings (29, 28, 12 s).
- **Summary and figures:** correct. One flag: the summary says unit test = "one function", section 1 says "one function or class".

## Lesson text that looks wrong

- Section 7, survivors aside: "max(1.0, seconds) where max(0.0, seconds) belongs, which survives because no test sends a negative value". The two differ for every value below 1, so the stated reason is probably incomplete. I did not check it against the mutant list.
- Section 1: "most of this lesson's tests start as" regression tests (written after a fix). Section 5's xfail test covers a bug still unfixed.

## Where the lesson is probably unclear

1. **Section 5 setup.** `hang` is defined as "never answer", but the shown test and table stall 3 s, then store a reply. `max_tokens: 3` sits beside "5-token" replies. The ASGITransport sentence packs three names together, and its reason is in a closed aside. The reader still got the cut result right.
2. **Section 2, the await correction.** "socket" and "a real yield" are undefined, and the pausing fake's code is not shown.
3. **Section 9, "What runs where".** "derandomize", "CI is set" and "one fixed search" are explained only in a closed aside. The reason for choosing determinism is never given.
4. **Section 4, second-crash sentence.** Two cases and two examples in one clause.
5. **Section 3.** The lesson does not explain how only 40 can be charged. The sketch's `how` and pool come from nowhere. "Load small data per test" sits beside the app's 600,000-message tests.
6. **Sections 7 and 8.** "The earlier version of this page" means nothing to a learner.
7. **Sections 6 and 9.** An end-to-end tier that runs nightly could let the cut-reply bug be re-merged for a day. The lesson does not say how that is handled.
