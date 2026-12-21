# Cold read, lesson 3 (Testing and quality), text v2

Reader: an ML engineer who knows only lessons 0 to 2's summaries (including the HTTP page's summary) and nothing else about backends.

## Where we are (opening, puzzle table, setup, goals)

1. LOST AT: None in the main line. The recap of lessons 0 to 2 (handler, Postgres, event loop, lost update) matches what the summaries gave me, and "test" is defined before it is used. The puzzle table is readable as a preview, though its third row ("A test with the model in the same process as the app") only makes sense later.
2. UNEXPLAINED: "Authorization: Bearer ²" (the Bearer scheme is used as if known; the summaries only say 401 means a missing or bad token); "a stand-in for Postgres written in Python" (fine as a preview; "stand-in" is defined in section 2); "src/world/app/v3"; "AMD Ryzen 9 9950X". None of these blocks the reader.
3. EXPLAIN BACK: Lesson 2's lost update was found only because someone ran an experiment looking for it. The app changes every week, and nobody reruns experiments by hand, so a test, code that checks a claim about the app automatically, does it instead. The lesson's question is how you know the app still works after a change. It gives three cases where a check passed and the app was still broken (a spend tested on a Python stand-in, a token check whose every line ran under tests, a cut stream tested in one process), and each is caught by a different kind of test.
4. QUESTIONS:
   - "The same test on a real Postgres: 49 or 50 charged": why not exactly 50 every time, when lesson 2 reported 50 charged?
   - "A test with the model in the same process as the app: the credit comes back": why would the same fault behave differently depending on whether the model is in the same process? (A teaser, answered in section 5.)
   - "Nobody will rerun every experiment by hand after every change": then who runs the tests, and when? (Answered in section 9.)
5. MISCONCEPTION: that the three bugs are all in the app as shipped. The first is a hypothetical teammate's rewrite. The other two are real bugs in v3. The table does not say which is which.
6. FOLLOW: 5

## The app as this lesson tests it (figure)

1. LOST AT: None.
2. UNEXPLAINED: None.
3. EXPLAIN BACK: The figure is lesson 0's drawing: one app, Postgres, and the model. The red mark is this lesson's wall: a change that breaks the app while every check still passes. Each test in the lesson draws a line on this picture between what it runs for real and what it replaces.
4. QUESTIONS:
   - "Each test in this lesson draws a line somewhere on this picture": is there a test that replaces nothing, and is that what production monitoring is?
5. MISCONCEPTION: None likely.
6. FOLLOW: 5

## 1. Unit tests

1. LOST AT: None in the main line. One small snag: "So it takes microseconds and gives the same answer every time" is followed by "All 14 pass in 0.07 s", which is about 5 ms a test, and the heading says "milliseconds". A careful reader stops to work out which is right. (Main line.)
2. UNEXPLAINED: "hmac.compare_digest" (why use it instead of ==; its constant-time purpose is never given); ".hexdigest()[:24]" (why cut the signature to 24 characters); "In the test's settings" (the breaker has settings, and tests choose them? a guess); "ignore red" ("red" as failing is used without being said; the colour is guessable); "assertEqual-style helpers" (aside; unittest is never named).
3. EXPLAIN BACK: A test is a function that runs some of the app's code on chosen inputs and checks a claim with assert. A unit test runs one function or class in the test's own process, with no database or network, so it is fast and deterministic. pytest finds functions named test_ in files named test_*.py and reports each one. parametrize turns one function into one test per listed value, so the bad-header test is seven tests. The app's 14 unit tests take 0.07 s. Tests should check behaviour (what goes in and what comes out), not private details, because a test that breaks on a correct change teaches people to ignore failures. A regression test is written for a fixed bug so the bug cannot come back.
4. QUESTIONS:
   - "return int(uid) if hmac.compare_digest(make_token(secret, int(uid)), token) else None": why compare_digest and not ==?
   - "That is cheap enough to run on every save of a file": how, in practice? Does a tool watch the files, or does the editor run it?
   - "A unit test runs one function or class inside the test's own process": the handler uses Postgres and the model, so can any of it be unit tested at all, or only small helpers? (The page sets this up as the next question.)
