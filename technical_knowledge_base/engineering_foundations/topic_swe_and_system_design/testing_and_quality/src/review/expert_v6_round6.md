# Expert review v6, lesson 3, 2026-12-21 (round 6: changes since v5 only)

No Docker. Script: <review dir>/expert_l3/v6/r6.py (reads the page's run JSONs).

## Errors
1. S9: "Section 5's fault tests take under a second and would fit the integration job". Not true of the file. In l3_model.json the xfail test test_model_hang_without_a_deadline... takes 3.03 to 3.05 s in each of the 3 repeats, because the stub stalls for 3 s. pytest reports "4 passed, 1 xfailed ... in 5.32 to 5.34s", and 1.4 s of that is the container start. Correction: "Section 5's fault tests take about 5 s with their container (3 s of it the deliberate hang) and would fit the integration job".
2. S9: "they are left out only because they are this lesson's lab tests" contradicts "It holds the app's tests and section 4's property tests". The property tests are lab tests too: make_ws.py line 33 copies src/ci/test_auth_property.py into tests/unit. test_spend.py (section 3) is also a lab test, and it is also left out without being mentioned. Correction: "the workflow holds the app's own tests plus the property tests that carry section 4's fix; the other lab tests (section 3's race, section 5's faults) would fit the integration job but are left out to keep the example to the fix it ships".

## Doubtful but defensible
1. S9: "or a nightly job without the CI profile". On GitHub a nightly job also has CI=true, so Hypothesis loads the ci profile there too unless the job opts out. Add how: e.g. `pytest --hypothesis-profile=default`.
2. S5: "A deadline is ... for the whole call (... its deadline applies to each attempt)". In main.py R.call wraps only first_token, and resilience.py line 82 applies wait_for to that coroutine. In process (ASGITransport buffers) that covers the whole reply. Over a network it covers the time up to the first token, not the stream. "for the call up to its first token" would be exact.
3. S7: "The whole mutmut run took 0.56 s". It is one run (l3_mutation_recheck.json), not a median of three as the setup aside states for timings. Say "one run".

## Checked and correct
- Hypothesis 6.177.1: CI with any value loads the ci profile at import (derandomize=True, database=None). run_local.py sets CI=true; l3_ci_nopin.json passes 3 of 3. The four steps are in order, result first. ci.yml: integration needs unit, postgres:17.6.
- S6 and S9 agree on the level of test_model_call.py.
- S2: one_statement matches spend.py. With the pause, all 50 read 10, so 50 are charged and the balance ends at 9.
- S3: the race paragraph is consistent: the last stale write wins, 0 to 9, 800 of 800.
- Regression test: one definition (S1 and the summary).
- Summary: the four bugs are right, and the last three are in the send handler (main.py 236 to 275).
- Numbers: 0.095 or 0.099 s against 0.01 s; mutmut 0.56 s; 1.3 + 3.1 + 0.5 = 4.9 s; 6.5 + 0.37 = 6.9 s.
