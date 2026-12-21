# Cold read, lesson 3 (Testing and quality), text v6

Reader: an ML engineer who has read the summaries of lessons 0, 1 and 2 and nothing else on this subject. Figure headings are folded into the section they belong to.

## Where we are (with "The app as this lesson tests it")

1. LOST AT: None in the main line. The puzzle table is dense, but each row reads. Its third row does make me stop a moment: "A test that runs the model stand-in inside the test program, beside the app, with no network between: the credit comes back". Why would being in-process change what the app does? The table can't say yet; section 5 does. In the setup aside I stop at "sections 2 and 3 run the spend through src/lab/spend.py, whose FakeStore and PgStore hold the teammate's broken version beside the app's (PgStore calls the app's own spend_credits)". FakeStore and PgStore are not explained until section 2.
2. UNEXPLAINED: "Bearer ²" (that ² is a superscript two, and why that character in particular, is left to section 4: fine for a teaser); "500" (glossed as "the server crashed", which is enough); in the aside: "src/world/app/v3", "FakeStore", "PgStore", "spend_credits"; "the red mark" in the figure (the wall idea is from lesson 0, so fine).
3. EXPLAIN BACK: The app will keep changing, and nobody will rerun lesson 2's experiments by hand after each change, so tests have to do it automatically. The lesson asks how you know the app still works after a change. It shows three things that passed a check and were still broken: a broken spend that passed against a Python stand-in for Postgres, a token check that every test ran and that crashes on a strange header, and a cut model stream that was refunded in-process but not over a real network. It lists nine ideas, from unit tests to CI.
4. QUESTIONS:
   - "The first change is made for this lesson; the other two bugs are real in the app as it stands." Will this lesson fix the two real bugs, or only find them?
   - "A test that runs the model stand-in inside the test program, beside the app, with no network between: the credit comes back pass". Why would where the stand-in runs change the app's behaviour?
5. MISCONCEPTION: That the three bugs are mistakes in the tests rather than in the app, or that "a stand-in for Postgres" means a mock that cannot hold data.
6. FOLLOW: 4

## 1 Unit tests (with figure "What a unit test runs for real")

1. LOST AT: Main line: "Its test replaces the clock with a number the test controls (pytest's monkeypatch swaps an attribute for one test and puts it back after)". The page never says which attribute the clock is, or how the breaker reads time so that swapping an attribute replaces it. The answer ("the breaker reads the clock through a module the test can patch") only comes in a closed aside in section 2. A smaller stop: "(section 5 keeps one, marked, until the app is fixed)". "Marked" means nothing yet.
2. UNEXPLAINED: "the helper that times a request's parts" (I can link it to lesson 0's Server-Timing, but the page doesn't say so); "hashlib.sha256" and "hexdigest()[:24]" (fine as Python); "the clock" as an attribute; "marked" (xfail, before section 5); "0.20 s with Python's start" (does that mean interpreter start-up? I am guessing).
3. EXPLAIN BACK: A unit test is a function that runs one function or class inside the test's own process, with no database or network, and checks a claim with a plain assert. It takes milliseconds and always gives the same answer: the app's 14 run in 0.07 s. pytest finds the test_ functions and reports each one, and parametrize turns one function into one test per value. Tests should check behaviour (inputs and outputs), not private fields: a test that fails on correct code teaches people to ignore red. A regression test reproduces a bug and is kept so the bug cannot come back. Passing tests show only that the inputs someone thought of work.
4. QUESTIONS:
   - "A regression test is a test that reproduces a bug, kept so the bug cannot come back, written before or after the fix; most of this lesson's are written before". Why is before better? No reason is given.
   - "return int(uid) if hmac.compare_digest(make_token(secret, int(uid)), token) else None". Why rebuild the whole token and compare it, rather than checking only the signature part?
   - "cheap enough to run on every save of a file". How do people actually do that, and with a big suite, which tests run on a save?