5. MISCONCEPTION: that "unit" means "one function" in a strict sense, so a test that calls two of the app's functions together is no longer a unit test. The page's real criterion (in the process, no I/O) is stated, but the heading wording ("one piece") pushes toward the size reading.
6. FOLLOW: 5

## 2. Test doubles

1. LOST AT: "The model client takes a transport argument (httpx's hook for where requests go)": I know httpx only as "the app's client" from lesson 1, and "transport" as a hook for where requests go is too short to picture. Can a test hand it a function? An object? A fake server? (Main line, minor.) The rest of the section reads cleanly.
2. UNEXPLAINED: "transport"; "getattr(store, how)(uid)" (Python, guessable); "one_statement" (its FakeStore code is not shown, so why it passes on the fake is taken on trust); "Postgres has no seam in the handler" (why not, and is that a design flaw? lesson 4 is hinted at only later); "the course's stand-in for the model ... a stub". By the definitions just given, a stand-in that streams replies at measured timings is a small working implementation, which makes it a fake, not a stub.
3. EXPLAIN BACK: A test double stands in for a dependency: a fake is a small working version (a dict for Postgres), a stub gives canned answers, a mock records calls, and a seam is where a test can swap one in, usually an argument. The teammate's read-check-write spend, run 50 times at once against a dict fake, charges exactly 10 and passes, because nothing in the fake waits, so the event loop never switches between a read and its write. Add one asyncio.sleep(0) between them and the fake fails too (50 charged, balance 9). A fake catches only what its author modelled, and a mock checks how pieces talk, not whether the result is right.
4. QUESTIONS:
   - "One await asyncio.sleep(0) between the read and the write ... makes the fake fail too": if a fake with a pause catches the bug, why do we need the real Postgres in section 3? Is the paused fake a faithful model, given that it gives 50 and 9 while Postgres gives 49 or 50 and 0 to 9?
   - "Postgres has no seam in the handler, so the app's own tests of it use a real Postgres": is having no seam a mistake to fix, or the right choice?
   - "a stub returns canned answers ... as the course's stand-in for the model can": is the model stub a stub or a fake by this section's definitions?
5. MISCONCEPTION: that the cure is to sprinkle asyncio.sleep(0) into fakes until they behave like the real thing, so a good enough fake replaces the real database. The page's own preference order (real first) is only in the AT SCALE box.
6. FOLLOW: 4

## 3. Integration tests

