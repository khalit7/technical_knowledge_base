# Lesson 15, fix list 1 (coldread_v1.md: section 3 at 3, the rest 4 or 5; expert_v1.md)
1. Section 3, the bill: one line per reply that adds up (expert_v1.md, question 1); what was already in the cache at the start and from where; the aside agrees; one sentence with the price from an empty cache; compare like with like. The caption's 16,000 beside 17,624.
2. Section 4: the mode of claude -p and the rule that asked in this run, named; three lists, six modes, a hook and two error rates are too much at once: the main line keeps what this one request met, the rest goes to a table or an aside.
3. Section 5: in the main line, one sentence: in these runs every command was allowed, so the rule on one tool did not cover it; did set-up 3 keep the deny rule? In principle only, no recipe.
4. Section 1: what Claude Code does by itself and what we added. Section 6: the numbers behind 33,504; "beside the main one". Section 7: which hook ran, other exit codes. Section 8: "server", "stations".
5. Lessons 4, 6 and 10 are live: link them (ids in common_lesson.txt). Wide code at iPad widths.
Length: at most 23 minutes.

## From the expert (expert_v1.md, in full there, with the five answers). Check each yourself before changing.
6. FIRST, error 1 (section 5, set-up 2): our hook replaced every command, so the rule could recognise none; the runs do not test what the page says. The claim is the documentation's: say so, here and in A1; what our runs do show is that the wall held. You may repeat set-up 2 WITHOUT the replacing hook only if model-written commands still run only in finch's sandbox; if that cannot be had, leave it at the documentation. Budget: at most 5 more calls, 1 dollar.
7. The bill: the expert's table (answer 1), with 9.7 cents from an empty cache (derived), like with like (16.5 against 5.1); point 5 (one hour only on a subscription; with an API key five minutes, other prices); list prices, not what a subscription pays: in the main line. "The same for everybody" is wrong.
8. Errors 2, 6, 7, 8 (section 4: the question came from OUR hook; Manual lets cat, ls, grep through; the mode of claude -p is Manual).
9. Section 7: say that the runs used our stop.py, and give the printed command a saved try of its own; without `|| exit 2` failing tests would stop nothing: this belongs in the main line.
10. Doubtful points: added runs named where they stand; what the 17,624 leave out; the classifier's date; a failed command may be retried outside the sandbox by default; subagents: attribute. SCOPE: Advanced B, section 3, bullet on Bash deny rules: principle only. check_controls.mjs: a clean saved run.
