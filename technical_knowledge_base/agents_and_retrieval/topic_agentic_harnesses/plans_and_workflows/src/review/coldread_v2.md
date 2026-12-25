# Cold read, lesson 8, text v2

I read the main line first, then the asides. Figures were read only as their text and step lists; what a drawing shows without words I could not judge.

## 0. Opening: "The same three steps repair one fault and miss the next"
1. LOST AT: None. (Small stumble, main line: "takes the piece cl\" for the price". One has to rebuild the comma cutting by hand; it works out.)
2. UNEXPLAINED: "Scaffolding", "Plan mode", "Workflow patterns" in the list of ideas, as expected in a list. Nothing else.
3. EXPLAIN BACK: Up to now the model chose every step. Repairs seem to need the same three: find, change, test. A program that fixes these steps repairs format_money (4 of 5 tries) and never the price list (0 of 5), because the faulty file, catalog.py, was not opened in step 1 and cannot be opened in step 2. All 46 tests pass in both cases, since none loads such a file. The question is who chooses the next step. Nothing I could not write.
4. QUESTIONS:
   - "in the second step it cannot open a file any more": why forbid it? (Section 1 shows that it is forbidden; section 2's aside says the path is strict.)
   - "46 tests pass; none of them loads such a file": would a test for it have saved the path? (Section 1: nothing comes after step 3.)
5. MISCONCEPTION: that the path fails mainly because it opens the wrong file. Section 2 corrects this late (170 of 186 had the right file open).
6. FOLLOW: 5

## 1. Fixed path
1. LOST AT: None.
2. UNEXPLAINED: STEP_1, STEP_2, STANDING_TEXT and LIST_OF_FILES are not glossed in the sentence before the code, but the names and the step list make them clear.
3. EXPLAIN BACK: A fixed path is a program that calls the model in steps laid down beforehand. Loop as steps: (1) messages = standing text, task, list of files, order 1; (2) call the model with only the reading tool, append its reply; (3) carry out its calls, append the files' text; (4) append order 2, call the model with only the editing tool; (5) put the change into the file; (6) run the tests, return the result, end. Stored: the message list; the second reply and the test result are not sent to any model. The example took two replies, 2,102 tokens read, 166 written, 4 seconds. If the tests fail, nothing follows. I could write all of it.
4. QUESTIONS:
   - "For both together it was given 2,102 tokens to read": the mean in section 2 is 13,000 for the same two replies. Why six times more? (Presumably larger files; not said.)
   - "after step 3 comes nothing: finch ended with a broken file": why does the program not at least put the old file back?
   - "In step 1 the model is offered only the tool for reading": what if it asks for another tool, or for nothing? (Section 2 shows the first case, not the second.)
5. MISCONCEPTION: that a fixed path uses no choice of the model at all. The page counters this well ("Which files, was its choice").
6. FOLLOW: 5

## 2. Free loop
1. LOST AT: main line, mild: "The path solves 28 points less than the loop. That is no accident: this loop solved between 88 and 108 in our batches (lesson 3), and even against 88 the path is 19 points behind." I have to convert 88 and 44 of 230 into shares myself, and the sentence is needed to see why 108 is not just a lucky batch. I could do it, so not a full stop. In the asides: none.
2. UNEXPLAINED: "batches" (known only loosely from lesson 3: equal runs); "typically for seven calls" (median or mean?); "Ranges: Advanced, A2" (pointer only).
3. EXPLAIN BACK: In a free loop the model chooses after each result what comes next. On the price list the loop solved 5 of 5, the path 0 of 5, because the loop can look again and change again. On 46 tasks with five tries each, the loop solved 108 of 230 at 114,000 tokens a try, the path 44 at 13,000. Tokens for each solved try are all tokens divided by solved tries: about 243,000 against 69,000. The loop's gain has two parts: the first change was right in 71 tries against 44, and 37 more became right by a later change, 29 of them after a command in between. A file never opened is seldom the reason. All of it could be written from the page; the division behind 69,000 and 243,000 I had to infer.
4. QUESTIONS:
   - "in 170 of its 186 unsolved tries every file that had to be changed was open": then why is the loop's first change right more often? "It may look around before that" is offered, but the needed file was open on the path too. The real reason stays open.
   - "Even counted for each solved try it is cheaper": then why not run the path several times? (The aside treats path then loop, not path repeated.)
   - "30 of the 46 tasks were never solved on it": are these the tasks the loop solves by a second change?
5. MISCONCEPTION: that the loop wins because it can open more files. The lead example teaches exactly this, and the correction is one late paragraph.
6. FOLLOW: 4

## 3. Workflow patterns
1. LOST AT: main line: "Nothing is chosen any more." (Side by side.) Does it mean that the model chooses nothing, or that nobody does? The program's author chose the three questions. I had to guess the first. Asides: none.
2. UNEXPLAINED: "gate" (clear from its use); in the aside "SWE-bench Lite" and "32.0% at $0.70": the task set's name is not explained, though "300 real repair tasks" stands before it.
3. EXPLAIN BACK: An arrow is one "what comes next". In a chain all arrows are the program's; in routing the model picks one of the arrows drawn; side by side all are taken at once; an orchestrator writes the list of parts, so it decides how many workers there are; with an evaluator one arrow goes back, chosen by a test (program) or by a second model; in the loop every arrow out of the model is the model's. It is not a ladder; ask whether the task needs a choice during the work. I could not write a program for any of these from the page, only name the shape.
4. QUESTIONS:
   - "The program puts the answers together": how, if the three answers contradict each other?
   - "The program starts one call, a worker, for each part": is a worker an agent with its own loop, or one reply? (Section 8 uses agents.)
   - "each suits a kind of task": were any of these shapes tried on finch? Only the ends were counted.
5. MISCONCEPTION: that the orchestrator is a boss that stays and steers the workers. On the page it only writes the list once.
6. FOLLOW: 4 (six shapes in a row, and only the first two are tied to kiosk clearly)

## 4. Plan
1. LOST AT: None.
2. UNEXPLAINED: nothing. "[ ]", "[x]", update_plan and standing text are all explained.
3. EXPLAIN BACK: A plan is a text of steps in the window. Algorithm: (1) the model calls update_plan with the whole list; (2) the program keeps the newest version; (3) before every reply it takes out the copy shown last time and puts the newest at the very end; (4) repeat. Stored: one version of the plan; discarded: the older shown copy. The program compares ticks with nothing. In the recorded try the model ticked "Test the change" without any change, and the task was not solved. All could be written.
4. QUESTIONS:
   - "The copy shown before the last reply is taken out": do the older versions still stand in the window as the model's own update_plan calls? The page does not say.
   - "So to know whether a step was done, look at the work, not at the plan": could the program refuse a tick when no file has changed?
   - "puts this version at the very end": is this so that the cached beginning stays unchanged (lesson 6)? Only "cannot be buried" is given.
5. MISCONCEPTION: that a tick is checked by the program. The page names and refutes it.
6. FOLLOW: 5

## 5. Wrong plan
1. LOST AT: main line, the table: "the file that the wrong plan names | 54 (5)". How can a try be solved that changed the wrong file? And without a plan, 7 of 19. I had to guess that this column includes tries that changed the right file as well, because the next column says "only other files". One sentence is missing. Asides: none.
2. UNEXPLAINED: "Breakfast bundle" and its saving (inferable from the plans); "in a typical try".
3. EXPLAIN BACK: For 12 tasks the authors wrote a right and a wrong plan and put it under the task; ten tries each. Solved of 120: 87 right, 62 none, 25 wrong. The right plan already holds the answer to where and why, so this does not show that planning helps. With the wrong plan 87 of 100 tries changed the named file or nothing; the 13 that left it did about as well as tries without a plan. One try refuted the plan and then took the task for finished. I could write all but the meaning of the solved tries in the first column.
4. QUESTIONS:
   - "It had refuted the plan and took that for the end of the task": why does the model not go back to the task? Only one try is told; are the 33 with no change all of this kind?
   - "a wrong plan was worse than none": is this a small model's weakness, or would a larger one resist?
   - "Nothing forced the model to follow it": what if the plan were marked as a guess? (Aside: not counted.)
5. MISCONCEPTION: that the 87 against 62 proves that planning helps. The page refutes it directly.
6. FOLLOW: 4

## 6. Scaffolding
1. LOST AT: main line: "Only the first difference in solved tasks is more than chance." No reason is given, not even that the study says so; each task was tried once, and I have just learned that equal runs differ by up to 9 points. I must take it on trust. In the aside on three tries: "This range only knows that other tasks could have been taken." Followed with effort, thanks to lesson 4's note.
2. UNEXPLAINED: "30B", "120B" (size; the caption "from small to large" suffices for this reader); "mixed with tries of the free loop" (run in between, so that both meet the same conditions? not said); "agent score" in the check question is fine.
3. EXPLAIN BACK: Scaffolding is a part of the harness that makes up for a weakness of the model. In a published test a to-do tool lifted one model from 13.6% to 25.2%; it often ended without a change (69% of runs, 28% with the tool). For three others no difference was shown. For finch: 91 against 108 of 230, and 63 against 52 of 138 with a larger model; both within what equal runs differ by, so no verdict, but more tokens read in both. Difference in points = share solved with minus share solved without. Rule: write down the weakness and measure again when the model changes. How the 12 points come from the 9 I could not calculate from the page.
4. QUESTIONS:
   - "For the others the price went up once and down twice": why would a tool that costs tokens make a run cheaper?
   - "Perhaps because our small model seldom stops early": how does a to-do list keep a model from stopping?
   - "in 86 of its 230 tries with it the model never wrote a plan": how did the 144 others do?
5. MISCONCEPTION: that the to-do tool harms small models and helps large ones (−7 and +8). The page says "cannot tell" twice, but the table invites it, and the published table shows the reverse.
6. FOLLOW: 4 (two tables, seven models and set-ups, two kinds of uncertainty)

## 7. Plan mode
1. LOST AT: None.
2. UNEXPLAINED: "the editing tools" against "a shell command" is clear from lesson 3. In the aside: "side panel", "current mode"; harmless.
3. EXPLAIN BACK: In plan mode the agent looks around and shows a plan before it changes things; a person approves, edits or answers. It is useful because a person can see a wrong direction before the first change. After the yes the model is free and may leave the plan. Editing tools are usually blocked, but a shell command may run and can change files, so it is an order of work and not a lock. All could be written.
4. QUESTIONS:
   - "\"usually blocked until you approve\"": when is it not blocked?
   - "it can leave an approved plan too": how would I notice that?
   - "Then correct the plan itself, so that only one text stands in the window": does the old plan not stay in the window as an earlier message?
5. MISCONCEPTION: that plan mode is read-only. Named and refuted.
6. FOLLOW: 5

## 8. Written workflow
1. LOST AT: main line, mild: "const missing = found.files.filter((file, i) => !audits[i])". For a Python reader the callback with (file, i) and the `!` are not explained; the sentence after it gives the meaning of the line, so I can go on. The example itself is well covered by its four steps.
2. UNEXPLAINED: "{ label: file }", "export const", "log(...)", the backticks with "${file}", ".ts"; none of them blocks the idea. "It says itself why" in the aside: "It" is the documentation.
3. EXPLAIN BACK: The model writes a program and an ordinary program runs it. Steps: (1) one agent lists the files, as data; (2) for each name start an agent with its own empty window, up to 16 at once; (3) store the answers in a list with one place for each file, null where an agent failed; (4) drop the empty places and return the rest. Only this result reaches the model that wrote the program. A failed file vanishes silently unless the program compares the list of files with the list of answers. The list itself comes from a model and should be compared with an ordinary command. All could be written.
4. QUESTIONS:
   - "nothing in the run can change them": who corrects the program if the first list is empty? It "works with an empty list"; does it report success?
   - "You can read the program before it runs": must I approve it? (Only the figure's caption hints at it.)
   - "every file on the list gets an agent": what does this cost against one loop? No figure is given, and lesson 9 is not announced here as the place for it.
5. MISCONCEPTION: that a program guarantees a complete audit. It guarantees that each listed file gets an agent, not that the list or the answers are right. The page says the first half clearly, the second (a wrong answer from an agent) not at all.
6. FOLLOW: 4

## 9. Summary for later
1. LOST AT: None.
2. UNEXPLAINED: nothing.
3. EXPLAIN BACK: Whoever chooses the next step should know what the choice depends on. Same steps for every task: write the path. Next step depends on the last result: free loop. In between: give away single arrows. A plan as text may be left; a plan as a program may not. Shapes can stand inside each other. All could be written.
4. QUESTIONS:
   - "a model often stops too early": how do I find out that mine does? (Count the runs that end without a change, as section 6 did; not repeated here.)
   - "The shapes can also stand inside each other": can a free loop start a workflow in the middle of its work?
5. MISCONCEPTION: that the table's last column is measured. For the patterns and the written workflow nothing was counted here.
6. FOLLOW: 5

## End
Three places most likely to make a newcomer give up:
1. Section 6: two tables, a published test and an own count, "more than chance" without a reason, and "cannot tell" by 9 or 12 points.
2. Section 2, after the results table: a dense run of numbers (28, 88 to 108, 19, a ninth, 69,000, 243,000, 30, 13, then 71, 44, 37, 29, 170 of 186).
3. Section 5, the table with counts in brackets, where tries that changed "the file that the wrong plan names" are nevertheless solved.

The single change that would help most: in section 5, say that the first column also holds tries that changed the right file as well (if that is so), so that "54 (5)" and "19 (7)" stop looking like a contradiction. It is the only place where I had to guess what a number means. Next in line: one half sentence in section 6 on who judged "more than chance", and how.
