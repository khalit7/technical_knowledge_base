# Lesson 4, plan of the runs, written 2026-12-25 before the first run
(16:25: the runs moved to card 0, by the lead, because card 1 had a queue; same model, revision and server settings. All of runs A, B and C on this one card.)
Model: small (Qwen3.5-4B, revision 851bf6e8, thinking off), temperature 0.7, vLLM as in the world's serve.sh. finch's code, texts and sandbox from H/src/world, unchanged.

## Run A: four forms, whole runs
finch's plain loop (30 calls, same standing text, read_file and run_command in every set-up). Only the tool for changing files differs:
1. whole: write_file (path, content). 2. exact: edit_file (path, old, new; old must be there exactly once). 3. patch: apply_patch (patch), a unified diff. 4. shell: no further tool, changes only by run_command.
run_command can change files in every set-up; changes made that way are counted apart.
The patch tool places a hunk like git apply: counts in the header must fit, the old lines must be in the file exactly, a wrong start line is tolerated (nearest place). Which numbers were wrong is recorded.
Then the same four with a syntax check: after a call that changed a .py file, the program tries to parse it; if it does not parse, the error is added to the result. The change stays. Same text for all forms.
8 set-ups x 46 test tasks x 5 runs (seeds 11 to 15), passes interleaved, so that all set-ups meet the same load.
Counted: (main) tasks solved, as in the world (hidden tests and the project's own tests), with paired ranges that draw tasks; calls to change a file that were refused, by reason; calls after which a .py file that parsed (or was new) does not parse; runs that end with such a file; tokens written per run and per change; calls; tokens read.
Compared, with ranges: each form against exact; each form with the check against without. All others are descriptions.
Practice tasks (10 x 3 runs) are used only to see that each tool's description is understood; only descriptions may be changed after it.

## Run B: the same change in a longer file, one reply
The tiny task's bug, in a file made of 1, 3, 6 or 11 of kiosk's modules (money.py in the middle). The file has been read (it stands in the messages). One reply, tool for one form offered. 20 draws per form and length, up to 12,000 tokens. Counted: accepted; the bug repaired and no other line different; other lines different; tokens written; seconds.

## Run C: what to answer when a change does not fit
Refused changes from run A (exact, without the check). The messages up to the refusal are kept; the answer is one of three: (1) "Error: the edit failed." (2) finch's: how often old was found and the rule; (3) the same, plus the lines of the file that are most like old, or the line numbers of all places. One reply each, 5 draws. Counted: the next reply holds a change to that file that is accepted. Texts fixed before looking at the refusals.

## Without a model
The refused changes of run A are given to more forgiving matchers (spaces at line ends; spaces at both ends; first place if several): how many would have been accepted, and what they would have done.
Anything found by looking is called that.

## After the practice runs (16:52, before any test run)
- Tool descriptions unchanged: all four were used as described.
- One fault of the applier repaired: an empty line at the end of a patch was dropped before counting; now it counts as a line that stays if the header counts it (2 of 177 refusals).
- Run B, commands: in its one reply the model mostly runs a test and changes nothing. That is no measure of the form; run B reports the other three forms, and commands only as a note.
