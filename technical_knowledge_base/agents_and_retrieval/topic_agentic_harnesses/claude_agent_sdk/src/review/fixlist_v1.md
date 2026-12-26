# Lesson 16, fix list 1 (coldread_v1.md: sections 4 and 5 at 3, others 4 or 5; expert_v1.md to be added)
1. Sections 4 and 5: ONE order of decision for a call, once, in section 4, agreeing with the advice; what each mode does at its place; one call (Edit on money.py) walked through it three times (program B, acceptEdits, allowed_tools plus dontAsk). Section 5 adds only hook and callback to the SAME picture, each with a few lines of code, and marks the measured exception. The exercise answer agrees with the advice.
2. Section 1: before the code, one sentence each on what is imported from finch and on the three SDK names that come early ("explained in section 2 / 3"); fewer new names at once: the 15 lines first in their shortest form.
3. Section 6: one rule for the count with its reason; finch's "30 calls" in the same unit.
4. Section 8: the two saved things apart, which one answers lesson 14, and the limits of the answer (one version, not promised, an early kill) in the main line, not in small print.
5. Section 7: where "[exit code 0]" comes from; limits per question or together; could the agent change the tests (lesson 10)?
6. Section 2: why "server". Summary: "all but my own tools, which run in my program".

## From the expert (expert_v1.md, in full there, with the order, the walked call and all answers). Check each yourself before changing.
7. The ONE order of answer (a) (steps 0 to 6, dontAsk at step 6) replaces section 4's figure and section 5's list; the walked call in four rows as given there. "Everything not on the list is refused" is wrong: calls that need no approval still run (reads in the folder, read-only commands): to remove a tool, leave it out of `tools`.
8. Errors 3 to 6: the mode; "success" (a failed request also gives success with is_error true; money1 and money2 ended with a reply and report the budget): the rule is "read is_error, then check the work"; section 8: "so the answer is yes" is too strong: the note answers lesson 14, but an early kill loses the conversation, and a new run may send again; section 5's measured case explained: step 0 is the tool's own check, before the hook. One sentence: a hook hears every call that passes the tool's own check, not every call that the model writes.
9. (b): teach only "max_turns counts replies"; leave num_turns to a closed box. (c): limits start again with each question, the budget runs over all; a check runs with a fresh copy of the tests. (e): the "server" sentence. Doubtful: program A also sends the SDK's one sentence.
10. Defence only: modes and rules are described as the documentation does, no recipe round a rule.
Length: at most 24 minutes.
