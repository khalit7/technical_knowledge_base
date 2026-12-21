# Cold read, lesson 4 (text_v6): a newcomer's read

The reader: an ML engineer who knows only the summaries of lessons 0 to 3 (swe0 to swe3).

## Where we are

1. LOST AT: None in the main line. The first place I hesitate is the table cell "+7 / −6: one new line, one changed, 5 moved (section 4 shows them)". 1 + 1 + 5 is 7, but where does −6 come from? The page says section 4 will show it, so I can wait. In the setup aside: none.
2. UNEXPLAINED: "5 moved" (how a moved line counts in +/−, held back until section 4); "fixed in lesson 3's own copies" (which copies? my lesson 3 summary does not mention copies); "step 6", "step 8 changes one answer on purpose" (forward references, flagged as such). In the aside: "the app's schema", "1 GiB", "relative imports made absolute" (Python, fine), "radon 6.0.1 (section 1)".
3. EXPLAIN BACK: Lesson 3 found four bugs. The token check crashes on some headers (in auth.py). A cut reply is charged and never stored. The model call has no default deadline. A stalled model gets an empty reply stored and charged. Two of them, the cut reply and the empty reply, live in the 83-line send handler. The lesson makes the same two fixes, test first, on the handler as it is (step 0) and after ten small tested steps (step 10). Fix A (refund a cut reply and release its key) costs +30 / −6 with 3 refund copies at step 0, against +7 / −6 with one copy at step 10. Fix B costs +2 lines in both. The question is why shape matters for one fix and not the other, and how to change shape safely.
4. QUESTIONS:
   - "the step 0 fix follows one rule: the most direct edit that works, with no restructuring": is that comparison fair? A careful engineer might add a helper at step 0 and pay far less than +30. The page admits "a version with such a helper was not measured", so how much of the gap is design and how much is a deliberately naive fix?
   - "the missing deadline is a default of the model client (it sets no read timeout ...; lesson 3's deadline caps the whole call)": are a read timeout and a deadline two different fixes for the same bug, and which one does lesson 11 add?
   - "How much a fix costs depends less on the bug than on the shape of the code around it": is that always true, or only for bugs whose fix repeats in several places? Fix B already suggests the latter.
5. MISCONCEPTION: that the ten steps were done to make fix A cheap, so refactoring pays back on the very next fix. The page later says one fix is not the payoff, but this opening table invites that reading.
6. FOLLOW: 4

## How the app charges a message

1. LOST AT (main line): "tests 12 and 13 cut a whole reply and a stream before its first token, sent without a key, and show the same missing refund." The third ending is defined by the key's row ("the row stays claimed with no response"). A request without a key has no row, so does it "end this way" or not? I have to guess that "this way" means only "no refund" for 12 and 13. Also missing: why a cut lands in "neither" and not in "the model call fails in a way the handler handles". That reason comes only in section 1.
2. UNEXPLAINED: "lesson 2, section 1 introduced the key". My lesson 2 summary never mentions idempotency keys, so this is new to me, though the page explains it here. "claims the key"; "(header Idempotent-Replayed)", which reads as if the header were about streaming rather than about the replay; "fails in a way the handler handles" (which ways? section 1); figure: "Red: the ending no code path is written for".
3. EXPLAIN BACK: A client may send an Idempotency-Key header so that a message sent twice is carried out once. The first transaction claims the key (inserts a row with no response yet) and spends the credit, both or neither. Then one of three things happens. If the reply is saved, it is stored in the row, and a retry with the same key gets it back without a second charge. If the model call fails in a handled way, the credit is refunded and the row deleted, so a retry runs fresh. In any other case the row stays claimed forever and every retry gets 409, because the handler cannot tell a live request from a dead one. A cut reply ends in that third case, which breaks the rule "the user pays only for a reply they got"; fix A is about it.
4. QUESTIONS:
   - "The row has no expiry in this app, so that is forever.": why not give the row an expiry or an owner and heartbeat? Is that a later lesson, or does fix A make it unnecessary?
   - "The handler cannot tell a request still running from one that died ..., so it refuses rather than risk carrying out the message twice.": what does carrying out the message twice cost here, a second credit or a second model call? Why is 409 forever better than that?
   - "A retry sent without a key is a new message and is charged again": does the real client always send a key, or is double charging on retry the normal case?
5. MISCONCEPTION: that the idempotency key is what loses the money, so a cut reply sent without a key would be fine. Tests 12 and 13 show it is not, but the box is about the row.
6. FOLLOW: 4