5. MISCONCEPTION: That a "unit" means exactly one function, so a test of the breaker with a fake clock is not a unit test; or, the other way, that a high count of passing unit tests makes the code correct (the Dijkstra box guards against this).
6. FOLLOW: 4

## 2 Test doubles (with figure "Three spends, against the fake and against Postgres")

1. LOST AT: Main line, briefly: "if self.pause:  # the pausing fake only:". The pausing fake has not been introduced when the code shows it; the table a few lines later explains it. Otherwise the await paragraph ("an await hands control back to the loop only when it reaches something not ready") is new, careful, and readable.
2. UNEXPLAINED: "self.pause" / "the pausing fake" before the table; "getattr(store, how)" (fine as Python); in the aside: "transport object", "model stub" (glossed), "the breaker reads the clock through a module"; "Meszaros, xUnit" (sources only). In the figure: none.
3. EXPLAIN BACK: A test double stands in for a real dependency, and a seam is where it is swapped in, usually an argument. A fake is a small working version, a stub returns canned answers, and a mock records calls. The broken read-check-write spend passed against a dict-based fake, because the fake never really waits, so the 50 spends ran one after the other. With one asyncio.sleep(0) between the read and the write, all 50 read 10 and all were charged. On Postgres every statement is a network round trip, so the spends overlap and lose updates. A double is only as true as its author's model of the dependency, and mocks check how pieces talk, not results.
4. QUESTIONS:
   - "A fake catches only what its author modelled". So should I put pauses into every fake? When is a pausing fake good enough that I can skip Postgres?
   - "Postgres has no seam in the handler, so the app's own tests of it use a real Postgres". Why not add one? Is that what lesson 4 means by code that is easy to test?
   - "The course's model stub ... by section 2's terms a fake" (section 5). Why is it called a stub if it is a fake?
5. MISCONCEPTION: That the bug is in asyncio or in the fake ("the fake is wrong, fix the fake"), rather than in the spend code, which the fake was too simple to expose. Close second: the model "stub" is a stub in this section's sense.
6. FOLLOW: 4

## 3 Integration tests (with figure "Which stand-in catches the broken spend")

1. LOST AT: Main line: "As counts vary, run such a test often (section 8)." Two sentences earlier the page says "Catching the bug needs no luck" and that it failed 800 of 800. If it always fails, why run it often? The variation is in how many were charged, not in pass or fail, so the advice looks unjustified here. Before that, "(lesson 2's three runs against the running app charged all 50)" also reads as a non sequitur in the middle of the explanation.
2. UNEXPLAINED: "yield dsn" as setup and teardown in a fixture (the comments mostly carry it); "the course's seeded world" (I infer it means pre-filled data); "pinned image" (explained in the aside); "Ryuk" (aside); "a fresh user each time" (fine).
3. EXPLAIN BACK: An integration test runs the app's code with a real dependency. testcontainers starts Postgres in a container for the test run, and a session-scoped fixture starts it once and hands its address to every test that asks. The same race test against PgStore failed the broken spend in 800 of 800 runs and passed the one-statement spend in all of them. Each spend holds a connection for its read and its write, so the spends overlap; the balance ends anywhere from 0 to 9 because the last write wins. The container costs 1.3 s once per run and each race 0.09 s: what is slow is loading a large dataset, not the database.
4. QUESTIONS:
   - "each spend holds one of the 10 connections for its read and its write (one transaction), so ten run at once and some always read the same balance". It is in one transaction, yet still loses updates. I know from lesson 2 that read committed allows this, but would a stricter isolation level make this test pass the broken code?
   - "testcontainers is a library that starts the dependency in a Docker container ... from inside the test run". Does every developer's machine and CI need Docker for this? (Section 9 then uses a different mechanism, a service container, with no reason given.)
   - "Each test here creates the rows it needs ... and checks only those" (aside). With a session fixture shared by all tests, what happens when two tests run in parallel?
