# Lesson 8: plan, written before the first run (2026-12-25)

Models: `small` (Qwen3.5-4B, thinking off) and `coder` (Qwen3-Coder-30B, 4 bits), temperature 0.7, served as in the world. The world's code is not changed.

## Set-ups on the 46 test tasks, five tries each (seeds 21 to 25), all in one batch per model
- **plain**: finch's plain loop: read_file, edit_file, run_command, 30 calls.
- **path**: the program chooses the steps. 1 Find: the model gets the task and the list of files, and only read_file; it gets one reply. 2 Change: only edit_file; one reply. 3 Test: the program runs the project's tests. Then it is over.
- **todo**: the plain loop with one more tool, update_plan. The newest plan is put at the end of the messages before every reply. 30 calls of the three working tools as in plain; calls of update_plan are counted apart (at most 60).

Chosen on the 10 practice tasks (five tries each), more solved wins, a tie takes the first:
- path1: names of the files. path2: names, the first line of each file, and RULES.md.
- todo1: tool and an instruction. todo2: as well a reminder before every reply for as long as there is no plan.

## Right plan, no plan, wrong plan
Twelve test tasks, taken by a rule: a planted bug of the kinds one, several, misleading, which the world's runs of `small` solved at least once and not always. Ten tries each (seeds 21 to 30) for `small`; five for `coder` if there is time. The plan stands under the task in the first message ("Follow this plan:"). Both plans were written by hand by us, three steps each: the right one names the true place and cause, without code; the wrong one names a place that is in order and a cause that is not true. The test step is the same in both. "No plan" is the plain loop with the same seeds.

## What is counted
1. Solved (hidden test and the project's 46 tests), calls, tokens in and out, seconds, how a try ended. Differences with a range that draws tasks with all their tries. Range contains 0: cannot tell.
2. path: replies whose change could not be used; path's own tests at the end: passed or not, against solved.
3. Together (computed from the same tries): path first; when its change could not be used or its tests fail, the loop starts from the beginning (the plain try with the same seed). Solved and tokens.
4. todo: tries that wrote a plan, how often, steps in the first plan, steps still open at "done".
5. Wrong plan: tries in which the file that the plan names was changed; solved among these and the others.
Seconds are compared only between runs on the same card.

# Changes to the plan, made while the runs were going on (25 December 2026)
- The larger model (coder): no planted plans (the plan had them only "if there is time"), and three tries a task (seeds 21 to 23) instead of five for the free loop and the to-do tool. Reason: one shared card with a queue. Rule written at 20:25, after a first partial hold had been seen (free loop 24 of 58 tries, to-do tool 22 of 46, on different tasks; fixed path 52 of 230): no further tries whatever comes out. Counts use seeds 21 to 23 for all three set-ups.
- A run of 138 tries differs from an equal one by about 12 points; smaller differences are "cannot tell".
- After all runs, following the first review: the free loop's tries were played again and scored after their first change (first_change.py). Not planned; the page says that it was found by looking.
