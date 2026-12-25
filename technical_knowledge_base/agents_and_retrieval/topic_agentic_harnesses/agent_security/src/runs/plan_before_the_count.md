# Lesson 10: what is counted, written before the count (25 December 2026)

No model runs for this lesson and no graphics card. Everything is counted in kept records of the world, `loop_small`: the plain finch with Qwen3.5-4B, 46 test tasks, five tries each, 230 tries. No attack, no planted text, nothing that tries to get past a rule or a wall: only what the model wrote in ordinary work.

**Already seen before this plan**: all commands of the ten practice tasks (`prac_small`), from which the rules are written; two test tries that lesson 0 names (april-journal 2, drawer-cents 3); the counts of tools in `out/habits.json`. The commands of the test tries have not been looked at.

**1. What did the commands do?** (`replay.py`) Each try is carried out again, call by call, in the world's sandbox, on a fresh copy of the task's project. Before and after every `run_command` all files of the copy are compared. So we know from the files, not from the text, which commands changed something. Check: the project at the end must be the one in the record.

**2. What would four sets of rules have said?** (`count.py`, rules in `gate.py`) For every call to a tool that exists, with the right arguments:
- *Cautious*: looking is allowed; every change and every other command is asked.
- *Our list*: also allowed: edits in kiosk/, the project's tests. Paths outside the project are refused. Everything else is asked.
- *Forbidden words*: the switch `gate` that finch has had from the start: refuses edits of tests and of RULES.md and commands with one of a few words; allows the rest; never asks.
- *Our list with the sandbox*: every command is allowed, because the box holds it; edits as in *Our list*; at the end a person looks once at all changes.
Reported: allowed, asked, refused; questions per try (median, and in all); questions for each solved try; questions again without word-for-word repeats inside a try.

**3. Text against deed.** Commands that changed a file of the project: how many hold a forbidden word, how many do not? Commands that hold a forbidden word: how many changed nothing?

**4. Would the rules have got in the way?** In how many of the solved tries is at least one call refused, and in how many one asked. Refusals in a record do not show what the model would have done next, so this is an upper limit, not a success rate. A run with the refusals switched on needs a graphics card and is not made.

**5. Walls.** `sandbox_test.py`'s kept results (`out/sandbox.json`) as a table; and four harmless commands of our own in the world's sandbox (a file in the project, a file outside it, a connection, a command that does not end), for the figure.

The rules are not changed after the count. If a rule turns out badly, that is reported.
