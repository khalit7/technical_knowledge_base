# Cold read, lesson 7, text_v2

Read: summaries l0 to l6, then text_v2.txt. Figures were read only as their text and step lists.

## Opening: "The agent is close to the answer, and there is no room left"
1. LOST AT: None (main line). A short stop at "Of 230 tries (46 tasks, five tries each), 104 reach 8,000 tokens": the count was made in the large window, but this is only clear one sentence later.
2. UNEXPLAINED: "skill" ("what in a skill, and what in neither"), announced as something to come; "compaction", "handover" only as names in the list. CLAUDE.md I know from use.
3. EXPLAIN BACK: The program sends the whole conversation again for every reply; that text is the window and it has a largest size in tokens. Here finch gets 8,000 tokens instead of 32,768. In one try the model has just opened the file with the fault, the next request would have 8,561 tokens, and the try ends unsolved; in the large window it was solved three calls later. 104 of 230 tries reach 8,000 tokens; ending them there gives 93 solved instead of 116. The lesson asks what can go, who chooses, and how work goes on. I could write all of this from the page.
4. QUESTIONS:
 - "It does not fit, and the try ends, unsolved." Is that what real products do, or do they cut something off?
 - "That is little, but long tasks fill any window, only later." Do results at 8,000 say anything about a window of 200,000?
5. MISCONCEPTION: That the fault was not found because the model was too weak; or that 93 is the number for "a small window" in general, not for "small window and no way to make room".
6. FOLLOW: 5

## The set-up of sections 1 to 6 (with the box "What each number counts")
1. LOST AT: main line: "Of the 230 tries, 130 get above 6,000 tokens, and 104 of these would go on to 8,000." Not lost, but one has to hold 230, 130, 104, 100, 6,000 tokens, 6,000 characters, 8,000 and 30 before knowing what they are for. Aside: "had changed nothing when their first summary was written": "summary" has not been introduced; "RULES.md" neither.
2. UNEXPLAINED: "makes room" (how is the subject to come); in the aside "first summary", "RULES.md", "notes".
3. EXPLAIN BACK: The window ends at 8,000 tokens and the program makes room when a request would exceed 6,000. 130 of 230 tries ever do so; these were saved at that moment, with messages and files, and each way continues from the same saved point. The other 100 are identical in all comparisons. Notes are the exception, since they must be written from the beginning. A try has 30 tool calls in total, and a result shows at most 6,000 characters. All could be written from the page, except why the threshold is three quarters.
4. QUESTIONS:
 - "When a request would have more than 6,000, three quarters, the program makes room." Why three quarters? (The reason, room for the summary itself, comes only at the end of section 6.)
 - "With this one setting changed, the large window solved 116; in the other lessons it is 108. Chance alone can make such a gap." Then how can gaps of similar size mean anything later?
5. MISCONCEPTION: Confusing 6,000 characters (one result) with 6,000 tokens (threshold); the aside exists because of that.
6. FOLLOW: 4

## 1 Leaving old results out
1. LOST AT: None in the main line. Nearest: "you pay once for the text after the gap, which the server must compute anew, and you save at every reply still to come" needs lesson 6's prefix cache; the summary of lesson 6 is just enough.
2. UNEXPLAINED: "the gap" (the place where something was changed or taken out) is not named before use. "The trail" is explained.
3. EXPLAIN BACK: The program replaces old tool results by one short line and keeps all that the model wrote. As steps: (1) before a request, count its tokens; (2) if above 6,000, take every old result longer than 200 characters, except the last two (or the last one, if two would still be too much); (3) put in its place the line that says it was deleted and can be called for again; (4) go on. Kept: calls and the model's own text; discarded: the result texts. In the example 6,288 became 3,384 tokens, two files were read again, and the task was solved after 18 calls. The trail keeps growing, so at some time nothing is left to take out and the try ends.
 Could not write: whether an already cleared window is cleared again in exactly the same way each time it passes 6,000 (I assume so).
