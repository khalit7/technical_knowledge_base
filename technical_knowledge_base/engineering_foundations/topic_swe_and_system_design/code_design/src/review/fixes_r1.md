SWE lesson 4, fix list round 1 (lead, 2026-12-21). Inputs: l4/coldread_v1.md, l4/checker_v1.md, l4/expert_v1.md (read all three in full; this list is the order of work, not the whole content). Apply every item in place, rebuild, rerun every check, update src/README.md and reading_time.txt, write src/review/*_r1.md as before. Report under 300 words.

A. The charge and the idempotency key (cold read's top item; opening, s1, s2 at 3).
1. Early (the opening or the head of s1), one short paragraph plus a small state picture (a static diagram, split layout) of how the app charges a message, restated from lessons 1 and 2 in this app's own terms with a link to where lesson 2 teaches it: the client sends the key header; the first transaction claims the key and spends the credit; on success the reply is stored against the key so a retry replays it; on a handled failure the credit is refunded and the key released; a key claimed with neither a stored reply nor a release answers 409 "still in progress", which is why a cut reply locks it forever. Every later mention (the charge in 5 places, tests 08 to 11, "409 forever", fix A) then points back to it.

B. Errors (expert): fix each as the expert's file says.
2. Summary "Still broken": not "every number measured with one user at a time" (section 7 sends ten at once).
3. s3 step 8: "before its body is validated", not "before its body is looked at" (FastAPI 0.118 parses the body before dependencies; malformed JSON without a token still gets 422). Check the 401 against 422 discussion stays true.
4. s3 the rewrite: the slips no test covers are three, not one: the outbox, the dropped cache invalidation, and spending the credit before claiming the key (a replay or a 409 is charged; test 08 fails on its header check first, which hides it). Say so.
5. s1 radon 13 against ruff 14: use the expert's measurement (expert_l4/cc_probe.py; copy the script and its output into your src/ and cite it). Fix the main line's counting rule so it describes what radon counts (and, or, comprehensions; nested functions not counted), and say what ruff counts differently.
6. A13 pre-commit and A4 import-linter versions: date them as "as of <date read>" or update to the PyPI reading of 2026-12-21 (pre-commit 4.7.0, 2026-10-12; import-linter 2.18).
7. A4 "0.06 s": use the rerun's 0.05 s from inputs/llmcall.json, labelled rough.
8. s7 table and A14: the AI-style test ran on the copy with fixes A and B; label it so (it also passes on fix A alone: say that in one clause if useful).

C. Consistency.
9. MODEL_ERRORS at step 0 (s1): at step 0 the handler lists the errors inline (a tuple); the name arrives at step 3. Describe step 0 as it is.
10. Fix A's size: one count used everywhere (opening, s4, s6), with what is new and what moved stated the same way; the changed MODEL_ERRORS line counted once and named.
11. "Three of those bugs live in one 83-line function": the missing default deadline is set in the model client and policy defaults, not the handler. Reword truthfully.
12. "One class holds every line that ... releases": release_key() is module level; fix the claim or the code description.
13. Steps described as commits: they are files (step_00.py ...). Say "steps (one file each, as if each were a commit)" once, then keep it consistent.
14. Google's review guide: the reading order is in "Navigating a CL in review"; cite that page for the order.

D. Reader stops.
15. s2: fix the broken sentence ("...no test here pins. the stub cuts..."); tie the three cut moments to tests 11, 12 and 13 by number in the main line; say exactly what "stalls 0.3 s and sends nothing" does (hangs then closes with no token, or what it is).
16. s5 ports and adapters: the "imports point inward" sentence must match the figure. Either redraw so arrows show dependency direction toward the rules (Turn/domain) with main.py and adapters outside, or reword the sentence to what the figure shows; name which module is the "inside". Define DSN in a clause.
17. s4 Turn's cohesion: answer the reader's question in two sentences: why Turn holding the model call and the save is still one concern (one turn's lifecycle: everything that must happen together or be undone together), and where the line would be drawn if it grew. Explain "8 parameters" and "prepend" where first used.
18. Undefined before use: "deepen" (before s4 defines deep modules), "history" (s3 step 5), "the course's wiring pass" (say: the app itself keeps these bugs until a later lesson fixes them; name lesson 11 for the deadline), "world" (say "the app"), "breaker", "resilience", retries and retry_on in s6 (one clause each, with a link forward to the lesson that teaches them, or remove).
19. Reader's open questions worth one clause each: why fix A does not make ModelClient translate transport errors (the deeper fix, said as such, and why the lesson does not do it here: the client is shared world code; or do it on the copy if cheap); whether the one-go rewrite comparison is fair (its slips were planted to show the kinds a rewrite tends to have: say it plainly in the main line, not only in an aside); "revert the fix, run the test, expect red" as a one-mutant case of lesson 3's mutation testing (link); 401 against 422, which a team should pick and why (one sentence); how characterization inputs are chosen and when they are enough (one or two sentences: the outbox slip is the example of what they miss).

Hold the Reading length near 34 + 5: pay for A with cuts elsewhere if it grows past about 37.
