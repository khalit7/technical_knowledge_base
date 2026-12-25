# Lesson 5: plan, written before the first run (2026-12-25)

Model: `small` (Qwen3.5-4B, thinking off, temperature 0.7), finch's plain loop, tools read_file, edit_file, run_command, 30 calls. The world's code is not changed: `check_runs.py` uses its functions.

## One beginning, several endings
Every try runs until the model writes a reply without a call. If that reply is a normal end ("done"), the project and the messages are copied, and each way of checking goes on from the same point. So the ways differ only in what happens after "done". Tries that end otherwise (30 calls, window full, reply cut off) count for every way with the same result.
- **kept**: the program runs the project's tests as they were at the start (its own copy; tests that the model changed or added do not count). While they fail, it sends their output back, at most 3 times. Stopping this after 0, 1, 2 or 3 times gives check = 0, 1, 2, 3 on the same tries.
- **own**: the same, but the tests are run as the model left them (finch's switch `check` as it is).
- **look**: one message asks the model to review its change without running anything; run_command is refused, reading and editing are allowed.
- **first** (a separate set of tries, same seeds): the task is followed by the wish to write a test first.
The limit of 30 calls holds for beginning and ending together.

## Tries
Seeds 11 to 15. Practice set (10 tasks, 5 tries) only to choose between two wordings of "look" and two of "first": the one with more solved tries; a tie takes the first wording. Test set: 46 tasks, 5 tries each = 230, once.

## What is counted
1. Tries that end with "done"; how many of them are not solved (hidden test or the project's 46 tests fail); in how many of those the project's own tests fail at that moment (all that a test check can see).
2. kept: solved after 0, 1, 2, 3 times sent back; difference to 0 with a range that draws tasks; calls and tokens added; solved tries spoiled.
3. look: wrong tries repaired, solved tries spoiled, tries in which a file changed; difference and range.
4. Existing tests altered (a test method of the start is missing or has another body): at "done", after own, after kept. False green in own: tests pass as the model left them, but not in their first form.
5. first against the plain beginning: solved, wrong "done", existing tests altered, calls and tokens; difference and range.
A range that contains 0: we cannot tell.

## Also looked at (not a planned comparison, will be called that)
- Starting again instead of sending back, from the same tries: a try whose tests fail is replaced by another try at the task.
- After a call that ended in an error: how often is the next call exactly the same?

## Added 2026-12-25 15:40, after looking at the first 58 test tries
At "done" the project's own tests almost never fail: the model has already run them itself, and in many tasks the tests that show the bug are not in the project (world README, `quiet`). So "kept" and "own" hardly ever send anything back. To see what a check does that knows something the model does not know, one more ending, from the same beginnings:
- **all**: the program holds all 46 tests of the finished project, also those that finch's copy of the project does not have, and runs these. At most 3 times back, output as before. A try counts as solved only if these 46 pass and the hidden test passes, so this check is a part of the scoring; the hidden test itself is never shown.
Counted like kept. Called an addition on the page. Order of the runs: "all" first, then "first".
For "look": did the repaired tries open a file that they had not opened before? (looked at)

## Added 2026-12-25 15:55, after reading six endings of "look"
Our refusal in the review said only what is not possible ("Not now: this is a review without running anything."). In one try the model then asked for the same command 19 times. The next question is whether the wording of an error decides this:
- **say**: "look" once more from the same beginnings, same review message, other refusal: "Nothing can be run during this review. You can still read and edit files. When the review is finished, answer in one sentence without a call."
Counted, per wording: refused calls that are followed by exactly the same call; reviews that end at a limit; solved after the review. Difference of the solved share with a range. The figures for "look" stay those of the first wording.
