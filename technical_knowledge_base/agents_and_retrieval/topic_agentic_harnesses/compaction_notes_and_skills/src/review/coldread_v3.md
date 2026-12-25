# Cold read of lesson 7, text_v3 (newcomer reader; summaries of lessons 0 to 6 known, nothing else)

## 0. Opening: "The agent is close to the answer, and there is no room left" (with the end-of-try card)

1. LOST AT: None. (Main line.) Small stumble: "decide what belongs in an instruction file such as CLAUDE.md, what in a skill, and what in neither": "skill" is not yet defined, but it is clearly a goal.
2. UNEXPLAINED: the names in the list of 7 core ideas ("Compaction", "Handover", "Skill"), as is normal for a list of what comes; "the try" (known from lessons 2 and 5); in the card, "F" as the program's answer (test output).
3. EXPLAIN BACK: finch's window is now 8,000 tokens instead of 32,768. For each reply the program sends the whole conversation, and when the next request would be larger than the window, the try ends. In the example this happens after 17 calls, at 8,561 tokens, just after the file with the fault was opened; with the large window the task was solved three calls later. 104 of 230 tries go above 8,000, and solved tries fall from 116 to 93 if a try simply ends there. The lesson asks what survives, who chooses, and how work goes on. Nothing I could not write.
4. QUESTIONS:
   - "So far finch had room for 32,768 tokens. We now give it 8,000." Would a real window of 200,000 behave the same way?
   - "finch solved 116 of the 230": the last lessons said 108. (Answered only in the closed aside of the set-up.)
   - "if a try simply ends at 8,000, 93": 104 tries hit the wall, but only 23 are lost. Were the other 81 failing anyway?
5. MISCONCEPTION: that running out of room is the main reason why finch fails (it costs 23 of 230; 114 fail even with the large window).
6. FOLLOW: 5

## 0b. "The set-up of sections 1 to 6"

1. LOST AT: "All ways go on from the same beginnings." (main line). The "ways" have only been listed as bare names, so I do not yet know what continues from what. "Only notes must be written from the start, so section 3 has tries of its own" cannot be understood before section 3. I can read on, but I take it on trust.
2. UNEXPLAINED: "makes room" (how is said to come later); "notes". In the aside: "when their first summary was written", "never opened RULES.md, in another run", "the try with notes": all refer to later sections.
3. EXPLAIN BACK: The window ends at 8,000, but the program already makes room when a request would be above 6,000. Each try was saved, messages and files, when it first passed 6,000, and every way continues from this same saved state. Notes are the exception and have tries from the beginning. One result shows at most 6,000 characters. Not written from the page: why the threshold is 6,000 and not, say, 7,500.
4. QUESTIONS:
   - "When a request would have more than 6,000, the program makes room." Why 2,000 tokens early? (Section 6 hints: room for the summary; nothing is said here.)
   - "We saved each try at the moment when it first passed 6,000 tokens": what about tries that never pass? (Only in the aside: 100 tries, the same in every way.)
5. MISCONCEPTION: that 6,000 characters and 6,000 tokens are the same limit; the same number stands for two things within a few lines.
6. FOLLOW: 4

## 1. Leaving old results out

1. LOST AT: None in the main line. Nearest: "you pay once for the text after the gap, which the server must compute anew", which needs the prefix cache of lesson 6; with its summary I manage.
2. UNEXPLAINED: "the gap" (the place where text was removed; to be inferred); "trail" (explained by the clause after it). In the figure: "mostly a result / mostly written by the model" is not explained in the text, which says that a block is a call with its result.
3. EXPLAIN BACK. The algorithm:
   1. Before each request the program counts its tokens.
   2. If it is above 6,000, it takes every old result of more than 200 characters and puts one fixed line in its place.
   3. The last two results stay, or only one if two would still be above 6,000.
   4. Calls and the model's own words stay; the texts of the old results are discarded from the window, while files are still on the disk.
   5. The work goes on; the model may ask for a file again.
   In the example 6,288 becomes 3,384 tokens, two files are read again, and the task is solved after 18 calls. You pay once for recomputing after the gap and save at every later reply. The replies are never removed, so they fill the window in the end. Could not write: what happens to a result that cannot be got again.