1. LOST AT: "here a run that is killed instead can leave its container behind: testcontainers' clean-up helper, Ryuk, is switched off on this machine, so the lab names its containers and removes leftovers itself": this sits in the definition sentence of the main line, and a newcomer cannot tell whether it matters, or why Ryuk is off. (Main line, a detour more than a block.)
2. UNEXPLAINED: "Ryuk"; "driver=None makes testcontainers return a plain postgresql:// address, the form asyncpg takes" (plain compared with what other form?); "yield" in a fixture (the comment helps; the setup-yield-teardown pattern is not named); "test_concurrent_spending_never_overdraws" ("overdraw" suggests a negative balance, yet the section's own aside says the broken spend never made the balance negative, and section 9 shows this test failing with "50 charged where 10 were allowed"; the name and the claim do not match); the timing caption ("pytest's own per-test time for the first Postgres test also includes the container start ... the median over the six fresh containers of the spend and integration runs"): dense, and its six containers are not counted anywhere a reader can check.
3. EXPLAIN BACK: An integration test runs the app's code with a real dependency. testcontainers starts Postgres in a Docker container from inside the test run and removes it afterward, and a session-scoped fixture does this once for the whole run and hands each test the database's address. On real Postgres, through a pool of 10 connections, the broken spend charged 49 or 50 and failed in 200 of 200 runs, while the one-statement spend passed every run, because ten spends hold connections at once and read the balance before the others' writes land. The container costs 1.3 s once per run; loading a large dataset (3.1 s) is the slow part. Tests stay apart by each creating its own rows.
4. QUESTIONS:
   - "The test does not need to be lucky: 50 spends released together against a pool of 10 connections overlap every time on this machine": what would make them not overlap elsewhere, and how would I know my CI machine is like this one? (Section 8 returns to it, without a remedy.)
   - "The app ships 10 more in tests/test_app.py ... One of them, test_concurrent_spending_never_overdraws, makes the claim of this section against the app's own spend function": if the app already had a real-Postgres test of this claim, in what sense did the spend rewrite "look fine" in the puzzle table?
   - "load small data per test unless the test is about the data's size": then why do the app's own integration tests load 600,000 messages?
5. MISCONCEPTION: that wrapping each test in a transaction (lesson 2) would make the race test isolated and still valid. The page defers the ways of keeping tests apart to Advanced A5 without warning that a rolled-back transaction around a concurrency test changes what it tests.
6. FOLLOW: 4

## 4. Property-based testing

1. LOST AT: The table header "Median input at the first failure": I first read "input" as the failing string. Only the figure caption later makes clear it is the index of the generated input (input number 54). (Main line.)
2. UNEXPLAINED: "Median input" (as above); "no saved examples" in the table caption (explained only in the next paragraph, "a local folder"); "@given" (its effect is clear from the comment, but it is never named); "crash consistency" (AT SCALE box); "derandomize" is not here, good. "seed" is defined here and again in section 8, harmless.
3. EXPLAIN BACK: A property is a claim for every valid input. Hypothesis generates inputs from a strategy and, on a failure, shrinks it to the simplest failing input. The claim "the token check returns an id or None and never raises" failed on input 88 ('²²'), shrunk to '²', because isdigit accepts '²' and int refuses it. Longer runs found a TypeError from compare_digest on non-ASCII tokens, and reading the code found a third crash (more than 4,300 digits). A property test is a search: at 100 inputs it found the crash for 9 of 50 seeds, at 1,000 for 41. So pin found inputs with @example, and raise the budget for parsers. The fix refuses non-ASCII tokens and accepts at most 18 ASCII digits as the id.
4. QUESTIONS:
   - "The fix accepts only what the token format allows": why not wrap the whole check in try/except and return None on any error? Is that worse, and why?
   - "A green property test is evidence, not proof": then how much budget is enough for code that faces users? 1,000 still missed 9 of 50.
   - "Round trips (encode then decode, save then load) are the most common good property": how do I find a property for code with no obvious inverse, like the spend? (The interview box in section 3 gives one, min(n, b), but the page does not connect it.)
5. MISCONCEPTION: that pinning @example("²") covers the bug class, when it covers one input. Or, for a Python user, that "property" relates to Python's @property; the definition prevents this if read.
6. FOLLOW: 4

## 5. Fault injection

1. LOST AT: "In-process, ASGITransport collects the stub's whole response before handing any of it to the app, so the cut (the stub raises ConnectionResetError, a kind of OSError) arrives while the app still waits for its first token, in the part of the handler that catches OSError and refunds." I have never seen the send handler's structure. "The part that catches OSError" and "a part of the handler that has no refund" refer to code I cannot see, so I must take the explanation on trust. (Main line; the figure's step list helps, but it narrates rather than shows.)
2. UNEXPLAINED: "ASGITransport" ("ASGI" is never expanded or explained; "calling an app directly" leaves unclear whether the stub is itself an app); "app_client" (it has .post and .stub, so it is a test client, but that object is not described); "app_client.stub.MODE.update"; "@pytest.mark.xfail(strict=True ...)" (it appears in code before the paragraph that explains it); "block a merge" (forward reference to section 9); "RemoteProtocolError"; "deadline" against lesson 0's "timeout" (the query parameter is model_timeout_ms; are they the same thing?); "max_tokens": 3 in the test against "a normal 5-token reply" in the table.
3. EXPLAIN BACK: Fault injection makes a dependency fail on purpose and checks what the app does. The course's model stub can fail, hang or cut a reply. The app refunds and answers 503 on an error, and on a hang when the request sets a 300 ms deadline (0.312 s). With no deadline, the app's default, the user waited the full 3.0 s hang and was charged; that test is marked xfail(strict) until lesson 11 adds deadlines, so it runs every time without turning the run red, and turns it red if it unexpectedly passes. The cut passed in-process only because the in-process transport buffers the whole response, so the error arrived before the first token, in the refunding branch. Over a real network, the tokens arrive first and the error lands where nothing refunds. Testing the model call means testing the app around it; reply quality is an eval.
4. QUESTIONS:
   - "chatapp/main.py catches model errors only while waiting for the first token": what is the right behaviour for a cut after tokens were streamed: store the partial reply, refund, or both? The page states the user's claim ("saved, or my credit back") but not which the app should choose.
   - "Without it there is no deadline: the app's default is none": why would anyone ship an HTTP client with no default deadline? Does httpx not have one?
   - "app_client is the app in the test process, its model client pointed at the stub through httpx's ASGITransport": if the in-process transport is known to buffer, why do the app's own tests use it for a streaming endpoint at all?
