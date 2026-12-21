# Cold read, lesson 3 (Testing and quality), text v1

Reader: ML engineer, knows only the summaries of SWE lessons 0, 1, 2 (with the HTTP page summary).

---

## Where we are (opening, puzzle table, setup, core ideas)

1. **LOST AT:** None in the main line. The first small snag: "A request arrives with the header Authorization: Bearer ²" (puzzle table). Lesson 0 told me 401 means "bad access token" and that requests have headers, but not that the token travels in a header called Authorization with the word "Bearer" in front. Section 1 explains it, so I can guess and move on.
2. **UNEXPLAINED:** "Authorization: Bearer" (until section 1); "The app's own 24 tests" (24 is only split into 14 unit + 10 integration in section 7); "src/world/app/v3" (what the earlier versions were); "a stand-in for Postgres written in Python" (made clear in section 2); "the model in the same process as the app" (what being in the same process means for the model is only explained in section 5).
3. **EXPLAIN BACK:** Lesson 2 found the lost update only because someone ran an experiment looking for it, and the app changes every week, so the checks have to be automatic: tests. The lesson's question is how to know the app still works after a change. It opens with three bugs that a check passed and a better check caught: the read, check, write spend passed on a Python stand-in and failed on real Postgres; a "Bearer ²" header crashes the app (500) even though 24 tests run the token check; a stream cut after 5 tokens looked refunded in-process but over a network the user paid and nothing was stored. Everything runs on one machine with pytest, Postgres 17.6 in Docker, three repeats.
4. **QUESTIONS:**
   - "The app's own 24 tests, which run every line of the token check": if every line ran, how could a crash be left in it? (Answered in sections 4 and 7, fine as a hook.)
   - "the test failed in 200 of 200 runs": why 49 *or* 50 charged, and not always 50?
   - "A test with the model in the same process as the app: the credit comes back": why would where the model runs change whether I get my credit back?
5. **MISCONCEPTION:** That the three bugs are three bugs in the tests. They are bugs in the app that weak tests missed.
6. **FOLLOW:** 5

---

## 1. Unit tests