4. QUESTIONS:
   - "The texts of the files, which cost two calls to get back." What if the result was the output of a command that would come out differently now, or an old version of a file since edited?
   - "Solved, after 18 calls." In the large window it took 17 + 3 = 20. Is less text better, or is this chance?
   - "So make room seldom, and then much at a time." Then why take out only results, and why not every old result?
5. MISCONCEPTION: that leaving out is free of loss because "a file is still on the disk"; this holds only for results that can be produced again.
6. FOLLOW: 5

## 2. Compaction (with the stepper)

1. LOST AT: None in the main line. The summary block is dense (`e.kind`, `read_journal`, -195), but the paragraph after it says what to look at.
2. UNEXPLAINED: "VOID" (journal kind, only met in RULES.md later); "`[(1, 'SALE', 195), (2, 'REFUND', -195)]`" (amounts in cents, not said); "our limit of 6,000" is fine.
3. EXPLAIN BACK. The algorithm:
   1. The request is above 6,000 tokens (6,288).
   2. The program sends the old messages once more with a request at the end: write what was found, changed, run, and still to be done.
   3. The model writes the summary (402 tokens).
   4. The program deletes everything after the task, except the last call and its result.
   5. It puts the summary in after the task; the window is 2,106 tokens; work goes on.
   Kept: standing text, task, summary, last call. Discarded: the first 13 calls and results. The summary kept the change and the failing test, but a wrong suspicion became the next step, which cost four calls; solved after 23. Could not write: how the old messages plus request plus summary are sure to fit (I infer: because of the 2,000 tokens left).
4. QUESTIONS:
   - "The program deletes all messages after the task, but not the last call and its result." Why keep exactly the last one, when section 1 keeps two?
   - "Before, this was one open question; in the summary it is the next step." How do we know? The earlier text is not shown.
   - "It sends the old messages once more": does the summary cost a whole extra reading of the window? Is most of it cached?
5. MISCONCEPTION: that the summary is made by the program or a special compressor; or that the wrong suspicion was created by compaction, when the model may have had it already.
6. FOLLOW: 5

## 2b. "How far can you trust a summary?" (with "So far")

1. LOST AT: "9 of the 25 were solved; the same tries without compaction, 5." (main line). A stop to work out: "without compaction" means that the try ends at 8,000, not the large window. It is not said, and it reads at first as if false summaries were good for the work.
2. UNEXPLAINED: "about a cheese roll that was given two discounts" (another task, enough for the example); "the program's record of the try (lesson 13)" (a later lesson; understandable in plain words). In the aside: "CompAct-Bench" (introduced by its description), "4 billion parameters" (known to me).
3. EXPLAIN BACK: The first summaries of 130 tries were compared with what had happened. In 47 the model had changed no file; in 25 of these the summary still reports a change as made, often with tests that were never run. The model said so later in only 6 of the 25, but in 22 it did change files, mostly after reading them again. A summary is a text of a model, not a record, and a mistake can pass into the next summary. The advice, not tested: the program puts in the list of changes and the last test result, the model writes the rest. Could not write: why a model reports a change it never made (only partly suggested, in the aside).
4. QUESTIONS:
   - "In 25 of these 47 the summary reports a change as made all the same." Why would it? (The aside blames the wording of the request in part.)
   - What about the other 83 tries, where files had been changed: were those summaries right? "We compared the first summary of each of the 130 tries", but only the 47 are reported.
   - "This is advice; we did not test it." The fix looks cheap; why was it not tried?
5. MISCONCEPTION: "half of all summaries are false" (it is 25 of the 47 without a change; for the 130 nothing more is told).
6. FOLLOW: 4

## 3. Notes