5. MISCONCEPTION: that an xfail test is a skipped or ignored test. The page explains the difference, but the habit "xfail = tolerated failure" is easy to keep.
6. FOLLOW: 3

## 6. End-to-end tests and the test pyramid

1. LOST AT: None in the main line. The levels table is heavy (the app's own suite and this lesson's tests side by side in one table, plus a caption explaining which column is which), but the paragraph after it says how to read it.
2. UNEXPLAINED: "docker compose up --wait" (explained); "YAML file" (named here, defined only in section 9); "6.5" setup against 1.3 + 3.1 = 4.4 for integration (why 2 s more for three containers is not said; fine to leave); "none" in the app's own end-to-end cell (why the app has none is not said).
3. EXPLAIN BACK: An end-to-end test drives the running system from outside over real HTTP, with the app, Postgres and the stub in containers. Here three such tests confirmed the token crash as a 500 and found the cut-reply bug: over a network, the user gets 5 tokens, pays a credit, and nothing is stored. The pyramid says to write many unit tests, fewer integration tests and the fewest end-to-end tests, because each level up costs more setup, points less precisely ("a 500 somewhere" against a named line), and fails for unrelated reasons. Test each behaviour at the lowest level that can catch its bugs, and keep a few end-to-end tests for key journeys and for bugs between the pieces.
4. QUESTIONS:
   - "keep a few end-to-end tests ... for the bugs that live between the pieces": how do I know in advance which bugs live between pieces? The streaming bug was found only because someone tested it end to end.
   - "The middle columns are the app's own suite ... which passed every run: it tests none of these bugs": yet section 3 said the app's own test_concurrent_spending_never_overdraws makes the spend claim. Is "these bugs" only the three present in v3? The sentence reads as a contradiction.
   - "70% unit tests, 20% integration tests, and 10% end-to-end tests": is the ratio about counts, run time, or effort?
5. MISCONCEPTION: that a property test is its own level above unit. The table puts it at unit level, which is correct but easy to miss.
6. FOLLOW: 4

## 7. Coverage and mutation testing

