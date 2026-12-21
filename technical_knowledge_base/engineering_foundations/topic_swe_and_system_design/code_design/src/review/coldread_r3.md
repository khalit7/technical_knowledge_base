# Cold read, lesson 4 (text_v3), as the newcomer described

## Where we are (opening, the fixes table, the puzzle, core ideas, setup aside)

1. LOST AT: main line, the table cell "+7 / −6: one new line (the import), one changed line (MODEL_ERRORS), 5 lines moved". MODEL_ERRORS has not been introduced, and "the import" of what is not said. I can carry on by treating it as "a cheap fix", but I am guessing what the cell means; it is explained only in sections 3 and 4. Smaller: "it sets no read timeout": lesson 3 gave me "deadline" (the longest wait) but not "read timeout", and whether they are the same thing.
2. UNEXPLAINED: "MODEL_ERRORS"; "the import"; "read timeout"; "refund code then in 3 copies" (I do not yet know the handler has refund code at all, or that it starts with 1 copy); "src/lab/" (fine as a path). In the setup aside: "relative imports made absolute" (fine for a Python user); "real sockets" (the word is never defined; I can guess); "LAB_KNOBS" comes later.
3. EXPLAIN BACK: Lesson 3 found four bugs in the app. Two of them, the cut reply and the stored empty reply, live in the 83-line send handler. The lesson fixes both test first, once on the handler as it is and once after ten small tested steps that reshape it. Fix A (refund a reply that breaks off) costs +30 / −6 on the original and +7 / −6 after the steps; fix B (no token is an error) costs 2 lines either way. The lesson will explain why shape matters for one fix and not the other, and how to change shape without breaking things.
4. QUESTIONS:
   - "How much a fix costs depends less on the bug than on the shape of the code around it." How do I recognise the shape that makes a fix cheap before I need the fix?
   - "step 8 changes one answer on purpose": if a refactoring changes an answer, is it still a refactoring?
   - "the missing deadline is a default of the model client (it sets no read timeout)": is a read timeout the same as lesson 3's deadline, and why is it not fixed here when it is a one-line default?
5. MISCONCEPTION: that the ten steps were done in order to make fix A cheap and nothing else, i.e. refactoring is always justified by one specific upcoming fix.
6. FOLLOW: 4.

## The app as this lesson changes it (figure)

1. LOST AT: none.
2. UNEXPLAINED: none.
3. EXPLAIN BACK: The app's blocks are the ones lesson 0 drew. This lesson's wall is a fix that has to be repeated in every branch of one handler. No block is added; only the code inside the app box changes shape.
4. QUESTIONS:
   - "Nothing in this lesson adds a block": is "a fix written again in every branch" really a wall in the same sense as load or failures, or a different kind of limit?
   - Does this wall get worse as the team grows, or as the code grows?
5. MISCONCEPTION: that code design walls only appear in big systems.
6. FOLLOW: 5.

## How the app charges a message

1. LOST AT: main line, "(lesson 2, section 1 introduced the key; here is this app's version)". My lesson 2 summary says nothing about idempotency keys, so I stop to wonder what I am supposed to remember. The paragraph then explains it fully, so I lose only a moment. Second, also main line: "The handler cannot tell a request still running from one that died": I accept it, but the reason is not given (no heartbeat, no timestamp, no owner recorded?).
2. UNEXPLAINED: "test 11", "tests 12 and 13" (forward references to tests not yet described); "header Idempotent-Replayed" (guessable); "fails in a way the handler handles" (which ways? stated vaguely until section 1); in the third ending the credit's state is implied ("the same missing refund") rather than said.
3. EXPLAIN BACK: A client can send an Idempotency-Key header naming one message, so a retry of the same message runs once. The first transaction claims the key and spends a credit, both or neither. Then the reply is saved in the key's row (a retry replays it, uncharged), or the model call fails in a handled way (refund, key released, retry runs fresh), or neither happens, and the row stays claimed forever so every retry gets 409. The rule is that the user pays only for a reply they got; a cut reply falls into the third ending, and fix A is about it.
4. QUESTIONS:
   - "The row has no expiry in this app, so that is forever." Would an expiry fix the 409 forever problem, and why is fix A chosen instead?
   - "The handler cannot tell a request still running from one that died": why not, and what would it need to know?
   - "tests 12 and 13 show the same missing refund on requests sent without a key": without a key, is the cut reply then only a lost credit, not a stuck key?
