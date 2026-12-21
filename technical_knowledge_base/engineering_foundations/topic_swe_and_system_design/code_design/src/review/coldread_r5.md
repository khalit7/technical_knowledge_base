# Cold read, lesson 4 (text_v5), as a newcomer who knows lessons 0 to 3 from their summaries

## Where we are (with the opening table, the puzzle and the setup aside)

1. LOST AT: main line, the opening table's cell "+7 / −6: one new line, one changed, 5 moved (sections 1 and 4 show which)". How one new, one changed and five moved lines make +7 / −6 is not said until section 4 (a changed or moved line counts as both added and removed); a reader has to guess at the arithmetic here. Small stop. A second, smaller one: "lesson 2, section 1 introduced the key". My lesson 2 summary says nothing about an idempotency key, so I wonder what I have forgotten (the page re-defines it, so I can go on).
2. UNEXPLAINED: "read timeout" is explained, but nothing says why the model client would set none; "the course's chat backend" is fine. In the setup aside: "radon" (named only, explained in section 1), "Docker 29.1.3", "1 GiB". All the aside's tool versions are fine to skip.
3. EXPLAIN BACK: Lesson 3 found four bugs in the app. Two of them, the cut reply that is charged and never stored and the empty reply that is stored and charged, sit in the 83-line send handler. The lesson makes the same two fixes, test first, on a copy of the handler as it is (step 0) and on a copy after ten small tested steps (step 10). Fix A costs +30 / −6 at step 0 with the refund code written three times, and +7 / −6 at step 10 with it written once; fix B costs 2 lines in both. The question is why shape matters for one fix and not the other, and how to change shape safely.
4. QUESTIONS:
   - "The step 0 fix follows one rule: the most direct edit that works, with no restructuring". Is +30 a fair comparison? An ordinary engineer would pull the refund into a helper on the second copy, and then the step 0 fix would be much smaller. How much of the gap is design and how much is this rule?
   - "How much a fix costs depends less on the bug than on the shape of the code around it." Is that always so, or only for bugs whose rule is scattered? (Answered later for fix B, but the claim is made here.)
   - "it sets no read timeout". Why would a model client ship with no read timeout? Is that a common default in HTTP libraries?
5. MISCONCEPTION: that the course's app is now fixed. (The page does say it is not, but only in one sentence.)
6. FOLLOW: 4

## How the app charges a message

1. LOST AT: None in the main line. The paragraph is dense but each term is defined (idempotency key, 409, heartbeat).
2. UNEXPLAINED: "Idempotent-Replayed" (its meaning is clear from context); "the row records no owner and no heartbeat" (the idea is defined, but not how either would help); "tests 12 and 13 ... sent without a key" (nothing says what happens on a retry without a key).
3. EXPLAIN BACK: A client may send an Idempotency-Key header so that a message sent twice is carried out once. The first transaction claims the key and spends the credit together. After that, either the reply is saved and a retry replays it free of charge, or a failure the handler handles refunds the credit and deletes the key, or neither happens: the key stays claimed forever and every retry gets 409. A cut reply ends the third way. The rule is that the user pays only for a reply they got.
4. QUESTIONS:
   - "The row has no expiry in this app, so that is forever." Why not give it an expiry or an owner? Is that the usual fix, and why not here?
   - "tests 12 and 13 ... sent without a key, and show the same missing refund". Without a key, does a retry charge the user a second time for the same message?
   - "so a retry with the same key gets it back". What does a retry get back when the first request was streamed: a stream, or the whole stored reply?
5. MISCONCEPTION: that 409 "still in progress" is temporary and will clear once the first request finishes. (The page says forever, but the status text suggests otherwise.)
6. FOLLOW: 4

## 1. Complexity, cohesion and coupling