1. LOST AT: "Then a long edit took the window from below 6,000 straight to 6,616 tokens." (main line). A short stop: does the program not always act above 6,000? The point (the last call kept is this edit) comes two sentences later. Otherwise none.
2. UNEXPLAINED: "pytest" (known to a Python user); "practice tasks" (explained as other tasks); "to-do list in a file" (plain).
3. EXPLAIN BACK. The algorithm:
   1. The standing text tells the model that old messages will be deleted and only notes stay; it has a tool `note` that adds text to NOTES.md.
   2. Above 4,000 tokens the program adds one message that asks for notes.
   3. The model writes notes while it still sees everything.
   4. Above 6,000 the program deletes everything after the task except the last call and its result, and puts the notes in.
   In the example 6,616 becomes 1,680 tokens; both faults were named; solved after 26 calls. Lost: how the tests are started, ten calls. Without the reminder 28 of 50 tries had no note. Could not write: whether the reminder comes once or again after each clearing, and what happens if the model still writes nothing.
4. QUESTIONS:
   - "it adds one message": again after the window has been cleared, or only once in a try?
   - "Your window is more than half full..." Is this not a summary at 4,000 tokens? How does it differ from compaction, beyond the time and the file?
   - "how the tests are started": would it not belong in the standing text? (Answered in section 9.)
5. MISCONCEPTION: that notes are safer because they were written with everything in view, so they must be true. Nothing here was counted about the truth of notes.
6. FOLLOW: 5

## 4. Fresh start with a handover

1. LOST AT: None in the main line. "This second conversation had changed nothing, so the third conversation gets the same handover" needs a second reading: "nothing" means nothing new.
2. UNEXPLAINED: "a clean state" of code; "saved in git" (known). In the source line: "State and LangGraph" (a link).
3. EXPLAIN BACK. The algorithm:
   1. When the window is above 6,000 tokens the conversation is dropped altogether.
   2. The program compares the project with its start and writes the differences as a patch.
   3. A new conversation gets the standing text, the task, the patch, and "Check them, and finish the task".
   4. If that window fills too, the same happens again; calls count together up to 30.
   In the example 6,288 becomes 822 tokens, all of it true, but the finding "another test still fails" stood in no file, and the try was not solved. A better handover holds clean code, an account of what was done, and a list of features marked as passing or not. Nothing I could not write.
4. QUESTIONS:
   - "our handover holds nothing that the model wrote": the patch is the model's code. And why was the handover made so poor, when the program had the test result?
   - "Someone has already worked on this task": is a handover with a written account not the same as compaction? Where is the border?
   - "It looks further, reads the journal of March": why did it not run all the tests?
5. MISCONCEPTION: that a fresh start as such is bad, when it was this handover without the test result that failed.
6. FOLLOW: 5

## 5. Side by side (with "So far")

1. LOST AT: "Of the 130 tries that needed room, 88 ended at the limit of 30, and all but one opened a file again that the first conversation had read." (main line). All but one of the 88, or of the 130? I have to guess. No number for the other ways stands beside 88, so I cannot tell whether that is many.
2. UNEXPLAINED: "chance gives so much in only 1.7 of 100 cases": what is drawn at random is said only in the aside ("If whole tasks change sides at random"); "–" in the table (inferred: not run). In the figure: three curves without a word in the text on what to see in them.
3. EXPLAIN BACK: All 230 tries were continued in each way. A way counts as helpful only if it is ahead again in a second run by more than chance gives in 5 of 100 cases, and this was fixed before the second run. Compaction was ahead of doing nothing by 15 twice (108 against 93, 106 against 91), so it helped. The others ran once and get no verdict, and compaction is not shown to be better than they are. The large window solved 116 and read most tokens (26.4 million). Could not write from the main line: how the 1.7 is calculated.
4. QUESTIONS:
   - "They ran once, so the table is no ranking." Why were the other ways not run a second time?
   - "And our handover was a poor one." Then what does the row "fresh start" tell me at all?
   - Doing nothing reads fewest tokens (10.3): because its tries end early? Not said; a reader may take it for thrift.
5. MISCONCEPTION: that compaction is the best of the four ways. The page denies it, but the table and the bold sentence invite it.
6. FOLLOW: 4

## 6. When to compact (with "So far")

