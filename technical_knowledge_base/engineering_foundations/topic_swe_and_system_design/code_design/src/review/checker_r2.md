# Checker v2: explanations vs lesson 4 (text_v2)

Overall: the EXPLAIN BACK answers are mostly correct. Nothing in them contradicts the lesson. The gaps are omissions, plus two places where the reader's complaints are right and the lesson is wrong.

## Per section

**Opening.** Correct: four bugs, two in the 83-line handler, A is +30/-6 with 3 refund copies against +7/-6 with 1 copy, B is 2 lines in both. Skipped: the four tests that fail then pass, and the list of what the learner will be able to do. Added: nothing.

**Figure ("The app as this lesson changes it").** Correct. Nothing added.

**Recall.** Correct on all three endings and the rule. Skipped: the Idempotent-Replayed header and the "no expiry" detail. Added: nothing.

**1 Complexity.** Correct (6 concerns, charge rule in 5 runs, 1 of 3 paths refunds, radon 13, "length is a symptom"). Skipped: step 10's complexity of 5, ruff's flag, McCabe 1976, and that the labels are by hand. Not an error.

**2 Characterization tests.** Correct on the groups 1-5, 6-10, 11-14, the "one per path plus each bug" rule, and keeping the bug tests green. Skipped: the outbox event that none of the 14 notices, the four test suites (v1 to v3), and the "write the tests for what it should do" wrong idea. The explanation says tests assert bugs must stay green but not why a mixed red/green suite is useless.

**3 Refactoring.** Correct on all ten steps, 83 to 12 lines, complexity 13 to 5, the one decided change, and the rewrite failing 4 tests with 3 unseen slips. Skipped: why FastAPI turns 422 into 401 (dependencies run before the body is validated), the GitHub Scientist example, the "fix bugs while you're in there" wrong idea, and that ruff stops flagging at step 5.

**4 Deep modules.** Correct on hiding, depth, Turn, save-or-cancel, and the fact that step 9's small functions did not help. Incomplete: it credits fix A to the token loop moving inside the try. The lesson says fix A is also the changed MODEL_ERRORS line and the import, and that this is the cause of the 500 (section 5). The reader skipped that link here. It also skipped Turn's 66 lines and 8 parameters and the 13-test versus 14-test table note.

**5 Interfaces and DI.** Correct on the three seams, errors as part of the interface, RemoteProtocolError not being an OSError, and fix A. Skipped: the chain of exception ancestors, the mock wrong idea, and the lesson-3 in-process stub that hid the cut. Its ports-and-adapters summary ("does not follow") is thin: it does not say which way the arrows should point.

**6 Code review.** Correct, including the four comment types and the four example comments. Skipped: the 36-changed-lines step 0 comparison, the SmartBear caveat, and the "better, not perfect" reason.

**7 AI code.** Correct on the AI-style test passing both before and after the fix, and on why. Skipped: the hallucinated-package figures, the Pichai quote and the METR/DORA aside.

**Summary.** Correct. The "A cut reply was a 500" row of the puzzle table is skipped.

## Reader's complaints that are right (lesson defects)

- Opening: "ten small tested steps that change its shape and nothing else" is false. Step 1 changes no code and step 8 changes behaviour.
- Opening: "a helper that holds the refund would already be the first of section 3's ten steps" is wrong. The refund helper is step 6 (cancel_turn); step 1 is pinning.

## Where the lesson is probably unclear (judged from the explanations)

1. **Section 1, "What that costs a change".** The reader never says why a whole reply has a "first token" moment; the explanation just says "three failure paths". The handler's control flow is not shown until section 6's closed aside. This is the weakest point. The same paragraph also carries forward references (step 3, section 5, test 13).
2. **Section 4 payoff.** The reader reproduces the +7/-6 figures but cannot say what the 5 moved lines are or what fix B's 2 lines are. The code is in a diff two sections later.
3. **Section 3, step 8.** The explanation drops the parsing-versus-validation-versus-dependency mechanism entirely and keeps only "401 before 422".
4. **Section 5, "inward/outward".** The explanation does not state the direction of the arrows. Section 5's ports-and-adapters passage is not understood as a picture.
5. **Section 7, "(It also passes on fix A alone.)".** The parenthesis is not picked up and its point is unclear. The table shows only "before" and "after A and B".
6. The "recall" of idempotency keys reads as new material, and the "test first" idiom is never defined.

## Not errors

The reader's explanations do not add facts that the lesson does not state. Their QUESTIONS are the reader's own and are not part of the explanation.
