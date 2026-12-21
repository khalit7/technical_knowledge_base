# Cold read, lesson 4 (text_v2): Code design

I read this as the learner the prompt describes: I know PyTorch, have served a model once, and know only what the summaries of lessons 0 to 3 say.

## Where we are (opening, puzzle table, setup aside, "You need")

1. LOST AT: main line, "+7 / −6: one new line (the import), one changed line (MODEL_ERRORS), 5 lines moved; the refund code in 1 copy". At this point I don't know what MODEL_ERRORS is (it is first explained in section 1, and named at step 3), which import is meant, or why moving 5 lines would fix anything. The table can be read as "small number against big number", but its cells can't be understood yet. A smaller stop comes earlier: "made test first". The lesson 3 summary never defines writing the test before the code, so I have to guess what it means.
   Also in the main line: "a helper that holds the refund would already be the first of section 3's ten steps" turns out to be wrong. Section 3's step 1 is "pin the behaviour", and the refund helper is step 6, so a careful reader who checks back gets confused.
2. UNEXPLAINED: "test first"; "MODEL_ERRORS"; "(the import)"; "5 lines moved"; "read timeout" (the model client "sets no read timeout"); "model client" (used as a known thing); "idempotency key" (defined in a clause here, but the lesson 2 summary never mentions an idempotency_keys table, so "recalled" overstates what I know); "lesson 11 adds the default deadline". Setup aside: "uvicorn" (glossed), "radon", "ruff" (glossed), "src/lab/", "relative imports made absolute".
3. EXPLAIN BACK: Lesson 3 found four bugs. Two of them (the cut reply and the stored empty reply) live in the 83-line send handler. The lesson makes the same two fixes on the handler as it is and on the handler after ten small tested steps. Fix A (refund a reply that breaks off) costs +30/−6 lines and three copies of the refund code on the original, but +7/−6 and one copy on the reshaped handler. Fix B costs 2 lines either way. The question is why shape matters for one fix and not the other, and how to change shape safely.
4. QUESTIONS:
   - "made test first on a copy of the handler": does "test first" mean write the failing test, then the code? Is that a rule this course follows?
   - "ten small tested steps that change its shape and nothing else": how can ten steps change nothing, when the point is to make a fix easier? (Section 3 later says step 8 does change behaviour, so this line turns out to be inaccurate.)
   - "the missing deadline is a default of the model client (it sets no read timeout)": why is a missing timeout a bug in the client and not in the handler, and why wait until lesson 11 to fix it?
5. MISCONCEPTION: that "+7 / −6" means the reshaped code is smaller overall. Section 3 later says the file grew from 84 to 156 lines. Also that the ten steps change no behaviour at all.
6. FOLLOW: 4

## The app as this lesson changes it (figure)

1. LOST AT: None.
2. UNEXPLAINED: "this lesson's wall: a fix that has to be written again in every branch". "Branch" is used before the page has shown that the handler has branches for a whole reply and for a stream.
3. EXPLAIN BACK: The lesson adds no new block to lesson 0's drawing. It changes the shape of the code inside the app box. The wall is a fix that has to be repeated in every branch of one handler.
4. QUESTIONS:
   - "Nothing in this lesson adds a block": is code design a "wall" in the same sense as load, or a different kind of limit?
5. MISCONCEPTION: that code design is about architecture boxes, not about the inside of one function.
6. FOLLOW: 5

## Recall: how the app charges a message (with the three-endings figure)