## 1 Complexity, cohesion and coupling

1. LOST AT (main line): in the failure-point table, "No: wrong error type. httpx raises its own RemoteProtocolError, which is not in the except list (below), while asyncio.TimeoutError, which a deadline raises, is: that is why test 10's deadline is refunded". Test 10 does not exist for me yet (section 2 introduces it), and the error classes are explained only in the closed aside below. A second stop comes in "So far": "fix A must reach 3 failure points, of which only one refunds". Two paragraphs earlier the page said "today a cut is refunded at none of the three points". I have to work out for myself that point 1 refunds some errors (a model error, a deadline) but not a cut. As written, "none" and "only one" read as a contradiction.
2. UNEXPLAINED: "the stored response inside the save" (the save appears in the figure's list before the skeleton shows it); "test 10"; "the 14 tests" ("fails 4 of the 14 tests": the main line has not introduced 14 tests yet); "httpx" and "RemoteProtocolError" (httpx is defined only in the aside; I know the name from lesson 1); "failure point 2", "failure point 3" (point 1 is never marked; I infer it is the R.call); "ruff ... flags it too: below" (only in an aside); "body.stream"; "async def events(): ... yield" inside the handler (a nested async generator; I know Python, but not that a StreamingResponse consumes one); "outbox event" (a clause plus "lesson 8"; fine); "R.BreakerOpen" (explained in a comment). In the asides: "C901", "A13 on the Advanced tab".
3. EXPLAIN BACK: Complexity is whatever about code's structure makes it hard to understand and change. It shows as change amplification, cognitive load and unknown unknowns. Cohesion is how much a module's lines serve one purpose; coupling is how much one module depends on another's insides. The send handler's 83 lines mix six concerns. The charge rule is spread over 14 lines in 5 runs, the reply is written twice (whole and streamed), and plumbing is threaded through everything. A reply can be cut at three points. None of the three refunds a cut: the first misses because of the error type, the other two because they sit outside the try. So fix A must touch three places at step 0. Cyclomatic complexity (radon: 13, then 5 after the steps) points at a function worth reading but cannot judge its structure.
4. QUESTIONS:
   - "retrying is safe only before the first token is sent": why exactly? Because the user would see the tokens twice, or because the charge would be wrong? The reason is not given.
   - "Part way through a whole reply: 500" against "Part way through a stream, after the 200": why does the same cut give a 500 in one case and a broken 200 stream in the other? Answered only in section 2.
   - "Aim for high cohesion and low coupling.": how do I measure either? The page measures concerns by hand-labelling lines ("you can disagree with any of them"). Is there a tool, or is it always judgement?
5. MISCONCEPTION: that the step 0 handler has no refund at all, from "refunded at none of the three points". Or the opposite, from "only one refunds": that point 1 already refunds a cut before the first token.
6. FOLLOW: 3

## 2 Characterization tests

1. LOST AT: None in the main line. "Test 14: the stub waits 0.3 s and then ends its reply cleanly with no token at all" is clear. In the aside: none.
2. UNEXPLAINED: "a final done event" (lesson 1 taught SSE as `data:` lines; named events are new); "steps 7 and 9 move the code of both branches" (a forward reference, acceptable); "the missing default deadline is an absence no test here pins" (why can it not be pinned?); in the table: "tests_v2", "tests_v3" (explained in the same table); "10 integration" (my lesson 3 summary gave only the unit count).
3. EXPLAIN BACK: A characterization test records what the code does now, bugs included, and asserts exactly that. A set of them makes any change in behaviour turn a test red. The 14 tests talk to the handler copy over a real socket, with Postgres in a container and the model stub, in about 2.9 s. They cover the checks before the charge (01 to 05), the working paths (06 to 10) and the four pinned bug cases (11 to 13 for the cut reply at three moments, 14 for the stall). They are enough when every branch you are about to move runs in at least one of them, and even then they catch only what some test asserts. During a refactoring they must stay green; the fixes come afterwards, with tests 11 to 14 rewritten to state the wanted behaviour.
4. QUESTIONS:
   - "the missing default deadline is an absence no test here pins": why not? A test could send a message to a stub that never answers and assert that it hangs (or times out at the client).
   - "they are enough when every branch you are about to move runs in at least one of them": how do I know which branches run? Is this lesson 3's coverage, and is branch coverage the tool for it?
   - "a retry gets 409 'still in progress' forever": how does a test assert "forever"? Does it retry once, or several times after a wait?
5. MISCONCEPTION: that a characterization test is a permanent test that keeps asserting the bug. The page says it is rewritten when the fix lands, but a reader may think characterization and regression tests are two separate suites kept side by side.
6. FOLLOW: 4

## 3 Refactoring

1. LOST AT (main line): in the step 10 skeleton, `return await whole_reply(turn, prepend(first, events))` and `return StreamingResponse(sse(turn, prepend(first, events)))`. At this point "whole_reply", "sse", "prepend", "Event", `anext` and the reason for reading the first event before choosing the response are all unexplained. prepend is explained only in section 4's figure caption, and Event only in section 4's reading notes. Before that, Step 9's "the try that refunds is still in the handler, so fix A here would still be more than one move" asks me to see why without showing step 9's code.
2. UNEXPLAINED: "Fowler's catalogue"; "a Turn (one message and its reply, from the charge to the end)" (a "small record" at step 5, a class at step 10: the same thing or not?); "ruff stops flagging it" (ruff's limit of 10 is only in section 1's aside); "+8 / −3 lines in the file"; in the skeleton: `async def open(cls, ...)` (cls without a classmethod decorator shown), "Event", "anext", "prepend", "whole_reply", "sse", "turn.replay", "first.kind"; "tests_v2"; "probe" and "src/lab/probes/" (in an aside); "merge commits" (merge is not defined anywhere I know); "Scientist".
3. EXPLAIN BACK: Refactoring changes the structure of code without changing what it does. It is done in small named moves (Extract Function, Move Function, a rename, a named constant), each followed by the tests, so a red test points at the last few lines. Ten steps took the handler from 83 lines and complexity 13 to 12 lines and complexity 5. The surrounding code grew from 84 to 156 lines, and the steps touched 439 lines in all. Step 8 changed behaviour (no token plus empty content became 401 instead of 422) because FastAPI runs dependencies before validating the body. That change was decided and its test updated on its own. A rewrite straight into step 10's shape had the same numbers but failed 4 of the 14 tests, with three more slips no test caught.
4. QUESTIONS:
   - "if first.kind == "error" or not body.stream:": why does the handler pull the first event out of the generator and then put it back with prepend? I can guess from section 2 (the status line goes out before the body, so an error must be known before streaming starts to become a 503), but the page does not say so here.
   - "Step 10: one Turn owns the credit, the key and the reply.": why are steps 9 and 10 still refactorings when step 10 is described as a design decision ("one class")? Is any structure change a refactoring as long as the tests stay green?
   - "the ten steps added or removed 439 lines in all, each one read and tested": in a real team, would those ten steps be ten pull requests, each reviewed? Is that affordable, or does it make refactoring rare?
5. MISCONCEPTION: that refactoring makes code shorter. The page warns against it, but "83 lines to 12" is the headline number. A second risk: that a refactor which changes a status code is acceptable as long as the test is updated, whereas the page's point is that it is a decision, not part of the refactor.
6. FOLLOW: 3

## 4 Deep modules and information hiding

1. LOST AT (main line): the results table, "Tests 11 to 14 stating the fixed behaviour (each cell: which of the four pass; "13 of 13" counts the 13 tests both shapes run)", and its note about test 04. I have to go back to step 8 and to the test-suite table in section 2 to see why step 0 runs 13 tests and step 10 runs 14. The diff and the +7 / −6 arithmetic are now explained ("each counted as added and as removed") and follow well.
2. UNEXPLAINED: "8 parameters" and "66 lines" (counted, fine); "M.MODEL_CALLS" (explained); "self.timer.parts["model"]", "t_model" (diff context lines); "ModelError" (defined only in section 5 as what ModelClient promises); "A3 on the Advanced tab"; "information leakage" (defined in the box); in the figure: "prepend (which puts the already-read first event back in front of the rest)" (useful, but arrives a section late).
3. EXPLAIN BACK: Information hiding means each module hides one design decision likely to change, so changing it touches only that module. A deep module hides a lot behind a small interface. Here the decision is the charge rule. Turn is the only code that spends, refunds, claims or releases for a message. Callers use two methods with 8 parameters, while 66 lines sit behind them, so a turn ends either in save or in cancel. Fix A moves the five lines of the token loop into the try whose except already calls cancel, and adds httpx.TransportError to MODEL_ERRORS: +7 / −6. Fix B is two lines inside the try in both shapes, because "no first token" was already one place. A scattered rule made fix A expensive; a rule already in one place cost the same either way.
4. QUESTIONS:
   - "The five lines of the token loop in section 3's skeleton move up into the try": once the loop is inside the try, a cut after five tokens refunds in full. Is that what "the user pays only for a reply they got" means, when they got half a reply? Section 6 raises this, but it is the fix's main consequence.
   - "Deep does not mean big": how do I tell a deep module from a "god class" that does everything? The aside's test ("a second reason to change") helps, but how do I spot that reason in practice?
   - "They rely on the model client returning an empty first piece when the model sends nothing": that is part of the client's contract. Is it written down anywhere? If the client changed to raise instead, would fix B silently become dead code? (Section 5's "errors are part of the interface" makes this natural to ask.)