1. **LOST AT:** None in the main line. The closest: "Its test replaces the clock with a number the test controls (pytest's monkeypatch swaps an attribute for one test and puts it back after)". I can't see which attribute is the clock. Section 2 later says the breaker "reads the clock through a module the test can patch", which answers it after the fact.
2. **UNEXPLAINED:** "hmac.compare_digest" (why not ==? Section 4 later shows it can raise); "hexdigest()[:24]" (why cut the signature to 24 characters); "the helper that times a request's parts" (probably Server-Timing from lesson 0, but not said); "private fields"; "takes microseconds" next to "14 ... in 0.07 s" (that is about 5 ms a test, so microseconds sounds wrong unless pytest's own overhead is counted); in the AT SCALE box "medium tests", "large tests".
3. **EXPLAIN BACK:** A test is a function that runs some of the app's code on chosen inputs and checks a claim with assert. A unit test runs one function in the test's own process, with no database or network, so it is fast and gives the same answer every time. The token check gets a round-trip test and seven bad headers through parametrize, each written as arrange, act, assert, and pytest finds and runs every test_ function. The app's 14 unit tests pass in 0.07 s. Tests should check behaviour (what a caller sees), not implementation, because a test that breaks on a correct change teaches people to ignore red. A regression test pins a fixed bug so it can't come back.
4. **QUESTIONS:**
   - "return int(uid) if hmac.compare_digest(make_token(secret, int(uid)), token) else None": why compare_digest and not ==? And why rebuild the whole token instead of comparing only the signature (the code parses `_sig` and never uses it)?
   - "A regression test is one written for a bug after it was fixed ... most of this lesson's tests start as one.": section 5 keeps a test failing *before* the fix. Is that a regression test too, or something else?
   - "So it takes microseconds and gives the same answer every time.": is that always true? What about a unit test of code that uses time or random numbers (section 8 answers this later)?
5. **MISCONCEPTION:** That "unit" means a test of one function no matter what it touches. The page's definition is about what it may use (one process, no database or network), which the AT SCALE box backs up, but a newcomer may hold on to "one function".
6. **FOLLOW:** 5

---

## 2. Test doubles

1. **LOST AT:** Main line: "def test_fake_store_charges_exactly_ten(how):". Where does `how` come from? No parametrize decorator is shown, fixtures aren't introduced until section 3, and `getattr(store, how)` only tells me it is a method name. I have to guess that it is a parametrized value naming "read_then_write" or the one-statement spend. A second, smaller one: the table row "The fake with one pause between read and write: 50 charged, balance 9" comes before the paragraph that says what the pause is (it is explained two paragraphs down, and the figure helps).
2. **UNEXPLAINED:** "how" (the parameter and its values); "store.create", "store.balance" (inferable); "Postgres has no seam in the handler" (why not? What would a Postgres seam look like?); "transport argument (httpx's hook for where requests go)" (explained in a clause but still abstract); "contract tests" (Sources, deferred to Advanced); "dummy, spy" (Sources). The term "stub" is defined as "returns canned answers", yet "the course's model stub" streams at real timings and fails on command, which by this page's own definitions sounds more like a fake.
3. **EXPLAIN BACK:** A test double stands in for a real dependency: a fake is a small working version, a stub gives canned answers, a mock records calls. A seam is where a test can swap one in without editing the code, usually an argument. The broken read-check-write spend passes against a dict-based fake (10 charged, balance 0) because nothing in the fake waits, so the event loop never switches between the read and the write. With one `asyncio.sleep(0)` between them, the fake fails too (50 charged, balance 9), like Postgres, where every statement is a round trip. A double is only as true as its author's model. Mocks check the calls, not the results, so use them only where the call itself is the behaviour.
4. **QUESTIONS:**
   - "A fake catches only what its author modelled.": how would I know in advance which behaviours of the real dependency I need to model? Is putting a sleep(0) in a fake something teams really do, or just a demonstration?
   - "Postgres has no seam in the handler, so the app's own tests of it use a real Postgres": is that a design flaw to fix (lesson 4?) or the right choice, given section 2's lesson that the fake hides the bug?
   - "a stub returns canned answers" vs "the course's model stub ... which can fail on command": is the model stub a stub or a fake?
5. **MISCONCEPTION:** That the fake is wrong because it is too simple, so a "better" fake would fix it. The page's point is narrower: it leaves out concurrency. Also, a newcomer may decide fakes are useless; the Check aside shows they are fine for logic.
6. **FOLLOW:** 4

---

## 3. Integration tests

1. **LOST AT:** None that stops me, but a guess is needed at "with PostgresContainer("postgres:17.6@sha256:00bc8661...", driver=None) as pg:". The comment says "pinned image", but `@sha256:...` (a digest) and `driver=None` are not explained. "yield dsn" is explained by its comment, but "dsn" is never spelled out (I guess it means a connection address).
2. **UNEXPLAINED:** "dsn" / "pg_dsn"; "@sha256:00bc8661..." (why pin by digest when the tag already says 17.6); "driver=None"; "load_schema" (clear from the comment); "PgStore(pool)" (where the pool comes from); in the cost table caption, "pytest's own per-test time for the first Postgres test also includes the container start"; "seeded world" (inferable as data loaded in advance); "SQLite" (Sources only).
3. **EXPLAIN BACK:** An integration test runs the code with a real dependency, here Postgres started in a Docker container by testcontainers. A session-scoped pytest fixture starts it once per run (about 1.3 s) and loads the schema. The same race test now fails the teammate's read-check-write spend in 200 of 200 runs (49 or 50 charged) and passes the app's one-statement UPDATE in all 200. The container cost is paid once; a race costs about 0.09 s. Loading a big dataset is the slow part (3.1 s), so tests should create the small data they need, which also keeps them apart so they can run in any order.
4. **QUESTIONS:**
   - "50 spends released together against a pool of 10 connections overlap every time on this machine": with only 10 connections, at most 10 spends talk to Postgres at once. How do 50 still overlap enough to lose 40 updates? And why is it sometimes 49 rather than 50 charged?
   - "It still is a race, so a test like this is best run often": how often, and what would make it stop overlapping on another machine (section 8 touches this)?
   - "Each test here creates the rows it needs ... so the tests can run in any order": what goes wrong if two tests run *at the same time* against the one session database?
5. **MISCONCEPTION:** That an integration test means "the whole app running", which is what section 6 calls end to end. Here it is only the code plus one real dependency. Also, from "a constraint is a last line of defence", a newcomer may take the opposite away: "add enough constraints and you don't need the test".
6. **FOLLOW:** 4

---

## 4. Property-based testing

1. **LOST AT:** None in the main line. A small stop in the table caption: "no saved examples". The idea that Hypothesis saves failing inputs only comes in the next paragraph.
2. **UNEXPLAINED:** "@given" (inferable from the code's comment); the "E" prefix in the output (pytest's failure lines; inferable); "no saved examples" (before it is explained); "at most 18 of them" (why 18?); "Median input at the first failure" (median over the seeds that found it, I assume); in the AT SCALE box "crash consistency", "reference models", "ShardStore"; "Above sampling" and "fuzzing" (deferred).
3. **EXPLAIN BACK:** A property is a claim for every valid input. Hypothesis generates inputs from a strategy and, when one fails, shrinks it to the simplest that still fails. The claim "the token check returns an id or None and never raises" failed at input 88 of a seed-0 run, and shrinking led to '²', which `isdigit` accepts and `int` refuses. A non-ASCII character after the id makes `compare_digest` raise TypeError. A property test is a search: at 100 inputs it found the crash for 9 of 50 seeds, at 1,000 for 41. So pin found inputs with @example (CI has no saved folder) and raise the budget for parsers. The fix accepts only ASCII and at most 18 ASCII digits.
4. **QUESTIONS:**
   - "accepts as the id only ASCII digits, at most 18 of them": why 18? Does it match a column type in Postgres?
   - "A property test is a search, and a passing run means 'not found this time'.": how do I choose a budget? Is 1,000 enough for code that parses what users send, or should it be 100,000?
   - "Both are reachable by anyone who sends a header": would a normal web client even send '²' in a header (section 6's aside says httpx refuses), and does the server decode it the same way?
5. **MISCONCEPTION:** That property tests are random tests that might be flaky. The page says the result varies by seed but doesn't link that to section 8's flaky tests (section 9 later shows CI fixes the seed). A newcomer may also think the fix is "more inputs" rather than "pin, then fix the code".
6. **FOLLOW:** 5

---

## 5. Fault injection

1. **LOST AT:** Main line, "In-process, httpx's test transport (the ASGITransport behind the seam) collects the stub's whole response before handing any of it to the app, so the cut arrives before the app's first token, in the part of the handler that refunds." "ASGI" is never explained, and the timing argument (the cut is raised before the first token arrives, so it lands in the refund branch) packs three ideas into one sentence. The aside helps, but the main line needs a step-by-step picture or a figure. Earlier, a guess is needed at "def test_model_hang_without_a_deadline_still_answers_within_a_second(app_client, user): h, cid = user". The fixtures `app_client` and `user` aren't shown; I guess h is the headers and cid the conversation id.
2. **UNEXPLAINED:** "ASGITransport", "ASGI"; "app_client", "user", "h, cid"; "app_client.stub.MODE.update(...)"; "max_tokens": 3 (while the table's normal reply is "5-token"); "stream": False (why this test doesn't stream); "model_timeout_ms ... a per-request setting the course's app reads" (who sets it? the client in the request body?); "a fake model server, recorded replies, snapshot tests of prompts" (deferred); the figure's "dashed line is the 1 s the test allows".
3. **EXPLAIN BACK:** Fault injection makes a dependency fail on purpose and checks what the user gets. The model stub can fail, hang or cut a stream, and a deadline is the longest the app waits. The app spends a credit, and if the model fails before the first token it refunds and answers 503. With an error, or a hang under a 300 ms deadline, the user gets a fast 503 and a refund. With no deadline (the default) the user waits the full 3 s hang and is charged, so the test fails and stays in the suite as the written-down missing behaviour. A cut stream passed in-process only because the test transport buffers the whole response, so the cut comes before any token. Over a network it comes after, in code with no refund. Reply quality is an eval, not a test.
4. **QUESTIONS:**
   - "by default it is off": why would the app ship with no deadline on its riskiest dependency? And who sets `model_timeout_ms`, the client or the operator?
   - "The test stays in the suite, failing, until then": doesn't a permanently red test do what section 1 warns about ("teaches people to ignore red") and block CI's required check? How is it kept from blocking merges (marked expected-to-fail? quarantined?)
   - "The in-process test was a faithful test of a situation that never happens in production.": how would I know in advance that a test transport behaves differently from a network? Is there an in-process option that does stream?
5. **MISCONCEPTION:** That the in-process test was wrong because of a mistake in the test code. Really it was the transport double hiding streaming: section 2's lesson again, applied to a transport. A newcomer may also think "a 503 with refund" is the fix for the cut, when the page leaves open whether a cut should save the partial reply or refund.
6. **FOLLOW:** 3

---

## 6. End-to-end tests and the test pyramid

1. **LOST AT:** Main line, the levels table: "Integration ... Tests here 10 ... Caught in this lesson: the lost update (section 3); a hang with no deadline (section 5)". The 10 are the app's own integration tests, but the lost update and the hang were caught by the *lesson's* tests (section 3's race, section 5's five fault tests), which are not obviously among the 10. Likewise "Unit ... 14 ... the token crash (as a property, section 4)": the property test isn't one of the app's 14. The caption ("tests of that level run in this lesson on the app") doesn't settle which tests are counted. A smaller one: "docker compose up --wait". Docker is from lesson 1, compose is not.
2. **UNEXPLAINED:** "docker compose"; "the course's core stack" (inferable); "99 credits left" (that a new user starts with 100 is only implied by section 5's caption); "0.16 s" for the journey compared with the table's "Run 0.37"; "testing trophy", "static checks" (deferred); the "Tests here" counts.
3. **EXPLAIN BACK:** An end-to-end test drives the running system from outside over real HTTP: three containers started with docker compose, then three journeys. A normal message works; "Bearer ²" gets a 500 instead of 401; a stream cut after 5 tokens delivers 5 tokens, charges a credit and stores nothing, a bug only visible over a real network. The pyramid says many unit tests, fewer integration tests, fewest end-to-end tests, because each level up costs more setup, fails for more unrelated reasons and points less precisely at the cause. So test each behaviour at the lowest level that can catch it, and keep a few end-to-end tests for key journeys and bugs between the pieces.
4. **QUESTIONS:**
   - "Run (s) ... 0.07 ... 0.5 ... 0.37": once the stack is up, three end-to-end tests run faster than ten integration tests. So is the cost of end to end really just setup (6.5 s)? Would a team keep the stack running between test runs?
   - "fails for more reasons that have nothing to do with the change being tested": the three runs here were "identical results". At what point does that unreliability show up?
   - "As a good first guess, Google often suggests a 70/20/10 split": is that a count of tests or of time spent? This lesson's numbers (14/10/3) are roughly 52/37/11.
5. **MISCONCEPTION:** That the pyramid is a quota (70/20/10) rather than a consequence of "lowest level that can catch it". Also, from the cut bug, that end-to-end is the only honest level for anything involving the model.
6. **FOLLOW:** 4

---

## 7. Coverage and mutation testing

1. **LOST AT:** Main line, "Part 2: the Mutation lab. A small retry-policy module (how long to wait before retrying a failed model call: a base delay that doubles per attempt up to a cap, and the server's Retry-After header), with two real test suites, built for this page's earlier version." "Retry-After header" isn't explained, and "built for this page's earlier version" is about the site's history, not for the learner (why should I care which version built it?). In the interactive lab's text, "all  mutants mutmut generated" and "mutmut's own verdicts (weak /, improved /)" have blank numbers. If the page renders them blank too, that is a bug; if the script fills them, fine.
2. **UNEXPLAINED:** "Redis" ("The Redis cache (cache.py, switched on in lesson 6)"); "Retry-After"; "mutmut" (named as the tool only implicitly); "pytest-cov"; "an exponent off by one" (Check aside; the formula is never shown); "RETRYABLE constant" (lab text); "green edge" (lab legend); "the combined figure (74%)" (how combining works is not needed but is mentioned).
3. **EXPLAIN BACK:** Coverage is the share of code that ran under the tests: lines, and branches taken both ways. The app's 24 tests reach 77% of statements and 60% of branches, 100% of the token check and 0% of the cache. The useful half is the list of code no test runs. The misleading half is that 100% didn't stop two crashes, because coverage records that a line ran, not what was checked. Mutation testing plants small bugs (mutants) and asks whether some test fails. On the retry-policy module, a weak suite with 100% coverage killed 16 of 23 mutants (the survivors all wrong values, since it only asserts the delay is positive), and an improved suite that pins exact values killed all 23.
4. **QUESTIONS:**
   - "mutmut generated 23 mutants": how long does a mutation run take on a real app (each mutant reruns the tests)? The main line doesn't say why it isn't run on every change; only the AT SCALE box hints at this ("only changed code").
   - "The useful half of coverage is the list of what never ran": would mutation testing have found the '²' crash? (It plants code changes, not inputs, so presumably not, but the page doesn't link sections 4 and 7.)
   - "a target number invites tests that run lines without checking them": should a team set a mutation-score target instead, or does that invite the same gaming?
5. **MISCONCEPTION:** That a 100% mutation score means the code is correct. It only means the asserts notice these planted changes. The token check's crash, which is about inputs, is out of its reach.
6. **FOLLOW:** 4

---

## 8. Flaky tests

1. **LOST AT:** Main line, "The first checks that a retry waits at least 0.1 s, where the wait is drawn at random between 0 and 2 s with no seed: def test_jitter_waits_a_bit(): assert full_jitter(3) >= 0.1". "Jitter" / "full jitter" is never defined. I can work out that it is a random wait up to the backoff cap (attempt 3: 0.5 doubled twice = 2.0), but I have to work it out. Second stop: "The second flaky test changes a shared setting and never puts it back, so the test after it fails, but only when it runs after it: under 200 random orders it failed in 100." Which test is the flaky one, the one that changes the setting or the one that fails? And whose fix is "Restoring the setting"? In the aside, the text is garbled: "pytest --randomly-seed=the printed seed (-p randomly -p "randomly_seed=…") replayslt;seedthe printed seed (-p randomly -p "randomly_seed=…") replaysgt;) replays the exact failing order". That looks like a broken HTML entity (`&lt;seed&gt;`) plus a bad replacement, and should be fixed.
2. **UNEXPLAINED:** "jitter", "full_jitter"; "pytest-repeat"; "pytest-randomly" (main line names monkeypatch but the aside introduces pytest-randomly); "an unawaited task" (Tempting box); "the cap" in "every wait lies between 0 and the cap" (the cap for attempt 3 is 2.0, but "the cap" in section 7 was 8); "2000 of 2,000" (formatting); "seed" is defined a second time (already in section 4; harmless).
3. **EXPLAIN BACK:** A flaky test passes and fails on the same code, because its result depends on something it doesn't control: randomness, test order, time or another process's speed. An unseeded random-wait test failed 4.7% of 12,000 runs, close to the predicted 5%. Seeding it and asserting the real rule made it pass every time. A test that changes a shared setting without restoring it made another test fail in 100 of 200 random orders; restoring it with monkeypatch fixed that. Flaky tests cost more than they seem: people rerun until green, and real failures get rerun away. So find the cause, quarantine while fixing, then fix or delete. The race test isn't flaky here, but it could be on another machine, and timing claims need wide margins.
4. **QUESTIONS:**
   - "The fixed test seeds its own generator and asserts the real rule": with a seed, the test sees one fixed sequence of waits. Doesn't it stop testing the randomness at all? Which of the two changes (the seed, or the new assert) made it pass?
   - "The race test is not flaky, and why it could be ... on a machine where the 50 spends did not overlap, it could pass a broken spend.": how would I make the race test reliable everywhere? Force the overlap with a barrier, like the fake's pause?
   - "quarantine it (run it, record it, do not let it block a merge)": is section 5's failing deadline test quarantined in this sense?
5. **MISCONCEPTION:** That seeding a random test is always the fix. A seed can hide a bug that only some draws trigger, and the page's fix also changed the assertion, which a newcomer may miss.
6. **FOLLOW:** 3

---

## 9. Continuous integration

1. **LOST AT:** Main line, in the workflow excerpt, "group: ci-${{ github.ref }}". The `${{ ... }}` syntax and "github.ref" aren't explained; the comment gives the effect, so it is a guess rather than a stop. A firmer stop: "run: python -m pytest -q tests/unit". The app's tests were in "tests/test_units.py" and "tests/test_app.py"; now there are tests/unit and tests/integration folders, which the page doesn't explain (I guess the three "versions of the app's repository" were laid out this way). Also, the integration job in the "verbatim" excerpt has no `runs-on`, and nothing shows how the tests find the Postgres service (address, user, password). A reader copying it would be stuck.
2. **UNEXPLAINED:** "${{ github.ref }}"; "ubuntu-24.04" (inferable); "pg_isready -U app" (explained in the aside); "--health-retries 60"; "scripts/load_db.py"; "tests/unit", "tests/integration"; "passed, 16 tests" (14 unit plus 2 property tests? not said); "derandomize"; "lint and types" ("Cheapest checks first (lint and types in seconds..."); "merge queue" and "presubmit" (interview and AT SCALE); "TAP"; "python:3.12-slim".
3. **EXPLAIN BACK:** CI runs the checks on every push and pull request, on a clean machine, and blocks the merge if any fail. On GitHub Actions this is a YAML workflow of jobs, each running steps on a fresh runner, with Postgres as a service container beside the job. The app's workflow has a fast unit job and an integration job that waits for it. Run locally on three versions: the fixed app passed both (29 s); the spend rewrite passed unit and failed integration; the token revert failed unit at its pinned inputs, and integration was skipped (12 s). Without the pinned @example lines the revert passes on CI, because Hypothesis runs a fixed search there and has no saved inputs. Order checks cheapest first, schedule the slow tiers, cancel stale runs, and make the workflow a required check. Most of the time went to installing libraries, so cache them.
4. **QUESTIONS:**
   - "On CI, Hypothesis runs a fixed set of inputs (its derandomize setting is on when CI is set)": then CI never searches new inputs. Who does the searching that finds the next '²'? A nightly job with a bigger budget?
   - "make the workflow a required check, so a red run blocks the merge": section 5's deadline test is deliberately left failing. With a required check, how does anyone merge anything until lesson 11?
   - "Caching the installed libraries between runs is usually the cheapest speed-up a workflow has.": how does a cache stay correct when requirements change? Doesn't it bring back the "laptop with a warm cache" problem from the Tempting box?
5. **MISCONCEPTION:** That CI is what *finds* bugs. Here CI only reran tests that already existed and caught regressions; the '²' crash was found by a local property search and survived on CI only because it was pinned.
6. **FOLLOW:** 3

---

## Summary for later

A clean recap of the nine ideas and the puzzle; nothing new. One mismatch: the puzzle's second row cites section 7 under "What catches it", but section 7 (coverage) is where it was shown *not* caught. Also "the cut reply: tokens delivered, credit kept" is ambiguous: "kept" by the app (the user was charged), not by the user. FOLLOW: 5.

---

## The three places most likely to make a newcomer give up

1. **Section 5, "The cut that passed".** Why an in-process transport turns a mid-stream cut into an early failure that lands in the refund branch takes buffering, two branches of the handler and an unexplained "ASGITransport", all in one paragraph with no figure.
2. **Section 8, the second flaky test and the pytest-randomly aside.** It is unclear which test is flaky. "Jitter" is never defined. The aside's replay command is garbled text ("replayslt;seed...replaysgt;").
3. **Section 9's workflow excerpt together with section 6's levels table.** Counts and layouts that don't match earlier sections (24 vs 16 + 10, tests/test_units.py vs tests/unit, which tests the "Tests here" column counts), plus a "verbatim" YAML that omits how the job reaches Postgres. The reader starts doubting what they understood.

Smaller but repeated: test code that uses parameters and fixtures never shown (`how` in section 2, `app_client` and `user` in section 5).

## The single change that would help most

In section 5, put a two-row step figure (or a stepper) beside "The cut that passed": in-process vs over a network, each showing token 1 to 5, the cut, when the app sees it, and which handler branch catches it (refund vs none). Name ASGITransport in a clause ("httpx's way of calling the app directly, without a network"). This is the lesson's one genuinely new idea that the newcomer can't rebuild from earlier lessons, and it is also the bug that sections 6 and 9 and the next lesson build on.
