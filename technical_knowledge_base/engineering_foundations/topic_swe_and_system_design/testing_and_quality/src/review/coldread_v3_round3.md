# Cold read, lesson 3 (Testing and quality), text v3

Reader: an ML engineer who knows only the summaries of lessons 0, 1 and 2 (and the HTTP page's summary as folded into lesson 0).

---

## Where we are (opening, puzzle table, setup aside, core ideas)

1. **LOST AT:** None in the main line that blocks. Two puzzle cells lean on things the reader has to take on trust: "A request arrives with the header Authorization: Bearer ²" (the word "Bearer" and the token format are not explained until section 1; lesson 0 only said 401 means a bad access token), and "A test with the model in the same process as the app: the credit comes back" (why being in the same process would change anything is the puzzle, so this is fine as a hook). Main line.
2. **UNEXPLAINED:** "Bearer"; "Authorization" as a header name (headers are known, this one is not); "in the same process" (process known from lesson 1's workers, but what "the model in the same process" means for a model call is not); aside: "src/world/app/v3", "the course's world", "src/lab/", "src/runs/".
3. **EXPLAIN BACK:** Lesson 2 found the lost update only because someone ran an experiment for it; a test is code that checks a claim about the app automatically, so the check is rerun after every change. The lesson's question is how you know the app still works after a change. Three cases looked fine and were not: a read-check-write spend that passed on a Python stand-in for Postgres but failed on real Postgres; a header "Bearer ²" that makes the app answer 500 although its 24 tests run every line of the token check; and a model stream cut after 5 tokens that refunded in-process but, over a network, charged the user and stored nothing. The first is a change made for the lesson; the other two are real bugs in the app.
4. **QUESTIONS:**
   - "The app's own 24 tests, which run every line of the token check": if every line runs, how can a header still crash it? (Answered later, in sections 4 and 7.)
   - "The same test over a real network: the user got 5 tokens, paid 1 credit, and no reply was stored": why would the network change the app's behaviour, when the code is the same?
   - "A test (a piece of code that checks a claim about the app automatically) does it instead": who runs the tests, and when? (Answered in section 9.)
5. **MISCONCEPTION:** That the three bugs are bugs in the tests (a bad stand-in, a bad transport) rather than in the app; the table's "A check that passed" column invites reading them as test failures only.
6. **FOLLOW:** 5

---

## 1 Unit tests

1. **LOST AT:** Main line, "In the test's settings, the circuit breaker refuses calls for 2 s after 3 failures, then lets one trial call through." Neither the breaker's code nor its test is shown, so "the test's settings", "a trial call" and the later "allowed, refused, allowed once" have to be imagined; the point (test what a caller sees, not private fields) still comes through.
2. **UNEXPLAINED:** "Bearer" (still only used, not named as a scheme); "hexdigest()[:24]" (why 24 characters of the signature); "the helper that times a request's parts" (presumably lesson 0's Server-Timing, not said); "the test's settings"; "trial call"; "red" ("teaches people to ignore red": a failing test run, never defined); "EWD249"; "Software Engineering at Google" (a book, fine from context).
3. **EXPLAIN BACK:** A test is a function that runs some of the app's code on chosen inputs and checks a claim with assert; a unit test does this for one function or class in the test's own process, without database, network or other service, so it takes milliseconds and always gives the same answer. The token check is the example: a token is the user id, a dot and an HMAC signature, and user_from_token returns the id or None (the handler then answers 401). Each test has three parts, arrange, act, assert; pytest finds test_ functions and parametrize runs one function once per listed value. The app's 14 unit tests pass in 0.07 s. Tests should check behaviour (what goes in, what comes out), not implementation, because a test that breaks on a correct change teaches people to ignore failures; a regression test is one written for a fixed bug.
4. **QUESTIONS:**
   - "sig = hmac.new(...).hexdigest()[:24]": why cut the signature to 24 characters; is a shorter signature weaker?
   - "That is cheap enough to run on every save of a file.": how do people actually run tests on every save? Is that a tool, an editor setting?
   - "A regression test is one written for a bug after it was fixed": should the test be written before the fix (to see it fail first) or after?
5. **MISCONCEPTION:** That "behaviour, not implementation" means a test may never depend on how the code is built; yet the breaker test itself swaps the clock through a module attribute, which is an implementation detail (a seam). A newcomer may not see where the line is.
6. **FOLLOW:** 4

---

## 2 Test doubles

1. **LOST AT:** Main line, "The event loop switches requests only where one actually waits." Lesson 1's summary said the event loop runs coroutines "switching at every await"; the fake's methods are async def and are awaited, so by what this reader knows they should interleave. The page's reason (an await on a coroutine runs it directly until something is not ready) is only in the closed aside "Why does an await that never waits not let other requests run?". On the main line alone the reader holds two contradicting rules. (Smaller: the results table shows "The fake with one pause between read and write" before the text says what the pause is.)
2. **UNEXPLAINED:** "one pause" (in the table, before asyncio.sleep(0) is introduced); "getattr(store, how)" (Python, fine for this reader); "PgStore" is not here yet; "locking" in "Postgres brings its real locking and isolation" (row locks known from lesson 2's FOR UPDATE, but what locking the plain UPDATE path uses is not said); in the aside: "transport", "transport object", "the course's model stub".
3. **EXPLAIN BACK:** A test double stands in for a real dependency: a fake is a small working version, a stub returns canned answers, a mock records calls so a test can check them; a seam is where a test can swap one in without editing the code. The same race test (50 spends against a balance of 10) is run on stores passed in as an argument. Against a dict-based fake the broken read-check-write spend charges exactly 10 and passes, because nothing in the fake waits, so the 50 spends run one after the other; with one asyncio.sleep(0) between read and write it charges 50 and fails. A fake catches only what its author modelled, which is why a real Postgres is still used; mocks check how pieces talk, not whether the result is right, and should be used only when the call itself is the behaviour.
4. **QUESTIONS:**
   - "The fake with one pause between read and write: 50 charged, balance 9": why exactly 9 here, when on Postgres the balance ends anywhere from 0 to 9? (The figure suggests all read 10 and write 9, but the text does not say so for the fake.)
   - "That is why section 3 still uses a real Postgres although the pausing fake catches this bug": if a pause in the fake catches it, when is a pausing fake good enough, for example to keep tests fast?
   - "Postgres has no seam in the handler, so the app's own tests of it use a real Postgres" (aside): is having no seam a design problem the course will fix (lesson 4?), or the right choice?
5. **MISCONCEPTION:** That every await hands control to the event loop, so async code always interleaves; or the reverse, after reading this section, that the fake was "wrong" rather than simply not modelling waiting.
6. **FOLLOW:** 3 (the key reason is in an aside and clashes with lesson 1's summary)

---

## 3 Integration tests

1. **LOST AT:** None in the main line that blocks. Closest: "the test is section 2's, with PgStore, whose methods send the same SQL the handlers do through a pool of 10 connections (lesson 2)": the reader may wonder whether this tests the app's code at all, since the setup aside said "the tests import its code ... and never copy it"; the main line answers it two paragraphs later (test_concurrent_spending_never_overdraws runs the app's own spend function). Main line.
2. **UNEXPLAINED:** "yield dsn" in a fixture (how pytest uses a generator for setup and teardown is only in a code comment); "postgres:17.6@sha256:00bc8661..." (main line, explained only in the aside); "driver=None" (aside); "load_schema"; in the measurement aside, "The count charged was 50 in 589 of the 600 runs counted value by value": why 600 of 800? Not explained; "Ryuk" (aside, named and dismissed, fine).
3. **EXPLAIN BACK:** An integration test runs the app's code with a real dependency; testcontainers starts Postgres in a Docker container from inside the test run and removes it afterwards, and a session-scoped pytest fixture does that once per run. The same race claim against real Postgres 17.6 fails the read-check-write spend in 800 of 800 runs (40 to 50 charged) and passes the app's one-statement UPDATE in 800 of 800, because 50 spends against a pool of 10 connections overlap every time on this machine. The container costs 1.3 s once per run and one race 0.09 s, so a real database is not too slow; what is slow is loading big data (3.1 s). Tests stay independent by each creating its own rows and checking only those.
4. **QUESTIONS:**
   - "It still is a race, so a test like this is best run often": on a CI machine with different speed, how would you know the test still produces overlap, rather than passing silently?
   - "load small data per test unless the test is about the data's size": then why do the app's own integration tests load the 3.1 s seeded world of 600,000 messages?
   - "Each test here creates the rows it needs ... so the tests can run in any order": can tests sharing one session database also run in parallel, and what breaks if they do?
5. **MISCONCEPTION:** That because a real database failed the broken spend 800 of 800 times, a real-database test reliably catches any concurrency bug; the page says it is still a race, but the 800/800 figure dominates.
6. **FOLLOW:** 4

---

## 4 Property-based testing

1. **LOST AT:** Main line, "Longer runs found a second crash: when the id passes the guard (ASCII digits, or a Unicode digit that int does accept, such as the Arabic-Indic zero '٠'), a token with any non-ASCII character ('1.é', or '٠' itself) reaches hmac.compare_digest, which raises TypeError on strings that are not ASCII." One sentence carries two cases, a nested parenthesis and the odd "'٠' itself" (a whole token that is one Arabic-Indic zero, which the reader has to work out: isdigit true, int gives 0, then compare_digest meets a non-ASCII token). It needs a reread or two.
2. **UNEXPLAINED:** "Unicode digit" versus what int accepts (the reader learns the fact, not the rule behind it); "base 10" in the error message (fine); "18 digits is more than any user id needs" (why 18 and not 19 or 10, likely a 64-bit integer, not said); "@given" (shown in a comment, fine); in the aside, "Latin-1" and "code table" are explained in passing; "SOSP 2021"; "crash consistency" is explained.
3. **EXPLAIN BACK:** A property is a claim that must hold for every valid input; Hypothesis generates inputs from a strategy, checks the claim, and shrinks a failure to the simplest input that still fails. The property "whatever follows Bearer, the check returns an id or None and never raises" failed on seed 0 at input 88 ('²²'), shrunk to '²', because isdigit accepts '²' and int refuses it; longer runs found a TypeError from compare_digest on non-ASCII tokens, and reading the code found a third crash for ids over 4,300 digits. Finding it is chance: 9 of 50 seeds at 100 inputs, 41 of 50 at 1,000, so pin what is found with @example and raise the budget for code that parses user input. The fix refuses non-ASCII tokens and accepts only up to 18 ASCII digits as the id, and the property then found nothing under the same seeds.
4. **QUESTIONS:**
   - "And raise the number of inputs for code that parses what users send.": what does 1,000 inputs cost in time? The page gives the hit rate but not the price.
   - "The fix accepts only what the token format allows": why validate up front instead of wrapping the parse in try/except and returning None on any error? Which is the better habit?
   - "Hypothesis then shrank it, '²²' to '²0' to '²'": what makes '²0' "simpler" than '²²'? What rule does shrinking follow?
5. **MISCONCEPTION:** That the fixed check is now proven safe because the property found nothing in 100 runs; the "evidence, not proof" warning comes before the fix and is about the bug, not the fix. A second likely one: that Hypothesis draws uniformly random strings (the aside corrects it).
6. **FOLLOW:** 4

---

## 5 Fault injection

1. **LOST AT:** Main line, "In-process, ASGITransport collects the stub's whole reply before handing any of it to the app, so the cut (the stub raises ConnectionResetError, a kind of OSError) arrives while the app still waits for its first token, inside the try that refunds." The reader must hold three things at once: there are two in-process links (the test client to the app, and the app's model client to the stub, both via transports), the second one buffers, and buffering moves the error from the streaming part to the try. It is understandable with the figure, but on the text alone it needs rereading. The sketch's comments ("the in-process cut lands here", "a cut over a network lands here") also point forward to this before it is explained.
2. **UNEXPLAINED:** "ModelError"; "async def stream(): ... yield" (an async generator returned as the response: the reader knows generators but not that a web framework streams one); "app_client.stub.MODE.update(...)"; "max_tokens": 3, "stream": False (the hang test uses a non-streamed request; whether the cut test streams or not is not said); "a timeout per attempt" (attempts and retries not taught yet); how long the model hung in the 300 ms deadline row (3 s presumably, not said); "ASGI" is defined in a clause, fine.
3. **EXPLAIN BACK:** Fault injection makes a dependency fail on purpose and checks what the app does; the course's model stub can fail, hang or cut a reply, and a deadline is the longest the app waits. The handler spends a credit first, waits for the first token inside a try that refunds and answers 503 on failure, then streams the rest in a part that has no refund and stores the reply only if the stream ends normally. Tests with the app, the stub and a real Postgres show: an error gives 503 and a refund in 0.005 s; a hang with a 300 ms deadline gives 503 and a refund in 0.312 s; a hang without a deadline (the app's default) holds the user for the whole 3 s, kept as a strict xfail until lesson 11. The cut test passed in-process only because the test transport buffers the stub's reply, so the error landed before the first token; over a network it lands in the streaming part.
4. **QUESTIONS:**
   - "A deadline is the longest the app will wait for something before giving up: lesson 0's timeout, for the whole call": a normal reply takes about 2.5 s (lesson 0), so what deadline would not kill normal replies; is it on the first token or the whole call?
   - "a cut over a network lands here: no refund": what should the app do: store the partial reply, refund, or both? (Deferred to lesson 4, not said here.)
   - "The test stays in the suite until then, marked as an expected failure ... so the suite stays green.": does a green suite with an xfail risk shipping the known bug unnoticed, for example to someone who reads only "green"?
5. **MISCONCEPTION:** That the in-process cut test was a bad test, or that httpx's transport is buggy; the page says it is "a faithful test of a situation that never happens in production", but a newcomer will likely blame the tool rather than the handler's missing refund in the streaming part.
6. **FOLLOW:** 3

---

## 6 End-to-end tests and the test pyramid

1. **LOST AT:** Main line, "docker compose up --wait (Docker Compose starts the containers a YAML file describes, together ...)": "YAML" is first explained in section 9. Mild; the sentence is still followable. The levels table also takes effort: it mixes the app's own suite (middle columns) with this lesson's tests (last column), and the paragraph that explains this comes after it.
2. **UNEXPLAINED:** "YAML" (defined only in section 9); "port in use" ("port" not taught; lesson 0's network path did not name ports); "the course's core stack"; "1.3 + 3.1" in the integration setup cell (the lesson's test_spend.py did not load the seeded world, so the setup belongs to the app's suite, which the reader has to infer); "0.37" run versus the journey's "0.16 s"; "testing trophy" (sources only).
3. **EXPLAIN BACK:** An end-to-end test drives the running system from outside with real HTTP requests to the app in its container, which talks to Postgres and the stub over the network. Three journeys on a fresh stack (6.5 s to start): a normal message passes; "Bearer ²" gives a 500 instead of a 401, confirming section 4 on the real app; and a cut after 5 tokens delivers the tokens, charges the credit and stores nothing, a bug only a real network shows. The pyramid says many unit tests, fewer integration, fewest end-to-end, because each level up needs more setup, points less precisely and fails for unrelated reasons; test each behaviour at the lowest level that can catch it and keep a few end-to-end tests for key journeys and bugs between pieces.
4. **QUESTIONS:**
   - "keep a few end-to-end tests ... for the bugs that live between the pieces": how do you know in advance which bugs live between the pieces, before an end-to-end test has found one?
   - "Use a real server (section 6) for those" (section 5's aside): is there a middle level, the app running as a real server in the test process with a real socket, that would catch the streaming bug without three containers?
   - "70% unit tests, 20% integration tests, and 10% end-to-end tests": is the ratio counted in tests, in time, or in effort?
5. **MISCONCEPTION:** That end-to-end tests are a last resort to be avoided; the page's message is "few and chosen", but "Tempting, but wrong" plus the pyramid may leave the impression they are mostly cost, when here they found the one bug nothing else could.
6. **FOLLOW:** 4

---

## 7 Coverage and mutation testing

1. **LOST AT:** Main line, "Part 2: the Mutation lab. A small retry-policy module ... written for the earlier version of this page (2026-10-04), before the course's app existed." The switch from the app to a different module, justified by the page's own history, is jarring for a learner: why not mutation-test the app's token check or spend? It is followable but breaks the running world.
2. **UNEXPLAINED:** "an earlier version of this page" (meaningless to a learner); "branch arc" is defined, but "100% (all 4)" for auth.py when the function visibly has three conditionals (the reader counts the `... if ... else` expression too); in the aside, "Of the app's 102 arcs, 61 were taken; 21 ifs went one way only" (102 minus 61 is 41, how 21 ifs relate is left to work out); "mutmut"; "max(1.0, seconds) where max(0.0, seconds) belongs" (aside: why 0.0 is the right one is not said); "pytest-cov" (sources).
3. **EXPLAIN BACK:** Coverage is the share of code that ran under the tests: line coverage counts lines, branch coverage each way out of every if. The app's 24 tests run 77% of statements and 60% of branch arcs; the token check is at 100% yet crashes, and the Redis cache is at 0%, so coverage's use is finding code no test runs, not proving code checked. Mutation testing plants small changes (mutants) and sees whether a test fails; on a retry-policy module, a weak 3-test suite with 100% coverage killed 16 of 23 mutants (the survivors all wrong values its asserts do not pin), and an improved 7-test suite that pins exact values killed all 23. Mutation testing would not have found '²' either, since it changes code, not inputs.
4. **QUESTIONS:**
   - "mutmut ... generated 23 mutants": how long does mutation testing take on a real codebase, if every mutant reruns the tests? (Pointed to Advanced A10.)
   - "one in reading Retry-After, max(1.0, seconds) where max(0.0, seconds) belongs" (aside): why is waiting at least 1 s wrong, when it seems a reasonable floor? Is every survivor really a bug?
   - "Use coverage to find code no test runs, and never as the goal": then what number should a team watch, if any? The mutation score?
5. **MISCONCEPTION:** That a 100% mutation score means the suite catches every bug; the '²' remark counters it, but it is one sentence before the lab.
6. **FOLLOW:** 4

---

## 8 Flaky tests

1. **LOST AT:** Main line, "The second pair shares a setting: test_large_model_override (the culprit) sets the model to "large" and never puts it back". Which setting, where it lives (a module global? an environment variable?), and how a test "sets" it are not said; the reader understands the outcome but not the mechanism.
2. **UNEXPLAINED:** "backoff_delay(attempt)" (named in main-line code here; section 7's main line gave only the delay's formula, the name appears in an aside); "full_jitter(attempt, rng)" taking an rng argument (a seam, not called one); "the model" setting; "200 random orders" (the tool, pytest-randomly, only in an aside); "pytest-repeat" (sources).
3. **EXPLAIN BACK:** A flaky test passes and fails on the same code because its result depends on something it does not control, such as a random number, test order, time or another process's speed. An unseeded test that a random wait in [0, 2] s is at least 0.1 s failed 563 of 12,000 runs (4.7%, near the predicted 5%); the fixed test asserts the true bound (0 to the delay) and seeds its generator, and passed 2,000 of 2,000. A pair of tests sharing a setting failed in 100 of 200 random orders, about the orders that put the culprit first; restoring the setting with monkeypatch fixed it. Flaky tests make people rerun until green, which also hides real failures; find the cause and fix or delete, and quarantine meanwhile.
4. **QUESTIONS:**
   - "a suite of many such tests fails on nearly every run": how many flaky tests before that happens? (The arithmetic, 1 minus 0.95 to the n, is left to the reader.)
   - "under 200 random orders the pair failed in 100": in a suite of thousands, how do you find which test is the culprit once a victim fails?
   - "about 16% of our tests have some level of flakiness": if Google lives with that, is the advice "fix or delete" realistic at scale?
5. **MISCONCEPTION:** That seeding is what fixed the jitter test (both changed in one step on the main line, and the summary says "seed, isolate"); the aside shows the assert was the fix and a seed can hide a wrong assert, but a reader who skips it learns the opposite.
6. **FOLLOW:** 4

---

## 9 Continuous integration

1. **LOST AT:** Main line, the workflow file. "options: >- --health-cmd "pg_isready -U app" --health-interval 1s --health-timeout 3s --health-retries 60", "ports: ["5432:5432"]", "${{ github.ref }}" are explained only in closed asides; the YAML block's ">-" and "|" are not explained at all. The reader can follow what the jobs do from the comments, but not read the file as claimed ("read ... a CI workflow" is in the "You can now").
2. **UNEXPLAINED:** ">-" and "|" in YAML; "pg_isready"; "5432:5432"; "branches: [main]", "push", "merge" (git terms assumed); "a type checker" (lint is defined, the type checker is not); "derandomize" (explained in the same paragraph, fine); "requirements-test.txt"; "the integration job's first three steps ... replaced by a comment"; "scripts/load_db.py"; "'1.é'" as a pinned example (the table shows it before the paragraph saying it was pinned; section 4 only showed @example("²")).
3. **EXPLAIN BACK:** CI runs the checks on every push and pull request on a clean machine and blocks the merge if any fail; on GitHub Actions a workflow file holds jobs, each run on a fresh runner as steps, and a service container starts a dependency such as Postgres beside a job. The app's workflow has a unit job (unit and property tests) and an integration job that waits for it, starts Postgres and runs the integration tests. Run locally, it passed the fixed app (29 s), stopped the spend rewrite in the integration job, and stopped the token revert in the unit job in 12 s, the integration job skipped. On CI Hypothesis runs a fixed search, so it caught the revert only because '²' and '1.é' had been pinned with @example; new failing inputs come from developers' runs or a scheduled job with more inputs. Put the cheapest checks first, slow tiers on a schedule, cancel stale runs, and make the workflow a required check.
4. **QUESTIONS:**
   - "slow tiers (big end-to-end suites, GPU tests, evals) on a schedule or before release": the cut bug was caught only end to end; if end-to-end tests run nightly, can a change that reintroduces it be merged during the day?
   - "starts Postgres as a service container": why does CI use a service container when section 3 used testcontainers; does the same test code work under both?
   - "The app with section 4's fix and its property tests (the starting point)": the hang and cut tests this lesson wrote are not in the workflow; where do they go, and does CI stay green while those bugs remain?
5. **MISCONCEPTION:** That the property test in CI "found" the revert by searching; the page explains it was the pinned examples, but a reader who skims the table will credit the search.
6. **FOLLOW:** 3

---

## Summary for later

1. **LOST AT:** None. Main line.
2. **UNEXPLAINED:** None new; "Unit tests: one claim about one function" narrows section 1's "one function or class" (harmless).
3. **EXPLAIN BACK:** A test is a claim about behaviour that a machine checks every time. Nine ideas: unit tests in-process and fast; doubles only as true as their author's model; integration tests with a real Postgres from testcontainers; property tests that search inputs and must pin what they find; fault injection that checks what the user got; end-to-end tests for what lives between pieces, under the pyramid rule; coverage for what ran and mutation testing for what was checked; flaky tests to seed, isolate, quarantine, fix or delete; and CI checking every change from scratch, cheapest first. The puzzle table ties each of the three bugs to its cause and the test that catches it.
4. **QUESTIONS:**
   - "What is still broken": the three bugs are found but not fixed; will lesson 4's fixes come with these exact tests turned green (the xfail removed)?
   - "fixing them means changing the send handler, about 80 lines ... all in one function": was the lack of a Postgres seam and the in-process-only model seam the reason the tests needed so much setup?
5. **MISCONCEPTION:** That the lesson's tests are now in the app's CI; they are not (only the token fix and its properties are), which the summary does not say.
6. **FOLLOW:** 5

---

## The three places most likely to make a newcomer give up

1. **Section 2, why the fake passes.** "The event loop switches requests only where one actually waits" contradicts lesson 1's summary ("switching at every await"), and the reconciling reason (an await on a coroutine runs it directly until something is not ready) sits in a closed aside. The lesson's first and central bug depends on it.
2. **Section 5, the cut that passed.** Two in-process transports, one of which buffers, an error that moves from the streaming part into the try, and a handler sketch whose comments refer forward to the explanation. Heavy on text alone; it relies on the figure.
3. **Section 9, the workflow file and derandomize.** A long YAML block whose syntax is half-explained in asides, then a subtle point (CI's fixed search plus pinned examples) right after a table that already shows '1.é' as pinned.

(Close fourth: section 4's one-sentence second crash, "'٠' itself".)

## The single change that would help most

Move the reason into section 2's main line, in one or two sentences that name lesson 1's rule and refine it: "Lesson 1 said the loop switches at every await; more exactly, it switches only when an await reaches something not ready (a socket, a timer). Awaiting a coroutine that never reaches one, like the fake's dict methods, runs straight through, so no other request runs between the read and the write." This removes the contradiction with what the reader already knows and makes the lesson's first bug, and the later "the in-process transport does not stream" point, follow from a rule rather than from an aside.