5. MISCONCEPTION: that the idempotency key alone guarantees the user is charged once; in the third ending it guarantees the user is charged and can never retry.
6. FOLLOW: 4.

## 1. Complexity, cohesion and coupling

1. LOST AT: main line, "a cut connection is not one of them, so even there it is charged (test 13 ...)". The except list I was just shown visibly contains ConnectionError, so "a cut connection is not one of them" reads as a contradiction. The reason (httpx raises its own RemoteProtocolError, which is not an OSError, and ConnectionError is a kind of OSError) arrives only in section 5, and this sentence does not point there. Earlier, the skeleton itself makes me guess: `R.call`, `R.BreakerOpen`, `(first, rest, ttft), _`, `hist`, `state["model"]` are not explained.
2. UNEXPLAINED: "R.call", "R.BreakerOpen" (the breaker is defined only in section 5's figure caption), "first, rest, ttft" (I guess rest is the remaining tokens and ttft the time to first token), "hist", "state["model"]" (section 5), "the save" before the skeleton shows it, "the timer" (as a plumbing concern), "S.cost_per_message" in the check aside (what S is), "failure point 2 / 3" are labelled in the code but point 1 is not; in the radon/ruff aside "rule C901", "A13".
3. EXPLAIN BACK: Complexity is whatever about code's structure makes it hard to understand and change; it shows as change amplification, cognitive load and unknown unknowns. Cohesion is how much a module serves one purpose, coupling how much it depends on another's insides; aim for high cohesion, low coupling. Coloured by concern, the 83-line handler mixes six concerns, and the charge rule is written in 5 separate runs; the reply is done twice, once whole and once streamed. A reply can fail at three points but only the first (before the first token) is refunded, so fix A at step 0 must add refunds at the other two. Cyclomatic complexity (13 for this handler by radon) points at functions worth reading but cannot judge structure.
4. QUESTIONS:
   - "a cut connection is not one of them": ConnectionError is in the list, so why is a cut connection not caught?
   - "radon gives the handler 13 ... After the ten steps the handler's own number is 5." Is 5 good? Did the complexity disappear or just move into Turn, and does anyone count the whole file?
   - "labelled by hand ... so you can disagree with any of them": if concerns are labelled by judgement, how do two engineers agree on what counts as one concern?
5. MISCONCEPTION: that "the charge rule in 5 places" is the same thing as "fix A edits 3 paths". The section's own "So far" says the 5 places are "why fix A costs 30 lines", but fix A's 30 lines come from the refund being missing on two failure paths (and the error list written twice), not from the 5 runs. A newcomer may think fix A edits all five places.
6. FOLLOW: 3.

## 2. Characterization tests

1. LOST AT: main line, "Section 3's rewrite spends the credit before it claims the key: every branch involved runs in the 14 tests, but test 08 stops at the missing replay header before it checks the balance, so the double charge goes unseen." I have not met the rewrite, I do not see why spending before claiming is a double charge (that reason, "a replay or a 409 is charged too", is in section 3), and "the outbox" and "the rule above was not met" pile on in the next sentence. I have to skip this paragraph and come back after section 3.
2. UNEXPLAINED: "Section 3's rewrite"; "double charge" (why); "outbox event" (defined in a clause, but why it matters here is unclear); "the rule above" (I had to work out it means "every branch you are about to move runs in at least one test"); "carries its timing" (which timing, the Server-Timing header?); "a final done event"; "the model call's defences" (which ones); in the table, "Test 04 expects 401 (section 3)" before step 8 is explained.
3. EXPLAIN BACK: A characterization test asserts what code does now, even where that looks wrong, so a structural change that alters behaviour turns a test red. The handler is pinned by 14 HTTP tests over real sockets with Postgres and the model stub, in about 2.9 s: five checks before the charge, five working paths, and four pinned bugs (the cut reply at three moments and the stall). Inputs are chosen as one test per reachable path plus each known bug, which is enough only when every branch to be moved runs, and even then misses what no test asserts. The bug tests must stay green during refactoring; the fixes come afterwards, with those tests rewritten.
4. QUESTIONS:
   - "Tests 11 to 14 assert today's wrong answers on purpose." Lesson 3 taught a regression test as one that reproduces a bug so it cannot come back; is a characterization test of a bug the opposite of that, and how do I keep the two straight in a real suite?
   - "they are enough when every branch you are about to move runs in at least one of them, and even then they miss what no test asserts": how do I find out what my tests do not assert, before I refactor? (Would lesson 3's mutation testing answer this?)
   - "no token and empty content together is 422": why 422 and not 401? (Answered only in section 3.)
5. MISCONCEPTION: that passing characterization tests prove behaviour is unchanged; the section says otherwise, but in a dense paragraph that is easy to skip.
6. FOLLOW: 3.

## 3. Refactoring

1. LOST AT: none in the main line that stops me. A small puzzle: "Step 2 ... +8 / −3 lines; the handler 81 lines": +8 / −3 is a net gain, yet the handler shrinks by 2; I work out that the new function sits outside the handler, but it is not said.
2. UNEXPLAINED: "Fowler's catalogue" (fine); "first-token timing" (what the whole reply reports); "state["cache"].invalidate" (lesson 0's cache, but "the cached copy of the conversation" is new); "merge commits" and "merge engine" in AT SCALE (I know git a little; the "engine that performs merges on its site" is unclear); "outbox" again.
3. EXPLAIN BACK: Refactoring changes structure without changing observable behaviour, in small named steps (Extract Function, Move Function, rename, named constant), with the tests run after each so a red test points at a few lines. Ten steps took the handler from 83 lines and complexity 13 to 12 lines and complexity 5, all 14 tests green after each, except step 8: making authentication a FastAPI dependency moved the token check before body validation, so test 04 went from 422 to 401, which was accepted as a decision and the test changed on its own. The file around the handler grew from 84 to 156 lines and the steps touched 439 lines. The same design written in one go failed 4 tests and had three more slips no test saw.
4. QUESTIONS:
   - "Three more slips no test covers": the step-by-step path ran the same blind tests, so what would have stopped it from making the same untested slips (the outbox, the cache)? Is the advantage that each small step is easier to read, and if so, is that measured or argued?
   - "the ten steps added or removed 439 lines in all, each one read and tested": how long did this take, and how does a team justify that against fixing the bug directly?
   - "Both answers are defensible; this lesson keeps 401 first": who should make such a decision on a real team, and where is it recorded?
5. MISCONCEPTION: that refactoring makes code smaller (the section addresses it), or that the rewrite failed because rewriting is inherently worse, when its slips were planted for illustration.
6. FOLLOW: 4.

## 4. Deep modules and information hiding

1. LOST AT: main line, the step 10 diff. It is a unified diff with hunk headers ("@@ -208,5 +209,5 @@") that are not explained, and the key claim, "the try whose except already calls self.cancel()", cannot be checked because the except body is elided in the diff. I have to take it on trust. The comment "the ones that end the call (the breaker's refusal)" uses the breaker before it is defined.
2. UNEXPLAINED: the "@@ ... @@" lines; "Event(...)"; "on_attempt", "retry_on", "M.MODEL_CALLS.labels(...).inc()"; "the breaker's refusal"; "httpx.TransportError ... (section 5)" (forward); "prepend" (explained in the figure caption, fine); "whole_reply and sse" appear by name for the first time here (step 9 said "two small functions").
3. EXPLAIN BACK: Information hiding puts each design decision likely to change inside one module, so changing it touches one place; a deep module hides a lot behind a small interface. At step 10 the class Turn owns the charge: the handler uses two methods, open and events, with 8 parameters, and behind them are 66 lines including the refund and the save. Every turn should end in save or cancel, and fix A moves the token loop inside the try whose except already cancels, and adds httpx.TransportError to MODEL_ERRORS: +7 / −6, mostly moved lines. Fix B costs 2 lines in both shapes because "no first token" was already one place. Make the change easy, then make the easy change.
4. QUESTIONS:
   - "The decision to hide here is the charge rule": how do I know in advance which decisions are "likely to change"?
   - "a turn should end either in save ... or in cancel": what if save itself fails (Postgres down) after the whole reply was sent; is that a third way out, and is the credit then spent with nothing stored?
   - "If Turn grew a second reason to change ... that part would leave it": Turn now holds the model call, SQL and metrics; is it not a new place that mixes concerns, just a deeper one?
5. MISCONCEPTION: that a deep module is simply a big class, or that wrapping helpers in a class is what fixed it; the point is that the class gives one exit for every failure, which the section says but a reader may miss.
6. FOLLOW: 4.

## 5. Interfaces and dependency injection

1. LOST AT: main line, "The wiring module imports everything in that pattern too; what breaks the rule here is that the rules sit in the wiring module itself." "Wiring module" has not been defined (the figure caption, later, says main.py "wires the rest"), and "imports point inward toward the rules" assumes a picture of an inside and outside that is never drawn; the figure shows the arrows the other way. I cannot tell whether step 10's design passes or fails this standard.
2. UNEXPLAINED: "wiring module"; "inward"; "MODEL_URL from its environment" (environment variables, guessable); "Protocol" (Advanced tab); "RemoteProtocolError, whose ancestors are ..." (fine), but "not an OSError" only explains the ConnectionError puzzle if you already know that Python's ConnectionError is a subclass of OSError, which is not said; "the circuit breaker" is defined only in the figure caption, after earlier uses; why test 11 is a 200 that then breaks while 12 and 13 are 500 (the status is sent before a streamed body) is never explained.
3. EXPLAIN BACK: An interface is everything a caller must know, including errors and side effects; dependency injection hands a piece of code its dependencies from outside so tests can swap them. The handler's seams are the model client built from MODEL_URL, the database pool built from a DSN, and the current user as a FastAPI dependency that tests can override. Ports and adapters is the same idea at service size: the rules define interfaces and technology code implements them, so imports point at the rules; the app does not do this, which is acceptable at its size. A cut was a 500 because httpx raises RemoteProtocolError, a TransportError and not an OSError, so no except caught it; fix A names TransportError, and the deeper fix would be the client translating errors into ModelError.
4. QUESTIONS:
   - "fix A adds httpx.TransportError to MODEL_ERRORS, which covers the broken connection, timeouts and refused connections in one name": does catching a whole family risk swallowing errors that should crash loudly?
   - "The wiring module imports everything in that pattern too": is step 10 then still a violation, and what would the first step toward ports look like here?
   - "app.dependency_overrides[current_user] = lambda: 1 ... for the whole app": is that global state, and does it cause the shared-state flakiness lesson 3 warned about?
5. MISCONCEPTION: that dependency injection means using a framework feature like Depends; the two other seams (client from configuration, pool from DSN) are plain injection, but a newcomer will remember Depends.
6. FOLLOW: 3.

## 6. Code review

1. LOST AT: none in the main line. "code health" is used without a definition, but it is understandable.
2. UNEXPLAINED: "code health"; "the lab knob model_retries" (new knob name, fine); "(on the right)" refers to the figure.
3. EXPLAIN BACK: Code review is a second person reading a change, a pull request shown as a diff, before it merges, and approving or asking for changes. Google's bar is to approve once a change definitely improves code health, not when it is perfect. Read the change whole first, then its most important part, then the rest, checking design, behaviour, complexity, tests and names, and label each comment blocking, question, nit or praise. Fix A at step 10 gets praise for tests that fail without it, two questions (retries now cover a cut before the first token; a partial reply is now free, a product decision) and a nit, and is approved; small changes reviewed the same day are the norm at Google.
4. QUESTIONS:
   - "The pull request includes tests_v3's tests 11 to 13, red on the old code and green on this one ... the reviewer does not have to trust the description": does the reviewer run them, or does CI (lesson 3) show the red run on the old code?
   - "Adding TransportError makes a cut before the first token retryable": could a cut after the first token also be retried, and send the user duplicate tokens?
   - "That is a product decision, not a code one": who answers it, and does the change wait for the answer?
5. MISCONCEPTION: that "approve when it improves code health" means approve anything that is better than before, even with a blocking issue.
6. FOLLOW: 4.

## 7. Reviewing AI-written code

1. LOST AT: none in the main line.
2. UNEXPLAINED: "ConnectionResetError" (its being an OSError is given, enough); "one-mutant case" (relies on lesson 3's mutation testing, fine).
3. EXPLAIN BACK: An AI-written change is reviewed like any diff, with one question asked first: would this test fail if the fix were reverted? An illustrative AI-style test for fix A mocks the model client and cancel and raises ConnectionResetError before the first token; it passes on code with and without the fix, because that error was already caught and that moment was already refunded, while the real test 11 fails without the fix. Check that tests fail without the change and use the real dependency, the edges (errors, retries, empty inputs, cuts, concurrency), that every new package exists, and behaviour changes no one decided. Code with runnable checks, seams and one module per rule also suits the assistant.
4. QUESTIONS:
   - "Two choices made it blind": if the mock raised httpx.RemoteProtocolError after the first token, would a mock-based test then be fine, or is the lesson that mocks are the problem?
   - "The reviewer's check takes a minute: revert the fix, run the test, expect red": could CI do this automatically for every test in a diff?
   - "A behaviour change a human decided ... the kind of change an assistant makes silently": do characterization tests exist in most real codebases, so that this is caught?
5. MISCONCEPTION: that the revert check is only for AI-written tests; it applies equally to human ones.
6. FOLLOW: 4.

## Summary for later

1. LOST AT: none.
2. UNEXPLAINED: none new.
3. EXPLAIN BACK: Good design makes the next change cheap: find scattered rules by concern, pin behaviour with characterization tests, refactor in tested named steps with behaviour changes kept separate, put each rule in one deep module, know the seams and the error contract, review small diffs with labelled comments, and check that every test fails when its change is reverted. The app itself still has its four bugs, and the next lesson moves to latency under load.
4. QUESTIONS:
   - "At step 0 the rule "no reply, no charge" had to be written on each of three failure paths": the core ideas list says "the charge rule in 5 places"; are 5 and 3 the same claim?
   - "the refactor's numbers were measured one request at a time": would the step 10 shape behave differently under concurrency?
5. MISCONCEPTION: as in section 1, conflating "5 places" with "3 paths".
6. FOLLOW: 5.

## The three places most likely to make a newcomer give up

1. Section 1, the skeleton and "a cut connection is not one of them": the code uses R, BreakerOpen, rest, ttft, hist and state unexplained, and then claims a cut connection is not caught while ConnectionError is visibly in the list; the reason waits until section 5 with no pointer.
2. Section 2, the "Choosing the inputs" paragraph: it leans on section 3's rewrite, a double charge whose cause is not given, the outbox and "the rule above", all before the reader has met them.
3. Section 5, the ports and adapters paragraph: "imports point inward", "the wiring module", "the rules sit in the wiring module itself", with a figure whose arrows go the other way and no verdict on whether step 10 passes.

(Close behind: section 4's diffs, with hunk headers unexplained and the except body that calls cancel elided.)

## The single change that would help most

In section 1, right after "a cut connection is not one of them", add one sentence with the reason and a pointer: when the model's connection breaks, httpx raises its own RemoteProtocolError, which is neither an OSError nor a ConnectionError (Python's ConnectionError is a kind of OSError), so it passes every except (section 5). That sentence resolves the visible contradiction at the heart of the lesson's running bug, explains why fix A adds httpx.TransportError, and turns section 5's error paragraph into a confirmation rather than a first revelation. (Second choice: move the rewrite and outbox sentences from section 2's "Choosing the inputs" into section 3's "The rewrite, measured", leaving in section 2 only the rule and the reminder that tests miss what nothing asserts.)
