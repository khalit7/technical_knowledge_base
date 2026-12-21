# Cold read, SWE lesson 4 (text_v1), as the ML engineer described in the prompt

## Opening ("Where we are", the puzzle, the core ideas, setup aside, "The app as this lesson changes it")

1. LOST AT (main line): "Fix A. A reply that breaks off part way is refunded and its idempotency key released (the key a client sends so that a retry is not charged twice; lesson 2, and lesson 7 for delivery guarantees)". The clause says what the key is for, but not how it works, and the lesson 2 summary I have never mentions idempotency keys at all. "Released" has no meaning for me yet: what holds the key, what does releasing do, what happens if it is not released? Everything about "the charge" later (claim, replay, release, 409 forever) leans on this mechanism.
2. UNEXPLAINED: "idempotency key ... released" (the mechanism); "made test first" (writing the failing test before the fix is implied but not named); "the course's wiring pass"; "lesson 7 for delivery guarantees"; "concerns" is glossed only as "separate jobs"; in the setup aside: "world version 3", "the world" (src/world), "uvicorn", "radon", "lab mode"; the opening's "2 new lines, 5 lines moved" against the "+N / -M" form used in the other cell (are moved lines counted as added and removed?).
3. EXPLAIN BACK: Lesson 3's tests found bugs in the send handler; this lesson asks how to keep code easy to change. Two fixes were made, test first, on two copies of the handler: one as it is, one after ten small tested steps that change only its shape. Fix A (refund a reply that breaks part way) costs 30 lines and leaves the refund code in three copies on the original shape, but 2 new lines and one copy on the reshaped one; fix B (no token is an error) costs 2 lines in both. The course's real app keeps the bugs; the fixes are on copies.
4. QUESTIONS:
   - "the most direct edit that works, with no restructuring": is that a fair baseline, or was step 0's fix made deliberately clumsy? Would a sensible engineer really write +30 lines there?
   - "Three of those bugs live in one 83-line function." Which three, and why is the fourth (the token crash in auth.py) not one of them? (Answered later, but not here.)
   - "The course's app keeps the bugs until the course's wiring pass": why not fix the real app now, if the fix is known and cheap?
5. MISCONCEPTION: that the lesson's thesis is "shorter code is better" (the numbers 83 to 12 and 30 to 2 invite it), rather than "a rule in one place".
6. FOLLOW: 3

## 1. Complexity, cohesion and coupling

1. LOST AT (main line): "The charge. 14 lines in 5 separate runs: the key's header in the function's signature, the claim and the spend in the first transaction, the credits metric after it, the refund (with the key released) after a failed first token, and the stored response inside the save." I cannot picture claim / replay / release / stored response without the idempotency mechanism (see opening). A second stop, also main line: "even there only for the errors listed in MODEL_ERRORS" refers to a name that section 3 says is created at step 3 ("The list of errors a model call raises was written twice; now once, by name"), so at step 0, which this section describes, there is no MODEL_ERRORS. I would wonder whether I misread which copy is being discussed.
2. UNEXPLAINED: "the key's header" (which header?); "the claim"; "the stored response"; "the credits metric"; "MODEL_ERRORS" (used before it exists or is defined); "a connection cut before the first token is not one of them" (why not: only answered in section 5); "test 13, section 2" (forward reference to a test not yet listed); "PEP 8"; Beck's "reveals intention" and "fewest elements"; "S.cost_per_message" (what S is) in the check aside; "radon" and "ruff" are named but radon is not glossed in the main line until here (fine) and "C901", "A13" in the aside.
3. EXPLAIN BACK: Complexity, in Ousterhout's sense, is whatever in a code's structure makes it hard to understand and change; it shows as change amplification, cognitive load and unknown unknowns, and comes from dependencies and obscurity. Cohesion is how much one module's lines serve one purpose; coupling is how much a module depends on another's insides. Colouring the handler's 83 lines by six concerns shows the charge rule written in five places, so fix A must add the same refund at the two failure paths that lack one. Cyclomatic complexity (13 by radon) flags such a function but cannot judge its structure; length alone is not the problem.
4. QUESTIONS:
   - "a connection cut before the first token is not one of them, so it is charged": why is a cut connection not in the list of model errors? It looks like the most obvious failure.
   - "Aim for high cohesion and low coupling." How do I decide what counts as "one purpose"? The concern labels were "labelled by hand"; would two engineers colour the lines the same way?
   - "Kent Beck's four rules of simple design, in priority order": why is "reveals intention" above "no duplication", and what does "fewest elements" mean in practice?
