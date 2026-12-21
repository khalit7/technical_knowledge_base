SWE lesson 4, fix list round 2 (lead, 2026-12-21). Inputs: l4/coldread_v2.md, l4/checker_v2.md, l4/expert_v2.md (read all three). Apply in place, rebuild, rerun every check, update src/README.md, reading_time.txt and src/review/*_r2.md. Report under 300 words.

A. The handler's shape first (cold read's single change; s1, s3, s4 at 3).
1. Early in section 1, before "What that costs a change", show the step 0 handler's skeleton as a short code block (8 to 12 lines, real names, comments for elided parts): claim and spend; the try around fetching the first token whose except refunds and releases; the whole-reply branch and the stream branch (say in one sentence why a whole reply also fetches a first token first); the save. Then one sentence: the refund covers only that try. Use it to explain the three failure points, why fix A at step 0 needs more refund copies, and (forward) why at step 10 the fix is moving five lines. Pay for it by trimming section 1's forward references (to section 5 and test 13) and the retry mention there.
2. Section 4's payoff shown, not claimed: put the fix A diff at step 10 (the 5 moved lines, the one new line, the changed MODEL_ERRORS line and its import) in the main line, small, and fix B's two lines beside it. Spell out the arithmetic once: +7 / -6 = 1 new + 1 changed + 5 moved. Move the closed aside's duplicate out. Section 6 can then refer back instead of re-showing.
3. Section 4's test table: compare like with like (both on the same 14 tests, or say why step 0 has 13 there).

B. Errors.
4. Opening: "ten small tested steps that change its shape and nothing else" is false: step 1 only pins the tests and step 8 changes behaviour on purpose (401 before 422). Say so in the sentence.
5. Opening: the refund helper is step 6 (cancel_turn), not the first step. Fix.
6. Expert: test 11 alone sends an Idempotency-Key and checks the 409; tests 12 and 13 send none. Fix the charge recall ("a cut reply ends this way: test 11; tests 12 and 13 show the same missing refund without a key") and section 1 ("charged (test 13); with a key it would also stay claimed, as test 11 shows").
7. Section 6: "36 changed lines" for the step 0 fix: say +30 / -6 as everywhere else, or say the unit (36 = 30 + 6).

C. Clarity.
8. Section 3 step 8: one or two sentences drawing the difference lesson 1 did not: parsing turns bytes into JSON (a malformed body fails here, 422, before anything else); validating checks the JSON against the model's fields, which FastAPI does after dependencies such as the token check run; so a well-formed body with a missing field and no token now gets 401. Move step 8's first mention after section 2's table if it is referred to before (or forward-link it plainly).
9. Section 5 ports and adapters (expert: coherent, tighten): say the figure draws the app's main.py, which holds the step 0 handler, and that Turn lives in the lab's step 10 copy; "every arrow from main.py points outward" (two arrows, cache to metrics and resilience to metrics, do not start at main); add a clause that the wiring module imports everything in this pattern anyway; what breaks the rule here is that the rules sit in that same module. Tie "inward" and "outward" to the figure (the rules drawn at the centre, an arrow drawn toward them).
10. "Choosing the inputs": use the credit-spent-before-the-key-claim slip as the example of what branch coverage misses (its branches all run; test 08 checks the header first); say the outbox gap is a branch that never ran (the rule not met).
11. The "Recall" heading: lesson 2's summary does not cover keys in this detail: call the section "How the app charges a message" with "(lesson 2 introduced the key; here is this app's version)" so it reads as teaching, not recall.
12. Define "test first" at first use (write the failing test, see it fail, then fix).
13. Section 7: replace the bare "(It also passes on fix A alone.)" with a clause saying why it matters (the label was about which copy; the result is the same), or cut it.
14. Section 7: "often" about AI-style tests passing on the bug: the cases are staged; say it is an illustration and cite the source if one supports "often".

Hold the Reading near 37 + 7; item 1 and 2 may push it to about 39: pay with cuts in section 1's and section 6's repetitions.