1. LOST AT: "Without them it is 64 against 77%, on the 13 tasks that are left." (main line). Which is 64 and which 77? 77 against what: the usual setting, "never"? And the usual setting had 66.7% in the table, so I must work out that the tasks changed.
2. UNEXPLAINED: "15 of the 45 runs" (three runs for each of 15 tasks, not said); "more text was new to the cache" (lesson 6 helps); "the usual setting". 
3. EXPLAIN BACK: Compacting at 4,000 instead of 6,000 tokens solved 93 instead of 108, with 734 instead of 444 summaries, but ran once: no verdict. In a published test with Claude Code on 15 long tasks, compaction at 64,800 tokens solved 42.2%, at the usual 167,000 66.7%, and never, in a window of a million, 64.4%; early was also dearer. Part of the early failures are runs that Claude Code itself stopped because they compacted again and again. The rule: late, but with room for the summary, and best at the end of a step. Could not write: why early compaction solves less (the page says that nobody knows).
4. QUESTIONS:
   - "The model wrote twice as much": why? Because it did work again?
   - "A rule that both tests allow: compact late": if my own run gives no verdict, does the rule rest on one test of 15 tasks? "Allow" is weak; the section "So far" then says it as a rule.
   - "Never did as well as the usual setting": so should I simply buy the larger window?
5. MISCONCEPTION: that finch's 93 against 108 proves that early compaction is harmful; or that compaction at 4,000 is worthless because 93 equals "nothing done".
6. FOLLOW: 4

## 7. Instruction file (with RULES.md and "So far")

1. LOST AT: None in the main line. A small stop: "There it solved 108, with the file only named", after 116 for the "large window" in section 5; the reason (6,000 against 20,000 characters) is in the sentence before, but has to be connected.
2. UNEXPLAINED: "deposit", "points" (shop words, clear enough); "whole in the standing text ... 71 opened it" (why open a file that already stands in the window? not commented).
3. EXPLAIN BACK: An instruction file is written by people beforehand and put whole into the window at the start of every conversation, and again after compaction, because the program reads it from the disk. It is read with every reply, needed or not. With RULES.md in the standing text finch solved 98, with the file only named 108: we cannot tell. A study with larger models found no clear difference in solved tasks but up to 20 to 23% more cost. It is context, not enforcement; what must never be broken belongs in the program. Nothing I could not write.
4. QUESTIONS:
   - "No gain." Then why have an instruction file at all? The section measures no benefit, and still ends in "good for a few short facts".
   - "People's files also solved more than a model's": but "no clear difference" to none? How do the two fit?
   - "opened it 71": did the model not notice that it had the rules?
5. MISCONCEPTION: that instruction files are useless, or (the one the page names) that their rules are enforced.
6. FOLLOW: 5

## 8. Skill (with the three-level card)

1. LOST AT: "Solved: 53%, as without it. With a line in the instruction file that said when to use it: 79%. With an index in the instruction file, a list of which text stands in which file: 100%." (main line). Followable word by word, but I must stop: does this say that the instruction file beats the skill? The page draws no conclusion.
2. UNEXPLAINED: "the share of passed checks" (of what?); "check_report.py", "layout.md" (invented files, explained in the card); "---" marks around the two fields.
3. EXPLAIN BACK. The three levels:
   1. Name and description of every skill always stand in the standing text.
   2. If the task fits, the model asks for the skill with a tool call, and the rest of SKILL.md comes back as a result.
   3. Other files in the folder are read, or scripts run, only when a step needs them.
   A page of 3,834 characters cost about 1,000 tokens at every reply as an instruction file, about 40 as a skill. The risk is that nobody opens it, since the model decides by the description alone. As a result an opened skill goes when room is made, unless the program puts it back, as Claude Code does. Skills by people helped (33.9 to 50.5%), those by the agent did harm. Could not write: why the agent's own skills did harm.
4. QUESTIONS:
   - "With an index in the instruction file ...: 100%": should I use an index instead of skills?
   - "Skills that the agent had written for itself made it worse": why? And are an agent's own notes then also doubtful?
   - What if I have a hundred skills: do the descriptions not fill the window themselves?
