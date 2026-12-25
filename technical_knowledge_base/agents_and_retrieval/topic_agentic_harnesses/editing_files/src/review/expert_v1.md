# Expert review, lesson 4, text_v1

## The five questions
**1. Tokens a change.** The patch row's 154 is the median of the 58 accepted patches only: no refused calls, no commands. "Calls that changed a file" is also inexact: 5 of the 58 changed nothing (whole file 20 of 485, old/new 14 of 550). Fair figure: tokens of all change-tool calls (refused included) plus commands that changed a file, divided by calls that changed a file:

| form | tokens | changes |
|---|---|---|
| whole | 745 | 468 |
| old/new | 376 | 538 |
| patch | 1,083 | 404 (53 patches, 351 commands) |
| commands | 523 | 440 |

These are means; the page's are medians. Commands that failed to change anything are left out (cannot be told safely from tests), so 523 is a lower bound. Patch tool alone: 5,443 per change.

**2. The 32.** 15 "0 times" refusals in the run without the check (section 6's 16 = these 15 + one "2 times") plus 17 in the run with it. Same seeds, so 3 calls occur in both: 29 different ones. The two Saturday cases are the same refused call: 2 distinct damaging cases, not 3.
Worked case (weekend-hours, try 12): the file's lines 13 to 16 have 8, 8, 8, 12 spaces, inside `for part in text.split(";"):`. The copy has 4, 4, 4, 8. A matcher ignoring end spaces finds them and writes the new text with 4. `start, end = ...` now stands after the loop, so it runs once, with the last part's values. For "Mon-Fri 08:00-18:00; Sat 09:00-13:00" that is Sat: days {0..5} become {5} (rerun in the sandbox).

**3. Which answer.** By lesson 3's rule finch keeps answer 2: no gain in solved tasks or price was measured. It could hardly show: 16 of 230 tries had a refusal, 6 were solved anyway, so at most 10 tries (4 points) are at stake, under the 9. Answers 1 and 2 are not failures: 68 and 70 of 80 replies read the file first; in the real runs the change mostly went in at the second reply. Answer 3 saves that round trip. Agrees with lesson 3 ("the model can look for itself"; fewer failed next calls, no sure gain). Advice: showing the lines is reasonable in your own agent; call it a saved reply, not more solved tasks. "Went in" was counted, not "was right".

**4. Luck.** The range covers which tasks were drawn, not all differences between equal batches (up to 9 points). Patch: 10.4 points, just over 9; second round 87 against 102, 6.5 points, range -15 to +2: cannot tell. Both: 8.5 (3 to 14). Say: "Probably worse: 79 against 103, then 87 against 102. Certain is that 741 of 799 patches were refused." Delete "so this is more than luck" and "makes the whole agent worse". Whole file (7) and commands (2): cannot tell, correct.

**5. The refused whole-file call** (wrapped-names, try 13): the reply hit finch's limit of 4,096 tokens after long thinking aloud, so the call had a path and no content. Write: "It can never fail to fit; one call of 486 was cut off before its content."

## Errors
1. S7 "All three would have done damage": true only for a matcher that keeps the model's spaces. aider's own function (main, run on the three) repairs both Saturday calls correctly and refuses the third. Say so.
2. S9, the tool. (a) CRLF: one edit silently turns every line ending into LF. (b) A character that cannot be encoded raises after the file was emptied: contents lost. (c) A null byte raises after writing. (d) A BOM file is reported as unreadable Python. (e) Missing, deleted or non-UTF-8 files raise instead of answering. (f) Paths outside the folder and links are followed. Fix a and b (`newline=""`, encode before writing); name the rest. Also "three checks": the code has four. "24 lines" omits blank ones (29 with them).
3. S4 "git apply also accepted 3": not the same 3; one in common. git refuses two of ours (no lines after the change, not at the file's end) and takes two of our "wrong counts" (extra lines ignored). GNU patch, too, takes only 1 of our 3.
4. S2 "finch's tool for it is write_file": finch's normal set is read_file, edit_file, run_command. Say it was given for this comparison.

## Doubtful
- S4: "counts come before the lines" is a plausible cause, not tested. Many wrong headers say 7,7 whatever follows: habit fits as well.
- S7: 3 of kiosk's tests fail after the Saturday edit (1 fails before it): main text should say tests would catch this one.
- S5: forms had unequal descriptions (patch: a full example; others: one line). This favours the patch.

## Correct
Recomputed: all solved counts, refusals, ranges; 399/409; 35 broken tries (30 of 36 breaks by commands); check spoke in 4 tries, so it cannot explain 15; 5,227/196, 51 s/2 s; losses 46, 95, 492; 3/47/29/1; recount 10; GNU 48/42/6; run C 1/1/26; the 14-line case; 11 of 86 sed; discount example. Sources opened: Claude Code Edit, Codex matcher and grammar, aider code and its 9X. Pi and SWE-agent: only against our facts file. Old bench tab: all element ids present; old section 6: only rewordings and cross-references differ.