5. MISCONCEPTION: that the cure for a scattered rule is to put everything into one class. The page calls Turn deep for its small interface, but a reader may leave with "fewer, bigger pieces" as the rule.
6. FOLLOW: 4

## 5 Interfaces and dependency injection

1. LOST AT (main line): "Turn gets no client passed in, it reads state["model"] (section 3's skeleton). This lesson's tests use configuration: MODEL_URL points at the stub on a local socket." The definition just given says dependency injection means receiving dependencies "from outside instead of building them itself". Is reading a client from app state, built from an environment variable, injection or not? The page calls it a seam but never says whether it counts as DI. I have to guess. Second stop: "Picture the core in the middle with every import arrow pointing toward it." Why the arrows should point inward, rather than which way they point, is left for the reader to infer.
2. UNEXPLAINED: "MODEL_URL" and "its environment" (environment variables; plausible for me, but not taught); "app.state.model_transport"; "the wiring module (below)" (defined a paragraph later); "Authorization header" (I know access tokens from lesson 0, not the header's name); "ProtocolError, TransportError, RequestError and HTTPError" (named, not explained, apart from TransportError in the aside); "A4 on the Advanced tab", "lesson 3, A4 there"; "adapters" (defined); "port" (defined).
3. EXPLAIN BACK: A module's interface is everything a caller must know: names, parameters, results, and also the errors it raises and its side effects. Dependency injection hands a piece of code its dependencies from outside, so a test can swap them. The handler has three seams: the model client built from configuration (MODEL_URL pointed at the stub), the database pool built from a DSN, and the current user as a FastAPI dependency, which a test can override. Ports and adapters is the same idea for a whole service: the core defines the interfaces it needs and imports no technology. This app does not do that (the rules sit in main.py, which imports everything), a fair trade at this size. A cut was a 500 because httpx raises RemoteProtocolError, which is not an OSError, so naming httpx.TransportError is half of fix A.
4. QUESTIONS:
   - "The deeper fix would be for ModelClient to translate transport errors into ModelError itself" (aside): if that is the right fix, is fix A's widened list a workaround that leaks httpx into the handler, the very coupling section 1 warned about?
   - "A second model provider, or a test that needs no server at all, would change it": at what point do I add a port? Is "a second implementation exists" the rule?
   - "the 14 tests here keep the real one, because tests 01 and 04 are about it": would overriding current_user in the other 12 tests make them faster or simpler, and why was that not done?
5. MISCONCEPTION: that dependency injection requires a framework (FastAPI's Depends), or that reading global state set up from configuration is the same thing as injection.
6. FOLLOW: 3

## 6 Code review

1. LOST AT: None in the main line. In the asides: none.
2. UNEXPLAINED: "merged into the shared code" (merge and branches not defined); "the guide's Navigating a CL in review" and "What to look for list" (named; their content is given only in brief: design, behaviour, complexity, tests, names and style); "the lab knob model_retries"; "LOC" (in the aside, glossed by context); "the Review lab tab", "A12 on the Advanced tab".
3. EXPLAIN BACK: Code review is a second person reading a change, arriving as a pull request (a diff), before it is merged. Google's bar is to approve once a change definitely improves code health, even if it is not perfect. Read the whole change first, then its most important part, then the rest, looking at design, behaviour, complexity, tests, then names and style. Label each comment blocking, question, nit or praise. On fix A at step 10 the reviewer praises the tests that fail without the fix, asks whether making a pre-token cut retryable is intended, asks that the free partial reply be owned as a product decision, notes a nit, and approves. Small changes reviewed the same day are the norm (Google's median: 24 lines, one reviewer).
4. QUESTIONS:
   - "nit The error text names the exception class ... a follow-up, not a reason to block.": why is naming the exception class a problem at all? Leaking internals to users? The reason is not given.
   - "A good question is one the diff cannot answer.": what happens if the author answers "not intended"? Who decides, and does the pull request then go back to the start?
   - "fewer than 25% of changes have more than one reviewer": is one reviewer enough for something like the charge rule, which handles money?
5. MISCONCEPTION: that review mainly catches bugs. This section's example is mostly about intent and product decisions, but a newcomer may think the reviewer's job is to re-run the tests in their head.
6. FOLLOW: 5

## 7 Reviewing AI-written code

1. LOST AT: None in the main line. In the asides: none.
2. UNEXPLAINED: "ConnectionResetError" (its being an OSError is explained in the same paragraph); "revert the fix" (how in practice, with git? I can guess); "USENIX Security", "METR", "DORA" (named sources, harmless); "the Review lab's diff 7" (in the aside, explained).
3. EXPLAIN BACK: An AI-written change is reviewed like any diff, with one question asked first and harder: would this test fail if the fix were reverted? An AI-style test for fix A builds a Turn by hand, mocks the model client and cancel, raises ConnectionResetError before the first token, and asserts that cancel was called. It passes with and without the fix, because that error is an OSError the handler already caught, and the cut it simulates comes on the one path that already refunded. The real test 11 fails without the fix. Also check the edges assistants handle worst, that every new package exists (assistants invent names and attackers register them), and any behaviour change nobody decided.
4. QUESTIONS:
   - "The AI-style test passes on the code without the fix, so it tests nothing the fix changed.": is it still worth keeping as a fast unit test of the pre-token path, or should a reviewer ask for it to be deleted?
   - "The edges assistants handle worst: error paths, retries, empty inputs, cut connections, concurrency.": is this list measured or a rule of thumb? No source is given, unlike the package numbers.
   - "the problem here is not AI-specific": then what, if anything, should a reviewer do differently for an assistant's diff than for a colleague's, beyond the package check?
5. MISCONCEPTION: that a mock-based test is bad in itself. The page's point is narrower: a test must fail without the change, and this one mocked the real failure away.
6. FOLLOW: 5

## Summary for later

1. LOST AT: None. The puzzle table's "only one refunded" brings back the "none / only one" tension from section 1, but by now I can resolve it.
2. UNEXPLAINED: "TransportErrors" (the plural for a family of classes, fine); "lesson 5, Latency and queueing" (forward).
3. EXPLAIN BACK: Good design makes the next change cheap. The handler's charge rule was written in five places, and fix A had to reach three failure points, so it cost +30 / −6. Characterization tests pinned today's behaviour, and ten named, tested refactoring steps moved the rule into one deep class, Turn, where fix A cost +7 / −6. Fix B, already in one place, cost 2 lines both ways. A cut was a 500 because the error list named OSError and httpx's errors are not OSErrors. Review reads a diff whole first and labels its comments, and every test in a diff, an AI's above all, must fail when the change is reverted.
4. QUESTIONS:
   - "the refactor's numbers were measured one request at a time": do any of the ten steps change performance (an extra function call, an extra object per message)? Is that ever a reason not to refactor?
   - "this lesson fixed copies of its handler, so the app the next lessons run still has all four bugs": why not apply the fixes to the real app now that they are written and tested?
5. MISCONCEPTION: that the course's app now has the fixes. The page says it does not, but the whole lesson builds and measures them.
6. FOLLOW: 5

## The three places most likely to make a newcomer give up

1. Section 1's table of the three failure points and the paragraphs around it. "Refunded at none of the three points" against "of which only one refunds", a forward reference to test 10, and error classes (RemoteProtocolError, TransportError, OSError) explained only in a closed aside. This is the heart of the puzzle, and the reader has to assemble it from three places.
2. Section 3's step 10 skeleton. Event, prepend, anext, whole_reply, sse, turn.replay and the "read the first event, then choose 503 or a stream" logic are all used before any of them is explained (prepend and Event only in section 4). Step 9's "would still be more than one move" asks for a judgement without the code.
3. Section 5's account of the seams. The DI definition says "handed in from outside", the model client is read from app state built from an environment variable, and the page never says whether that counts. Ports and adapters is then described by arrow directions without the reason for the direction.

## The single change that would help most

In section 1, say in one plain sentence (in the table's lead-in, and the same words in "So far" and the summary): "Only failure point 1 has a refund, and it refunds the errors it names (a model error, a deadline) but not a cut, whose httpx error is not in its list; points 2 and 3 have no refund at all because they sit after the try." Then move the one-line reason RemoteProtocolError is not an OSError from the aside into that table. That removes the apparent contradiction and gives the newcomer the whole mechanism of fix A before the lesson starts reshaping the code.