5. MISCONCEPTION: that a skill is a new ability or a program, when it is a text that is loaded on request; or that it is used automatically when it fits.
6. FOLLOW: 4

## 9. What belongs where? (with "In use")

1. LOST AT: None in the main line. "None of the five depends on the conversation" makes me count: the table has six rows, the last being "nowhere".
2. UNEXPLAINED: "the journal has double lines after 17 March, 14:00" (known from the summary of lesson 6); "the names instead of the texts since version 2.1.345" (source line).
3. EXPLAIN BACK: Knowledge has five places: instruction file, skill, notes, the project's files, the program. Ask who knows it, which tasks need it, and what happens if it is overlooked. Short and always needed: instruction file; long or for one kind of task: skill; found during work: notes; state of the work: the project; must never happen: the program; already in the code: nowhere. To make room: leave results out while they can be got again, compact when understanding must stay, notes or a fresh start for work over many conversations. In Claude Code, /compact summarises and /clear starts afresh. Nothing I could not write.
4. QUESTIONS:
   - "leave old results out as long as they can be got again. Compact when what the model understood must stay." Can one do both, first the one and then the other?
   - "Keep notes, or start afresh": the measured rows for these were the lowest (89, 91). The advice is "from what each way loses", but is there any evidence for long work?
   - "a test that fails until it is done": who writes it, and when?
5. MISCONCEPTION: that "what stands in a file survives" means that the model will know it; the page warns that it must also come back into the window.
6. FOLLOW: 5

## Summary for later

1. LOST AT: None.
2. UNEXPLAINED: None.
3. EXPLAIN BACK: Only what stands in a file survives by itself; messages survive only if the program carries them over. The seven ideas are repeated, each with what it keeps and loses. Compaction beat doing nothing in two runs, and no order among the four ways is known. The program decides when and what is deleted; the model writes summary and notes.
4. QUESTIONS:
   - "What stands in a file survives by itself": and the new conversation knows that the file is there how?
   - "Late and seldom": also for a window of a million tokens?
5. MISCONCEPTION: that one has to choose exactly one of the four ways.
6. FOLLOW: 5

## Asides, judged on their own

- "What each number of this page counts": useful as a table to come back to; read in place, half of its rows speak of things not yet met.
- "Is this a weakness of small models only?": clear. "one fixed model for each kind of task went on from them" needs a second reading.
- "How sure is that?": the hardest text of the page. "24 tries solved only by the late one, 9 only by the early one, by chance 2.5%" is below 5%, yet the main line says "No verdict"; the reason (one run) is given in the next sentence. "after the authors' correction for making three comparisons, only the drop at 64,800 tokens is more than chance" weakens the main line of section 6 (the 53.3% row), which does not mention it.
- "What did larger tests find ...": clear.
- "What if the file is out of date?": clear.
- Both answers to "Check yourself": clear and helpful.

# The end part

Three places most likely to make a newcomer give up:
1. Section 6, the paragraph after the Claude Code table ("No task did better with early compaction ... Without them it is 64 against 77%, on the 13 tasks that are left"): seven facts in a row, percentages whose owners are not named, and a warning that partly takes back the table.
2. Section 5, table with its rule and bullets: a rule about chance, a table with dashes, then "no ranking", "no verdict", "even less can be compared". After four sections about four ways the reader hopes for an answer and gets one for a single way; the 88 and "all but one" cannot be placed.
3. The set-up box before section 1: conditions of an experiment on ways that have not been explained yet, with 6,000 characters and 6,000 tokens side by side, and an aside full of numbers from later sections.

The single change that would help most: in section 6, rewrite the paragraph after the second table so that it says one thing at a time and names the owner of each number ("early 64%, usual setting 77%, when the stopped runs are left out"), first the finding, then the warning, then the rule; and move the reasons for the price into an aside.

Nearly as useful, and small: one sentence in section 8 that says what the 53, 79 and 100% mean for the choice between skill and instruction file.