5. MISCONCEPTION: That because the race test failed 800 of 800, a concurrency test is deterministic everywhere; or that the CHECK (balance >= 0) constraint would protect the money (the aside corrects this).
6. FOLLOW: 4

## 4 Property-based testing (with figure "One property run, input by input")

1. LOST AT: Main line: "The Arabic-Indic zero '٠' passes isdigit and int('٠') is 0, so the check compares the ASCII token for user 0 with the non-ASCII '٠'; '1.é' does the same with a non-ASCII signature." I had to rebuild the call in my head: make_token(secret, 0) is "0.<sig>", compared with the header's token, which is the single character '٠'. This works only after rereading. Next stop: "user ids are bigserial, 64-bit, at most 19 digits, so 18 always fit". "bigserial" is not in lesson 2's summary, and why 18 and not 19 is left to arithmetic (some 19-digit numbers exceed the 64-bit limit).
2. UNEXPLAINED: "bigserial"; "18 always fit" (why not 19); the "E" prefix on pytest's output lines; "shrank it toward fewer and simpler characters ('0' first)" (is '0' the simplest character to Hypothesis? I guess so); "@example" and "@settings" are named but not shown in place; "S3" and "ShardStore" in the At-scale box; in the figure, "the calls (to 112)" is clear.
3. EXPLAIN BACK: A property is a claim that must hold for every valid input. Hypothesis generates inputs from a strategy, and when one fails it shrinks it to the simplest failing input. The property "whatever follows Bearer, the check returns an int or None and never raises" failed at input 88 of seed 0, shrunk to '²': isdigit accepts it but int refuses it. Longer runs found a crash in compare_digest on non-ASCII tokens, and reading the code found a third (more than 4,300 digits). A run is a search: at 100 inputs only 9 of 50 seeds found the crash, at 1,000 inputs 41. So you pin what you find with @example, and raise the budget for code that parses user input. The fix accepts only ASCII, ASCII digits, and at most 18 of them.
4. QUESTIONS:
   - "assert result is None or isinstance(result, int)   # checks "no crash", not that the answer is right". Should a property also check that the answer is right, and how would I state that for arbitrary text?
   - "here a run then took 0.1 s instead of 0.01 s". Then why is 100 the default, when 1,000 costs a tenth of a second? Should CI use 1,000? (Section 9 never says what budget CI uses.)
   - "Under the same 50 seeds at both budgets the property found nothing". How would I know my strategy can even reach the inputs that matter? Is there a way to measure that?
5. MISCONCEPTION: That Hypothesis tries new random inputs on every run, so CI will eventually find a bug. Section 9 shows CI repeats one fixed search, but nothing here prepares for that.
6. FOLLOW: 3

## 5 Fault injection (with figures "How long the user waited" and "The same cut, in the test process and over a network")