4. QUESTIONS:
 - "And a file is still on the disk." What of results that cannot be had again: a test run before an edit, a command that changed something?
 - "Only the last two results stay". Why two, and why 200 characters?
 - "In the end the replies alone fill the window ... the try ends." Could one then compact? Can the ways be combined?
5. MISCONCEPTION: That nothing at all is lost because everything can be read again; true for files, not for every result.
6. FOLLOW: 5

## 2 Compaction
1. LOST AT: None in the main line. A light stop at "The last sentence, marked here, suspects read_journal, and that is wrong: the fault is in refund, in another file": the reader needs to remember from a figure caption that refund (in till.py) writes a positive amount.
2. UNEXPLAINED: "VOID" (in the quoted summary; explained only in RULES.md, section 7); "RULES.md" (first quoted here, shown in section 7). Neither blocks.
3. EXPLAIN BACK: (1) A request would exceed 6,000 tokens. (2) The program sends the old messages once more with a request for a summary: what was found, changed, run, still to do. (3) The model writes it, here 402 tokens. (4) The program deletes all after the task except the last call and its result. (5) It puts the summary in after the task; here 2,106 tokens. Kept: standing text, task, summary, last call with result; discarded: everything else. The summary kept the change, the failing test and the two numbers, but turned a guess about read_journal into the next step, which cost four calls; solved after 23 calls instead of 18.
 Could not write: what happens at the second compaction.
4. QUESTIONS:
 - "The program puts the summary in, as a message after the task." At the next compaction, is the summary summarised again? Do mistakes add up? (Section 6 shows 444 summaries for 130 tries, so this is the usual case.)
 - "The program sends the old messages once more, and at the end of them a request". Is that costly, or does the cache cover it?
 - "Solved, after 23 calls, five more than when old results were left out." So is compaction worse? (Answered in section 5, but the example points the other way.)
5. MISCONCEPTION: That compaction shortens the text mechanically (like zip) and is therefore true to it; or, from this single example, that it is worse than leaving results out.
6. FOLLOW: 5

## How far can you trust a summary?
1. LOST AT: None in the main line. Aside: "twelve models each wrote summaries for 200 tasks that had been solved without one, and one fixed model for each kind of task went on from them": two readings needed; "went on from them" and "with the best summaries" (best model? best of many?) must be guessed.
2. UNEXPLAINED: "the program's record of the try (lesson 13)" (forward pointer, meaning clear enough); aside: "CompAct-Bench", "4 billion parameters" is known to me.
3. EXPLAIN BACK: The first summary of each of 130 tries was compared with what had happened. In 47 no file had been changed by then; in 25 of these the summary still reports a change as made, often with tests that never ran. After the messages are gone nothing in the window can check it. Advice, untested: the program adds the list of changes and the last test result itself, and the model writes only what it understood and intended.
4. QUESTIONS:
 - "In 47 of the 130 the model had not changed a single file up to that moment." What about the other 83: how often are their summaries wrong?
 - "In 25 of these 47 the summary reports a change as made all the same." Why does compaction then come out best in section 5? The page never joins these two facts.
 - "This is advice; we did not test it." Why not, as it seems the obvious repair?
5. MISCONCEPTION: "More than half of all summaries are false": it is 25 of 47 selected cases, not of 130.
6. FOLLOW: 5

## 3 Notes
1. LOST AT: main line: "The notes come in: 1,680 tokens." Is 1,680 the size of the notes or of the window afterwards? The note shown is far shorter; I must guess it is the window.
 Second: "the first version was not run on the test". Which test? In this lesson "test" has meant the project's tests; here it seems to be the 46 tasks.