1. LOST AT: "mutmut generated 23 mutants": mutmut appears with no introduction (presumably Python's mutation-testing tool), and the retry-policy module's code is not shown in the main line, so "two exponents off by one" and "a base delay of 1.5 instead of 0.5" describe lines I have not seen (they are visible only inside the lab). (Main line, minor.)
2. UNEXPLAINED: "mutmut"; "branch arc" (explained, good); "74% here" combined figure (explained); "21 ifs went one way only" (it works out: 51 ifs, 20 both ways, 21 one way, 10 never reached, but the reader has to do that arithmetic to see that some ifs never ran at all); "built for this page's earlier version" (meaningless to a reader, and distracting); the retry formula itself.
3. EXPLAIN BACK: Coverage is the share of code that ran under the tests: lines, and branch arcs (each way out of an if). The app's suite runs 77% of statements and 60% of arcs; it never touches the cache (0%), which is the useful finding, and it runs 100% of the token check, which still crashes, so coverage says nothing about inputs or checks. Mutation testing plants small bugs (mutants) and counts how many some test notices (killed). A weak 3-test suite for a retry policy has 100% line and branch coverage yet lets 7 of 23 mutants survive, all wrong values that no assert pins; 7 exact-value tests kill all 23. Use coverage to find untested code, never as a target.
4. QUESTIONS:
   - "Mutation testing would not have found the '²' crash either": is there any tool that judges a suite's input coverage, or is that only property testing?
   - "a target number invites tests that run lines without checking them": then what number, if any, should a team track?
   - "mutating only changed code during code review": how long does a full mutation run take on a real codebase? (The page defers cost to Advanced A10.)
5. MISCONCEPTION: that a high mutation score means the code is correct, the same mistake the page warns against for coverage, moved one level up. The page's statement that mutation testing would not have caught '²' helps, but it does not say "a 100% mutation score is not proof either".
6. FOLLOW: 4

## 8. Flaky tests

1. LOST AT: "The seed only makes it repeatable: the same 7,000 draws on every run. With the seed and the old assert it fails on every run instead (its second draw at attempt 3 is under 0.1 s)." The fixed test's code is not shown, so "7,000 draws" (how many attempts, how many draws each?) and "its second draw at attempt 3" refer to a loop I cannot see. I could not reconstruct what the fixed test does. (Main line.)
2. UNEXPLAINED: "the same 7,000 draws"; "its second draw at attempt 3"; "the model" in test_large_model_override (a setting, not the language model; guessable); "an unawaited task" (Tempting box; never explained, and a trap for someone who knows async only from lesson 1); "pytest-repeat" (Sources only).
3. EXPLAIN BACK: A flaky test passes and fails on unchanged code because it depends on something it does not control: randomness, test order, time, or another process's speed. An unseeded test asserting that a random wait in [0, 2] s is at least 0.1 s failed 4.7% of 12,000 runs, as the arithmetic predicts. The fix asserts the true rule, which holds for every draw, and seeds the generator only to make it repeatable. A test that changed a shared setting without restoring it broke another test in the half of the random orders that ran it first; restoring the setting fixed it. Flakiness makes people rerun until green, which hides real failures, so find the cause, and quarantine the test while fixing it.
4. QUESTIONS:
   - "on a machine where the 50 spends did not overlap, it could pass a broken spend": how do I make such a race test reliable, for example by releasing the spends with a barrier or checking that they overlapped? The page names the risk but no remedy.
   - "it seeds its own generator": if every test seeds, every run tries the same random values. Doesn't that hide bugs that other values would show, the same trade-off as Hypothesis's derandomize in section 9?
   - "quarantine it (run it, record it, do not let it block a merge)": how does a quarantined test differ from an xfail test (section 5)?
5. MISCONCEPTION: that seeding the random generator fixes a flaky test. The page explicitly says the new assert is the fix, but "seed" is the memorable word in the section and in the summary ("seed, isolate, leave margins").
6. FOLLOW: 3

## 9. Continuous integration

1. LOST AT: "In the repository the workflow checks, the app's two test files are split by kind into tests/unit/ (the 14 unit tests and the 2 property tests of section 4) and tests/integration/". Until now the app was "unchanged", with tests in tests/test_units.py and tests/test_app.py, and the property tests and the fix lived in this lesson's src/lab. Suddenly there is a different repository in which the app has the fix and the tests are reorganised. Where it came from (make_ws.py is named only in Sources) is unclear. (Main line.)
2. UNEXPLAINED: "options: >-" (YAML folded string); "-q"; "type checker" (named, not defined); "branches: [main]" and "merge" (assumed from git, which this persona likely knows); "the integration job's first three steps ... replaced by a comment" (fine); "CI is set" (an environment variable, which the persona knows); "Caching the installed libraries" (how is not said); "1.7 s" health-check wait (aside).
3. EXPLAIN BACK: CI runs the checks on every push and pull request on a clean machine and blocks the merge if any fail. On GitHub Actions, a YAML workflow has jobs that run on fresh runners as steps, and a service container (Postgres) can be started beside a job. The app's workflow runs unit and property tests first, then integration tests against a service Postgres only if unit passed. Run locally, it let the fixed app through, stopped the spend rewrite in the integration job, and stopped the token revert in the unit job in 12 s; most of each job's time was installing libraries. On CI, Hypothesis runs a fixed search and has no saved inputs, so without the pinned @example lines the reverted check passed. New finds come from developers' runs or a scheduled run with more inputs. Order checks cheapest first and make the workflow a required check.
4. QUESTIONS:
   - "a scheduled job (nightly, say) that runs the properties with more inputs and a fresh seed and reports what it finds, to be pinned": who pins it, by hand? What happens to the nightly failure until someone does?
   - "Installing the libraries took about 10 s per job; the unit and property tests themselves about 1.4 s": then is splitting into two jobs worth it, since the integration job pays the install again? Why not one job?
   - "make the workflow a required check": where is that set, and can someone bypass it?
5. MISCONCEPTION: that CI is a different, stricter test suite. It runs the same tests; what differs is the clean machine, the CI=true behaviour (derandomize), and the merge block.
6. FOLLOW: 4

## Summary for later (including the growing diagram)

1. LOST AT: None.
2. UNEXPLAINED: None new.
3. EXPLAIN BACK: The summary restates the nine ideas with their measured numbers, answers the puzzle (fake does not wait; isdigit and int disagree, plus compare_digest and the digit limit; the in-process transport does not stream), and gives a term table. The next lesson, Code design, starts from the 80-line send handler that the tests showed is hard to fake and inconsistent in its refunds.
4. QUESTIONS:
   - "fixing them means changing the send handler, about 80 lines": this is the first time I hear the handler's size and shape; would seeing it earlier have made section 5 clearer?
5. MISCONCEPTION: from the summary's puzzle table, row 1 ("caught in CI's integration job") might leave the impression that only a teammate's change was at risk, while the two real bugs in v3 remain unfixed. The closing paragraph does say they are still broken.
6. FOLLOW: 5

## The three places most likely to make a newcomer give up

1. Section 5, "The cut that passed": an explanation that depends on the send handler's branches (the OSError catch that refunds, the streaming part that does not) and on ASGITransport's buffering, none of which the reader can see. It comes with an unexpanded "ASGI", the undescribed app_client, and the stub-or-fake naming clash with section 2.
2. Section 8, the fixed jitter test: "7,000 draws", "its second draw at attempt 3", and the seed-against-assert logic, all about a test whose code is not shown.
3. Section 9's switch to a repository where the app is fixed and its tests are reorganised, arriving with a full YAML file, after eight sections in which the app was "unchanged".

(Runner-up: section 3's fixture paragraph, where Ryuk, the image digest, driver=None and the DSN come together in the definition paragraph.)

## The single change that would help most

In section 5, show a ten-line sketch of the send handler's shape (spend; try: wait for the first token, except OSError or a timeout: refund and answer 503; then stream the remaining tokens with no except; store), and mark on it where the in-process cut lands and where the network cut lands. The cut bug would then be visible in code rather than narrated. The same sketch would also make the "deadline" finding concrete and set up lesson 4's opening ("about 80 lines ... its refund happens in one branch but not another").
