# Cold read, lesson 3 (Testing and quality), text v5

Reader: ML engineer, knows only the summaries of lessons 0, 1 and 2.

## Where we are (opening, puzzle table, setup aside, core ideas)

1. LOST AT: None in the main line. The puzzle table is readable: "500 (the server crashed)" is a status code lesson 0 never listed (it listed 200, 401, 402, 404, 503, 504), but the table glosses it. Setup aside: none.
2. UNEXPLAINED: "500" (glossed in passing only; it is never said that an unhandled exception in a handler is what produces it until section 4); "src/world/app/v3" (harmless); "Bearer ²" is explained as where a token belongs, but why ² is special is left for later (intended).
3. EXPLAIN BACK: Lesson 2 found a lost update only because someone ran an experiment for it; the app changes every week and nobody reruns experiments by hand, so tests do it. The lesson asks how to know the app still works after a change, through three things that looked fine: a broken spend that passed against a Python stand-in for Postgres but failed on a real Postgres; a token header with ² that the app's own 24 tests (covering every line of the token check) never tried, which makes the app answer 500; and a model stream cut after 5 tokens that looked refunded in-process but over a real network charged the user and stored nothing. Nine core ideas follow, from unit tests to CI.
4. QUESTIONS:
   - "the other two bugs are real in the app as it stands": the app is the course's reference app; is it normal that a carefully built app has these bugs, or were they left in on purpose?
   - "The app's own 24 tests, which run every line of the token check": if every line ran, how can a crash be hiding there? (answered in sections 4 and 7, fine as a hook).
   - "A test that runs the model stand-in inside the test program, beside the app, with no network between": why would where the stand-in runs change the result at all?