5. MISCONCEPTION: that a high cyclomatic number is the thing to fix, or that the cure for "the charge in 5 places" is to split the function into smaller pieces (the page warns against this, but only by forward reference to section 4).
6. FOLLOW: 4 (the idea is clear; the charge details are not)

## 2. Characterization tests

1. LOST AT (main line): "a repeated idempotency key replays the stored reply and charges once; a model error is 503 ..., refunded, with the key released so a retry succeeds" and then, worse, "a retry with the same key gets 409 (a request with this key is "still in progress") forever." I can follow that 409 is the answer, but not why it is forever: the page never says that the key is stored with no response and only released on the refund path, so I have to reconstruct the mechanism. Also, the paragraph on tests 11 to 14 has a broken sentence: "... the missing default deadline is an absence no test here pins. the stub cuts a streamed reply after 5 tokens: 200, ..." The lowercase "the" with no "Test 11:" lead-in made me reread to see where test 11's description starts, and the three "moments" of the cut (streamed after 5 tokens, a whole reply cut, cut before the first token) are not tied to test numbers 11, 12, 13 in the main line.
2. UNEXPLAINED: "409"; why the key stays "in progress" forever; "a done event" (an SSE event type; lesson 1 taught data: lines only); "carries its timing" (Server-Timing, from lesson 0, could be named); "A cut whole reply" (when in the reply is it cut?); "A model that stalls 0.3 s and sends nothing" (does the stub hang, then close with zero tokens? "stall" suggests it never ends; lesson 3's version waited 3.0 s); "lab knob", "LAB_KNOBS=1" (glossed, fine); in the aside, "httpx.RemoteProtocolError" (explained only in section 5); in the table, "10 integration" tests and "the pool" (as a module); "tests_v1/v2/v3" naming.
3. EXPLAIN BACK: A characterization test records what code does now and asserts it, even where it is wrong, so any change to behaviour turns a test red. The lesson pins the handler with 14 end-to-end tests over real sockets: five checks before the charge, five paths that work, and four that assert today's bugs (the cut reply at three moments and the stall). The bug tests must stay green during the refactor; the fixes come later, with those four tests rewritten to say what is wanted. Writing tests for the desired behaviour first would leave red tests that cannot tell a known bug from a new one.
4. QUESTIONS:
   - "A set of them pins the behaviour": how do I choose which inputs to pin, and how do I know 14 are enough? (Section 3 later shows one slip, the outbox, that none of them caught.)
   - "a retry with the same key gets 409 ... forever": forever really? Is there no expiry on the key, and is this the same mechanism as the 503 path's "key released"?
   - "Tests 11 to 14 assert today's wrong answers on purpose": on legacy code, how do I know which observed behaviours are bugs and which are intended, if no one remembers?
5. MISCONCEPTION: that a characterization suite proves the code is correct, or that it covers all behaviour; it only pins what its tests observe.
6. FOLLOW: 3

## 3. Refactoring

1. LOST AT (main line): "Step 5: Extract Function, open_turn(). The first transaction (ownership, key, spend, store, history) becomes one function returning a small record, a Turn." "Turn" (one user message and its reply?) is never defined, and "history" (the conversation's earlier messages loaded for the model?) is new. Minor stop; I can guess.
2. UNEXPLAINED: "Turn" (as a concept); "history"; "deepen" in step 10 (section 4 defines deep modules after this); "+8 / -3 lines; the handler 81 lines" (net +5 but the handler shrinks by 2: lines counted where?); "the outbox ... lesson 8" (glossed in a clause, fine); "a separate probe" (what is a probe here, as opposed to a test?); "merge commits" and "Scientist" in the AT SCALE box; "ruff stops flagging it".
3. EXPLAIN BACK: Refactoring changes structure but not observable behaviour, in small named moves (Extract Function, Move Function, a rename, a named constant), each followed by the tests and committed so a failure points at a few lines. Ten steps took the handler from 83 lines and complexity 13 to 12 lines and 5, with all 14 tests green after each, except step 8, where making authentication a FastAPI dependency changed one answer (401 instead of 422); that was accepted on purpose and the test changed in its own commit. The code around the handler grew (84 to 156 lines). The same target written in one go failed 4 tests and dropped an outbox event no test covers, with the same complexity numbers as step 10.
4. QUESTIONS:
   - "Both answers are defensible": which would a team usually choose, and on what grounds? Does a client care whether it hears 401 or 422 first?
   - "A rewrite of the handler ... written for this lesson, with the slips such a rewrite tends to have": the slips were chosen by the author, so does this prove rewrites are worse, or only illustrate it?
   - "the ten steps added or removed 439 lines in all, each one read and tested": when is this not worth it? Would I refactor a handler before every fix, or only when a fix has become expensive?
5. MISCONCEPTION: that "refactoring" means any cleanup, including small behaviour changes and bug fixes along the way; or that green characterization tests guarantee nothing changed (the outbox slip shows they do not).
6. FOLLOW: 4

## 4. Deep modules and information hiding

1. LOST AT: None in the main line. One pause: "Fix B (a model that sends no token raises an error, so the turn is cancelled) is 2 lines in both shapes" does not show or describe the two lines, so I take "already one place in both" on trust.
2. UNEXPLAINED: "with 8 parameters between them" (which?); "the timer" as a field; "whole_reply and sse" (first named in the aside; the main line said "the two functions that format the reply"); "+7 / -6, of which 5 only moved" against the opening's "2 new lines, 5 lines moved" (the MODEL_ERRORS line is a changed line, not new, which is where the -6 comes from; I had to work it out); "information leakage" (defined, fine); "A3 on the Advanced tab"; "prepend" in the figure caption (never mentioned before).
3. EXPLAIN BACK: Information hiding (Parnas) puts each design decision likely to change inside one module, so changing it touches one place; a deep module (Ousterhout) hides a lot behind a small interface. At step 10 a class, Turn, holds everything that spends, refunds, claims or releases for a message; the handler uses two methods and three fields, and every turn should end in save or cancel. Because the model call and the token loop can sit inside one try whose except cancels the turn, fix A is the error added to MODEL_ERRORS plus moving the loop inside that try; fix B costs the same in both shapes because its rule was already in one place. Many small helpers that each hold a piece of a rule are not the same as one deep owner.
4. QUESTIONS:
   - "At step 10 one class holds every line that spends, refunds, claims or releases anything for a message." Turn also runs the model call (events) and stores the reply (save): is that not several concerns in one class again, by section 1's own colouring? Why is this cohesive?
   - "each module hides one design decision that is likely to change": how do I know in advance which decisions are likely to change?
   - "A reply cut after its first token is the one way out that reaches neither": could Python's try/finally or a context manager guarantee a turn always ends in save or cancel, so no future path can miss both?
5. MISCONCEPTION: that a deep module means a big class; or, from the table, that refactoring always makes fixes cheaper (fix B shows it only pays where a rule was scattered).
6. FOLLOW: 4

## 5. Interfaces and dependency injection

1. LOST AT (main line): "The same idea at the size of a whole service is ports and adapters (Alistair Cockburn, 2005): the core defines the interfaces it needs (ports), and code outside implements them ..., so imports point inward toward the rules. The app is small enough for one file per concern; the figure shows its real imports, all pointing away from main.py". main.py holds the handlers, which I took to be "the rules", yet its imports point away from it; that reads as the opposite of "inward toward the rules". I cannot tell whether the app follows ports and adapters, breaks it, or whether this is a different picture. Smaller stop: "The database pool, the same way (DSN, pointed at the container)."
2. UNEXPLAINED: "DSN"; "environment" (environment variable; I can guess); "the app's state" / state["model"]; "model_transport"; "ports and adapters ... imports point inward" against the figure; "Protocol" (Python's, Advanced tab); "the breaker" in R.BreakerOpen and "resilience" in the figure caption (circuit breaker was only a one-clause block in lesson 0); "which of them the caller retries" (retries as a discipline not taught yet).
3. EXPLAIN BACK: A module's interface is everything a caller must know, including the errors it raises and its side effects; dependency injection hands a piece of code its dependencies from outside so a test can substitute them. The handler has three seams: the model client built from MODEL_URL at start-up, the database pool built the same way, and the current user as a FastAPI dependency that tests can override. The cut reply was a 500 because httpx raises RemoteProtocolError, which is not an OSError, so no except in the handler caught it; fix A names httpx.TransportError. A deeper fix would have ModelClient translate transport errors into its own ModelError. Mocking everything tests that code calls the mocks as expected, not that the app works.
4. QUESTIONS:
   - "The deeper fix, left as a note for the world, would be for ModelClient to translate transport errors into ModelError itself": if that is the better design by the lesson's own argument, why does fix A not do it?
   - "imports point inward toward the rules": in this app, where are the rules, and do its imports point toward them?
   - "the 14 tests here keep the real one, because tests 01 and 04 are about it": would overriding current_user in the other 12 tests have been better (faster, more focused), or worse?
5. MISCONCEPTION: that catching a broad base class (or bare except) is the fix for "the error was not in the list"; or that dependency injection requires a framework.
6. FOLLOW: 3

## 6. Code review

1. LOST AT: None in the main line. A pause at "MODEL_ERRORS is also the retry list (retry_on=MODEL_ERRORS). Adding TransportError makes a connection that breaks before the first token retryable when retries are switched on": what retries, switched on where? Retries have not been taught. The step 0 diff aside is dense code I would skim; it is optional.
2. UNEXPLAINED: "merged" (git merge, assumed); "retry_on", "when retries are switched on"; "the client's docstring says retrying is safe only there" (why only there is half explained: nothing has reached the user); "CL" (glossed); "code health"; "A12 on the Advanced tab"; "Review lab tab"; in the diff figure, "Event(...)" and "self.save".
3. EXPLAIN BACK: Code review is a second person reading a change, shown as a pull request's diff, before it is merged. Google's guide asks reviewers to approve once a change definitely improves code health, not when it is perfect, and to read in order: design, behaviour, complexity, tests, then names and style. Comments carry labels (blocking, question, nit, praise) so the author knows what must change. Fix A at step 10 is seven lines with tests that fail without it, so it is approved; the step 0 version means checking three refund blocks against each other. Small changes get real reviews; Google's median is 24 lines with one reviewer.
4. QUESTIONS:
   - "the reviewer does not have to trust the description": does the reviewer actually run the tests, or does CI (lesson 3) do that? Section 7's "revert the fix, run the test" suggests the reviewer runs code; is that normal for every review?
   - "approving a CL once it ... definitely improves the overall code health ..., even if the CL isn't perfect": what if it improves health but has a bug the reviewer missed? Whose responsibility is that?
   - "The user saw part of a reply for free. That is a product decision": who makes it in practice, and does the code review wait for it?
5. MISCONCEPTION: that review is mainly about style and names (the order says design and behaviour first), or that "400 lines at a time" is a law.
6. FOLLOW: 4

## 7. Reviewing AI-written code

1. LOST AT: None in the main line.
2. UNEXPLAINED: "ConnectionResetError is an OSError" (stated, fine for a Python user, but the hierarchy is not shown); "Review lab's diff 7"; "the stub's first token at 200 ms"; the hallucinated-package attack ("attackers register such names") is a clause with no name or mechanism; "Best practices for Claude Code".
3. EXPLAIN BACK: An AI-written change is reviewed like any diff, but first ask whether its test would fail if the fix were reverted. An AI-style test for fix A, built from mocks and raising ConnectionResetError before the first token, passes both with and without the fix, because that error is an OSError the handler already caught and that path already refunded; the real test 11 fails without the fix. Beyond the review order, check that tests fail without the change and use the real dependency, the edges assistants handle worst, that new packages exist, and behaviour changes no one decided. Code designed with a runnable check, seams and one module per rule also suits the assistant.
4. QUESTIONS:
   - "revert the fix, run the test, expect red": is this the same idea as lesson 3's mutation testing (a planted change a test should kill)? Could it be automated in CI?
   - "Asked 'add a test for the cut-reply fix', an assistant often writes something like the test on the right": would a better prompt (naming the real error, asking for a socket test) avoid it, or is the reviewer's revert check needed regardless?
   - "Code designed this way also suits the assistant itself": does that mean the refactor should be done before handing a fix to an assistant?
5. MISCONCEPTION: that an AI-written test that passes and looks tidy is evidence the fix works; or, from the aside, that AI is proven to slow developers down (the page says it is not settled).
6. FOLLOW: 5

## Summary for later, "Still broken", the growing diagram

1. LOST AT: None.
2. UNEXPLAINED: "the default deadline is lesson 11's"; "a server at 80% busy" (utilisation not yet defined, fine as a teaser).
3. EXPLAIN BACK: The summary restates the seven ideas with their numbers and answers the puzzle: fix A was cheap at step 10 because every failure path ends in one except of Turn.events, fix B cost the same because its rule was already in one place, and the cut reply was a 500 because httpx's errors are not OSErrors. The real app still has all four bugs, and every number was measured with one user at a time; lesson 5 turns to load.
4. QUESTIONS:
   - "this lesson fixed copies of its handler, so the app the next lessons run still has all four bugs": will later lessons' measurements be affected by these bugs?
   - "every number here was measured with one user at a time": does the refactored design behave the same under concurrency (for example, two retries of a cut reply racing on the key)?
5. MISCONCEPTION: none new.
6. FOLLOW: 5

## Where a newcomer is most likely to give up

1. The charge and the idempotency key (opening, sections 1 and 2). The key's lifecycle (claimed in the first transaction, response stored for replay, released on refund, 409 "still in progress" while claimed) is the backbone of "the charge" concern, tests 08, 09, 11, and fix A, but it is never explained, and the lesson 2 summary the opening cites does not contain it. A newcomer has to reverse-engineer it from scattered clauses.
2. Section 2's paragraph on tests 11 to 14, together with section 1's reference to MODEL_ERRORS. The broken sentence ("no test here pins. the stub cuts ..."), the three cut moments not tied to test numbers, "409 forever" without a reason, and section 1 using MODEL_ERRORS at step 0 when section 3 says step 3 creates it, all land in the stretch where the reader is building the picture of what is broken.
3. Section 5's ports-and-adapters paragraph: "imports point inward toward the rules" next to a figure whose imports all point away from main.py (which holds the handlers) reads as a contradiction, with "DSN" unexplained just before it.

The single change that would help most: add one short paragraph (with a small state picture) early, in the opening or at the start of section 1, saying how a message is charged: the client sends an Idempotency-Key header; the first transaction claims the key and spends the credit; on success the reply is stored against the key so a retry replays it ("Idempotent-Replayed"); on a handled failure the credit is refunded and the key deleted so a retry can run; a key that is claimed but has neither a stored reply nor a release answers 409 "still in progress", which is why a cut reply locks the key forever. With that in place, "the charge in 5 places", tests 08 to 11, fix A and the Turn's save-or-cancel rule all read without guessing.
