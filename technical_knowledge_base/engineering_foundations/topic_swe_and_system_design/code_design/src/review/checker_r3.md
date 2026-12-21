# Checker v3: explanations against the lesson

## Per section

**Opening, table, puzzle, setup.** Correct and complete. Numbers (+30/-6, +7/-6, 2 lines, 83 lines, two of four bugs in the handler) match. Nothing added. Skipped: the other two bugs live in auth.py and the model client (lesson 11 adds the deadline).

**App figure.** Correct.

**How the app charges.** Correct and complete: claim and spend together, three endings, 409 forever, "pays only for a reply they got". Skipped: tests 12/13 are the keyless case (the reader asks about it).

**1. Complexity.** Correct. Half-covered: the plumbing (17 lines, 8 runs) and the reply's two copies. The reader's misconception note is right: the lesson says the "5 places" is "why fix A costs 30 lines", but the cost comes from the refund missing on two failure paths (3 copies). The explanation keeps this straight; the lesson does not.

**2. Characterization tests.** Correct (5 checks, 5 working paths, 4 pinned bugs, real sockets, 2.9 s, bug tests stay green). Skipped: what tests 11-14 do, the v1/v2/v3 table.

**3. Refactoring.** Correct. "The file around the handler grew 84 to 156" paraphrases "the part of the file the steps touched". "Green after each except step 8" is right (red, then test 04 updated). Skipped: steps 2-7, 9, 10 individually; the rewrite's four failures.

**4. Deep modules.** Correct (Turn, open and events, 8 parameters, 66 lines, +7/-6, fix B 2 lines). Skipped: "a reply cut after its first token is the one way out that reaches neither; that is fix A". The explanation says "every turn should end in save or cancel" without that exception. Also skipped: the "more small functions" wrong idea.

**5. Interfaces and DI.** Correct (three seams, ports and adapters, RemoteProtocolError is a TransportError and not an OSError, translate-in-client is the deeper fix). Skipped: why the deeper fix is not made; the mock-everything wrong idea.

**6. Code review.** Correct. Skipped: why "better, not perfect".

**7. AI-written code.** Correct. Skipped: hallucinated-package figures, the mutation-testing link.

**Summary.** Correct. Skipped: the table's "three failure paths" reason, which differs from the "5 places" line.

No explanation contradicts the lesson. Nothing material was added.

## Where the lesson is probably unclear

1. **Section 1, "a cut connection is not one of them"**: the except list visibly contains ConnectionError. The reason (section 5) has no pointer. Highest priority.
2. **"5 places" vs "3 failure paths"**: two different counts given as the cause of the +30 lines (section 1 "So far", core ideas, summary table).
3. **Fixes table**: MODEL_ERRORS, "the import", "refund code in 3 copies" are used before introduced.
4. **Section 2, "Choosing the inputs"**: depends on section 3's rewrite, an unexplained double charge, the outbox, and "the rule above".
5. **Section 5, ports and adapters**: "wiring module" undefined until a figure caption; the sentence "what breaks the rule here is that the rules sit in the wiring module" is hard to parse. A verdict exists ("a fair trade at this size") but is not tied to step 10.
6. **Section 4's diff**: hunk headers unexplained, the except body that calls cancel is not shown, "the breaker's refusal" precedes the breaker's definition; R.call and R.BreakerOpen in the section 1 skeleton likewise.
7. **Step 2**: "+8/-3" yet the handler shrinks by 2; the new function sits outside the handler, unsaid.
8. Smaller: "read timeout" vs lesson 3's "deadline"; why test 11 is 200 and tests 12/13 are 500; the idempotency-key recall line.
