# Checker v1: EXPLAIN BACK answers against the lesson (SWE lesson 4)

## Per section

**Opening: correct, complete enough.** Thesis, the two fixes, 30 lines against 2, fix B equal, and "copies, real app keeps the bugs" all match. Skipped: the four bugs are not listed in the answer, and "+30 in three places". Added nothing wrong.

**1 Complexity: correct, complete.** "The charge rule in five places" and "fix A must add the refund at the two paths that lack one" match. Skipped: the six concerns by name, ruff's flag, "the rewrite has the same number and four bugs". Nothing added that the lesson does not say.

**2 Characterization tests: correct, complete.** 5 + 5 + 4 grouping, over real sockets, bug tests stay green, fixes come later, and the "red tests cannot tell a known bug from a new one" reasoning all match. Skipped: the reason for sockets (in-process transport hides the cut), the test-04 change at step 8.

**3 Refactoring: correct, complete.** 83 to 12 lines, 13 to 5, 84 to 156 lines around it, and the step 8 401/422 decision all match. Imprecision: "ten steps ... all green after each, except step 8" is accurate only because step 8 ends at 14 of 14 after test 04 is updated. Skipped: the 439 lines, Scientist, the four rewrite failures.

**4 Deep modules: correct, partly incomplete.** Skipped: the one exit that reaches neither save nor cancel (a reply cut after the first token), which is what fix A closes; the table of which tests pass after each fix; Beck's quote. "Two methods and three fields" matches. Nothing added.

**5 Interfaces and DI: correct, partly incomplete.** Three seams, RemoteProtocolError not an OSError, the TransportError fix, and the deeper ModelClient fix all match. Skipped: the ports-and-adapters paragraph and the interview box.

**6 Code review: correct, complete.** Order, labels, "seven lines" and the 24-line median match. Skipped: the three "question" comments.

**7 AI-written code: correct, complete.** The mock test passes on both copies because ConnectionResetError is an OSError and the path already refunded; test 11 fails without the fix. All matches.

**Summary: correct.**

No statement in any explanation is wrong. No claim was added beyond the lesson.

## Where the lesson itself is probably unclear

1. **Idempotency key mechanism (opening, sections 1 and 2).** The reader never learns how a key is claimed, stored, replayed, released, or why a cut reply leaves a retry at 409 "forever". The one-clause gloss is all there is. The reader's suggested short paragraph is justified.
2. **MODEL_ERRORS at step 0 (section 1).** The lesson says the refund covers "the errors listed in MODEL_ERRORS" while describing step 0. The step 0 diff shows an inline tuple, and section 3 says step 3 creates the name. This is a real inconsistency in the lesson, not only a reader stumble.
3. **Section 2's broken sentence.** "...an absence no test here pins. the stub cuts ..." has a lowercase start and no "Test 11:" lead-in, and the three cut moments are not tied to tests 11, 12 and 13 in the main line.
4. **Section 5, ports and adapters.** "Imports point inward toward the rules" next to a figure where every import points away from main.py reads as a contradiction. DSN is unglossed just before it.
5. **Section 4, Turn's cohesion.** Turn also runs the model call and stores the reply, which looks like several concerns in one class by section 1's own test. The lesson says it holds "the charge", but not why the model call belongs there. Also "8 parameters between them" and "prepend" are unexplained.
6. **Section 6, retries.** "retry_on" and "when retries are switched on" use a concept not yet taught.
