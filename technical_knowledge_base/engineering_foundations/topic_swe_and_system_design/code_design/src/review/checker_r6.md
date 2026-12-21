# Checker v6: explanations against lesson 4 (text_v6)


## Sections

**Where we are.** Correct, complete on the main points. Skipped: step 1 only adds tests, step 8 changes one answer; the token crash was fixed in lesson 3's own copies.

**How the app charges.** Correct. Skipped: the Idempotent-Replayed header, a keyless retry being charged again, tests 11 to 13 as evidence. Slip: "A cut reply ends in that third case" is said of all cuts, but tests 12 and 13 have no key row; the lesson says only "the same missing refund".

**1 Complexity.** Correct (14 lines in 5 runs, six concerns, radon 13 then 5, three failure points, none refunds a cut). Skipped: Ousterhout's three symptoms, plumbing's 17 lines in 8 runs, the "long function is bad" wrong idea.

**2 Characterization tests.** Correct. Skipped: what tests 11 to 14 pin (409 forever, 500 charged, empty reply stored), why real sockets, the table of four suites.

**3 Refactoring.** Numbers correct (83 to 12, 13 to 5, 84 to 156, 439, 401 vs 422). Inaccurate: "three more slips no test caught"; the lesson says two no test covers and one the suite masks (test 08 fails first). Skipped: the individual steps, the rewrite's four failures, "refactoring does not make code smaller".

**4 Deep modules.** Correct on Turn (2 methods, 8 parameters, 66 lines), fix A +7/-6, fix B. Overstated: "a turn ends either in save or in cancel" is stated as fact; the lesson says "should", and that two ways out reach neither until fix A. Skipped: the tests_v3 table (A fixes 11 to 13, 14 needs B, test 04 omitted at step 0), fix B's reliance on the client returning an empty first piece.

**5 Interfaces and DI.** Correct. Skipped: the error ancestry, the 500 for tests 12 and 13, the TransportError aside, why the 14 tests keep the real current_user.

**6 Code review.** Correct, complete on process and the four comments. Skipped: why "better, not perfect". Loose: "reviewed the same day" blends the 4-hour median with the one-business-day maximum.

**7 AI-written code.** Correct, complete on the central point. Skipped: "not AI-specific", the mutation-testing link, "illustration, not a measured sample".

**Summary.** Correct, but repeats the lesson's own "A cut was a 500". Skipped: "still broken" (app unchanged, lesson 5 next).


## Where the lesson itself is probably unclear

1. Section 1: "refunded at none of the three points" against "of which only one refunds" (and the summary's "only one refunded"). Point 1 refunds named errors but not a cut, and the lesson never says that in one sentence. Strongest finding; the reader flagged it too.
2. "A cut reply was a 500" (puzzle table, section 5, summary). Test 11's cut is a broken 200 stream, and test 12 is a 500 because it sits outside the try, not because of an except mismatch. Only test 13 fits the error-class story.
3. Step 10's skeleton uses prepend, Event, anext, whole_reply, sse and turn.replay before they are explained, and never says why the first event is read before choosing 503 or stream.
4. The key-ending paragraph: tests 12 and 13 have no key row, so "ends this way" is ambiguous.
5. Section 4 mixes the rule ("should end in save or cancel") with the post-fix state.
6. The 13 vs 14 test counts (test 04 at step 0) need section 2's table and step 8; the results table is hard to read alone.
7. Section 5 never says whether reading state["model"] counts as injection, nor why arrows point inward.