1. LOST AT: Main line: "(2) The app calls the stub through its model client's transport (section 2), set to httpx's ASGITransport, which calls an ASGI app (the Python standard for async web apps) as a function: it runs the stub to its end, or its error, before handing anything back, so nothing streams." Every word is glossed, but at this point I do not know why buffering will matter. I file it away and have to come back to it at "The cut that passed". The second stop: "The user already has the 200 header, sent with the first token, so the stream breaks off after 5 tokens: a protocol error, not a status." Two things are missing. Lessons 0 and 1 never said that a streamed response sends its status before its body, so a later failure cannot become a 503. And "protocol error" is not explained: what does the user's program actually see?
2. UNEXPLAINED: "FastAPI's test client" (what it does, beyond "calls the app"); "200 header" (the status is not a header in lesson 0's terms); "protocol error"; "ModelError"; "a network cut here: 500, credit kept (untested)"; "lines 208 to 291"; the "dashed line" in the first figure is explained. "Deadline" is defined, and "lesson 0's timeout" is fine.
3. EXPLAIN BACK: Fault injection makes a dependency fail on purpose and checks what the user gets. The model stub can return an error, hang, or cut a reply after some tokens. With an error, or a hang under a 300 ms deadline, the app answered 503 and refunded the credit. With no deadline, the app's default, the user waited the whole 3 s stall and got an empty reply, stored and charged. That test is kept as a strict xfail until lesson 11 adds deadlines. The cut passed in-process only because the test transport buffers the stub's whole reply, so the error arrived before the first token, where the handler refunds. Over a real network the tokens arrive first and the error lands inside the stream, where nothing refunds or stores. Whether replies are good is an eval, a different thing.
4. QUESTIONS:
   - "async def stream():  # no except below". Why not just add a try/except there that refunds? Is it harder than it looks once the user already has 5 tokens (should they be charged?)
   - "the app can retry a failed model call, and its deadline applies to each attempt". So with retries on, could the user wait several deadlines? What bounds the total?
   - "The in-process test tested a situation production never has." Is there an in-process transport that does stream, so this could be caught without the whole stack?
5. MISCONCEPTION: That xfail means "skip it, we know it fails" (the aside corrects this, but it is closed); or, more dangerously, that a fault test passing in-process proves the app handles that fault in production.
6. FOLLOW: 3

## 6 End-to-end tests and the test pyramid (with figure "The pyramid, with this lesson's measured costs")

1. LOST AT: Main line: the levels table. "The middle columns are the app's own suite" is ambiguous: do the Setup and Run columns belong to the app's suite or to this lesson's tests? The end-to-end row says "none" for the app's suite, yet gives 6.5 and 0.37, which the note says are for "this lesson's 3". I had to read the footnote twice. A smaller stop in the Tempting box: "(a container slow to start, a port in use)". "Port" is first defined in section 9.
2. UNEXPLAINED: "port" (defined later); "docker compose up --wait" (glossed, fine); "the stack" (fine); in the figure, "Each band's width shows how many tests of that level ran here": the app's tests, the lesson's, or both?; "Latin-1" in the aside (glossed in section 4's aside).
3. EXPLAIN BACK: An end-to-end test drives the running system from outside, with real HTTP to the app in its container, which talks to real Postgres and the stub over the network. Three journeys: a normal message works, Bearer ² gives a 500 on the real app, and the cut reply is charged but never stored. The pyramid says to write many unit tests, fewer integration tests and fewest end-to-end tests. Each level up costs more (0.07 s, 4.9 s, 6.9 s) and catches bugs the level below cannot see, but points less precisely. So test each behaviour at the lowest level that can catch it, with a few end-to-end tests for the main journeys and for bugs between pieces.
4. QUESTIONS:
   - "End-to-end tests are also the most likely to fail for reasons unrelated to the change". If they are flaky by nature, how do teams keep them "kept green" without rerunning them (which section 8 forbids)?
   - "Going up, each level costs more (... 6.9 s end to end ...)". 6.9 s does not sound expensive. At what size does the end-to-end level become really costly, and is it the time or the flakiness that costs more?
   - "Google often suggests a 70/20/10 split". Is that by count of tests or by effort? Where would property and fault tests go?
5. MISCONCEPTION: That end-to-end means through a browser and a real UI, or that "the lowest level" means always writing a unit test even when, like the streaming cut, only the network shows the bug.
6. FOLLOW: 4

## 7 Coverage and mutation testing (with the Mutation lab and its figure)

1. LOST AT: None in the main line that blocks me. A short stop: "the one-line ... if ... else None is not counted as a branch". Why not? It is a branch in every sense I know. Reading only the text, the lab is unusable ("Try it below: tick tests on and off"), but the caption explains what it shows.
2. UNEXPLAINED: "backoff" in backoff_delay (the formula is given but not the name "exponential backoff", nor why the delay doubles); the weak suite's 3 tests (only one assert is described); "Statements covered out of 15" (15 is first given in the figure); "pytest-cov"; "branch point" (aside).
3. EXPLAIN BACK: Coverage is the share of code that ran under the tests, counted by lines or by each way out of each if. The app's 24 tests cover 77% of statements, 100% of the token check, and 0% of the cache. It is useful for finding code no test runs, and misleading at 100%, because it says nothing about inputs or checks. Mutation testing plants small changes (mutants) and asks whether some test fails. A weak 3-test suite with 100% coverage killed only 16 of 23 mutants, because it asserts only that the first delay is positive; a 7-test suite that pins exact values killed all 23. Coverage says what ran, mutation testing what was checked.
4. QUESTIONS:
   - "The whole mutmut run took 0.56 s here; a large service can have tens of thousands of mutants." So should I run it in CI on every change, nightly, or only on changed code like Google?
   - "none here is an equivalent mutant (a change no test could ever notice)". When a mutant survives in my own code, how do I tell an equivalent mutant from a missing test?
   - "Use coverage to find code no test runs, and never as the goal". Then what goal should a team set, if not a coverage number? A mutation score?
5. MISCONCEPTION: That a 100% mutation score means the code is bug-free (the closed aside on '²' says otherwise, but the main line never does).
6. FOLLOW: 4

## 8 Flaky tests (with figure "The same unchanged test, six batches")

1. LOST AT: Main line, a small one: "under 200 random orders the pair failed in 100". How tests are run in random order (pytest-randomly) is only in a closed aside, so the main line leaves me guessing at the tool.
2. UNEXPLAINED: "random orders" (the mechanism is in the aside); "pytest-repeat" (sources); "unawaited task" is glossed in the box. "Full jitter" and "jitter" are defined.
3. EXPLAIN BACK: A flaky test passes and fails on the same code, because its result depends on something it does not control: randomness, test order, time, or the speed of another process. An unseeded jitter test asserting a wait of at least 0.1 s failed 4.7% of 12,000 runs, as the arithmetic predicts; the fix asserts the real promised bound and seeds its generator. A test that changed a shared CONFIG without restoring it broke another test in about half of the orders; monkeypatch fixed it. Flaky tests make red mean "maybe noise", people rerun until green, and real failures get rerun away. Find the cause, quarantine the test meanwhile, then fix or delete it.
4. QUESTIONS:
   - "The fixed test asserts the rule the code really promises and seeds its own generator". Which of the two fixed it? A newcomer would credit the seed (the aside answers: the assert), and that is the point most worth putting in the main line.
   - "quarantine it (run it, record it, do not let it block a merge)". Who makes sure quarantined tests are ever fixed, and how is quarantine done in pytest or CI?
   - "Almost 16% of our tests have some level of flakiness". At that rate, how does Google still treat red as meaningful?
5. MISCONCEPTION: "Seed every random test and it stops being flaky." The main line pairs the seed with the fix, and the correction (a seed can hide a wrong assert) is in a closed aside.
6. FOLLOW: 4

## 9 Continuous integration (with figure "Three changes through the same workflow")

1. LOST AT: Main line: "Without the pins, CI passed the reverted token check, in three runs of three: one fixed search, three times." This arrives before its explanation ("Why one fixed search", next paragraph), and it contradicts my picture from section 4 of a random search. Then "'1.é' is a readable case of the second, hit as '0.\x80'". "Hit as" where, by which run? The YAML itself mostly reads thanks to the comments, but "ports: ["5432:5432"]" gives two numbers and explains only one.
2. UNEXPLAINED: the two halves of "5432:5432"; "localhost" (known enough); "ubuntu-24.04", "timeout-minutes" (fine); "derandomize" (glossed); "the CI profile" (what a Hypothesis profile is); "'0.\x80'"; "scripts/load_db.py", "requirements-test.txt" (fine); "merge" and "pull request" (glossed); "lint" and "type checker" (glossed).
3. EXPLAIN BACK: CI runs the checks on every push and pull request, on a clean machine, and blocks the merge if any fail. On GitHub Actions a workflow file holds jobs, each a list of steps on a fresh runner, and a service container starts Postgres beside a job. The app's workflow runs unit and property tests first, then, only if they pass, integration tests against a health-checked Postgres. Run locally on three versions, it passed the good app, stopped the spend rewrite in the integration job, and stopped the token revert in the unit job in 12 s. On CI Hypothesis repeats one fixed search and has no saved inputs, so only the pinned examples catch the revert; new failing inputs have to come from developers' runs or a nightly job. Order checks cheapest first, run slow tiers on a schedule, cancel stale runs, and make the workflow a required check.
4. QUESTIONS:
   - "integration starts a Postgres service" against section 3's testcontainers. Why does CI use a service container instead of the fixture the tests already have? Do the integration tests then run differently locally and in CI?
   - "The profile turns derandomize on, so every run repeats one search". Then why not raise max_examples on CI (section 4 advised it for parsing code), or let CI use fresh seeds and record them?
   - "The end-to-end tests ... belong to a slower tier, nightly or before release, which catches a cut-reply bug merged in the morning that night." So a bug can be merged and deployed before the nightly run? Is "before release" a gate that stops deployment?
5. MISCONCEPTION: That a green required check means the change is safe to ship. This workflow would pass the cut-reply bug and any unpinned token crash, and the page says so only in pieces.
6. FOLLOW: 3

## Summary for later

1. LOST AT: "What is still broken ... The tests found four bugs (the token crash, ...)". The token crash was fixed in section 4 and CI's repository has the fix, yet here it is "still broken", and section 6 says the stack is "the unchanged world app". It is unclear whether the fix is applied to the app or exists only in the lab. Also, the lost update is not in the list, which is right (it was the teammate's change), but a reader may wonder.
2. UNEXPLAINED: None new.
3. EXPLAIN BACK: A test is a claim about behaviour that a machine checks every time. The nine ideas run from cheap single-process unit tests, through doubles (only as true as their model), real-dependency integration tests, property tests (a search, pin what it finds), fault injection, end-to-end tests and the pyramid, and coverage against mutation testing, to flaky tests and CI. Each of the three puzzle failures was caught by a level that runs the right thing for real. Lesson 4 picks up the send handler, which tests found hard to test and where three bugs live.
4. QUESTIONS:
   - "the last three live in the send handler, about 80 lines that check, spend, call, stream, store and refund in one function". Will lesson 4 fix these bugs, or only restructure the code so tests are easy?
   - "the token crash" listed as still broken. Was the fix merged into the app or not?
5. MISCONCEPTION: That the fixed token check is now in the app.
6. FOLLOW: 5

## The three places most likely to make a newcomer give up

1. Section 5, from the "two links" paragraph to the end of "The cut that passed". The transport-buffering mechanism comes before the reason it matters. And understanding point B rests on an HTTP fact the earlier lessons never gave: in a streamed response the status (200) goes out with the first piece, so a later failure cannot become a 503. "Protocol error" is never explained.
2. Section 4's second crash ("compares the ASCII token for user 0 with the non-ASCII '٠'"), followed by the bigserial and 18-digit reasoning of the fix. It is compact enough that I had to rebuild the calls myself.
3. Section 9's pins paragraph ("Without the pins, CI passed ... one fixed search, three times"). It states a surprising result before its cause, against the section 4 picture of a random search, in the middle of a YAML-heavy section.

## The single change that would help most

In section 5, before the "two links" paragraph, add two sentences and a tiny timeline. First, the fact: a streamed response sends its status (200) and headers with the first token, so once streaming has started, a failure can only break the connection, never become a 503. Then the two cases, in-process (whole reply buffered, so the cut arrives before the first token: refund) and over a network (tokens first, so the cut arrives mid-stream: no refund). After that, ASGITransport's buffering and the handler sketch would read as a confirmation instead of a puzzle.
