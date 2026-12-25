# Cold read, lesson 7, text_v1

Read: summaries l0 to l6, then text_v1.txt, nothing else. Figures were judged only from the captions and step text in the file.

## Opening: "The agent is close to the answer, and there is no room left" (with the figure "The end of the try in the small window")
1. LOST AT (main line): "In the large window finch solved 116 of the 230; if everything ends at 8,000, 93." Every earlier lesson said finch solves 108 with its usual large window. The likely cause (results cut at 6,000 characters instead of 20,000) stands in a bracket two paragraphs earlier and is not connected. A reader has to guess whether 116 is a new agent, chance, or an error. It gets worse in section 7, where the large window is 108 again.
2. UNEXPLAINED: "116" against the earlier 108; "best lesson 6" in "You need: lesson 0 ... and best lesson 6" (reads as "the best lesson"; meant: ideally); "CLAUDE.md", "skill" (named in the goals, explained later, acceptable).
3. EXPLAIN BACK: finch sends the whole conversation for each reply, and that text, the window, has a largest size. Here it is set to 8,000 tokens instead of 32,768, so that the end comes early. In the example try the model repairs one of two faults, and when it has just opened the file with the second fault, the next request would have 8,561 tokens, so the try ends. In the large window it was solved three calls later. 104 of 230 tries reach 8,000 tokens; 116 are solved in the large window and 93 if all end at 8,000. Could not write: why 116 and not 108.
4. QUESTIONS:
 - "In the large window finch solved 116 of the 230": is this the same finch as the 108 before?
 - "We now give it 8,000. That is little, but long tasks fill any window, only later.": do results from a tiny window hold for a real one of 200,000 or a million?
 - "Something has to go.": why not simply buy a larger window?
5. MISCONCEPTION: that the model notices that the window is full, or gets worse gradually; in fact the program cannot send the request.
6. FOLLOW: 4

## 1 Leaving old results out
1. LOST AT (main line): "The model asks for kiosk/till.py and kiosk/journal.py a second time, sees the fault, repairs it and runs all tests." The opening said that the model had "just opened" till.py after call 17, but here we branch off after call 14. Was till.py read before call 14 too? If yes, why did it not see the fault then? The page does not say that the comparison starts at an earlier moment than the ending shown in the opening.
2. UNEXPLAINED: "our try after 14 calls" (why 14: only inferable from the 6,000 limit in the next paragraph); "or one, if two are too large" (too large for what?); "masking, clearing" (names only, fine); "mostly a result / mostly written by the model" in the legend, against "Each block is one call with its result".
3. EXPLAIN BACK: The program frees room without asking the model.
 1. Before each request count the tokens of the window.
 2. Below 6,000 (three quarters of 8,000): send as it is.
 3. From 6,000 on: replace every old tool result by one fixed line; keep the last two results (or one), and all that the model wrote.
 4. Send the shorter window; if a file is needed, the model reads it again.
 Stored: the calls and the model's words. Discarded: the texts of old results. It costs one new computation of everything after the first change and saves the removed tokens at each later reply. In the example 6,288 becomes 3,384 tokens and the try is solved after 18 calls. The trail keeps growing, so in the end nothing is left to remove. Could not write: what "too large" means, what the program does when nothing is left.
