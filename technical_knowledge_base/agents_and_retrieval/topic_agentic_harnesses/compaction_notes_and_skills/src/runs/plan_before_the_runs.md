# Lesson 7: plan, written before the runs (2026-12-25)
Model: Qwen3.5-4B ("small"), thinking off, temperature 0.7, seeds 1 to 5, 16 tries side by side. finch's own functions (src/world: ask_model, find_calls, act, the sandbox, the hidden tests); only the list of messages is handled differently (`long.py`). Limit: 30 tool calls for a whole try, as in the world.
Seen before this plan: the world's loop records (size of the largest window per try: 105 of 230 tries went above 8,000 tokens; 183 of 230 opened RULES.md).

## Run 1: a window of 8,000 tokens
All set-ups cut one result after 6,000 characters (lesson 6), so that one result cannot fill the window alone. The program counts the tokens of the next request before it sends it.
- **Base**: the plain loop with a large window (32,768). Whenever a try first goes above 4,000 and above 6,000 tokens, its messages and its project are kept as a branching point.
- **Nothing done**: the same tries, scored at the moment at which 8,000 tokens are reached. No own run is needed: up to there both are the same.
- **Drop, compact, fresh start**: each goes on from the same branching point at 6,000 tokens (three quarters of the window), and acts again each time the next request is above 6,000.
  - drop: all results but the last two are replaced by one line.
  - compact: the model writes a summary (at most 1,000 tokens). It takes the place of everything after the task, except the last reply and its results.
  - fresh start: only the standing text, the task and a list of the changes made so far, which the program takes from the files.
- **Compact early**: the same, but from 4,000 tokens (half the window).
- **Notes**: has to start at the beginning (own 230 tries): one more tool, `note`, writes a line into NOTES.md; at 6,000 tokens everything after the task goes, except the last reply and its results, and the text of NOTES.md is put in. Notes do not count towards the 30 calls.
Main count: solved, of 230. Tries that never reach the threshold are the same in all set-ups but notes. Comparisons fixed now: each of the four ways against nothing done; compact early against compact. Secondary: each against the large window. Cost: tokens read, tokens written, calls, seconds, per try, over the whole try (before and after the branching point). What was lost: files read a second time after the first cut; ends by the limit of 30 calls.
Range: tasks drawn with replacement, each with its five tries, 10,000 times, middle 95 percent (the world's analyse.py).

## Run 2: an instruction file
RULES.md (1,096 characters) stands whole in the standing text, against the world's plain loop, where the standing text only names it ("RULES.md says how it should behave"). World settings otherwise (32,768 tokens, results to 20,000 characters). Main count: solved, of 230; tokens read; how many tries open RULES.md.

## Practice tasks
Only to see that each set-up works and to correct the wording of the messages. The test tasks are run once, with everything fixed.

## Reading by hand
Twenty first summaries (compact), drawn with a fixed seed from different tasks, read against their records: what is missing, what is wrong.

## Changed after the practice runs, before the first test run (2026-12-25, 16:35)
Practice: 50 tries in the large window, 44 solved; 17 of them went above 6,000 tokens.
- Notes: told only at the beginning, the model wrote no note at all in 28 of 50 tries, and NOTES.md was empty at the first cut in 16 of 18. So the program now reminds it once the next request is above 4,000 tokens and no note has been written since the last cut (text: REMIND).
- Summary: in 23 of 187 replies to the request for a summary (compact 6, compact early 17) the text ended in a tool call. The first version threw such a summary away. Now only the call is left out.
- Fresh start: with the same seed in every request the model repeated its first steps word for word after each new start (journal-spaces, eight calls, three times over). In part this comes from our fixed seed, so the seed now changes after each cut.
- Drop: two dense results can be more than 6,000 tokens together, and the window filled up at once (5 of 17). If two do not fit, only the results of the last reply stay.