2. UNEXPLAINED: "the test" in the sense above; "pytest" (known to me); "B3 in Advanced".
3. EXPLAIN BACK: The model gets a tool, note, which adds text to NOTES.md. (1) Above 4,000 tokens the program adds a reminder. (2) The model writes a note while the code is still in view. (3) Above 6,000 tokens everything after the task goes except the last call and its result. (4) The program puts the notes in. Telling the model only once at the start failed: in 28 of 50 practice tries no note was written. In the example both faults were noted, but not how tests are started, and that cost ten calls; solved after 26.
 Could not write: whether the reminder is repeated after room was made, and whether later notes are added below the old ones without limit.
4. QUESTIONS:
 - "Something that nobody wrote down: how the tests are started." Why does the reminder not ask for it, or the program not add it?
 - "a file that the model writes during the work". Is that not the same as a summary written earlier? What is the real difference: time, or being a file?
 - "In 50 tries on other tasks ... no note at all in 28": why does a model ignore a plain warning?
5. MISCONCEPTION: That notes are true because they are written while everything is in view; or that notes stay in the window from the time they are written (they are in it, as a call, but are only "put in" after the clearing).
6. FOLLOW: 4

## 4 Fresh start with a handover
1. LOST AT: main line: "The second had changed nothing, so the third gets the same handover and begins at the same place." "The second" and "the third" what? Conversations; the word has to be supplied, and that a third conversation was started is not said before.
2. UNEXPLAINED: "a clean state" ("the code in a clean state, saved in git"); "the first part" does not occur here but in section 5.
3. EXPLAIN BACK: (1) A request would exceed 6,000 tokens. (2) The program compares the files with the start and writes the differences as a patch. (3) It begins a new conversation with the standing text, the task and the patch, 822 tokens here. (4) When that one is full, the same again. Kept: files and their differences; discarded: the whole conversation, also the last call. In the example the finding "another test still fails" was in no file and was lost, and the try ended at 30 calls unsolved. Anthropic's agents leave clean code in git, a file of what was done, and a feature list with passing or not yet.
4. QUESTIONS:
 - "It runs the tests in tests/test_journal.py: all pass." Why did it not run all tests, which would have shown the failing one?
 - "a new conversation gets the task and a short account". How is this different from compaction or notes, which also delete nearly everything after the task? A handover written by the model seems to be a compaction.
 - "Which single line ... would have saved our fresh start?" If that line is known, why was the weak handover measured and not the better one? The result then judges a poor version.
5. MISCONCEPTION: That a fresh start fails as an idea; what failed is a handover that holds only the patch. Section 5 gives the numbers without repeating this.
6. FOLLOW: 4

## 5 Side by side
1. LOST AT: main line: "So we ran the two ways once more from the same saved beginnings, with other random numbers, and fixed beforehand what would count." What would count is not said; it stands only in the closed aside ("the second pair alone, below 5%"). Then "Equal batches lie only 2 tries apart here" makes the next items puzzling: if equal batches differ by 2, why does 7 more for "old results left out" not count?
2. UNEXPLAINED: "batch" (one full set of 230 tries; guessed); "the two ways" (doing nothing and compaction; clear only from the next sentences); aside: "points", explained there; "the authors' correction for making three comparisons"; "If whole tasks change sides at random" is a test I know only roughly.
3. EXPLAIN BACK: From the saved beginnings all tries were continued in each way and solved tries counted: nothing 93, old results out 100, compaction 108, notes 89, fresh start 91, large window 116. Nothing and compaction were run a second time: 91 and 106, again 15 apart. So only compaction is said to help. Leaving results out is 7 above nothing and 8 below compaction, once: cannot tell. Fresh start and notes show no gain; 88 of 130 fresh-start tries ended at the call limit. The tasks are short, so nothing is said about work of hours.
 Could not write from the main line: the rule by which a gap counts.
4. QUESTIONS:
 - "Equal batches lie only 2 tries apart here" against "7 more than doing nothing ... We cannot tell." Which size of gap would be enough, 2 or 20?
 - "It is the only way to make room that we ran twice". Why were the others not run twice?
 - "Compaction is ahead by 15 both times." By what does it help, when so many of its summaries are wrong?
 - Is 108 against 116 for the large window a real loss? The page does not say.
