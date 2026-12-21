# Expert review v1, lesson 3, 2026-12-21

## Errors
1. S9, "An excerpt, verbatim": it is not verbatim. ci.yml has runs-on and timeout-minutes, the service's env (POSTGRES_PASSWORD...) and ports, and env TEST_DSN. The excerpt's integration job lacks them: there is no runs-on, and postgres will not start without a password. Fix: say "abridged", or show those lines.
2. S8 aside, garbled text: "pytest --randomly-seed=the printed seed (-p randomly -p "randomly_seed=…") replayslt;seed…gt;". It comes from a nested <code> in parts/20_read_i.html. Fix: "pytest -p randomly --randomly-seed=<seed>".
3. S1 aside: "A message after a comma ... replaces the generic text." pytest 8.4.2 prints both. Run here: "AssertionError: the user waited 3.03 s" then "assert 3.0324 < 1.0" (pytest docs: "printed alongside the assertion introspection").
4. S7 header "Branches taken both ways" with 61 of 102: coverage.py counts branch arcs (102 possible, 61 taken, 21 partial; l3_integ.json), not ifs taken both ways. Fix: "Branch arcs taken".
5. S6 levels table: "Tests here" and "Run" are the app's 14 and 10 tests. "Caught" credits other tests: the property test is not among the 14, and the lost update and the hang were caught by test_spend.py and test_model_call.py, while the app's 10 all passed.
6. S4 and summary: "a non-ASCII character after the id ('1.é')" and "a non-ASCII signature" are too narrow. Any non-ASCII character in the token raises, including in the id ('٠' passes isdigit and int; it is one of the page's own shrunk inputs). There is also a third crash the page omits: an id of 4,301 ASCII digits raises ValueError (int's digit limit). The fix's "at most 18" closes it, unexplained.
7. S8: "between 0 and the cap". The fixed test asserts <= backoff_delay(attempt); the cap is 8.0.
8. S7: "every one a wrong value ... check only that a delay is positive". One survivor is parse_retry_after's max(1.0, ...), not a delay (killmatrix.json).
9. Advanced (my subagent's findings; I confirmed the first):
   - A11 renders "${{{ matrix.python }}" and ci-${{{ github.ref }}.
   - The unit job's -m "not slow and not gpu" also runs the @integration tests, which have no database there.
   - --strict-markers without an integration marker fails collection.
   - The nightly schedule shares the concurrency group of pushes to main, so a merge cancels it.
   - "Reading A7" should be "Reading section 7".
   - A10's "Try it below" and "The figure shows" point to nothing in the Advanced tab.
   - A6's "cache the database" does nothing under the CI profile (database=None).

## Doubtful but defensible
- "the same seed makes the same inputs" holds only for the same test code and the same Hypothesis version. My own harness at seed 0 failed first at input 87. Latin-1 at 100 inputs found it 8 times in 50, not 7. The page's own script reproduces its numbers.
- S9 "3 of 3 runs" without pins: with derandomize on, that is one search run three times.
- S3 "49 or 50 charged": my unpinned Postgres charged 46 to 50 (balance 1 to 9). It still caught the bug in 200 of 200 runs.
- "removes it when the run ends": with Ryuk disabled, a killed run leaks the container.

## Checked and correct
- The auth code and the 14 unit tests match the world code. I reran them.
- The fakes give (10,0) and (50,9) in 200 of 200 runs; with no check, the balance ends at -40.
- My own Postgres 17.6 race, under the docker lock: the broken spend caught 200 of 200, the one statement 0.
- My own Hypothesis 6.177.1 sweep: 9/50 and 41/50, medians 54 and 351 (the page says 353), 36 ValueError and 5 TypeError, the shrink '²²' to '²0' to '²', and the fix 0.
- The ci profile (derandomize, database=None, the CI env var), read in the installed source.
- The httpx 0.28.1 ASGITransport buffering. The cut is refunded in-process (ConnectionResetError is an OSError) and not over the network (RemoteProtocolError raised in events()).
- Every run-JSON number: medians, coverage 77/60/74 and auth 13/4, flaky 563 of 12,000 and about 10 spread, 100 of 200 orders, the CI step sums, 1.71 s health, 16/26 tests, the seeded counts.
- The mutation results: 23 mutants, 16 and 23 killed, 10 by crashes.
- checkout v7.0.1 and setup-python v7.1.0 exist (gh).
- Every At scale quote, verbatim: SWE at Google ch. 11, 13 and 23, Wacker (2015-04-22), Micco (2016), the Petrović PDF, Bornholt.
- Docker: my container and its volume were removed.