1. LOST AT: main line, "every retry gets 409 (the status for a conflict: "still in progress")". I can follow it, but I am left asking why a claimed row with no response produces 409 and not a wait or a replay. The page states the behaviour and gives no reason. That is mild. The bigger issue is that this "recall" is really new material for me: the lesson 2 summary mentions no idempotency keys.
2. UNEXPLAINED: "Idempotent-Replayed" (header named, but how the client uses it is not said); "409" (glossed); "the first transaction claims the key (inserts the row user and key, with no response yet)": how the stored response is kept is not shown; "The row has no expiry in this app": expiry as a design option is not explained.
3. EXPLAIN BACK: A client can name a message with an Idempotency-Key so a retry is carried out once. The first transaction claims the key and spends a credit together. Then the message ends one of three ways. (a) The reply is saved in the key's row, so a retry replays it uncharged. (b) The model call fails in a handled way, so the credit is refunded and the key released. (c) Neither happens, so the row stays claimed and every retry gets 409 forever. The rule is that the user pays only for a reply they got, and fix A is about ending (c).
4. QUESTIONS:
   - "The row has no expiry in this app, so that is forever.": would a real system add an expiry, and wouldn't that fix the 409 problem without fix A?
   - "The first transaction claims the key ... and spends the credit, both or neither.": why spend before the model call instead of after the reply is saved? Charging only on success would remove the need for refunds.
   - "A cut reply ends this way": why does a cut reply reach neither the save nor the refund? Section 1 explains this; here it is asserted.
5. MISCONCEPTION: that 409 means the server is still working on the message (it is never retried or finished).
6. FOLLOW: 4

## 1. Complexity, cohesion and coupling