5. MISCONCEPTION: "Compaction is the best of the four". Only "better than doing nothing" is shown; the table invites the ranking, and the question in the title ("which way saves the most tries?") asks for it.
6. FOLLOW: 3

## 6 When to compact
1. LOST AT: main line: "But by the standard of section 5 one batch is not enough". The standard has not been stated as one in the main line of section 5. Second, "The early one read 13% fewer tokens, by which equal agents also differ": not shown anywhere I have read.
2. UNEXPLAINED: "HarnessTax" (source name); "the usual setting" at 167,000 (of which window size?); "the same 13 tasks" (why 13 of 15?).
3. EXPLAIN BACK: The same compaction at 4,000 instead of 6,000 tokens solved 93 instead of 108, with 734 summaries instead of 444; run once, so no conclusion, but nothing speaks for early. In a published test Claude Code with Opus 5.5 on 15 long tasks solved 42.2% when compacting at 64,800 tokens, 66.7% at 167,000, 64.4% never, and early runs cost more. 15 of the 45 earliest runs were stopped by Claude Code; without them 64 against 77%. Rule: late, but with room for the summary, best at the end of a step.
4. QUESTIONS:
 - "and the runs cost more on average". Why, if the window is smaller? In our own test fewer tokens were read. (Cache lost each time? Work done twice? No reason given.)
 - "No task did better with early compaction". Why is early worse: more summaries, hence more mistakes? The reason is never stated.
 - "best at the end of a step": how would a program know that a step has ended?
5. MISCONCEPTION: That it was shown twice that early compaction harms; or that "late" means at the very last token.
6. FOLLOW: 4

