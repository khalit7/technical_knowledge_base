# Checker v5: lesson 4 against the reader's EXPLAIN BACK answers

No explanation states anything false. The gaps are omissions, plus a few places where the reader's confusion points at the lesson.

## Section by section

**Where we are.** Correct: the two fixes, +30/−6 against +7/−6, fix B at +2 in both. Skipped: "the most direct edit that works, with no restructuring", which is the basis of the +30 comparison. The reader raised it only as a question. Also skipped: the four-tests-fail-then-pass row, and that the token crash and the missing deadline are fixed elsewhere (lesson 11). Added: nothing.

**How the app charges.** Correct and complete: the claim and spend, the three endings, the rule. Slight blur: "a cut reply ends the third way" holds only with a key. The lesson itself says tests 12 and 13 had no key.

**1 Complexity.** Correct: six concerns, five runs, three failure points, radon 13, length is not the problem. Skipped: the plumbing's 8 runs and the Ousterhout/Parnas lineage (aside, fine). Added: nothing.

**2 Characterization tests.** Correct: groups 5/5/4, 2.9 s, the choosing rule, fixes come afterwards. Skipped: why tests 11 to 14 assert wrong answers on purpose (a red test would no longer say whether the known bug or a new one broke it), and the four test suites v1 to v3.

**3 Refactoring.** Correct: 83 to 12 lines, complexity 13 to 5, 84 to 156 lines around it, the step 8 reason, the rewrite failing 4 of 14. Skipped: steps 2 to 7, 9 and 10 individually (it names only the move types). The 4 failures are not listed. The "ten steps added or removed 439 lines" cost is missing. Wrong or loose: "three more slips no test saw". The lesson's own aside says the third slip (a replay charged) runs in the suite but is masked by test 08, so "no test covers" is loose in the lesson too.

**4 Deep modules.** Correct: Turn.open and Turn.events, save or cancel, the loop moving into the try, TransportError, fix B. Skipped: the arithmetic "1 new + 1 changed + 5 moved", which the reader flagged as unexplained earlier. Also skipped: that two exits reach neither save nor cancel, that whole_reply and sse need no refund of their own, that fix B's two lines sit inside the try after the first token, and the table showing test 14 still failing after fix A.

**5 Interfaces and DI.** Correct: the three seams, RemoteProtocolError is not an OSError, the cost of TransportError, the deeper fix deferred. **Skipped entirely: the ports-and-adapters paragraph** (core, ports, adapters, main.py as wiring module, "what breaks the pattern"), the mocks "wrong idea", and why the 14 tests keep the real current_user.

**6 Code review.** Correct: the Google bar, the reading order, the four labels, the verdict, the median of 24 lines. Skipped: the content of the four sample comments (retry question, free partial reply, nit); the reader paraphrases "one reviewer" from "fewer than 25% have more than one".

**7 AI-written code.** Correct and complete on the central point: the mocked test passes with and without the fix, ConnectionResetError is an OSError, and the path before the first token already refunded. Skipped: that revert-and-run is a one-mutant case of mutation testing, and the 5.2% / 21.7% package figures.

**Summary.** Correct. The reader noticed the lesson's "since step 10 the refund is one call" against step 6's cancel_turn.

## Where the lesson is probably unclear (judged from the explanations)

1. **What step 10 adds over steps 6 and 9.** Step 6 already made the refund one function, and step 9 already read the reply in one place. The summary says "since step 9 ... since step 10 the refund is one call". The reader's reading ("one owner and one try") is not stated plainly. This is the lesson's key claim.
2. **Turn.events is never shown whole before the diff.** The reader had to rebuild it from hunks. This is the same point as the reader's "single change".
3. **Section 5's ports-and-adapters paragraph.** The reader skipped it, and "configuration, not injection" seems to contradict the seam list that opened the section.
4. **The +7/−6 arithmetic** is used in the opening table and explained only in section 4.
5. **Why a stream cut cannot change the status.** "the 200 went out with the first token" is stated, but its consequence is not spelled out.
6. **Why the 100 ms deadline refunds but a cut does not.** The lesson never says that asyncio.TimeoutError is in the except list. The reader asked about it.
7. **Steps 9 and 10 have no code**, so the central design move is abstract.
8. **"No test covers" for the rewrite's third slip**, against the aside.
9. **What a retry without a key does** (tests 12 and 13), and what a retry gets back after a streamed reply. Both were raised as questions the lesson does not answer.
