# Lesson 7, polish list 7 (coldread_v7: every section 4 or 5; expert_v7: two wording errors). Last pass before publishing. CPU only.

## Errors
1. "Still running" (text_v7 lines 554, 626, 643): the world's extraction is PAUSED. "not tested here yet: the pool's extraction is paused"; line 626 likewise.
2. Section 2: "a page made of one sentence repeated scores like that sentence once" -> "scores almost like that sentence once: only the end mark and the word pairs across each join differ".
3. Section 2, step 3 and its aside: "the pushes add up exactly to the logit" contradicts step 5 (175.14 / 313 = 0.560) and the summary's (1/N) sum push_f. Say: "the logit is the mean of the pushes: their sum divided by N". Define the page vector before step 3 uses it (move the definition up or reorder).

## Clarity
4. Section 8, test 2: one sentence on why two "cannot tell" gaps give "not supported": the explanation predicts a clear win on the pick's own kind of text; neither pick shows one, and both point the wrong way. Say what the held-out texts were held out from. Test 1's "seeds far apart": a clause on why 3.2 spreads still counts (the pooled spread already includes that distance).
5. Best reading: "two other sets of positives" -> "Wikipedia positives, and our copy of DCLM's, lose too".
6. Section 3: the -0.14 clause: say it is partly by construction (pages high on only one score are in the set by design), so it does not mean "they disagree at the top". "2,959,602 words": say training words or vocabulary. Say whether both halves' classifiers use the same positives.
7. Section 5's third paragraph: shares in a 3-row mini table (pool, text, share kept: DCLM's own pool 10%; ours extracted 22%; ours WET 9.0%) with the one explanation and the one unknown under it; drop "an earlier version of this page".
8. Section 6's length table: say the middle rows are merged bands (or show the bands).
9. Aside "Would people agree with it?": rewrite the 30.2 parenthesis so section 1's best fastText at 30.2 and "over 31 for several fastText filters" reconcile in plain words (say which table each comes from).
10. Section 4: one "the Wikipedia classifier" too many.
11. Opening: "(WET text skips extraction)" -> a clause a newcomer can read; section 1: move the 0.00001 floor detail to an aside or after the definition.

## After
Rebuild; all checks (check_l7, checkpage fail=0, term order, ledger, check_times, privacy grep); header "plus M in closed asides"; do not grow past 27 min (trim elsewhere if needed). Write text_v8.txt. Report in under 120 words. Then the lead publishes.