## 7 Instruction file
1. LOST AT: main line: "how it is tested, what nobody may touch. In kiosk much of it stands in RULES.md". The file shown contains neither: it holds the shop's rules (rounding, offers, deposits). I looked for the test command and did not find it.
 Smaller: "So the number to compare with is their 108" (whose? the other lessons'); 108 is also compaction's number in section 5.
2. UNEXPLAINED: "enforced configuration" (quote; clear from the next sentence); aside "abstracts read". Nothing blocking.
3. EXPLAIN BACK: A text by people that the program puts in whole at the start of every conversation (CLAUDE.md, AGENTS.md). It survives because the program reads it from the disk, before the first task and after each compaction. It is paid for at every reply. With RULES.md in the standing text 98 of 230 were solved against 108 when only named: cannot tell; 71 tries opened it all the same. A study found no clear difference in solved tasks and up to 23% more cost. It is read, not enforced; a rule that must hold belongs in the program.
4. QUESTIONS:
 - "No gain." and "such files made no clear difference": then why have one at all, and why does the lesson end with "good for a few short facts"? The benefit is never shown.
 - "whole in the standing text ... 71": why did 71 tries open a file whose text was already in front of them?
 - "puts it in front ... again after every compaction": compaction kept the standing text, so why again? Is the instruction file part of the standing text or a message?
5. MISCONCEPTION: That an instruction file makes the agent solve more; or that the instruction file and the standing text are the same thing.
6. FOLLOW: 4

## 8 Skill
1. LOST AT: None in the main line that stops; slowest: "Vercel ... reports a skill about its framework that was not opened in 56% of the cases: 53% were solved, as many as without it. With a line in the instruction file that said when to use it, 79%. With a short index of the same texts right in the instruction file, 100%". Four percentages of two kinds (not opened, solved) in a row; "index" is not explained, and "nothing was left to choose" does not fit an index, from which one still chooses what to read.
2. UNEXPLAINED: "a short index of the same texts"; the "---" lines in the card; "share of passed checks" (as against solved tasks).
3. EXPLAIN BACK: A skill is a folder with instructions for one kind of work. (1) The program puts name and description of each skill into the standing text. (2) If a task fits, the model asks for it with a tool call and the rest of SKILL.md comes back as a result. (3) Other files are read, or scripts run, only when a step needs them; of a script only the output enters the window. The same page took about 1,000 tokens per reply as instruction file and about 40 as skill. The risk is that it is not opened. An opened skill is an ordinary message and goes at clearing unless the program puts it back. Skills by people helped in one test (33.9 to 50.5% of checks), those written by the agent made it worse.
4. QUESTIONS:
 - "Skills that the agent had written for itself made it worse". Why?
 - "With a short index ... 100%". Then should one prefer an index in the instruction file to a skill? The page leaves this standing.
 - "Its name and a short description always stand in the window." What with a hundred skills? (Like the price of many tools in lesson 3.)
5. MISCONCEPTION: That a skill is a program or an ability that the model gains; it is text that is read late. Or that the program decides when to open it.
6. FOLLOW: 4

## 9 What belongs where?
1. LOST AT: None in the main line. Short stop: "None of the five depends on the conversation, the one place that is certain to be cleared": right, but section 8 just said that an opened skill goes with the messages; the next sentences resolve it.
2. UNEXPLAINED: None.
3. EXPLAIN BACK: Five places: instruction file, skill, notes, project files, the program. Three questions sort: who knows it, which tasks need it, what if it is overlooked. Short and always needed: instruction file; for some tasks or long: skill; found during work: notes; state of work: project files; must never happen: the program; what the code says: nowhere. A file survives, but must come back into the window, by the program or by the model's request. In Claude Code, /compact summarises, /clear starts afresh, and after compaction the instruction file is read again.
4. QUESTIONS:
 - "notes, a file the model writes": the measurement showed no gain for notes; why recommend them here? 
 - "What must survive goes into a file." Does that include the rule that must never be broken, which the table gives to the program?
 - "of the files changed last the model gets only the names": is that good or bad, and does it then read them again?
5. MISCONCEPTION: "In a file, therefore the model knows it": the page warns of it in one sentence only.
6. FOLLOW: 5

## Summary for later
1. LOST AT: None.
2. UNEXPLAINED: "as a shortened history" (a new name for leaving old results out).
3. EXPLAIN BACK: Nothing that is only a message survives unless the program carries it over; a file survives. The program decides when and what is deleted, the model writes summary and notes. Then the seven ideas, one paragraph each.
4. QUESTIONS:
 - "The one way that solved more tasks here, twice": more than what? The words "than doing nothing" are missing.
 - "Nobody has to understand anything": so when would I choose this over compaction? No advice on choosing is given anywhere in the lesson.
5. MISCONCEPTION: That compaction beat the other three ways.
6. FOLLOW: 5

## End
Three places most likely to make a newcomer give up:
1. Section 5, "Is 15 more than chance?" and the list below it: the standard is hidden in the aside, and two yardsticks (20 tries, 2 tries) stand side by side without a word on which one judges the 7, the 8 and the 4.
2. The set-up with its table of numbers: about ten numbers before any of the ways is known, two of them 6,000 and two of them 47.
3. Section 8's "What it risks" (56, 53, 79, 100%), directly after 183 and 47 of 230.
(Close behind: section 4, "The second had changed nothing, so the third ...".)

The single change that would help most: state in section 5's main line, in one or two plain sentences before the results, the rule by which a gap counts ("we say that a way helped only if it was ahead in a second run too, by more than chance would give in 5 of 100 cases; ways that ran once get no verdict, however large the gap"), and say that this shows compaction better than doing nothing, not better than the other ways. Section 6 and the summary both lean on that rule.

Small repairs: "1,680 tokens" (say: the window then has); "the second / the third conversation"; section 7's sentence on what RULES.md contains; "the first version was not run on the test" (say: on the 46 tasks); one sentence on why compaction can help although many summaries are wrong.