5. MISCONCEPTION: that the three bugs need three different tools because they are different kinds of bug, rather than because each tool hides something different (the lesson's real point arrives later).
6. FOLLOW: 4

## 1 Unit tests

1. LOST AT: Main line, mild: "A regression test is one written for a bug, so the bug cannot quietly come back; most of this lesson's tests are written before the fix, as a bug's failing test (section 5 keeps one, marked, until the app is fixed)." "marked" means nothing yet, and the summary table later defines a regression test as "a test written for a fixed bug", which contradicts "written before the fix". Otherwise none.
2. UNEXPLAINED: "hash" in "a keyed hash" (an ML engineer knows hashing roughly, fine); ".hexdigest()[:24]" (commented, fine); "_sig" is computed by partition and never used, with no word on why; "marked" (section 5); "red" is glossed. "the helper that times a request's parts" leans on lesson 0's Server-Timing, fine.
3. EXPLAIN BACK: A test is a function that runs some of the app's code on chosen inputs and checks a claim with assert; a unit test runs one function or class inside the test's own process, with no database or network, so it is fast and gives the same answer every time (14 run in 0.07 s). The worked example is the token check: tokens are id, dot, and an HMAC signature, and user_from_token returns the id or None (then 401). Tests follow arrange, act, assert; parametrize runs one test per value, and pytest finds test_ functions in test_*.py files. Test behaviour, not implementation: the breaker's test controls the clock with monkeypatch and checks only what a caller sees, because a test that breaks on a correct change teaches people to ignore red.
4. QUESTIONS:
   - "uid, _, _sig = token.partition(".")": why split out the signature and then ignore it, comparing the whole recomputed token instead?
   - "Its test replaces the clock with a number the test controls ... and checks only what a caller sees": isn't knowing that the breaker reads the clock through a particular module itself implementation knowledge? Where is the line between a seam and an implementation detail?
   - "cheap enough to run on every save of a file": does pytest do that by itself, or does it need a watcher tool?
5. MISCONCEPTION: that "behaviour, not implementation" means never replacing anything inside the code (the clock swap looks like it breaks the rule).
6. FOLLOW: 5

## 2 Test doubles

1. LOST AT: Main line: the paragraph "Lesson 1 said the loop switches at every await; more exactly, an await hands control back to the loop only when it reaches something not ready ..." comes right after the code, before the table, and it corrects lesson 1's summary ("switching at every await"). It is clear, but a reader must accept that lesson 1's rule was imprecise. A smaller stop: the test is parametrized over "one_statement" but the fake's one_statement method is never shown, so the reader guesses what "one statement" means against a dict.
2. UNEXPLAINED: "getattr(store, how)(uid)" (Python, fine); "self.pause" appears in the code before the text says there is a pausing fake; FakeStore's "one_statement"; "socket" is glossed. Also a provenance question: the intro aside says the tests "import its code from the course's world and never copy it", but FakeStore's read_then_write is "the teammate's code with the SQL replaced by dict operations", i.e. lab code, not the app's.
3. EXPLAIN BACK: A test double stands in for a real dependency: a fake is a small working version, a stub returns canned answers, a mock records calls; a seam is where a test can swap one in, usually an argument. The race test passes 50 spends at once to a store given as an argument; against a dict-based fake the broken read-check-write spend charges exactly 10, because nothing in the fake waits, so the spends run one after the other. With one asyncio.sleep(0) between read and write, it charges 50 and the test fails. A double is only as true as its author's model; mocks check how pieces talk, not results, so use them only where the call is the behaviour.
4. QUESTIONS:
   - "That is why section 3 still uses a real Postgres although the pausing fake catches this bug": if a fake can be made to catch it with one line, when is a pausing fake good enough and when is it not?
   - "Postgres has no seam in the handler" (aside): then are the race tests testing the app's real spend, or a copy of it in the lab's FakeStore and PgStore?
   - "The fake with one pause between read and write: 50 charged, balance 9": why exactly 9 and not some spread like Postgres's 0 to 9? (the figure under section 3 answers it for three spends; a sentence here would help.)
5. MISCONCEPTION: that making every fake method contain an await (or sleep(0)) makes a fake faithful to the database.
6. FOLLOW: 4

## 3 Integration tests

1. LOST AT: Main line: "A spend is refused only if its read saw 0, after enough writes had landed, so the count charged depends on that timing, even on one machine (lesson 2 sent 50 requests to the running app, in three runs, and reported all 50 as charged); the test's failure does not." The reader has to reconstruct how the balance can ever reach 0 when every write is "what I read minus one" (it needs some spends to start late, after earlier writes landed), and the paragraph opens with "The test does not need to be lucky" and closes with "It is still a race", which reads as a contradiction until section 8's aside.
2. UNEXPLAINED: "driver=None" and "@sha256:00bc8661..." in the main-line code (explained only in the closed aside); "yield dsn" in a fixture (the comment helps, but that code after yield runs at the end of the run is implicit); "seeded world" (glossed by its sizes); "PgStore" (lab class, introduced in one clause). "1 GB" in the aside, fine.
3. EXPLAIN BACK: An integration test runs the app's code with a real dependency; testcontainers starts Postgres in a Docker container from inside the test run and removes it after, and a session-scoped pytest fixture makes it once per run. The same race test on Postgres 17.6 failed the broken spend in 800 of 800 runs (40 to 50 charged) and passed the one-statement spend in all 800. Starting the container costs 1.3 s once per run and a race 0.09 s; what is slow is loading large data (3.1 s), so load small data per test unless the test is about the data. A constraint like CHECK (balance >= 0) is a backstop, not a test: the broken spend never makes the balance negative.
4. QUESTIONS:
   - "each spend holds one of the 10 connections for its read and its write (one transaction), so ten run at once": would the test still fail with a pool of 1, or with 50 connections? How does the pool size change what the test can see?
   - "It is still a race (section 8)": if it can in principle pass a broken spend, how many repeats does a team run in CI, and is one run enough?
   - "load small data per test unless the test is about the data's size (the app's own tests load the full seeded world once per run...)": the app's own tests ignore the advice; why?
5. MISCONCEPTION: that a real database guarantees the race shows up (the page says "800 of 800" loudly and "still a race" quietly).
6. FOLLOW: 3

## 4 Property-based testing

1. LOST AT: Main line: "The Arabic-Indic zero '٠' passes isdigit and int('٠') is 0, so the check compares the ASCII token for user 0 with the non-ASCII '٠'; '1.é' does the same with a non-ASCII signature." The reader must go back to section 1's code and see that the token here has no dot, so uid is the whole token and compare_digest gets make_token(s, 0) against '٠'. Readable after a reread.
2. UNEXPLAINED: the "E" prefix on pytest's failure lines; how a seed is set in Hypothesis (seed 0 is used but not shown how); "bigserial" (lesson 2 taught typed columns, not this type; the clause after it explains enough); why the fix checks both token.isascii() and uid.isascii(); "Latin-1" and "code table" (aside, glossed).
3. EXPLAIN BACK: A property is a claim for every valid input; Hypothesis generates inputs from a strategy and, on a failure, shrinks it to the simplest one that still fails. The claim "the token check returns an id or None and never raises" failed at input 88 ('²²'), shrunk to '²': isdigit accepts Unicode digits that int refuses. Longer runs found a second crash (compare_digest raising TypeError on non-ASCII), and reading the code found a third (more than 4,300 digits). A property test is a search: at 100 inputs it found a crash for 9 of 50 seeds, at 1,000 for 41, so pin what it finds with @example and raise max_examples for code that parses user input; the fix accepts only ASCII digits, at most 18.
4. QUESTIONS:
   - "raise the number of inputs (@settings(max_examples=1000)) for code that parses what users send": what does that cost in seconds? The page gives no time for 1,000 inputs.
   - "assert result is None or isinstance(result, int)": this would pass a check that returned 7 for every header; how do you write a property that also checks the right user, apart from the round trip in the aside?
   - "Under the same 50 seeds at both budgets the property found nothing: evidence, not proof": then how does a team decide the property has searched enough?
5. MISCONCEPTION: that a passing property test means the function is correct, when this property only checks that it does not crash.
6. FOLLOW: 4

## 5 Fault injection

1. LOST AT: Main line: "A deadline is the longest the app will wait for something before giving up: lesson 0's timeout, for the whole call (the app sets it per attempt; these tests make one)." "per attempt" brings in retries without saying the app retries, and "these tests make one" could mean one attempt or one deadline. Second stop, also main line: the two-links paragraph ("httpx's ASGITransport, which calls an ASGI app ... as a function and collects what it returns") packs ASGI, the test client and buffering into one sentence; it becomes clear only with the handler sketch and figure.
2. UNEXPLAINED: "app_client fixture, FastAPI's test client" (what it does is implied by "neither a network", not stated); "ModelError" (the app's own exception, guessable); why a hang with no deadline returns "200 and an empty reply" rather than an error (the hang ends "without a token", but why the app treats zero tokens as success is not said); "the 200 header, sent with the first token" (status sent with the first chunk is reasonable from lesson 1's streaming, but not stated as a rule).
3. EXPLAIN BACK: Fault injection makes a dependency fail on purpose and checks what the app does; the course's model stub (a fake by section 2's terms) can fail, hang or cut. With a 300 ms deadline a hang gives 503 and a refund in 0.313 s; with no deadline (the app's default) the user waits the full 3.0 s, gets an empty reply and keeps paying, so that test is marked xfail(strict=True) until lesson 11 adds deadlines. The cut test passed in-process only because ASGITransport collects the stub's whole reply before the app sees any of it, so the cut lands before the first token, in the refund branch (point A); over a network the first tokens are already streamed with a 200, the cut lands in the stream (point B), nothing refunds and nothing is stored. Reply quality is an eval, a scored check, not a test.
4. QUESTIONS:
   - "The model hangs for 3 s; no deadline: 200 and an empty reply, stored": why does the app store an empty reply and charge for it instead of treating "no token" as a failure? Is that a second bug?
   - "the course's app reads lab settings from the query string, and the test sends ?model_timeout_ms=300": would a real app let any client set its own timeout like this?
   - "The in-process test was a faithful test of a situation that never happens in production": does FastAPI's test client (the first link) buffer too, so that even a streaming endpoint never streams in these tests?
5. MISCONCEPTION: that the in-process transport is "the same but faster"; or the opposite overcorrection, that in-process fault tests are worthless.
6. FOLLOW: 3

## 6 End-to-end tests and the test pyramid

1. LOST AT: Main line, small: "The table puts two sets of tests side by side." It comes right after the journeys table and its commentary, but means the next table (the levels). A reader looks back at the wrong table.
2. UNEXPLAINED: "--wait" and health check are glossed; "port in use" (port is defined only in section 9's YAML comment); "the testing trophy" (sources line only, fine).
3. EXPLAIN BACK: An end-to-end test drives the running system from outside over real HTTP: here three containers started with docker compose up --wait. Three journeys: a normal message passes; a header with ² gets 500 instead of 401; a cut stream gives the user 5 tokens, charges a credit and stores nothing, which the in-process test could not see. The test pyramid says many unit tests, fewer integration, fewest end-to-end, because each level up costs more, fails for more unrelated reasons, and points less precisely ("a 500 somewhere" against a named line). Test each behaviour at the lowest level that can catch it, and keep a few end-to-end tests for main journeys and bugs between pieces.
4. QUESTIONS:
   - "each level up costs more time and more setup": the table's numbers are integration 1.3 + 3.1 + 0.5 s against end to end 6.5 + 0.37 s, only about 1.5 s apart; is cost really the reason here, or is it mainly flakiness and precision?
   - "Google often suggests a 70/20/10 split": by count of tests or by time spent? And does it fit an LLM app, where the costly bug (the cut) lived only between the pieces?
   - "keep a few end-to-end tests for the main journeys and the bugs between the pieces": how do you know in advance which bugs live between the pieces?
5. MISCONCEPTION: that the pyramid is about counts for their own sake, so a team should add unit tests to reach a ratio.
6. FOLLOW: 4

## 7 Coverage and mutation testing

1. LOST AT: None in the main line. A careful reader counting section 1's code finds two if statements plus a conditional expression (int(uid) if ... else None); "all 4: two ifs, both ways" works only if the ternary is not counted, which is not said.
2. UNEXPLAINED: "branch arc" is defined; "Retry-After" is glossed; "backoff" (the formula is given, the word is not); "equivalent mutant" is not mentioned (a mutant that cannot be killed because it changes nothing observable).
3. EXPLAIN BACK: Coverage is the share of code that ran under tests (lines, and branch arcs for each way out of an if); the app's 24 tests run 77% of statements and 60% of arcs, the token check 100%, the Redis cache 0%. Coverage is useful for what never ran and misleading at 100%, because it records that a line ran, not which inputs it saw or whether a result was checked. Mutation testing plants small bugs (mutants) and asks whether a test fails; on a small retry-policy module the weak 3-test suite has 100% coverage yet kills only 16 of 23 mutants, because its only delay check is "positive", while 7 tests that pin exact values kill all 23.
4. QUESTIONS:
   - "mutmut ... generated 23 mutants": how long does a mutation run take, and why was it run on a lab module rather than the app itself? (cost is only in Advanced A10.)
   - "every one a wrong value its asserts do not pin": is every survivor always a missing test, or can a mutant change nothing a test could ever see?
   - "Use coverage to find code no test runs, and never as the goal": many teams have a coverage gate in CI; is that wrong, or only a high target?
5. MISCONCEPTION: that a 100% mutation score means the code is correct (the aside on '²' says mutation testing changes code, not inputs, but the main line does not draw this conclusion for mutation itself).
6. FOLLOW: 4

## 8 Flaky tests

1. LOST AT: None in the main line.
2. UNEXPLAINED: why many clients retrying at the same instant is bad (jitter's purpose is given, the harm is not); "full jitter" against other kinds (named, not contrasted); "random orders" (the tool, pytest-randomly, is only in the aside); "unawaited task" is glossed.
3. EXPLAIN BACK: A flaky test passes and fails on the same code because its result depends on something it does not control. An unseeded check that a jittered wait is at least 0.1 s failed 4.7% of 12,000 runs, as 0.1 s of a 2 s range predicts; the fix asserts the rule the code really promises (between 0 and the delay) and seeds its generator, and it is the assert, not the seed, that fixes it. A test that changes a shared CONFIG and never restores it made another test fail in 100 of 200 orders; monkeypatch fixed it. Flaky tests make red mean "maybe noise", so people rerun until green and real failures get rerun away; quarantine, then fix or delete.
4. QUESTIONS:
   - "so that many clients retrying after the same failure do not all retry at the same instant": what goes wrong if they do?
   - "With many such tests nearly every run fails": how many? A number (say 50 tests at 1% each) would make this concrete.
   - "quarantine it (run it, record it, do not let it block a merge)": who makes sure a quarantined test is ever fixed rather than left there?
5. MISCONCEPTION: that seeding every random number fixes flakiness (the aside corrects it; the main line's "Seed randomness" in the So far line reinforces it).
6. FOLLOW: 4

## 9 Continuous integration

1. LOST AT: Main line: "The runner sets the environment variable CI, so Hypothesis loads its CI profile: derandomize on, the same inputs every run, so a failure reproduces for whoever looks at it; and no saved-inputs folder (database=None)." "profile" is new, and it is not said whether Hypothesis does this by itself when CI is set or the app's test configuration registers it. The next sentence, "That one fixed search passed the reverted check without the pins", carries the section's key finding (CI alone would have shipped the revert) in eleven words in the middle of a long paragraph.
2. UNEXPLAINED: "profile"; "derandomize" (glossed); "'0.\x80'" escape notation (a Python user reads it); "pytest -q"; "runs-on", "timeout-minutes" (self-describing); "requirements-test.txt"; "scripts/load_db.py"; "@v7.0.1" (version pin, inferable). "lint" and "type checker" are glossed.
3. EXPLAIN BACK: CI runs the checks automatically on every push and pull request, on a clean machine, and blocks the merge if one fails; on GitHub Actions a workflow file holds jobs, each run on a fresh runner as steps, with service containers such as Postgres beside a job. The app's workflow runs a unit job (unit and property tests) and, only if it passes, an integration job with Postgres health-checked first. Run locally on three versions, it passed the fixed app, stopped the spend rewrite in the integration job, and stopped the token revert in the unit job through pinned examples, in 12 s; without the pins, CI's fixed search would have passed the revert, so new failing inputs come from developers' runs or a scheduled run with fresh seeds. Order checks cheapest first, put slow tiers on a schedule, cancel stale runs, and make the workflow a required check.
4. QUESTIONS:
   - "The fault tests of section 5 and the end-to-end tests of section 6 are not in this workflow: they belong to the slower tier": section 5's tests run in the test process with a real Postgres in under a second each (section 6's table even files test_model_call.py under integration); why are they not in the integration job?
   - "a cut-reply bug merged in the morning is caught by that night's run": is a day's delay acceptable, and who is responsible for the red nightly?
   - "Installing the libraries took about 10 s per job; the unit and property tests themselves about 1.4 s": if setup dominates, why split unit and integration into two jobs that each pay it?
5. MISCONCEPTION: that CI is where property tests search for new bugs, when under derandomize it only replays one fixed search and the pins.
6. FOLLOW: 3

## Summary and what is next

1. LOST AT: None. One inconsistency: the terms table defines a regression test as "a test written for a fixed bug", while section 1 says this lesson's tests are written before the fix.
2. UNEXPLAINED: none new.
3. EXPLAIN BACK: The summary repeats the nine ideas with their numbers and answers the puzzle: the fake did not wait, so the race never happened; the token check's every line ran but no example tried the inputs that crash it; the in-process transport did not stream, so the cut landed where a refund exists. Lesson 4 picks up the 80-line send handler that the tests found hard to test and fix.
4. QUESTIONS:
   - "fixing them means changing the send handler, about 80 lines": is the cut bug fixed by adding an except around the stream, and would that be easy to test once fixed?
   - "What catches it: The same test against Postgres in a container, in CI's integration job": does every team run Postgres in CI, or do some accept the fake and a constraint?
5. MISCONCEPTION: that the four levels plus CI replace evals; the summary does say otherwise.
6. FOLLOW: 5

## The three places most likely to make a newcomer give up

1. Section 9, "What runs where": the CI profile (unsaid where it comes from), derandomize, the pins, the result without the pins, and the slower tier, all in one paragraph; the finding that CI alone would have shipped the revert is buried, and the reason section 5's fast tests are in the slower tier does not fit section 6's table.
2. Section 3, "The test does not need to be lucky ... It is still a race": the mechanism for 40 to 50 charged and a balance of 0 to 9 must be reconstructed, and the two claims read as contradictory.
3. Section 5, the deadline definition ("the app sets it per attempt; these tests make one") and the two-links paragraph (test client, ASGI, ASGITransport and buffering in one sentence), just before the A/B sketch that the section's main finding depends on.

## The single change that would help most

Split section 9's "What runs where" paragraph into short steps with the result first: (1) "Without the pinned examples, CI would have passed the reverted check: measured, three runs of three"; (2) why: say who turns on the CI profile (Hypothesis by itself, or the app's test settings) and that derandomize repeats one fixed search; (3) so the pins carry what developers' runs found, and new failing inputs come from runs with fresh seeds; (4) separately, which tests sit in the slower tier and a reason that fits section 5's sub-second fault tests (or move them into the integration job).
