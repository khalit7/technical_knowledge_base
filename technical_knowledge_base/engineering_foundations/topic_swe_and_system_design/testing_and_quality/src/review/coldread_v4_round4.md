# Cold read, lesson 3 (Testing and quality), text v4

Reader: ML engineer, PyTorch daily, knows only lessons 0 to 2 as their summaries state them.

## Opening: Where we are, the puzzle table, the setup, the core ideas

1. LOST AT: None. The three-row table is readable: I know a header, 401 and 500 (500 is glossed), a lost update and a stand-in. The "Bearer ²" row puzzles me, but the page means it to.
2. UNEXPLAINED: "the credit comes back" (refunds are not in lesson 0's summary, though the meaning is guessable); "over a real network" against "inside the test program, beside the app, with no network between" (why would that change the outcome? This is the puzzle, so it is fair). In the setup aside, "src/world/app/v3" and "the course's world" are used as names only.
3. EXPLAIN BACK: Lesson 2's lost update was found only because someone ran an experiment for it, and the app changes every week, so the checks have to run automatically: those checks are tests. Three things looked fine and were not. A read-check-write spend passed against a Python stand-in for Postgres but failed on real Postgres. A header "Bearer ²" crashed the token check (500) although the app's tests run every line of that check. A stream cut after 5 tokens was refunded in-process but over a network the user paid and got no stored reply. The lesson has 9 core ideas, from unit tests to CI.
4. QUESTIONS:
   - "The first change is made for this lesson; the other two bugs are real in the app as it stands." So does the course's app ship with a crash and a billing bug right now, and will this lesson fix them or only find them?
   - "A test that runs the model stand-in inside the test program, beside the app, with no network between: the credit comes back." Why would the presence of a network change whether a refund happens?
5. MISCONCEPTION: That the three rows are three kinds of flaky luck, rather than three cases where the test environment differed from production in one specific way (no waiting, no odd inputs, no streaming).
6. FOLLOW: 5

## Figure: The app as this lesson tests it

1. LOST AT: None.
2. UNEXPLAINED: None.
3. EXPLAIN BACK: The same three blocks as lesson 0 (app, Postgres, model). The wall this time is a change that breaks the app while every check passes. Each test draws a line between what it runs for real and what it replaces.
4. QUESTIONS: "Each test in this lesson draws a line somewhere on this picture" Is there one line that is right, or is the point that every line hides something?
5. MISCONCEPTION: None likely.
6. FOLLOW: 5

## 1 Unit tests

1. LOST AT: None in the main line. The nearest I came was the code line `hmac.new(secret.encode(), str(user_id).encode(), hashlib.sha256).hexdigest()[:24]`. I can read it, but I have to guess why the hash is cut to 24 characters and whether that matters for safety.
2. UNEXPLAINED: "hashlib.sha256" (taken as a known hash; fine for me); "[:24]" (why truncate?); "Basic 42.x" (the "Basic" scheme; the check aside calls it "another scheme", but the main line never says it); "lets one trial call through" (what happens after the trial: closed again on success?); "attribute" in "monkeypatch swaps an attribute" (fine for a Python user); "the helper that times a request's parts" (I connect it to lesson 0's Server-Timing, but the page does not say so).
3. EXPLAIN BACK: A test is a function that runs some code on chosen inputs and checks a claim with assert. A unit test runs one function or class inside the test's own process, with no database or network, so it is fast (the app's 14 take 0.07 s) and gives the same answer every time. pytest finds the `test_` functions in `test_*.py` files, and parametrize turns one function into one test per value. Tests should check behaviour (inputs and outputs, what a caller sees) and not private details, because a test that breaks on a correct change teaches people to ignore red. A regression test is one written after a bug is fixed, so the bug cannot come back. Passing tests do not prove correctness: the token check runs every line under test and still crashes.
4. QUESTIONS:
   - "A regression test is one written for a bug after it was fixed ... most of this lesson's tests start as one." But several of this lesson's tests are written for bugs that are not fixed (the hang in section 5 stays as an xfail). Are those regression tests, or something else?
   - "Its test replaces the clock with a number the test controls" How does monkeypatching the clock work if the breaker calls time.monotonic() directly? (The seams aside in section 2 says "the breaker reads the clock through a module the test can patch", so the code must have been written to allow it. That answers part of it, but only later and in an aside.)
   - "cheap enough to run on every save of a file" Who runs it on every save: an editor plugin, a watcher, me by hand?
5. MISCONCEPTION: That a unit test must test exactly one function, so testing the circuit breaker's behaviour over time (a sequence of calls) would not count as a unit test.
6. FOLLOW: 4

## Figure: What a unit test runs for real

1. LOST AT: None.
2. UNEXPLAINED: None.
3. EXPLAIN BACK: One process holds the test and the code it calls. Everything outside (Postgres, the model, the network) is never touched, which is why the set takes 0.07 s.
4. QUESTIONS: None new.
5. MISCONCEPTION: None.
6. FOLLOW: 5

## 2 Test doubles

1. LOST AT: Main line: "Lesson 1 said the loop switches at every await; more exactly, an await hands control back to the loop only when it reaches something not ready (a socket, a timer)." What is missing: "socket" is not defined anywhere I know of, and this sentence corrects what lesson 1 taught me, so I have to rebuild my model of the event loop in one sentence. The next clause, "one await asyncio.sleep(0) is a real yield, and the bug appears", uses "yield" in a sense I have not been given (a generator's yield is something else), and the pausing fake's code is never shown, so I have to guess where the pause goes (I assume between the read and the write). The closed aside explains the await point properly, but the main line depends on it.
2. UNEXPLAINED: "socket"; "a real yield"; where `asyncio.sleep(0)` sits in the fake (no code shown); `FakeStore`'s `one_statement` method (not shown; I assume it does the check and write with no await in between, which would make it pass trivially on the fake); `store.create`; "the course's world" (seams aside); "transport", "transport object" (seams aside, glossed).
3. EXPLAIN BACK: A test double stands in for a real dependency. A fake is a small working version, a stub gives canned answers, a mock records calls, and a seam is where a test can swap one in without editing code. The race test runs 50 spends at once against a store passed in as an argument. On the plain fake the broken read-check-write spend charges exactly 10, because nothing in the fake waits, so the spends run one after another. With one pause between read and write it charges 50 and fails, as Postgres would, because each round trip lets other requests read the old balance. A fake catches only what its author modelled. Mocks check how pieces talk, not results, so they suit only cases where the call itself is the behaviour.
4. QUESTIONS:
   - "That is why section 3 still uses a real Postgres although the pausing fake catches this bug" How would I know in advance which interleavings to write into a fake? Is there a systematic way, or is that exactly why one uses the real thing?
   - "Awaiting a coroutine that never waits, like the fake's dict lookups, runs straight through" Does this mean any async code I test against a fast in-memory double hides every race it has? Should I add sleep(0) everywhere as a habit?
   - "Use one only where the call itself is the behaviour (an email was sent, a payment API was called once)." For "called once", is that not the same shape as "spend was called once", which the page just said is a bad test? What makes the payment case different?
5. MISCONCEPTION: That `async def` alone makes code interleave with other requests. The page corrects this, but a reader who skims the asides will keep lesson 1's "switches at every await" and be puzzled why the fake passes.
6. FOLLOW: 3

## Figure: Three spends, against the fake and against Postgres

1. LOST AT: None.
2. UNEXPLAINED: None.
3. EXPLAIN BACK: On the fake, three spends run one at a time (10, 9, 8). On Postgres all three read 10 during their round trips and all write 9, so three are charged and only one credit is taken.
4. QUESTIONS: None new.
5. MISCONCEPTION: None.
6. FOLLOW: 5

## 3 Integration tests

1. LOST AT: None in the main line. The code sketch is the weakest point: `def test_postgres_charges_exactly_ten(how, pg_dsn): ...` takes `how` from nowhere (the parametrize line is not shown), and the body is "...", so I cannot see where the pool of 10 is made or how an async race runs inside a sync test. I can still follow the idea.
2. UNEXPLAINED: where `how` comes from; `PgStore(pool)` (where the pool is made); `PostgresContainer` (a guessable name); `yield dsn` inside a fixture (the comments explain the effect, but not that pytest runs the code after the yield as clean-up; the comment "leaving the block stops and removes the container" is close enough); "@sha256:00bc8661..." and "driver=None" (explained in the closed aside); "1 GB" cap (aside).
3. EXPLAIN BACK: An integration test runs the app's code with a real dependency, here Postgres in a Docker container that testcontainers starts once per run (about 1.3 s) through a session-scoped pytest fixture. The same race test against real Postgres failed the broken spend in 800 of 800 runs (40 to 50 charged) and passed the one-statement spend every time. With 50 spends sharing 10 connections they always overlap on this machine. The exact count depends on timing, but the failure does not. The container start is paid once, so integration tests are not slow; loading a large dataset is what is slow.
4. QUESTIONS:
   - "40 to 50, mostly 50" and "0 to 9 (median 5)" If every spend reads a stale balance and writes it minus one, how can only 40 be charged, which needs the balance to reach 0? I can half-derive it (5 waves of 10 connections would leave about 5), but the page does not walk through it.
   - "The test does not need to be lucky: 50 spends released together against a pool of 10 connections overlap every time on this machine." What about a faster or slower CI machine? (Section 8's aside answers this later: "it could pass a broken spend".)
   - "load small data per test unless the test is about the data's size" But the app's own integration tests load the 600,000-message seeded world. Is that a mistake in the app's suite, or do those tests need it?
5. MISCONCEPTION: That the CHECK (balance >= 0) constraint would catch the broken spend. The check aside fixes it, but the main line's "despite its name, the broken spend never makes the balance negative" is easy to skim past.
6. FOLLOW: 4

## Figure: Which stand-in catches the broken spend

1. LOST AT: None.
2. UNEXPLAINED: None.
3. EXPLAIN BACK: A grid of stores against ways of spending, each cell the share of 800 runs that failed. Only the read-check-write column has a bug. The pausing fake and Postgres catch it; the plain fake does not.
4. QUESTIONS: None new.
5. MISCONCEPTION: None.
6. FOLLOW: 5

## 4 Property-based testing

1. LOST AT: Main line: "An id can pass the guard as ASCII digits or as a Unicode digit that int does accept, such as the Arabic-Indic zero '٠'; such a token, if it holds any non-ASCII character ('1.é', or '٠' itself), reaches hmac.compare_digest, which raises TypeError on strings that are not ASCII." What is missing: I have to stop and work out what "such a token" refers to, and why '٠' on its own reaches compare_digest. It took me a while to reconstruct that `int('٠')` is 0, `make_token` then builds an ASCII string, and compare_digest gets one ASCII and one non-ASCII string. The sentence packs two cases and an example of each into one clause.
2. UNEXPLAINED: `@given` (what the decorator does is implied by the comment, not stated); "Unicode" (taken as known; fine); why '²0' counts as "smaller" than '²²' during shrinking; "Inputs tried up to the first failure (median)" (the median over which runs: only the ones that found it?); how to "raise the number of inputs" (the setting is never shown); "bigserial" (glossed as 64-bit); "ShardStore", "S3", "SOSP" (AT SCALE; S3 is guessable).
3. EXPLAIN BACK: A property is a claim that must hold for every valid input. Hypothesis generates many inputs from a strategy and, when one fails, shrinks it to the simplest failing input. The property "the token check returns a user id or None and never raises" failed at input 88 of seed 0 and shrank to '²', because isdigit accepts it and int refuses it. Longer runs found a non-ASCII TypeError in compare_digest, and reading the code found a third crash (over 4,300 digits). A property test is a search: at 100 inputs only 9 of 50 seeds found the crash, at 1,000 inputs 41 did. So pin found inputs with @example, and raise the budget for parsing code. The fix accepts only ASCII tokens with ids of at most 18 ASCII digits, and the property then found nothing, which is evidence, not proof.
4. QUESTIONS:
   - "A strategy describes the inputs to generate (st.text(): any string of Unicode characters ...)" How do I choose a strategy for a realistic input, such as a whole HTTP request or a JSON body? Is st.text() always the starting point?
   - "Run once with Hypothesis's default of 100 inputs, from seed 0 ..., it fails." Does Hypothesis use a random seed by default each run, so my colleague and I see different results? (The CI aside in section 9 answers this partly: derandomize under CI.)
   - "And raise the number of inputs for code that parses what users send." By how much, and what does it cost in time? The table shows 1,000 finds it most of the time, but no timing is given.
5. MISCONCEPTION: That Hypothesis tries every possible string, or draws uniformly from Unicode, so a pass means the input space was covered. The table and the aside correct this, but "for every valid input" in the definition invites it.
6. FOLLOW: 3

## Figure: One property run, input by input

1. LOST AT: None.
2. UNEXPLAINED: None.
3. EXPLAIN BACK: The ticks are calls in order. The first red tick is input 88, and calls 89 to 112 are shrinking attempts ending at '²'. A second panel shows the chance of finding the crash at each budget.
4. QUESTIONS: Why does shrinking take 24 calls to get from a two-character string to a one-character string?
5. MISCONCEPTION: None.
6. FOLLOW: 5

## 5 Fault injection

1. LOST AT: Main line, the table row "The model hangs for 3 s; no deadline (the app's default) | 200, the reply, stored, after the whole hang". What is missing: the first paragraph defined hang as "accept the request and never answer", but here the hang ends after 3 s and a reply is stored. I had to guess that the stub's "hang" means "stall for hang_s seconds, then answer". Earlier in the section, the two-links paragraph ("There are two links, neither a network ... ASGITransport, which calls an ASGI app ... ASGITransport reads the stub's whole reply before handing any of it back.") is dense: three new names in one sentence, and its last sentence, which the whole cut result depends on, is stated without its reason (the reason is in a closed aside further down).
2. UNEXPLAINED: `@pytest.mark.xfail(strict=True, ...)` (used in the code before the page explains it two paragraphs later); `app_client.stub.MODE.update(...)`; `"max_tokens": 3` while the table's normal reply is "5-token" and the cut comes "after 5 tokens" (with max_tokens 3, how does a cut after 5 tokens happen? I assume the cut test uses a different max_tokens, but its code is not shown); "ASGI"; "ModelError"; "ConnectionResetError" (glossed as an OSError); the sketch's "if not streaming: ... a cut here: 500, credit kept, no reply" (a fourth outcome that is not in the table: is it tested?); "lines 208 to 291" (fine).
3. EXPLAIN BACK: Fault injection makes a dependency fail on purpose and checks what the app does. The course's model stub can fail, hang or cut a stream, and a deadline is the longest the app will wait. With the app and stub in the test process (real Postgres), an error and a hang with a 300 ms deadline both gave 503 and a refund. Without a deadline the user waited the whole 3 s hang, and that test stays as a strict xfail until lesson 11 adds deadlines. The cut passed in-process only because the in-process transport reads the whole reply before the app sees any, so the error arrives before the first token, where the handler refunds. Over a network the first tokens arrive first, and the error lands in the streaming part, which has no refund and stores no reply. Reply quality is an eval's job, not a test's.
4. QUESTIONS:
   - "Over a network the first tokens arrive and are streamed on to the user, and the cut lands at B, where nothing refunds" Once the user has 5 tokens, what status code did they get? The 200 and its headers must already have been sent, so how can the app tell the user anything went wrong?
   - "The 300 ms deadline is set by the test itself: the course's app reads lab settings from the query string" Is it normal or safe for a real app to let a caller set its timeouts in the URL, or is this only for the course?
   - "The in-process test was a faithful test of a situation that never happens in production." How would I have known, before seeing this result, that the test transport buffers? Is there a rule for which in-process tools to distrust?
5. MISCONCEPTION: That "hang" means a request that never ends (the definition says so), so the no-deadline row's "200, the reply, stored" looks like a contradiction, or like the app having some hidden timeout of its own.
6. FOLLOW: 3

## Figures: How long the user waited; The same cut, in process and over a network

1. LOST AT: None.
2. UNEXPLAINED: None.
3. EXPLAIN BACK: The bars show each fault's time to answer against the 1 s line, with only the no-deadline hang crossing it. The second figure shows the cut landing before the first token in-process (refund) and after the tokens over the network (no refund, no stored reply).
4. QUESTIONS: None new.
5. MISCONCEPTION: None.
6. FOLLOW: 5

## 6 End-to-end tests and the test pyramid

1. LOST AT: None in the main line.
2. UNEXPLAINED: "a port in use" (port is defined only in section 9's YAML comment); "latin-1" (aside); `test_no_token_is_401` (named in the check aside, fine); in the levels table, why the hang test (test_model_call.py) counts as integration when it also runs the stub in-process (I accept it because Postgres is real, but the page does not say what makes a test "integration" when it fakes one dependency and keeps another real).
3. EXPLAIN BACK: An end-to-end test drives the running system from outside over real HTTP, here three containers started with docker compose. Three journeys: the normal message passed, "Bearer ²" got a 500, and the cut reply charged the user and stored nothing, confirming sections 4 and 5. The levels table shows that each level up costs more setup (0, 4.4, 6.5 s), catches bugs the level below cannot, and points less precisely at the cause. So test each behaviour at the lowest level that can catch it and keep a few end-to-end tests for important journeys and for bugs between the pieces. That is the pyramid: many unit tests, fewer integration tests, fewest end-to-end tests.
4. QUESTIONS:
   - "keep a few end-to-end tests for the journeys that matter most and for the bugs that live between the pieces" How do I know in advance which bugs live between the pieces? The cut bug was found only because someone ran it over a network.
   - "End-to-end tests are also the most likely to fail for reasons unrelated to the change (a container slow to start, a port in use)" Does the 70/20/10 split still hold when the product is mostly a stream from a model, where so much of the risk is in the network path?
5. MISCONCEPTION: That the pyramid is a quota (write 70% unit tests) rather than a consequence of "lowest level that can catch it".
6. FOLLOW: 4

## Figure: The pyramid, with this lesson's measured costs

1. LOST AT: None.
2. UNEXPLAINED: None.
3. EXPLAIN BACK: Band width is the number of tests at each level and the label its setup plus run seconds; higher bands are more real and cost more.
4. QUESTIONS: None new.
5. MISCONCEPTION: None.
6. FOLLOW: 5

## 7 Coverage and mutation testing

1. LOST AT: None that stops me. One phrase made me pause: "it was written for the earlier version of this page". As a learner I do not know there was an earlier version, and it makes the retry module sound like a leftover rather than part of the app.
2. UNEXPLAINED: "the earlier version of this page" (in sections 7 and 8 both); the weak suite's 3 tests (described, not shown); "mutmut" (glossed); "Statements covered out of 15" (figure; fine); in the survivors aside, "max(1.0, seconds) where max(0.0, seconds) belongs, which survives because no test sends a negative value". As I read it, max(1.0, s) also differs for any value between 0 and 1 (0.5 gives 1.0 instead of 0.5), so the reason should be "no test sends a value below 1". Either I am missing something or the aside is wrong.
3. EXPLAIN BACK: Coverage is the share of code that ran under the tests, by lines or by branch arcs (each way out of an if). Mutation testing plants small bugs (mutants) one at a time and counts how many some test kills. The mutation score is the share killed. The app's suite covers 77% of statements and 60% of arcs, and its list of what never ran (the cache, 0%) is the useful part. The token check's 100% is misleading, because it still crashes. On a small retry-policy module, a weak suite with 100% line and branch coverage killed 16 of 23 mutants, and an improved suite that pins exact values killed all 23. Coverage says what ran; mutation testing says what was checked.
4. QUESTIONS:
   - "Use coverage to find code no test runs, and never as the goal" Then what number should a team track, if any? Is the mutation score a better target, or does it invite the same gaming?
   - "Google runs mutation testing inside code review rather than over whole code bases" Why not over the whole code base? Is it too slow (23 mutants times the suite each)? The cost is only in Advanced A10.
   - "It is the same kind of code as the app's own retry wait (chatapp/resilience.py ...)" Why not run mutation testing on the app's own code instead of a separate module?
5. MISCONCEPTION: That mutation testing finds input bugs like '²'. The closed aside corrects it, but a reader who skips it may think the mutation score subsumes property testing.
6. FOLLOW: 4

## Figure and lab: coverage hits 100% at the third test; Mutation lab

1. LOST AT: None (I read it as text; the interaction itself was not available to me).
2. UNEXPLAINED: "Module-level lines (the import, the RETRYABLE constant and the def lines)": RETRYABLE is not otherwise introduced.
3. EXPLAIN BACK: Adding tests one at a time, coverage reaches 15 of 15 at test 3 while kills keep rising to 23. The lab lets me select tests and see which mutants they kill, split into crash mutants (killed by any test that runs the line) and value mutants (killed only by a test that checks the value).
4. QUESTIONS: None new.
5. MISCONCEPTION: None.
6. FOLLOW: 4

## 8 Flaky tests

1. LOST AT: None.
2. UNEXPLAINED: `full_jitter(attempt, rng)` with a second argument, while the first test calls `full_jitter(3)` (I infer an optional generator argument); "CONFIG ... every request is built from" (fine); "under 200 random orders" (how the orders were produced is in the closed pytest-randomly aside, not the main line); "pytest-repeat" (sources only); "seed" is defined again here after section 4 (harmless).
3. EXPLAIN BACK: A flaky test passes and fails on the same code because its result depends on something it does not control. An unseeded assert that a jitter wait is at least 0.1 s failed 4.7% of 12,000 runs, as the arithmetic predicts. The fix asserts the real promise (between 0 and the delay) and seeds its generator. A test that changed shared settings and never restored them made another test fail in about half of 200 random orders, and restoring the setting fixed it. Flaky tests cost more than they seem: people rerun until green and then rerun real failures away. So find the cause and fix or delete the test, quarantining it meanwhile.
4. QUESTIONS:
   - "a suite of many such tests fails on nearly every run" How many is "many"? (With 20 tests at 5% each, I compute about 64% of runs red, but the page does not give a number.)
   - "quarantine it (run it, record it, do not let it block a merge)" Who makes sure a quarantined test is ever fixed? Does quarantine not become the place tests go to die?
   - "Restoring the setting (pytest's monkeypatch, section 1) made it pass in all 200." Is the culprit's fault that it changed global state at all, so that the real fix is to stop the code reading a global CONFIG? (Probably lesson 4's subject.)
5. MISCONCEPTION: That seeding is the cure for a random test. The closed aside shows the assert was the fix and that seeding a wrong assert can hide a bug, but the main line says "seed randomness" first in its summary.
6. FOLLOW: 4

## Figure: The same unchanged test, six batches

1. LOST AT: None.
2. UNEXPLAINED: None.
3. EXPLAIN BACK: Six batches of 2,000 runs, each with roughly 100 failures, on unchanged code; not one batch was clean.
4. QUESTIONS: None new.
5. MISCONCEPTION: None.
6. FOLLOW: 5

## 9 Continuous integration

1. LOST AT: Main line: "CI does not find them, it replays them: its one fixed search (derandomize is on when CI is set) passed the reverted check without the pins (aside below the table)." What is missing: "derandomize" is never defined in the main line. "when CI is set" assumes I know CI is an environment variable (said only later, "GitHub's CI=true set"). "one fixed search" is explained only in the closed aside. I had to guess that Hypothesis uses a fixed seed under CI, so CI re-runs the same unlucky search every time.
2. UNEXPLAINED: "derandomize"; "CI is set" (an environment variable); "'0.\x80'" (a Python escape for a byte; readable for me); "ubuntu-24.04"; "timeout-minutes"; "requirements.txt", "requirements-test.txt" (fine); "scripts/load_db.py"; "python:3.12-slim"; "push", "merge" (git; known to me); "presubmit" (AT SCALE, roughly glossed); "so it batches" (what batching means for which tests run is not said).
3. EXPLAIN BACK: CI runs the checks automatically on every push and pull request, on a fresh machine, and blocks the merge if any fail. On GitHub Actions a workflow file holds jobs, each running steps on a runner, with services such as Postgres started beside a job and health-checked first. The app's workflow has a unit job (unit and property tests, with the two crash inputs pinned) and an integration job that runs only if unit passed, against a real Postgres. Run locally on three versions: the fixed app passed; the spend rewrite passed unit and failed integration; the token revert failed unit at the pinned inputs and skipped integration. Cheapest checks run first, slow tiers on a schedule, stale runs are cancelled, and the workflow is a required check.
4. QUESTIONS:
   - "The fault tests of section 5 and the end-to-end tests of section 6 are not in this workflow: they belong to the slower tier, a nightly job or a check before release." The cut-reply bug was only caught end to end. If e2e runs nightly, a change that reintroduces it can be merged during the day. Is that accepted, and how is the bad merge then found and reverted?
   - "its one fixed search (derandomize is on when CI is set)" Why would Hypothesis choose to be deterministic in CI, when that guarantees CI never finds a new failing input? (The aside says new inputs come from developers and a nightly job, but not why determinism was chosen.)
   - "Installing the libraries took about 10 s per job; the unit and property tests themselves about 1.4 s." If 85% of the run is installing, is the cheapest-first ordering of tests still the main lever, or is caching?
5. MISCONCEPTION: That CI, running property tests on every change, keeps searching for new failing inputs. In fact it replays a fixed search plus the pinned examples, and new inputs come only from non-derandomized runs.
6. FOLLOW: 3

## Figure: Three changes through the same workflow

1. LOST AT: None.
2. UNEXPLAINED: None.
3. EXPLAIN BACK: One row per version, with job boxes sized by seconds: the spend rewrite stops at integration and the token revert stops at unit, so integration never runs.
4. QUESTIONS: None new.
5. MISCONCEPTION: None.
6. FOLLOW: 5

## Summary for later, puzzle answered, terms, next lesson

1. LOST AT: None.
2. UNEXPLAINED: The unit-test line says "one function", where section 1 said "one function or class" (a small mismatch).
3. EXPLAIN BACK: A test is a claim about behaviour that a machine checks every time. The nine ideas each show what a kind of test catches and what it hides. The three opening puzzles came from a fake that never waits, examples that never tried odd input, and a test transport that does not stream, and they were caught by Postgres in a container, a pinned property test, and an end-to-end test. Lesson 4 is about reshaping the 80-line send handler so it can be fixed and tested easily.
4. QUESTIONS: "fixing them means changing the send handler" Are the three bugs fixed in lesson 4 or later? The deadline is promised for lesson 11, and the cut refund has no owner yet.
5. MISCONCEPTION: None new.
6. FOLLOW: 5

## Where a newcomer is most likely to give up

1. Section 5, the two-links paragraph plus the hang definition. Three new names (app_client, ASGITransport, ASGI) in one sentence. The fact that carries the whole section ("ASGITransport reads the stub's whole reply before handing any of it back") is stated without its reason. Then "hang" is defined as "never answer" but behaves as a 3 s stall, and the code's max_tokens 3 sits beside "5-token" replies and a cut "after 5 tokens". This is the lesson's most valuable insight and its most tangled passage.
2. Section 2, the await correction. "an await hands control back to the loop only when it reaches something not ready (a socket, a timer)" quietly revises lesson 1's model, uses "socket" and "a real yield" undefined, and never shows the pausing fake's code. Sections 3 and 9 both rest on this.
3. Section 9, "What runs where". "derandomize is on when CI is set" and "one fixed search" are needed to understand why pins matter, and both are explained only in a closed aside after the table. Close behind: section 4's second-crash sentence about '٠' and '1.é'.

Also, throughout sections 7 and 8, "the earlier version of this page" means nothing to a learner and makes those examples feel like leftovers.

## The single change that would help most

Rewrite section 5's setup paragraph as two numbered links and fix the hang definition. (1) The test calls the app through FastAPI's test client, so requests go straight in. (2) The app calls the stub through ASGITransport, which waits for the stub's whole reply and only then hands it over, so nothing streams in this test. Keep (2) in mind: it is why the cut test below passes. Define hang as "stall for a set time (here 3 s) before answering", and make the shown test's max_tokens agree with the 5-token rows (or say why it differs). That turns the lesson's central "faithful test of a situation that never happens" into something a newcomer can predict before reading the result, rather than untangle after it.