4. QUESTIONS:
 - "And a file is still on the disk.": what about results that cannot be got again (a command's output, a file since changed)?
 - "Solved, after 18 calls.": the large window needed 20 (17 + 3). Is less room better, or is this chance?
 - "So make room seldom, and then much at a time.": then why wait for a fixed limit; how much is "much"?
5. MISCONCEPTION: that the call itself is deleted too, or that the model decides what is left out.
6. FOLLOW: 4

## 2 Compaction (with "How far can you trust a summary?" and "So far")
1. LOST AT (main line): "In 47 of them the model had not changed a single file up to that moment": "them" is the first summary of every try, but how many summaries there are (130) stands only in the closed aside's source line. 47 of what? Smaller: "Look at the marked sentence. It suspects read_journal": in the text it is not clear which sentence is marked (a visual may solve it).
2. UNEXPLAINED: "first 13 calls" beside "after 14 calls" (solvable: the last call stays, but not said); "the last test result is in the log" (which log? not introduced); "parameters" fine. In the aside: "CompAct-Bench", "that had been solved without one".
3. EXPLAIN BACK:
 1. The window passes the limit (6,000).
 2. The program sends the old messages once more, with a request for a summary at the end: what was found, changed, run, still to do.
 3. The model writes it (402 tokens).
 4. The program deletes all messages after the task except the last call and its result.
 5. It puts the summary after the task: 2,106 tokens, and the loop goes on.
 It keeps what was understood, not only the trail. But a guess (read_journal) became the next step and cost four calls; solved after 23. In 25 of 47 cases without any edit the summary claimed a finished change. So the program should add the facts it has: the list of changes and the last test result. Could not write: whether finch's compaction really adds these facts, and whether that helps.
4. QUESTIONS:
 - "So give the program the part that it knows for certain.": was this tried? Did it raise the 108? (Not said to be untested.)
 - "It sends the old messages once more, and at the end of them a request": why at the end? (Probably the prefix cache; not said.)
 - "The program puts the summary in": what happens at the second compaction, is the summary summarised again?
5. MISCONCEPTION: that a summary is a compressed copy with some detail missing, rather than a new text that may state things that never happened. The page fights this well; the remaining risk is to conclude that compaction is the worst way, while section 5 shows it as the best.
6. FOLLOW: 4

## 3 Notes
1. LOST AT (main line): "When the window reaches 6,616 tokens, everything after the task goes. The notes come in, and the last edit stays". The limit was 6,000 and up to here the "last call and its result" or the "last two results" stay; now "the last edit" stays. A reader must guess that the check comes only between replies and that the last call happened to be an edit.
2. UNEXPLAINED: "practice tries" / "the practice tasks" and "was not run on the test" (which test? the 46 tasks; recalled only from a mention in the lesson 3 summary); "pytest" (known to a Python user).
3. EXPLAIN BACK:
 1. finch gets a tool note, which adds text to NOTES.md; the standing text says that only notes stay.
 2. Above 4,000 tokens the program adds one reminder.
 3. The model writes notes while the old messages are still in view.
 4. Near the limit the program deletes everything after the task, puts the notes in and keeps the last edit.
 Without the reminder 28 of 50 practice tries had no note. In the example both faults were noted, but not how the tests are started, which cost ten calls. Notes can also go out of date. Could not write: the exact rule for what stays, and how notes are corrected if the tool only adds.
4. QUESTIONS:
 - "Whoever keeps notes must also correct them.": how, if the tool note only "adds a text"?
 - "how the tests are started. The model had read it in README.md": why not put that in the standing text? (Answered only in section 9.)
 - "A summary is written at the last moment, from everything at once.": is a note not just as likely to contain something invented?
5. MISCONCEPTION: that notes are memory for the next task. A link line denies it only by pointing elsewhere.
6. FOLLOW: 4

## 4 Fresh start with a handover
1. LOST AT (main line): none that stops me. A stumble: "The third start knows nothing of the second and begins at the beginning." It does get the list of changes; what it lacks is the second's findings, and the second changed nothing. "Knows nothing" seems to contradict the handover.
2. UNEXPLAINED: "the smallest of the four" (four sizes, of which the reader has seen three plus this; fine); "all wanted features" (from another kind of work, building a product; not introduced); the patch header is known from lesson 4.
3. EXPLAIN BACK:
 1. Near the limit, stop the conversation.
 2. The program compares the files with the start.
 3. A new conversation gets standing text, task and the list of differences, with the advice to check them.
 4. Repeat when that window fills.
 Kept: the changed files. Discarded: all messages, so also every finding. 6,288 tokens become 822, all of it true. In the example the knowledge that one test still failed was lost, and the try ended unsolved at 30 calls. Anthropic's agents leave clean code in git, a progress file and a list of features marked passing or not.
4. QUESTIONS:
 - "In our version the model writes nothing at all.": is a test of the weakest possible handover a fair test of a fresh start?
 - "The program had it.": then why did you not add this line and measure it?
 - "Fresh start with a handover": how does it differ from compaction with a very short summary, since compaction also keeps only task and summary?
5. MISCONCEPTION: that the 30 calls start anew with the new conversation. The page says "the limit of 30 calls" without saying that all conversations of a try count together.
6. FOLLOW: 4

## 5 Side by side
1. LOST AT (main line): "the ways share their beginnings, and 'nothing done' ends exactly where the others go on." By sections 1 to 4 the others go on from 6,000 tokens and "nothing done" ends at 8,000, so this is not the same place. And the reason why sharing beginnings lets a smaller difference count is not given, although lessons 3 and 4 taught "more than 9 points". Fifteen tries are 6.5 points, less than 9, so the bold "Compaction helped" breaks the rule the reader has learned.
2. UNEXPLAINED: "of the 130 tries that got a fresh start" (the opening said 104 reach the end; that 130 reach 6,000 is never said); "large window 116" against 108; "tokens read" for the large window (26.4 million) being the highest although nothing extra is done (inferable from lesson 6); "points" in the main line is mixed with tries. Aside: "The range ... draw other tasks from our 46" (known from before).
3. EXPLAIN BACK: All 230 tries were continued in each way. Solved: nothing done 93, results left out 100, compaction 108, notes 89, fresh start 91, large window 116. Only compaction is clearly better than doing nothing; seven more tries is too few to tell; notes and fresh start show no gain. 88 of 130 fresh starts ended at 30 calls. The tasks are short and the model is small, so notes and handovers are not refuted for long work. Could not write: why 15 tries (under 9 points) is enough here, in the main line.
4. QUESTIONS:
 - "Compaction helped: 15 tries more than doing nothing.": is that not less than two equal agents may differ?
 - "Notes and the fresh start showed no gain": how can going on be worse than stopping? (26 tries between 6,000 and 8,000 that would have finished undisturbed? Not said.)
 - "88 ended at the limit of 30 calls": would a higher limit change the order of the ways?
5. MISCONCEPTION: a ranking "compaction > leaving out > fresh start > notes", though the difference between the first two is never judged in the main line.
6. FOLLOW: 3

## 6 When to compact
1. LOST AT (main line): "It was not cheaper either. 'Tokens computed' are those that the server could not take from its prefix cache". The section before measured "tokens read", this table measures "tokens computed", explained only after the table; and "nothing done" costs 1.7 million against 5.4, which the text does not comment on. Recoverable. The second table: "after the authors' correction for several comparisons" is not explained.
2. UNEXPLAINED: "correction for several comparisons"; "the usual setting" 167,000 (of what window size?); "HarnessTax", "Terminal-Bench 4" (source line); "models work worse with very full ones" (lesson 6 called this unsettled for agents, here it is said without that reserve, though as part of a tempting rule).
3. EXPLAIN BACK: The same compaction was started at 4,000 instead of 6,000 tokens. It solved 93 instead of 108, wrote 734 summaries instead of 444 and computed 6.1 instead of 5.4 million tokens. Tokens computed are those read minus those from the prefix cache; each compaction makes the text after the change new. In a published test with Claude Code compaction at 64,800 tokens solved 42.2% for $20.17, at 167,000 66.7% for $13.76, and never compacting did about as well. So: late, but with room left for the summary, and best at the end of a step. Could not write: how much room the summary needs, how a program would recognise the end of a step.
4. QUESTIONS:
 - "compact late, but while there is still room for the summary itself": how late is that in a real window?
 - "'Never' did as well as the usual setting there": then is compaction only a makeshift for windows that are too small?
 - "choose the end of a step": can the model itself ask for a compaction?
5. MISCONCEPTION: that early compaction is proven harmful for finch; the page says that 7 points alone prove little, but the summary line sounds firmer.
6. FOLLOW: 4

## 7 Instruction file
1. LOST AT (main line): "only named / 108 / 183 / 60,836": the large window had 116 two sections ago, now 108. The words "in the usual large window" do not tell that results may be 20,000 characters long again. Second: "Those that did not have it before them now had it, and many tasks can be solved from their own words and the tests." The first half says why it should help, the second why it does not; "their own words" (the tasks'?) is hard to resolve.
2. UNEXPLAINED: "tokens read, middle try" (the median, not said); "opened it: 71" with the text already in front (why open it?); "made no significant difference". Aside: "This round" / "turned this round" is readable.
3. EXPLAIN BACK: An instruction file is written by people beforehand and put whole into the front of every conversation by the program. It survives because it is read from the disk again and is not a message. It costs its length at every reply. With RULES.md in the standing text finch solved 98 instead of 108, so no difference can be told; most tries (183) read it anyway. A study found no significant gain and 20 to 23% more cost. The file is read, not enforced; what must never happen belongs in the program. Could not write: why 71 tries opened a file they already had.
4. QUESTIONS:
 - "It is read with every reply": lesson 6 said that a fixed front costs a tenth or less after the first time. Is 290 tokens worth worrying about?
 - "No gain.": if it helps nobody here and nobody in the study, why have one? The recommendation "a few short facts that every task needs" has no evidence beside it.
 - "Files that people had written did better": better than none, or only better than those of a model?
5. MISCONCEPTION: that RULES.md is kiosk's instruction file. It is a file that is only named, put in front for one test, and by section 9's rule much of it (offers, deposits) would not belong there.
6. FOLLOW: 4

## 8 Skill
1. LOST AT (main line): "finch shows the same thing on a small scale, for a file that is only named is a skill without the folder: in 183 of 230 tries the model opened RULES.md". It parses badly at first ("for a file" reads as a preposition), and the comparison must be worked out: name = description, opening = choosing.
2. UNEXPLAINED: "about 40" tokens (the description only; inferable); "passed checks" against "solved"; "8 to 11.5 points"; "a tool call like any other" (which tool: a special one, or reading the file?). Source line: "18 pairs of agent and model".
3. EXPLAIN BACK: A skill is a folder with SKILL.md.
 1. The program collects name and description of every skill and puts them in the standing text.
 2. If a task fits, the model asks for the skill by a tool call, and the rest of SKILL.md comes back as a result.
 3. Further files are read, or scripts run, only if a step needs them; of a script only the output enters.
 The same page cost about 1,000 tokens of each reply as an instruction file and about 40 as a skill. The risk is that the model does not open it: 47 of 230 for RULES.md, 56% at Vercel. Skills written by people helped (33.9 to 50.5%), those written by the agent itself harmed.
4. QUESTIONS:
 - "with a tool call like any other, and the text comes back as a result": then it is an old result; is it lost at the next compaction? This is the question of the whole lesson and it is not answered.
 - "raised the share of solved cases from 53 to 79%": is 53 the share with the skill, or without anything? 
 - "Always in the window: name and description": what if there are a hundred skills?
5. MISCONCEPTION: that a skill gives the model a new ability or runs by itself; it is text that the model may choose to read. Also that skills survive clearing as the instruction file does.
6. FOLLOW: 4

## 9 What belongs where?
1. LOST AT (main line): "You now have five places for a piece of knowledge." They are not named, and the table has six rows, one of them "nowhere". The reader counts back, and the first four "ways" of the lesson are not the same as these places. "None depends on the conversation" is then said of "all of them".
2. UNEXPLAINED: "lesson 10" program rules (a pointer, fine); "/compact", "/clear" explained in place.
3. EXPLAIN BACK: Three questions sort knowledge: who knows it, which tasks need it, what if it is overlooked. Short and always needed: instruction file. Long or for one kind of task: skill. Found while working: notes. State of the work: the project's own files, including a failing test. Must never happen: the program. Already in the code: nowhere. All of these outlive the conversation.
4. QUESTIONS:
 - "found out while working on this task / notes": but notes showed no gain (89 against 93). Why recommend them without a word on that?
 - "What must survive goes into a file.": compaction, the best way in section 5, is not a file. How do the two fit together? Should one use both?
 - "of the files changed last the model gets only the names": does the full text of an opened skill come back?
5. MISCONCEPTION: that writing something to a file is enough. The file must also come back into the window, by the program or by a call of the model.
6. FOLLOW: 4

## Summary for later
1. LOST AT: none.
2. UNEXPLAINED: none.
3. EXPLAIN BACK: Messages are lost unless the program carries them over, shortened, summarised or as notes; files survive by themselves. The program decides when and what is deleted, the model writes summary and notes. Seven ideas are repeated. The next lesson asks when steps should be fixed beforehand.
4. QUESTIONS:
 - "choose between four ways of clearing it": which should I take first? The numbers (108, 100, 89, 91) and a recommendation are missing here.
 - "What stands in a file survives by itself.": who tells the new conversation that the file exists?
5. MISCONCEPTION: that the four ways are equal choices; the measured result is not in the summary, except for the moment of compaction.
6. FOLLOW: 5

# End
Three places most likely to make a newcomer give up:
1. Section 5, "How large must a difference be? ...": the learned rule of 9 points is set aside in one sentence that does not give the reason and that seems not to match the limits (6,000 against 8,000).
2. The changing baselines: 116 (opening, section 5) against 108 (section 7 and all earlier lessons), 104 against 130 tries, and 108 meaning both compaction and the usual finch.
3. Section 1, the restart of the example: opening ends at call 17 with till.py just opened, section 1 continues from call 14, and till.py is read "a second time".

The single change that would help most: one short paragraph (or small box) before section 1 that fixes the set-up of the experiment for the whole page: the window ends at 8,000, room is made from 6,000 (130 tries get there, after 14 calls in our example, 104 reach 8,000), results are cut at 6,000 characters, therefore 116 and not the 108 of earlier lessons, and all ways except the notes continue the very same tries, so a difference can come only from tries that reach 6,000. Section 5 can then use this to say why 15 tries count here, and section 7 can say that it is back at the usual setting, 108.