1. LOST AT: None in the main line. The code skeleton's comments carry it. One small stop: "radon gives the handler 13". I cannot check this against the skeleton, which shows only a few decisions; the skeleton hides the rest (and, or, the comprehension).
2. UNEXPLAINED: "the timer" (part of the plumbing; presumably the Server-Timing parts from lesson 0, but never said); "for the dashboards" (what dashboard?); "R.call"'s "..." arguments; in an aside, "PEP 8"; in the asides, "A13 on the Advanced tab" and "C901" (named only).
3. EXPLAIN BACK: Complexity is whatever about the structure of code makes it hard to understand and change. It shows as change amplification, cognitive load and unknown unknowns. Cohesion is how much a module's lines serve one purpose, and coupling is how much it depends on another module's insides. Coloured by concern, the handler mixes six concerns: the charge rule is written in five runs and the reply in two copies. A cut can happen at three points and none of them refunds, so fix A must reach three places. Cyclomatic complexity (13 by radon) points at a function worth reading but cannot judge structure, and length alone is not the problem.
4. QUESTIONS:
   - "the labels are in src/lab/concerns_step0.py, so you can disagree with any of them". If labelling concerns is a judgement call, would two engineers draw the same runs? How do you do it on code you did not write?
   - "None of it is wrong; all of it is in the way when you read for one concern." The plumbing has 8 runs, more than the charge's 5. Why is it not the concern to pull out first?
   - "radon gives the handler 13, and 5 after the ten steps". Is there a number at which a function should be split? (The ruff aside gives 10 as a limit; the main line gives none.)
5. MISCONCEPTION: that a low cyclomatic complexity means good design. The page warns against this, but the number is the most concrete thing in the section.
6. FOLLOW: 4

## 2. Characterization tests

1. LOST AT: main line, "(the 200 went out with the first token, so a later cut can only break the connection)". This assumes that once a stream has started, its status cannot change. Lesson 1 taught streaming but not that rule, so I have to guess why the server cannot send an error status then.
2. UNEXPLAINED: "lab knob" (defined, but the parenthesis that defines it is very long); "model policy"; "a final done event" (SSE event names were not taught: lesson 1 gave only data: lines); "src/lab/tests_v1 / v2 / v3" (clear from the table).
3. EXPLAIN BACK: A characterization test asserts what code does now, wrong answers included, so that any change in behaviour turns a test red. Fourteen of them drive the handler copy over HTTP on real sockets, with Postgres in a container and the model stub, in about 2.9 s. Five check what happens before the charge, five cover paths that work, and four pin today's bugs (the cut at three moments and the stall). Choose one test for each path a user can reach, plus each known bug, until every branch you are about to move runs. During refactoring they must stay green, and the fixes come afterwards, each as its own change.
4. QUESTIONS:
   - "they are enough when every branch you are about to move runs in at least one of them". How do I check that a branch runs? Is this lesson 3's coverage report? The page does not say to run it.
   - "Test 14: the stub waits 0.3 s and then ends its reply cleanly with no token at all". The opening called this "a model that stalls". Is it the same thing as the missing deadline, or a separate bug?
   - "a 100 ms model deadline ... is 503 and refunded". If a deadline already refunds, why does a cut not take the same path?
5. MISCONCEPTION: that characterization tests prove the code is correct, or that green means safe. They catch only what some test asserts; the page says this, but in a subordinate clause.
6. FOLLOW: 4

## 3. Refactoring