1. LOST AT: main line, "A reply can fail in three places: before the first token, during a whole reply, during a stream." I don't know why a whole (non-streamed) reply has a separate "before the first token" moment. Lesson 0 taught time to first token for streaming, but nothing has said that the handler fetches the first token separately even when it then answers whole. The code that shows this (`[first] + [p async for p in rest]`) only appears in section 6's closed aside. The next part of the same paragraph is very dense for a main-line sentence: "even there only for the error classes its except lists (written out twice at step 0, once to catch them and once to say which may be retried; step 3 names it MODEL_ERRORS): a connection cut before the first token is not one of them (section 5 shows why)". It relies on retries (only named as a block in lesson 0), a forward step number, a forward section, and "test 13", which is defined in section 2.
2. UNEXPLAINED: "the first token" as a separate step of a whole reply; "which may be retried"; "test 13" (forward reference); "section 5 shows why" (forward); "metrics", "dashboards", "the timer" (plumbing: lesson 0 lists metrics and traces as blocks only); "radon counts each ... comprehension"; "59 against a limit of 50" (whose limit? ruff's default, presumably); "section 3's rewrite has the same number and four bugs" (forward); "PEP 8"; in the aside, "the nested save and its if, and events and its loop" and "C901", "A13"; in the check aside, "S.cost_per_message".
3. EXPLAIN BACK: Complexity is anything about a code's structure that makes it hard to understand and change. It shows as change amplification, cognitive load and unknown unknowns, and comes from dependencies and obscurity. Cohesion is how much one module serves one purpose, and coupling is how much it depends on another module's insides. The send handler mixes six concerns, and the charge rule is spread over 5 runs, so only one of three failure paths has a refund. That is why fix A must add it in two more places. Cyclomatic complexity (13 by radon) flags such a function but cannot tell good structure from bad, and length alone is not the problem.
4. QUESTIONS:
   - "Only the first has a refund, because only the first was written with one": was the missing refund simply forgotten, or is there a reason a mid-reply failure was left uncharged-for?
   - "Aim for high cohesion and low coupling.": the section 5 figure shows main.py importing all 9 other modules. Is that high coupling, and is it acceptable here?
   - "radon counts each if, loop and except ... as a measure of how many tests a function needs": does 13 mean I should write 13 tests? Section 2 wrote 14; is that a coincidence?
5. MISCONCEPTION: that the cyclomatic number is the measure of design quality. The page warns against this, but the number is the most concrete thing in the section. A second one: that "a concern" is an objective property. The labels are by hand, and the page says so.
6. FOLLOW: 3

## 2. Characterization tests

1. LOST AT: main line, "a 100 ms model deadline, set through a lab knob (a query-string setting the world app reads only in its lab mode, LAB_KNOBS=1, so a test can switch the model call's defences), is 503 and refunded." "The model call's defences" is not defined: what defences, a deadline, retries, the breaker? It is followable but heavy. Also, the table refers to "step 8's decision" and "Test 04 expects 401 (section 3)" before step 8 exists. A newcomer can't place it yet.
2. UNEXPLAINED: "lab knob", "LAB_KNOBS=1", "the model call's defences"; "a final done event" (the event format is defined only later, at step 9); "outbox event (the app's record of events for other services, lesson 8)", glossed, but why dropping it matters is not said; "step 8's decision" and "tests_v2" (forward); "tests_v3"; aside: "httpx's ASGITransport", "httpx.RemoteProtocolError", "unhandled error in the handler".
3. EXPLAIN BACK: A characterization test asserts what code does now, even when that is wrong, so any change in behaviour turns a test red. Fourteen HTTP tests against the handler on a real socket, with Postgres and the model stub, pin it in about 2.9 s. Tests 1–5 cover the checks before the charge, 6–10 the working paths, and 11–14 the cut reply at three moments and the stall, as they behave today. The inputs are chosen as one per reachable path plus each known bug, and they are enough when every branch about to move runs in some test. Tests that assert bugs must stay green during the refactor; the fixes come later with the tests rewritten.
4. QUESTIONS:
   - "they are enough when every branch you are about to move runs in at least one of them": how do I check that? Is this where lesson 3's coverage report comes in? The page does not say to run it.
   - "They miss what no test observes: section 3's rewrite drops an outbox event ... and none of the 14 notices.": why not add a 15th test for the outbox before refactoring, if we know it exists?
   - "Each test is an HTTP client ... talking to the handler copy": these run one request at a time. Would they catch a refactor that reintroduced lesson 2's lost update under concurrency? (The closing "Still broken" paragraph hints that they would not.)
5. MISCONCEPTION: that characterization tests prove the code correct. They only freeze current behaviour, and a newcomer may also think 14 green tests means "nothing could have changed".
6. FOLLOW: 4

## 3. Refactoring

1. LOST AT: main line, "FastAPI checks a route's dependencies before it reports errors in the request body, so ... a request with no token and empty content is refused as 401 before its body is validated (FastAPI 0.118.0 still parses the body first: malformed JSON without a token is still 422)." "Parses first" versus "validated after dependencies" depends on a difference between parsing JSON and validating its fields that the page never draws. Lesson 1 taught validation as one thing (422). A smaller stop: "Step 1: pin the behaviour. The 14 tests, no change to the code." Calling it one of "ten small tested steps that change its shape" contradicts the opening, and so does step 8, which changes behaviour.
2. UNEXPLAINED: "Turn (one message and its reply, from the charge to the end)": a "small record", but what fields?; "reply_events() ... one sequence of events (tokens, then done or error) that two small functions format": a generator is implied but not named; "methods of one class, which hides more behind fewer entry points"; "planted slips" (it is fair that this is disclosed); "the part of the file the steps touched went from 84 to 156 lines" (84 against the handler's 83: what is the extra line?); "439 lines in all"; "state["cache"].invalidate" (lesson 0 defines cache hit and miss only as a block; that this app has a cache of conversations is new); "with the outbox switched on"; "src/lab/probes/"; at scale: "merge commits", "Scientist".
3. EXPLAIN BACK: Refactoring changes structure without changing observable behaviour, in small named moves (Extract Function, Move Function, rename, named constant), with the tests run after each. Ten steps took the handler from 83 lines and complexity 13 to 12 lines and complexity 5. The steps were pinning the tests, naming the model policy, naming the error list, hiding the raw SQL, extracting the first transaction into a Turn record, extracting the refund, moving the save out, making authentication a dependency, unifying whole and streamed replies, and making Turn own the charge. Step 8 changed one answer (401 before 422), and that was decided and recorded rather than slipped in. A one-jump rewrite to the same shape failed 4 tests and had 3 more slips that no test saw. The file grew overall, and refactoring was not free (439 lines touched).
4. QUESTIONS:
   - "Both answers are defensible; this lesson keeps 401 first": if a characterization suite is meant to freeze behaviour, why accept a change at all instead of keeping authentication as it was? Who would make this call in a team?
   - "the ten steps added or removed 439 lines in all, each one read and tested": would a team really spend this on a handler that works? When is refactoring not worth it? (The Advanced tab has technical debt, but the main line gives no rule.)
   - "Three more slips no test covers": should those slips have become new characterization tests before step 1? If so, the pinning was incomplete, and how would I have known?
5. MISCONCEPTION: that refactoring makes code smaller (the page corrects this), or that "refactoring" covers any cleanup, including small behaviour changes like step 8.
6. FOLLOW: 3

## 4. Deep modules and information hiding

1. LOST AT: main line, "Fix A on step 10 is the changed MODEL_ERRORS line (and its import) and the token loop moved inside the try that already cancels the turn". To see why moving the loop is the whole fix, I need the code of Turn.events, which is shown only in section 6's diff and explained in this section's closed aside. The main line asks me to accept it. The same goes for "Fix B ... is 2 lines in both shapes, because 'the first token is missing' was already one place in both": I am never shown where that place is or what the 2 lines are.
2. UNEXPLAINED: "interface (what a caller must know to use it)": glossed here, defined fully in section 5; "Turn.events (the model's reply as tokens, then done or error)": an async generator, never named as such; "8 parameters between them"; "model policy"; "66 lines"; "whole_reply and sse" (the two formatting functions, first named here); "information leakage" (defined); "A3 on the Advanced tab"; aside: "yields an error event", "self.cancel()"; figure: "prepend".
3. EXPLAIN BACK: Information hiding means one module hides one decision likely to change. A deep module hides a lot behind a small interface. At step 10, the Turn class holds every spend, refund, claim and release. The handler uses only two methods and three fields, and the rule reads in one place: a turn ends in save or in cancel. A reply cut after the first token was the one way out that reached neither. Once the token loop sat inside the one try that cancels, fix A was +7/−6. Fix B cost 2 lines in both shapes, because its rule was already in one place. More, smaller functions alone (step 9) did not help, because the handler still had to know to cancel on each path.
4. QUESTIONS:
   - "Turn.events ... its except calls self.cancel() and yields an error event": after a stream has started, the status was already 200. How does a client learn the reply failed? Only from the error event? (Section 6 answers part of this.)
   - "The model call and the save are in Turn because they are steps of one turn's life": section 1 asked for one purpose per module. How do I tell "one turn's life" from several concerns in one class? The test offered, "a second reason to change", is stated without a way to apply it.
   - "Step 0 (13 tests: test 04 left out)": is comparing 13 tests to 14 fair? Could test 04 hide a difference?
5. MISCONCEPTION: that a class is what makes a module deep. A newcomer may conclude "put related functions in a class", when the point is the small interface that hides the rule.
6. FOLLOW: 3

## 5. Interfaces and dependency injection

1. LOST AT: main line, "so imports point inward toward the rules: the rules import nothing that names a technology. This app does not do that, and the figure shows it: ... every arrow points from the rules outward." "Inward" and "outward" are spatial metaphors that the text never ties to a picture of a core and a ring. Given that the figure is drawn as boxes and arrows, I can't tell which way the "right" arrows would go. It is followable on a reread, but it is the point where I had to stop.
2. UNEXPLAINED: "the app's state" / "state["model"]" (where it lives, lifespan start-up); "DSN" (glossed); "app.dependency_overrides[current_user] = lambda: 1"; "ports and adapters", "Protocol" (sent to Advanced); "ModelError"; "ancestors are ProtocolError, TransportError, RequestError and HTTPError"; "retries (calls again; lesson 11)"; figure: "resilience (the retries and the circuit breaker, which stops calling a failing model for a while; lesson 11)", "metrics" module; "R.BreakerOpen" appears in section 6 only because of this caption.
3. EXPLAIN BACK: An interface is everything a caller must know, its errors and side effects included. Dependency injection hands a piece of code its dependencies from outside, so tests can swap them. The handler has three seams: the model client built from MODEL_URL, the pool built from a DSN, and the current user as a FastAPI dependency that a test could override. The app does not follow ports and adapters, because main.py imports the technology modules directly, and the page calls that a fair trade at this size. A cut was a 500 because httpx raises RemoteProtocolError, which is not an OSError, so no except caught it. Fix A adds httpx.TransportError, and the deeper fix would be for ModelClient to translate its errors.
4. QUESTIONS:
   - "The fix is to name the error family the client really raises": why not catch Exception in the model call and refund on anything? What would that break?
   - "This lesson does not make it because the client is shared course code": in a real project, is translating errors in the client always the better fix? Does adding httpx.TransportError to the handler create the coupling section 1 warned about (the handler now knows the client uses httpx)?
   - "the 14 tests here keep the real one, because tests 01 and 04 are about it": what is lost when a test overrides authentication? Could an override hide a bug like step 8's?
5. MISCONCEPTION: that dependency injection needs a framework (FastAPI's Depends). The model client and the pool are injected through configuration and the app's state, but a newcomer will likely remember only Depends.
6. FOLLOW: 3

## 6. Code review

1. LOST AT: main line, "MODEL_ERRORS is also the retry list (retry_on=MODEL_ERRORS). Adding TransportError makes a connection that breaks before the first token retryable (the app calls the model again, when the lab knob model_retries asks it to; retries are lesson 11's)." Retries as a discipline are unknown to me, and "the client's docstring says retrying is safe only there" gives the rule without the reason. I can infer that nothing has reached the user yet, and the sentence half says so, but whether a retry is "safe" in terms of double charging is unclear. Also, the main diff uses `yield Event(...)`, `self.timer.parts`, `M.MODEL_CALLS` and `R.BreakerOpen`, which I have to skim past.
2. UNEXPLAINED: "CL" (glossed); "retry_on", "model_retries"; "the client's docstring says retrying is safe only there"; "36 changed lines" (the opening and section 4 said +30/−6; it is 30+6, but the change of unit is not said); diff: "@@ -19,4 +19,5 @@" (the caption says "grey the position", but the hunk header format is not explained), "Event", "self.timer.parts["model"]"; aside diff: "finish", "timer.part("db")", "M.MODEL_CALLS.labels(...)"; "A12".
3. EXPLAIN BACK: Code review is a second person reading a change (a pull request shown as a diff) before it merges. Google's bar is to approve when the change clearly improves code health, even if it is not perfect. Read the change whole first, then its main part, then the rest, checking design, behaviour, complexity, tests and names. Label each comment blocking, question, nit or praise. Reviewing fix A at step 10 gave praise for tests first, a question about it making early cuts retryable, a question about the free partial reply as a product decision, a nit on the error text, and approval. Keep changes small (about 100 lines is reasonable, and Google's median is 24) and respond within a day.
4. QUESTIONS:
   - "The user saw part of a reply for free. That is a product decision": since the opening rule is "the user pays only for a reply they got", does a partial reply count as got? Did the code just decide this?
   - "Better, not perfect: holding out for perfection teaches authors to batch changes into huge ones": how does a reviewer stop "approve if better" from letting quality drift down over many approvals?
   - "fewer than 25% of changes have more than one reviewer": who reviews risky changes, such as the charge logic? Is one reviewer enough for money code?
5. MISCONCEPTION: that a "nit" or a "question" can be ignored, or that approval means the reviewer vouches the code is correct. A second one: that small diffs are always easy, when fix A at step 0 is small but needs three blocks checked against each other.
6. FOLLOW: 4

## 7. Reviewing AI-written code

1. LOST AT: main line, "(It also passes on fix A alone. Reverting a change and expecting a test to fail is a one-mutant case of lesson 3's mutation testing, lesson 3, Testing.)" I don't know why the "fix A alone" result matters here: is it a second point, or the same one? It is a small stop. Otherwise followable. The worked test itself is shown only as a figure, and the main line describes it well enough.
2. UNEXPLAINED: "ConnectionResetError is an OSError" (fine for a Python user, but stated as known); "one-mutant case"; "hallucinated packages ... attackers register such names": where they are registered (PyPI) is not said; "DORA"; "delivery throughput", "delivery stability" (DORA's meanings, in the aside); "Review lab's diff 7 ... a blocking HTTP call inside the async handler" (lesson 1's blocking call, recalled).
3. EXPLAIN BACK: AI-written diffs are reviewed like any diff, with one question asked first: would this test fail if the fix were reverted? An AI-style test for fix A mocked the client and cancel and raised ConnectionResetError before the first token. It passed with and without the fix, because that error was already caught on the one path that already refunded. Real test 11 failed before the fix and passed after. Also check the edges (error paths, retries, empty inputs, cut connections, concurrency), that new packages really exist, and behaviour changes nobody decided. Code with a runnable check, seams and one module per rule suits an assistant too.
4. QUESTIONS:
   - "The reviewer's check takes a minute: revert the fix, run the test, expect red.": for a 300-line AI diff with several changes, which parts do I revert? Can this be automated in CI?
   - "Code designed this way also suits the assistant itself": should I give the assistant the characterization tests up front, so its test can be checked against them?
   - "an assistant often writes something like the test on the right (this one was written for this lesson in that style)": how often is "often"? The example is staged, so is this a measured tendency or an illustration?
5. MISCONCEPTION: that mocks are bad in general, or that AI tests are the problem. The real lesson is that any test, human or AI, must fail without the change.
6. FOLLOW: 4

## Summary for later and Still broken

1. LOST AT: None. One leftover for an attentive reader: "+7 / −6 (one new line, one changed, 5 moved)". The arithmetic (1 new + 1 changed + 5 moved = +7, 1 changed + 5 moved = −6) is never spelled out, though it can be worked out.
2. UNEXPLAINED: "why does a server at 80% busy feel so much slower than at 50%" (a teaser, fine); in the aside: "wrong-abstraction stepper", "functional core and imperative shell", "SemVer".
3. EXPLAIN BACK: Good design makes the next change cheap. Find scattered rules by colouring a function's concerns. Pin behaviour with characterization tests, bugs included. Refactor in named tested steps and keep behaviour changes separate. Put each likely-to-change rule in one deep module. Name your seams and your error contract. Review diffs with labelled comments, and check that each test fails when its change is reverted. The app itself still has all four bugs, and the next lesson is about load.
4. QUESTIONS:
   - "this lesson fixed copies of its handler, so the app the next lessons run still has all four bugs": why not apply the fix to the app, now that it is proven? Will later lessons build on the step 10 shape or on the step 0 shape?
   - "the refactor's numbers were measured one request at a time": could the refactor have changed behaviour under concurrency in ways the 14 tests can't see?
5. MISCONCEPTION: that the app now has the step 10 shape.
6. FOLLOW: 5

## The three places most likely to make a newcomer give up

1. **Section 1, "What that costs a change"** (main line). Three failure points, the "first token" of a whole reply, the error list written twice for catching and for retrying, a forward reference to section 5 and to test 13, all in one paragraph, before I know the handler fetches a first token separately. This is the paragraph the whole puzzle rests on.
2. **Section 4, the payoff** (main line). "The token loop moved inside the try that already cancels the turn" and "fix B ... was already one place in both" are claimed. The code that shows them is in a closed aside (here) and in a diff two sections later (section 6), and fix B's two lines are never shown. The lesson's main result is asserted, not seen, at the point where it is announced.
3. **Section 3, step 8's 401-against-422 explanation** (main line). Parsing versus validation versus dependency order in FastAPI is a detail I have no frame for, and together with the opening's "change its shape and nothing else" (contradicted here and by step 1 being "pin the tests"), it makes me unsure what "refactoring" includes.

## The single change that would help most

Show the handler's skeleton once, early in section 1 (or in the Recall). That means the 8–10 lines of control flow: claim and spend; get `first` inside a try whose except refunds; then `if not stream: [first] + rest`, else the streaming loop; save. Point at it: "the refund covers only this try; a failure after `first` in either branch escapes it". The skeleton would explain why a whole reply has a "first token" moment, why there are exactly three failure points, why fix A at step 0 needs two more refund copies, and, by contrast with step 10's one try around everything, why moving five lines is the whole fix. Today those facts are spread across a closed aside in section 4 and a diff in section 6's aside. With that fixed, also correct the opening's two small inaccuracies ("change its shape and nothing else" and "the first of section 3's ten steps").
