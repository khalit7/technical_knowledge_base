# Lesson 2: plan, written before the runs (2026-12-25)
Model: Qwen3.5-4B ("small"), thinking off, temperature 0.7, world code of finch unchanged. Seeds 11 to 15. Settings are chosen on the 10 practice tasks, results are the 46 test tasks, five tries each (230). Range: tasks drawn with replacement, each with its five tries, 10,000 times, middle 95 percent; two set-ups are compared on the same drawn tasks. Solved: the world's rule (hidden test and the 46 old tests).
Seen before this plan: the world's loop records of the practice tasks (how often a call is repeated there), and the world's endings of the test tasks (165 by the model, 47 at 30 calls, 14 window, 4 reply length).
## Set-ups, all with at most 60 calls
- long: the plain loop.
- say: like long, but a call that was made before, with the project unchanged since, is not carried out again; the program answers with a note. The wording is chosen on the practice tasks (two wordings).
- finish: a fourth tool, finish(report), is the only good ending; a reply without a call is answered with a request to go on or to call finish (after three in a row the try ends). The standing text's last sentence is changed to match.
After every call the state of the project is kept, and scored later.
## Counted from "long" alone, without further runs
1. The same tries cut at 5, 10, 15, 20, 30, 45 calls (and uncut at 60): the state of the project at the cut is scored. Solved, tokens read, how it ended. The model is never told the limit, so a cut try is what a run with that limit would have been.
2. How the 230 tries end; calls in solved and in unsolved tries.
3. Repeats: tries in which the same call (name and arguments) comes again with the project unchanged. What would stopping at the first repeat, or at the third time of the same call, have cost and saved.
4. The first moment at which the project is right (the hidden test as a perfect judge): how many calls come after it, and how many tries were right once and wrong at the end.
5. Among tries that the model ended: how many are not solved; how many last replies only announce more work (read by hand, all of them).
## Compared
- say against long, finish against long: solved, tokens read, calls, endings. Main count: solved at the end. "Cannot tell" if the range contains 0.
## Demonstrations, one each, labelled as such
The first program of lesson 1 with three tools on "please fix it"; the printed loop; a person who stops it.
## Settled on the practice tasks (before any test run)
- say: wording 1 (the call is not carried out) solved 43 of 50, wording 2 (carried out, with a note) 39, long 42. Wording 1 goes to the test tasks.
- finish: 47 of 50, wording kept as first written.
- Everything else is as planned.

Added 25 Dec 16:15, before the test counts were made: on practice (say1) the note is sometimes ignored many times in a row. A second rule is counted offline: stop once the note was needed 3 (or 5) times in a row. The value 5 goes into the printed program; it was fixed after seeing single test records (43 notes in a row), so its count is a description, not a test of a tuned rule.