1. LOST AT: main line, the rewrite's "a missing outbox event ... a stale cache". Neither the outbox nor a cache appeared among the handler's six concerns or in its skeleton, so I cannot tell where in the handler they live. A smaller stop: step 8's "the request body's schema (the Pydantic model's fields)". Pydantic is never introduced, and "schema" meant the database's tables in lesson 2.
2. UNEXPLAINED: "Pydantic model"; "state["cache"].invalidate" (in an aside); "outbox" (defined in a clause but not placed in the handler); "Fowler's catalogue" (named only); "commit" (defined); "Scientist" (explained); "reply_events()" and the "two small functions" that format it (not named until section 4: whole_reply, sse); "Turn" (defined in a clause at step 5).
3. EXPLAIN BACK: Refactoring changes structure without changing observable behaviour. It is done in small named moves (Extract Function, Move Function, a named constant), each followed by the tests, so a failure points at a few lines. Ten steps took the handler from 83 lines to 12 and its complexity from 13 to 5, while the code around it grew from 84 lines to 156. Step 8 changed one answer (401 before 422, because FastAPI validates the body after dependencies run); that was decided and the test updated on its own. The same design written in one go failed 4 of the 14 tests and had three more slips no test saw.
4. QUESTIONS:
   - "the ten steps added or removed 439 lines in all, each one read and tested". That is 439 lines of change to save about 23 lines on one fix. When is the refactor worth it? Does the page expect it to pay back over later fixes?
   - "This is the step that puts the reading of the reply in one place, which is what later lets fix A be one move." If step 9 already reads the reply in one place and step 6 already made the refund one call (cancel_turn), how cheap would fix A be at step 9? What exactly does step 10 add?
   - "The step-by-step route can slip too". The outbox branch was untested for the steps too. Would the steps have caught a dropped outbox event, or did they simply not drop it?
5. MISCONCEPTION: that step 8 is a refactoring because it was one of the ten steps. Or that refactoring makes code smaller (the page corrects this one).
6. FOLLOW: 4. Steps 9 and 10 are the steps that matter and are described without code.

## 4. Deep modules and information hiding

1. LOST AT: main line, the fix A diff. Turn.events has never been shown, so a reader meets its try, R.call and the token loop for the first time as a flattened diff with hunk headers. I have to rebuild the function from the pieces before I can see that the loop moved "inside the try". The short "except ... in full after the fix" block helps, but the try's opening is never shown.
2. UNEXPLAINED: "if not first" (what first_token returns when the model sends no token, and why it is falsy); "on_attempt", "retry_on" (explained in the reading note); "prepend" (only in the figure caption); "whole_reply and sse" (used as known names; step 9 only said "two small functions"); "8 parameters" judged as a "small interface" without saying what counts as small.
3. EXPLAIN BACK: Information hiding puts each decision likely to change inside one module. A deep module hides a lot behind a small interface. At step 10 the class Turn owns the charge rule: the handler uses only Turn.open and Turn.events, and a turn ends either in save or in cancel. Fix A moves the token loop inside the try whose except already calls cancel, and adds httpx.TransportError to MODEL_ERRORS, so a cut at any moment reaches the same refund. That is +7 / −6, against +30 / −6 at step 0. Fix B costs two lines in both shapes, because "no first token" was already one place; the lesson's moral is to make the change easy, then make the easy change.
4. QUESTIONS:
   - "control lands in the same refund". What if it is the user's browser, not the model, that disconnects mid-stream: is that refunded too, or does the generator stop with no refund?
   - "A stream cut after five tokens now ends in an error event and a full refund" (and here: "a turn should end either in save ... or in cancel"). Is the partial reply stored anywhere, or lost?
   - "If Turn grew a second reason to change ... that part would leave it". How do I tell one reason to change from two, when the model call and the save are already both inside Turn?
5. MISCONCEPTION: that a deep module means one big class that holds everything. Or that small helpers are bad (the page says release_key stays, but the "wrong idea" box leans the other way).
6. FOLLOW: 3

## 5. Interfaces and dependency injection

1. LOST AT: main line, "What breaks the pattern is that the rules, Turn at step 10, sit in the wiring module itself, so nothing stops them using db.py or httpx directly." The paragraph first sets up an abstract picture (a core, ports, adapters, arrows pointing inward). It then describes the real app (main.py imports everything), then says the real app breaks the pattern, and then that this is fine. Holding the ideal and the deviation at once loses me. Next comes "This app's test seam for the model is configuration ..., not injection", which seems to contradict the section's own list: that list put "the model client is built once, from configuration" first among the seams under a heading about dependency injection.
2. UNEXPLAINED: "DSN" (defined); "Protocol" (Advanced only); "A4 on the Advanced tab"; "resilience" (in the figure caption, defined there); "the wiring module" (defined in a clause).
3. EXPLAIN BACK: A module's interface is everything a caller must know, including the errors it raises and its side effects. Dependency injection hands a piece of code its dependencies from outside, so a test can substitute them. The handler's seams are the model client built from MODEL_URL, the pool built from a DSN, and the current user as a FastAPI dependency that a test can override. A cut became a 500 because httpx raises RemoteProtocolError, which is not an OSError, so it passed every except. Fix A names httpx.TransportError, at the cost of also retrying and refunding misconfigurations; the deeper fix, translating errors inside ModelClient, is left alone because that code is shared.
4. QUESTIONS:
   - "This app's test seam for the model is configuration ..., not injection: Turn reads the one client from state["model"]." Then is reading a global built from an environment variable good or bad design? Should Turn receive the client as an argument instead?
   - "those misconfigurations are also retried and refunded as 'model unavailable', which can hide them." How would anyone notice a misconfiguration then: metrics, logs? (Not said.)
   - "The deeper fix would be for ModelClient to translate transport errors into ModelError itself". Is that the standard practice for any client library wrapper, and would it have prevented the bug?
5. MISCONCEPTION: that dependency injection is what let these tests swap the model. Here it was configuration: the page says so, but only after presenting it as a DI seam. Or that DI needs a framework such as Depends.
6. FOLLOW: 3

## 6. Code review

1. LOST AT: None.
2. UNEXPLAINED: "merged" (roughly known from lesson 3's required check); "model_retries" lab knob (named for the first time); "LOC" (defined in the quote, in an aside); "A12 on the Advanced tab".
3. EXPLAIN BACK: Code review is a second person reading a change, as a pull request, before it is merged. Google's bar is to approve once the change clearly improves code health, even if it is not perfect. Read the change as a whole first, then its most important part, then the rest, checking design, behaviour, complexity, tests, names and style. Label each comment as blocking, question, nit or praise. Fix A at step 10 is approved: small, one idea, with tests that fail without it. Google's median change is 24 lines with one reviewer.
4. QUESTIONS:
   - "Verdict: approve." Two questions are still open (retrying a cut, the free partial reply). Does approval wait for the answers? Is a question ever blocking?
   - "That is a product decision, not a code one: say it in the pull request so someone owns it." Who is that someone in a small team, and what if they say no?
   - "fewer than 25% of changes have more than one reviewer". When should a change get a second reviewer?
5. MISCONCEPTION: that the reviewer's job is to find every bug, or to hold out for perfect code.
6. FOLLOW: 5

## 7. Reviewing AI-written code

1. LOST AT: None.
2. UNEXPLAINED: "hallucinated packages" (clear from context); "METR", "DORA" (asides; names only).
3. EXPLAIN BACK: AI-written code is reviewed like any diff, with one question asked first: would each test fail if the change were reverted? An AI-style test for fix A, built on mocks and raising ConnectionResetError before the first token, passed both with and without the fix. That error is an OSError the old code already caught, and that path already refunded. The real test 11 failed before the fix and passed after. Beyond that, check error paths and other edges, check that every new package exists, and look for behaviour changes nobody decided.
4. QUESTIONS:
   - "The reviewer's check takes a minute: revert the fix, run the test, expect red." Can CI do this automatically, since mutation testing is mentioned as the general case?
   - "It is tidy, fast (0.10 s) and needs no database." Is a test like this worth keeping at all once it is fixed to raise the right error after the first token, or should it be deleted in favour of test 11?
   - "Do they exercise the real dependency, or a mock of what the author imagined?" What should I do when the real dependency is a paid model provider that cannot be cut on command?
5. MISCONCEPTION: that the problem is specific to AI. The page says it is a check for every test, but the section's framing points at assistants. Or that a test that passes after the fix proves the fix.
6. FOLLOW: 5

## Summary for later (with Still broken)

1. LOST AT: None.
2. UNEXPLAINED: None new.
3. EXPLAIN BACK: The summary restates the seven ideas with their numbers and answers the puzzle. Fix A was cheap at step 10 because the reply was read in one place and the refund was one call, while fix B was already one place. Ten steps held all 14 tests, with one decided change. A cut was a 500 because of the error list. The app itself still has its bugs, and the next question is load (lesson 5).
4. QUESTIONS:
   - "since step 9 the reply is read in one place ..., and since step 10 the refund is one call". The refund was already one call at step 6 (cancel_turn). Which of the two was decisive?
   - "the refactor's numbers were measured one request at a time". Could the refactor change behaviour under concurrency (lost updates, lesson 2) that one-at-a-time tests cannot see?
5. MISCONCEPTION: that "refund is one call" is what step 10 introduced. What it introduced is that the refund and the reading of the reply share one owner and one try.
6. FOLLOW: 5

## The three places most likely to make a newcomer give up

1. Section 4's fix A diff. Turn.events is shown for the first time as a flattened diff with hunk headers, so the reader must rebuild a function they have never seen to understand "the loop moves inside the try".
2. Section 5's ports-and-adapters paragraph. An abstract pattern, then the real app's figure, then "what breaks the pattern", then "configuration, not injection", which seems to undo the seam list that opened the section.
3. The opening run before section 1. The "Where we are" paragraphs, a results table whose arithmetic (+7 / −6 = one new, one changed, 5 moved) is not explained until section 4, and the charge mechanism with three endings and three test numbers, all before the first core idea. Closely followed by section 3's steps 9 and 10, the ones that matter, which are described in prose with no code.

## The single change that would help most

Show Turn at step 10 as a short commented skeleton, the way section 1 shows the step 0 handler: open, events with its try around R.call and the token loop after it, save, cancel, and the 12-line handler calling it. Put it at step 10 in section 3 or at the top of section 4. With it, step 10 becomes concrete, the fix A diff reads as "these five lines move up into the try", the step 0 / step 10 contrast is visible side by side, and section 5's point that Turn reads state["model"] instead of receiving it has something to point at.
