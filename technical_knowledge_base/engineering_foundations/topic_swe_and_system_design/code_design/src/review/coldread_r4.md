# Cold read, lesson 4 (text_v4), as a newcomer who knows only lessons 0 to 3

## Where we are (opening, puzzle, setup aside)

1. LOST AT: None in the main line. Close call: "the missing deadline is a default of the model client (it sets no read timeout, a cap on the wait between bytes; lesson 3's deadline caps the whole call)". Both are glossed, but this is the first time I hear that a timeout can be per-byte as well as per-call, and I am left unsure which one the app is missing. In the setup aside: "talks to them over HTTP" on "real sockets": I can guess what a socket is from lesson 0's TCP, but it is never defined (aside).
2. UNEXPLAINED: "read timeout" (glossed, but how it differs from a deadline in practice is not said); "+30 / -6" (the notation is described in the table caption, fine); "auth.py" (I assume it is the token check's file); "real sockets" (aside); "relative imports made absolute" (aside, Python, fine); "radon" (aside, said only to be "section 1"); "src/runs/l4_steps.json" (fine). "idempotency key" is promised "below" and is explained there.
3. EXPLAIN BACK: Lesson 3 found four bugs in the chat app: a crash in the token check, a cut-off reply that is charged and never stored, no default deadline on the model call, and a stalled model whose empty reply is stored and charged. Two of them (the cut reply and the empty reply) live in the 83-line send handler. The lesson fixes both, test first, on two copies of the handler: the handler as it is, and the handler after ten small tested steps that change its shape. Fix A costs +30 / -6 on the old shape and +7 / -6 (mostly lines moved) on the new; fix B costs 2 lines in both. The lesson asks why shape matters for one fix and not the other, and how to change shape safely.
4. QUESTIONS:
   - "How much a fix costs depends less on the bug than on the shape of the code around it." Is a 30-line fix actually worse in practice than a 7-line one, if both pass the tests? What is the cost being counted (lines, risk, review time)?
   - "the most direct edit that works, with no restructuring": who decides what counts as "restructuring"? Would a careful engineer really write the refund three times rather than extract a helper first?
   - "The app itself keeps these bugs until a later lesson fixes them": why fix copies instead of the app?
5. MISCONCEPTION: That the four bugs are all fixed in this lesson. Only two are fixed, only on copies; the token crash and the deadline are not.
6. FOLLOW: 4

## How the app charges a message (with its figure)

1. LOST AT: Main line: "A cut reply ends this way: section 2's test 11 cuts a streamed reply after five tokens and then retries with the same key; tests 12 and 13 cut a whole reply and a stream before its first token, sent without a key, and show the same missing refund." Tests 11 to 13 have not been introduced; I have to hold three test numbers I cannot picture yet. Also "lesson 2, section 1 introduced the key": my lesson 2 summary says nothing about idempotency keys, so this recall points at something I do not have (the page then explains it, so I can go on).
2. UNEXPLAINED: "Idempotent-Replayed" (a header name, its meaning is implied); "claims the key" (glossed as inserting the row); "heartbeat" (glossed); "the model call fails in a way the handler handles" (which ways it does not handle is left for section 1); "tests 11, 12, 13" (forward references). What the user sees in the third ending (an error? a broken stream?) is not said here.
3. EXPLAIN BACK: A client may send an Idempotency-Key header naming a message, so that sending it twice is carried out once. The first transaction inserts a row for the user and key with no response yet, and spends the credit, both or neither. Then either the reply is saved into the row, so a retry gets it back uncharged; or the model call fails in a handled way, so the credit is refunded and the row deleted; or neither happens, and the row stays claimed forever, so every retry gets 409, because the handler cannot tell a running request from a dead one. The rule is that the user pays only for a reply they got; fix A is about the third ending.
4. QUESTIONS:
   - "The row has no expiry in this app, so that is forever." Why not just add an expiry, or an owner and heartbeat? Is that what real apps do, and is it part of fix A?
   - "so it refuses rather than risk carrying out the message twice": what is the harm of carrying out a chat message twice? It is charged twice? The model answers twice?
   - "sent without a key, and show the same missing refund": without a key there is no row to stay claimed, so is the bug for those tests only the missing refund? Is the "third ending" then two different bugs (credit and key)?
5. MISCONCEPTION: That the third ending happens only when a key is sent. The credit loss happens with or without a key; only the stuck 409 needs a key.
6. FOLLOW: 4

## 1. Complexity, cohesion and coupling

1. LOST AT: Main line, the paragraph after the skeleton: "When the model's connection breaks, httpx (the HTTP library the model client uses) raises its own RemoteProtocolError, a TransportError that is neither an OSError nor a ConnectionError (Python's ConnectionError is a kind of OSError), so it slips past the list; section 5 shows the fix's other half." One paragraph carries the retry rule, the three failure points, an exception hierarchy, test 13 and test 11, and two names I have not met ("Turn.events", "MODEL_ERRORS", "step 3"). I can follow each clause, but I cannot hold them all; I would reread it twice. A table of the three failure points (where, what error is raised, refunded today or not, which test shows it) would carry it.
2. UNEXPLAINED: "TransportError" (only its relation to OSError is given); "Turn.events" (Turn appears in sections 3 and 4); "MODEL_ERRORS" ("step 3 names it"); the ", _" in "(first, rest, ttft), _ = await R.call(...)" (what is discarded?); "failure point 2" and "failure point 3" comments with no "failure point 1" comment in the skeleton (the text says it is the try); "JSONResponse", "StreamingResponse" (guessable from lesson 1); "S.cost_per_message" in the Check aside (what is S?); "radon" (named as a tool, its counting is explained); "section 3's rewrite ... with four bugs" (forward reference, and "four bugs" collides with the app's four bugs from the opening; section 3 later says the rewrite fails 4 tests and has 3 more slips, so seven problems); "change amplification, cognitive load, unknown unknowns" (defined, fine). Figure: "A run is a stretch of lines of one concern" (defined, fine).
3. EXPLAIN BACK: Complexity, in Ousterhout's sense, is anything in code's structure that makes it hard to understand and change; it shows as change amplification, cognitive load and unknown unknowns. Cohesion is how much a module's lines serve one purpose, coupling how much it depends on another's insides. Coloured by concern, the handler's 83 lines mix six concerns, with the charge rule in 5 separate runs. A reply can fail at three points, and only the first (before the first token) refunds, and even there only for the listed errors; httpx's error for a broken connection is not in the list, so even an early cut is charged. That is why fix A costs +30 lines at step 0. Cyclomatic complexity (radon: 13) points at such a function but cannot judge its structure.
4. QUESTIONS:
   - "retrying is safe only before the first token reaches the user (first_token's own documentation says so)": why not retry after, and send only the tokens the user has not seen yet? Would the model give the same tokens again?
   - "except (ModelError, OSError, asyncio.TimeoutError, ConnectionError, R.BreakerOpen)": why list specific errors at all instead of catching every exception and refunding? (Section 5 gives a reason later, "failures of the connection only, not bugs in our own code", but here it is open.)
   - "The plumbing. 17 lines in 8 runs ... None of it is wrong; all of it is in the way": is plumbing scattered everywhere just accepted, or is there a design that removes it too? Does step 10 move it?
5. MISCONCEPTION: That "complexity" in the section title and "cyclomatic complexity" are the same thing, so that lowering the radon number is the goal. The page says the number cannot judge structure, but the two share a word and the figure in section 3 tracks the number at every step.
6. FOLLOW: 3

## 2. Characterization tests

1. LOST AT: None in the main line; the test list is dense but each item is glossed. In the table: "Tests 11 to 14 expect 503, a refund and a working retry". The section just told me "a stream's 200 goes out with its first token, so a later cut can only break the connection", so test 11 (a stream cut after five tokens) cannot expect 503. I am left guessing what the fixed test 11 expects (section 4 later shows an error event).
2. UNEXPLAINED: "a final done event" (lesson 1 gave SSE "data: lines", not named events); "lab knob" and "LAB_KNOBS=1" (glossed); "500 (the server crashed)" (fine); "ASGITransport" (aside, glossed as calling the app as a function); "src/lab/tests_v1, tests_v2, tests_v3" (fine); "The app's own 24 tests (14 unit, 10 integration)" (my lesson 3 summary has 14 unit tests, not the 10 integration ones; fine); "Test 04 expects 401 (section 3)" (forward reference).
3. EXPLAIN BACK: A characterization test records what code does now, wrong answers included, so any change to that behaviour turns a test red. Feathers named them for changing code you do not fully trust, where the question is "did I change it?". Fourteen HTTP tests over real sockets, with Postgres in a container and the model stub, pin the handler in about 2.9 s: five checks before the charge, five working paths, and four of the bugs pinned as they are (the cut reply at three moments and the stall). Inputs are chosen so every branch about to be moved runs in some test, and they catch only what some test asserts. During a refactoring these tests must stay green; the fixes come afterwards, with tests 11 to 14 rewritten to state the wanted behaviour.
4. QUESTIONS:
   - "no token and empty content together is 422": why is a bad body reported before a missing token? (Lesson 1 said validation runs before the handler; section 3 changes it.)
   - "they are enough when every branch you are about to move runs in at least one of them": how do I know which branches a test runs? Is that the coverage tool from lesson 3?
   - "Tests 11 to 14 expect 503, a refund and a working retry": what does the fixed test 11 expect, given its 200 has already gone out?
5. MISCONCEPTION: That a characterization test is a kind of bad test because it asserts wrong answers, so it should be deleted once the bug is fixed. The page says it is rewritten when the fix lands, which a newcomer may miss.
6. FOLLOW: 4

## 3. Refactoring

1. LOST AT: Main line: "Validating checks that JSON against the model's fields (here: content must not be empty)". "Model" here must mean the request-body schema, not the language model that the whole lesson calls "the model"; nothing says so, and for a moment I read it as the LLM. Otherwise none.
2. UNEXPLAINED: "the model's fields" (the body's schema; the word clashes with the LLM); "the model call's defences" in step 2 (I guess: deadline, retries, breaker; not listed); "Turn (one message and its reply, from the charge to the end)" (glossed, fine); "module level" (Python, fine); "the part of the file the steps touched went from 84 to 156 lines" (why 84 when the handler is 83?); "outbox event (the app's record of events for other services, lesson 8)" (glossed but unclear why other services need it); "a stale cache" (cache known only as a block from lesson 0); figure: "dots: its cyclomatic complexity", "squares" (both defined in the step list).
3. EXPLAIN BACK: Refactoring changes code's structure without changing its observable behaviour, in small named moves from Fowler's catalogue (Extract Function, Move Function, a rename, a constant), each followed by the tests, so a red test points at the last few lines. Ten steps took the handler from 83 lines and complexity 13 to 12 lines and complexity 5, while the code around it grew from 84 to 156 lines. Step 8 made authentication a FastAPI dependency, which runs before body validation, so one test changed from 422 to 401; that was a behaviour change, decided on purpose and recorded in its own test update. The same design written in one go failed 4 of the 14 tests and had three more slips no test covered, with the same complexity numbers as step 10.
4. QUESTIONS:
   - "Step 8 ... That is a behaviour change, not a refactoring; it is accepted on purpose": section 2 said behaviour changes come after the refactor as their own change, yet this one sits in the middle of the ten steps. Why is that allowed here and not for the bug fixes?
   - "the ten steps added or removed 439 lines in all, each one read and tested": when is that cost worth paying? Would I do ten steps before every two-line fix?
   - "Each step is one named move from Fowler's catalogue": how do I choose which move comes next, and in what order? The page gives the steps but not how they were found.
5. MISCONCEPTION: That refactoring makes code shorter. The page corrects it (84 to 156 lines), but the headline number "83 lines to 12" is what sticks.
6. FOLLOW: 4

## 4. Deep modules and information hiding

1. LOST AT: Main line: "A reply cut after its first token is the one way out that reaches neither; that is fix A." Section 1 told me that a cut before the first token is also charged (test 13), because httpx's error is not in the list, and fix A's diff adds httpx.TransportError for exactly that. So there are two ways out that reach neither, and I have to stop and reconcile. Then the diff itself, flattened into one line of text with "+" and "-" glued to code, is hard to read (the explanation of the hunk header comes after it).
2. UNEXPLAINED: "hunk header" (explained after the diff); "Event" (explained after); "M.MODEL_CALLS", "on_attempt", "retry_on" (explained after); "yield" inside "events" (Python async generators: I know generators, not async ones well); "whole_reply and sse" (the two formatting functions are named here for the first time, though step 9 mentioned "two small functions"); "prepend" (figure caption, glossed); in fix B, what "first" is when no token comes (empty string? None?), and at step 0, whether the two lines sit inside the try so that the raised ModelError reaches the refund.
3. EXPLAIN BACK: Information hiding (Parnas) means each module hides one decision likely to change, so changing it touches only that module; a deep module hides a lot behind a small interface. At step 10 the class Turn makes every call that spends, refunds, claims or releases for a message, and the handler uses only two of its methods with 8 parameters between them, while 66 lines sit behind. A turn ends either in save or in cancel. Fix A moves the five-line token loop into the try whose except already calls cancel, and adds httpx.TransportError to MODEL_ERRORS: +7 / -6. Fix B, two lines that raise ModelError when there is no first token, costs the same in both shapes because that check was already one place; make the change easy, then make the easy change.
4. QUESTIONS:
   - "At step 10 both branches read tokens in one place, Turn.events" (section 1) and "Step 9 already had small helpers ... the rule was still spread": was it step 9 (one path for the reply) or step 10 (one owner) that made fix A cheap? If the reply is read in one place at step 9, would fix A at step 9 also have been small?
   - "each module hides one design decision that is likely to change": how do I know in advance which decisions are likely to change?
   - "The model call and the save are in Turn because they are steps of one turn's life": Turn now talks to Postgres, the model client and the metrics. Is that not high coupling, the thing section 1 said to avoid?
5. MISCONCEPTION: That a deep module means a big class, so putting more code into one class is good design. The page's measure is interface size against what it hides, and it says a part leaves Turn when it gains a second reason to change.
6. FOLLOW: 3

## 5. Interfaces and dependency injection

1. LOST AT: Main line: "Picture the core in the middle, with every import arrow pointing toward it: the core imports nothing that names a technology." I cannot picture how the core then reaches the database or the model at all if it imports nothing about them; the link to injection (the core is handed an object that matches its interface) is not drawn, and no example of a port is shown ("where a port would go first" stays abstract; Protocol is deferred to the Advanced tab). The rest of that paragraph (wiring module, main.py arrows pointing away, the rules sitting in the wiring module) needs the idea to be clear first.
2. UNEXPLAINED: "MODEL_URL from its environment" (environment variables, guessable); "state" (the app's state, seen in section 1); "port", "adapter" (defined in a clause, without an example); "wiring module" (defined); "import arrow" direction (which end is which is not said, though the figure caption helps); "ProtocolError, TransportError, RequestError and HTTPError" (an exception family; fine for a Python user); "the 9 others" in the figure caption (the modules are not listed in the text); "resilience" (glossed in the caption).
3. EXPLAIN BACK: A module's interface is everything a caller must know, including the errors it raises and its side effects. Dependency injection means code receives what it depends on from outside, so a test can hand it something else. The handler has three seams: the model client built from MODEL_URL, the pool built from a DSN, and the current user as a FastAPI dependency that a test can override. Ports and adapters is the same idea for a whole service: the core defines the interfaces it needs and outside code implements them; in this app the rules sit in main.py, the wiring module, which is a fair trade at this size. A cut was a 500 because httpx's RemoteProtocolError is not an OSError, so the fix names httpx.TransportError; the deeper fix would have the client translate it into ModelError.
4. QUESTIONS:
   - "the core imports nothing that names a technology": then how does the core call the database? Is the pool passed to Turn.open an example of a port?
   - "The deeper fix would be for ModelClient to translate transport errors into ModelError itself": what errors does a caller then need to know about? Is ModelError plus the breaker's refusal the whole contract?
   - "httpx.TransportError ... covers the broken connection, timeouts and refused connections in one name": if httpx already raises its own timeout, does asyncio.TimeoutError in the list still catch anything?
5. MISCONCEPTION: That dependency injection requires a framework (Depends). The page says building the client from configuration is another way, but the FastAPI example is the one shown in code.
6. FOLLOW: 3

## 6. Code review

1. LOST AT: None in the main line. Small stumble: "Intended? Yes can be right: nothing has reached the user before the first token." reads as a typo; I take it as "Yes can be the right answer".
2. UNEXPLAINED: "merged into the shared code" (git merge, assumed known); "the lab knob model_retries" (a new knob name); "the figure, and its diff under it" (fine); "inspection rates" (aside, guessable).
3. EXPLAIN BACK: Code review is a second person reading a change, arriving as a pull request (a diff), before it is merged; the reviewer approves or asks for changes. Google's bar is to approve once a change definitely improves code health, even if imperfect, because holding out for perfection makes changes bigger. Read the change whole, then its main part, then the rest, checking design, behaviour, complexity, tests and names, and label each comment blocking, question, nit or praise. Fix A at step 10 is approved: small, one idea, with tests that fail without it; two questions raise that the cut is now retryable before the first token and that a partly seen reply is fully refunded, which is a product decision. Google's own reviews are small: median 24 lines, usually one reviewer, under 4 hours.
4. QUESTIONS:
   - "That is a product decision, not a code one: say it in the pull request so someone owns it." Does that block the merge until someone decides? Who is "someone"?
   - "red on the old code and green on this one ... the reviewer does not have to trust the description": does the reviewer run them, or does CI (lesson 3) show it?
   - "favor approving a CL once it ... definitely improves the overall code health": what if it improves health but adds a bug the reviewer missed? Is review meant to catch bugs or design?
5. MISCONCEPTION: That review is mainly bug hunting. The page frames it as design first and code health, with tests as the evidence of behaviour.
6. FOLLOW: 4

## 7. Reviewing AI-written code

1. LOST AT: None.
2. UNEXPLAINED: "revert the fix" (how, in practice: git? by hand, keeping the new test?); "hallucinated packages" (glossed by context); "METR", "DORA" (aside, named as sources); "the Review lab's diff 7" (aside, fine).
3. EXPLAIN BACK: An AI-written change is reviewed like any diff, but first ask whether its tests would fail if the fix were reverted. An AI-style test for fix A builds a Turn by hand with mocks, raises ConnectionResetError before the first token and asserts that cancel ran; it passes with and without the fix, because that error is an OSError the old code already caught and that moment already refunded. The real test 11 fails without the fix and passes with it. Also check the error paths and edges, that every new package exists, and that no behaviour change slipped in undecided.
4. QUESTIONS:
   - "revert the fix, run the test, expect red": if the test uses a name the fix added, it errors rather than fails on an assertion. Does an error count as the red we want?
   - "an assistant can write a test like the one on the right": how should I ask an assistant so it writes a test like test 11 instead?
   - "Every new package exists and is the one you think": how do I check that, beyond looking it up on the package index?
5. MISCONCEPTION: That mocks are the problem in themselves. The deeper cause shown is that the test simulated a failure the old code already handled; a mock raising the real error after the first token might have caught it.
6. FOLLOW: 5

## Summary for later

Consistent with the sections. One point remains unclear from the summary alone: "Fix A ... at step 10 tokens are read in one place, Turn.events": reading tokens in one place was step 9's change, while the core idea credited is Turn as a deep module (step 10). FOLLOW: 5.

## Where a newcomer is most likely to give up

1. Section 1, the paragraph after the skeleton: the retry rule, three failure points, an exception hierarchy, two tests and three forward names (Turn.events, MODEL_ERRORS, step 3) in one paragraph. It is the paragraph the whole puzzle hangs on.
2. Section 5, ports and adapters: arrow directions, core against wiring module, and "where a port would go first", with no concrete port and no link back to the injection just taught.
3. Section 4: the diff shown as flattened text before its notation is explained, together with "the one way out that reaches neither", which contradicts what section 1 said about a cut before the first token (test 13). Close behind: the inconsistency in section 2's table, where tests 11 to 14 are said to "expect 503" although test 11's 200 has already been sent.

## The single change that would help most

Replace section 1's paragraph after the skeleton with a small table of the three failure points: where the cut happens (before the first token, during a whole reply, during a stream), what the user gets today (500, 500, a broken connection after 200), refunded today or not and why (the wrong error type; outside the try), and the test that shows it (13, 12, 11). Then refer back to the table in sections 4 and 5 (the error-type row and the outside-the-try rows are exactly fix A's two halves) and in section 2 (what each fixed test expects, including an error event for test 11 instead of a 503). That one table removes the main overload and fixes the "one way out that reaches neither" and "expect 503" confusions with it.
