# Checker v4: explain-backs against the lesson

## Per section

**Where we are.** Correct and complete for the main line. Skipped: fix B's +2 lines in both shapes appears only in the table; the four-test row is not mentioned. Added nothing. (The "four bugs" are stated correctly; only two are fixed, which it gets right.)

**How the app charges a message.** Correct and complete (claim, three endings, 409 forever, "pay only for a reply they got"). Skipped: the Idempotent-Replayed header and that the third ending is the one fix A targets is kept. Nothing added.

**1. Complexity, cohesion, coupling.** Correct. Skipped: the 14 / 5 / 17-line run counts for the charge, reply and plumbing; the retry wrapper wraps only the first call and why (no token sent twice); the fix at step 10 is moving the loop into the existing try; ruff vs radon. Added nothing.

**2. Characterization tests.** One error. Quote: "four of the bugs pinned as they are (the cut reply at three moments and the stall)". The lesson says tests 11 to 14 pin **two** of the opening's bugs (the cut reply, at three moments, and the stall), not four. Skipped: why real sockets; the table of four suites (tests_v1/v2/v3); the 06/07 example of choosing inputs; that tests 11 to 14 are not the opposite of regression tests.

**3. Refactoring.** Correct. Skipped: the individual steps 1 to 7, 9, 10 (only step 8 is explained); the 439-line cost; the specific four failures of the rewrite and its three untested slips by name; the "wrong idea" about fixing bugs in passing. Added nothing.

**4. Deep modules.** Correct (8 parameters, 66 lines, save or cancel, +7/-6, fix B). Skipped: the breakdown of +7/-6 (one import, one changed, five moved); the step 0 vs step 10 table; "is that one concern?" (when a part leaves Turn); the small-functions "wrong idea". Added nothing.

**5. Interfaces and DI.** Correct on seams, ports and adapters, and the error contract. Skipped: the RemoteProtocolError ancestry chain, why the deeper fix (ModelClient translating) is not made here (shared course code), the mock "wrong idea". Added nothing.

**6. Code review.** Correct. Skipped: the praise and nit comments, the 100/1000-line and SmartBear figures, and the step 0 comparison (three refund blocks). Added nothing.

**7. Reviewing AI code.** Correct. Skipped: the mutation-testing link, 0.10 s speed, the hallucinated-package figures (5.2% / 21.7%), the Pichai quote.

**Summary.** Explanation raises step 9 vs step 10 for "tokens read in one place"; see below.

## Where the lesson itself is probably unclear

1. **Section 4 vs section 1, "the one way out".** "A reply cut after its first token is the one way out that reaches neither; that is fix A." Section 1 says a cut before the first token is also charged (test 13), via the missing error class. Two gaps exist (wrong error type, loop outside the try); the sentence names one.
2. **Section 2 table, "Tests 11 to 14 expect 503".** Test 11's 200 has already gone out, so it cannot expect 503 (section 4 says an error event). The reader flagged this independently.
3. **Section 1's paragraph after the skeleton** overloads: retry rule, three failure points, exception hierarchy, tests 11 and 13, and forward names (Turn.events, MODEL_ERRORS). The reader's suggested table of the three failure points would fix this and items 1 and 2.
4. **Section 5, ports and adapters.** No concrete port, and no link from "core imports nothing" to how the core reaches the database (injection).
5. **"Section 3's rewrite ... with four bugs"** (section 1) collides with the app's four bugs; the rewrite fails four tests.
6. **Step 9 vs step 10** as the cause of cheap fix A; the summary credits Turn.events (one place to read tokens) to step 10.
7. **"Intended? Yes can be right"** (section 6) reads as a typo.
8. Minor: "84 lines" for the touched part of the file vs the handler's 83; the "13 of 13" counts in the section 4 table beside 14 tests.
