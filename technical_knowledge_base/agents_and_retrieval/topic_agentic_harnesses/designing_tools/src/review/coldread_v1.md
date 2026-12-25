# Cold read, lesson 3, text_v1

Read: summaries of lessons 0 and 1, then text_v1.txt. Lesson 2 is unfinished, so unknown to me. I read the text only, not the drawn figures.

## Opening ("The model knows what it wants, and nobody has given it that")

1. LOST AT: None. (The title's "that" has no clear referent until the figure is read; a stumble, not a stop.)
2. UNEXPLAINED: "a record" ("find out from a record which tool is missing"): the page never says that a record is the saved list of all calls of a try (maybe an unfinished lesson). "third try": that each task is tried five times comes only in section 1.
3. EXPLAIN BACK: finch has three tools, read_file, edit_file and run_command, and nobody asked whether they are good. In one real try of a small task the model opens a file that does not exist, and twice asks for a tool that does not exist. The try is still solved. The model wanted to know which files there are and had no direct way to ask. The lesson keeps model and loop fixed, changes only the tools, and asks whether the same model does better.
4. QUESTIONS:
   - "finch solves it." If it is solved anyway, what do the three lost calls cost?
   - "It is easy to blame the model." It had run_command and ls from the start; why did it not use that first?
5. MISCONCEPTION: that the missing tool made finch fail, so that adding it will solve more tasks.
6. FOLLOW: 5

## 1 A missing tool

1. LOST AT (main line): "The range says how far the difference moves if we draw 46 tasks out of ours again and again and count anew: here from 8 points fewer to 5 points more." Missing: "the range" arrives with "the" but without its 95% and without the difference it belongs to. I must work out 100 - 103 = -3 tries = -1.3 points myself. "Points" is not said to be percentage points of the 230 tries, and drawing 46 out of 46 makes sense only if the same task may be drawn twice, which is not said. Lesson 0's summary (in a closed box) helps me recover, but I had to go back.
2. UNEXPLAINED: "points"; "The range" (95% not repeated); "wrong turns" (used as a count, never said which calls belong to it); "practice tasks" and "test" (only in a closed aside, yet section 4's main line needs them); "temperature 0.7", "thinking part" (source line only).
3. EXPLAIN BACK: A missing tool is something the model needs again and again and can get only by a detour. The counting: take 230 tries (46 tasks, five each), count calls to tools that do not exist and calls for files that do not exist. That was 141 and 178, and both come from not knowing the file names. A fourth tool, list_files, was added, nothing else changed, and the tasks were run again beside a second unchanged run. Missing-tool calls fell to 3 and missing-file calls to 50, but solved tries were 100 against 103, with a range that contains 0. So "better" has three meanings: more solved, cheaper, fewer wrong turns. Could not write: how the range is calculated in steps.
4. QUESTIONS:
   - "We compare with 'plain again', which ran together with the other changes of this lesson." Why does running together matter, if nothing changes between runs? And why not use both plain runs?
   - "calls for files that do not exist ... 50": why does the model still guess 50 times when it has the list? (The figure shows one guess before it lists; no reason is given.)
   - "tokens read in the middle try": 14 calls instead of 17.5, yet 62,199 is above the first plain run's 60,836. So was anything saved, or is this also chance?
5. MISCONCEPTION: "contains 0" means "list_files has no effect on success". The text says "cannot tell", but the next paragraph ("How can that be?") explains why there is no gain, as if that had been shown.
6. FOLLOW: 4

## 2 The interface of a tool

1. LOST AT (main line): "It still contains 0, so we cannot tell, but of our four changes this one came closest." Missing: which four changes. Only two have been met (list_files, full descriptions); the other two come in sections 3 and 7. Everything before that sentence is clear.
2. UNEXPLAINED: "our four changes"; "cd is forgotten after each command" (explained only in section 5); "a long file will be cut" (explained in section 3); "ls -R" (shell, fine for me).
3. EXPLAIN BACK: The interface is the five texts the model can see: name, description, arguments, result, error. The first three stand in the window before the first reply, the other two come after a call. The model never sees the code, so what is not in the texts does not exist for it. A description should read as if for a new colleague: what, when, what comes back, what it does not do. Fuller descriptions gave 118 against 103 solved of 230 (still not certain), and calls to missing tools fell from 127 to 15, perhaps because one sentence said how to list files.
4. QUESTIONS:
   - "only 15 calls went to tools that do not exist, against 127": so a sentence did nearly the same as the new tool of section 1. Which of the two should I choose, and what happens with both together?
   - "by far the most important factor in tool performance" / "Is that so for finch?": the answer "we cannot tell" stands beside the quote. Should I believe the quote?
   - "a name that it would guess anyway needs little explanation": then why did we not call the tool list_directory, the name it guesses most? (The reason is in section 1's aside, so it counts as given, but a skipper has it open.)
5. MISCONCEPTION: longer descriptions are proven to solve more tasks (118 against 103 looks like a win).
6. FOLLOW: 4

## 3 A good result

1. LOST AT (main line): "Both copies together do not fit into the window, which we set to 32,768 tokens." Missing: how many tokens 20,000 characters are. With "a token is often a word or part of one" I guess about 4 characters each, so two copies are about 10,000 tokens and would fit easily. The log must cost far more tokens per character, and the page does not say so.
2. UNEXPLAINED: tokens of one copy of the journal; "finch has to stop" (what finch does when the window is full: maybe an unfinished lesson); "with parts" (figure name for the changed read_file, not introduced as a name).
3. EXPLAIN BACK: A good result gives what the next step needs, says what was left out and how to get it. finch cut the journal after 20,000 characters and said only that something was missing, so the model read the same part again and filled the window. The new read_file works so: (1) take path and optional first_line; (2) return at most 100 numbered lines from there; (3) add a first line that says which lines, and a last line that says how many remain and which first_line comes next. Cut results fell from 41 to 2, full windows only from 10 to 6, solved 110 against 103 (cannot tell). It also raised refused edits from 29 to 53, 14 of them because the line numbers were copied. Could not write: when a try ends for a full window, in numbers.
4. QUESTIONS:
   - "In 14 of them the model had copied the line numbers": and the other 10 or so extra refusals? And why keep line numbers at all if they do harm?
   - "a model can also fill its window in eight small steps, and one did": so is a long file never solved by paging? Should the model search instead of read?
   - "We had said so in the description": section 2 said that a description repairs what the model does not know. Why did it not help here?
5. MISCONCEPTION: reading in parts saves the window. The parts stay in the window too; only not reading the rest saves it.
6. FOLLOW: 4

## 4 A useful error

1. LOST AT (main line): "We compared the three on the ten practice tasks, five tries each." Missing: "practice tasks" is explained only in a closed aside of section 1; a reader who skipped it does not know that they are other tasks than the 46, nor why these were used here.
   Second stop, same paragraph group: "We compared eight set-ups on only ten tasks" : only some of the eight have been named.
2. UNEXPLAINED: "practice tasks", "the test tasks" as a contrasting pair; "eight set-ups"; "finch's own kind" is clear from the bullets; "exit code 0" is used in the question and explained in its aside.
3. EXPLAIN BACK: A useful error says what was wrong, whether anything changed, and what to do next. The same failed call was answered in three ways: "Error", finch's "no such file", and a helpful text that lists the files. After finch's own error the next call failed too in 27 of 69 cases, after the helpful one in 3 of 39. Yet the helpful version solved 37 of 50 practice tries against 43 for both others, and the authors do not know why. The list tells which files exist, not which one to change. An error should be short and come back as a result, not stop the program.
4. QUESTIONS:
   - "So the helpful errors did worse here ... We do not know why." Then why does the lesson still tell me to write helpful errors? The advice and the only measurement of success point in opposite directions.
   - "the range is from 22 to 2 points fewer": this is the only range in the lesson without 0. By the rule used so far this is a real loss; why is it called chance here, when the others are judged by the range alone?
   - "'Error': 43, finch's own: 43": so the bare word "Error" was as good as a real message?
5. MISCONCEPTION: either "helpful errors are harmful" or, by skipping the paragraph, "helpful errors solve more tasks".
6. FOLLOW: 4 (every word is followable; the conclusion is not)

## 5 Arguments

1. LOST AT: None in the main line. (Smallest stumble: "Many servers can also hold the model to it while it writes, so that a fifth value cannot appear": how is not said, only linked.)
2. UNEXPLAINED: "In the schema this is an enum" ("schema" is known only as "JSON Schema" from lesson 1); how a server "holds the model to it".
3. EXPLAIN BACK: Error-proof arguments make a likely mistake impossible to write or refuse it before harm. Four means, weakest to strongest: say what goes in; ask for fewer values, with defaults; list the allowed values (enum); check and refuse what is unclear. edit_file refuses if the old text is not there exactly once, since guessing would make a quiet mistake. Anthropic's team required absolute paths after their model got lost with cd; finch starts each command in the project folder instead.
4. QUESTIONS:
   - "from the weakest to the strongest": why is refusing after the call stronger than an enum enforced while writing, which makes the mistake impossible?
   - "Many servers can also hold the model to it while it writes": does finch's server do so? If not, what happens with a fifth value?
   - "They did not write a longer warning": did absolute paths measurably help? (The source line says that no number was given.)
5. MISCONCEPTION: that an enum in the description by itself stops the model from writing another value.
6. FOLLOW: 5

## 6 The price of a tool

1. LOST AT: None in the main line; every step of the sum can be redone (4,069 - 850 = 3,219; times 16 = 51,504).
2. UNEXPLAINED: "the page on MCP" (MCP is a bare name to me; maybe a later lesson); "vLLM 0.35.0" (source line).
3. EXPLAIN BACK: The price of a tool is the tokens of its description times the number of replies, used or not. Calculation: count the first request with and without the tool, take the difference, multiply by the replies of a try. list_files: 54 x 16 = 864, little beside 60,836. Twenty tools: 3,219 x 16 = 51,504, almost another whole try. A second price is choice: similar tools make a wrong pick more likely. Keep a tool only if the model asks for it or fails without it.
4. QUESTIONS:
   - "may pick the wrong one": did the 20 extra tools make finch solve fewer tasks? Only their tokens were counted, and the page does not say that no such run was made.
   - "a tool earns its place if the model asks for it, or fails without it": list_files is asked for, but finch does not measurably fail without it. Does it stay?
   - "a program can show the model a few at a time and let it search for the rest": how would the model search for a tool it has never seen?
5. MISCONCEPTION: that a tool costs only when it is called, or (from the closed aside) that caching makes many tools free.
6. FOLLOW: 5

## 7 One shell or special tools

1. LOST AT (main line): "Over all tries together the difference is smaller, 1.13 times (0.98 to 1.30), and we cannot tell whether there is one." Missing: just before, the middle try read 106,522 against 66,829, about 1.6 times. Why the total gives only 1.13 is not explained, nor that a range of a ratio is compared with 1 and not with 0.
2. UNEXPLAINED: "1.13 times (0.98 to 1.30)"; "the limit of 30 calls" (maybe an unfinished lesson); "quoting rules of the shell" (I know them); "Harnesses for training and evaluation" (link name only).
3. EXPLAIN BACK: A shell runs typed commands, so it can already do what read_file and edit_file do. The difference is what can go wrong unseen: sed turned [\s\-] into [s-], and the answer was still exit code 0. edit_file has no second language in between. With the shell alone 102 of 230 were solved against 103, so no visible difference in success, but more tries hit the limit and the middle try read more. In an older test with another small model the shell alone solved 2% and file tools 52%. Special tools also give the program a place to refuse, log, show or undo.
4. QUESTIONS:
   - "the shell alone solved 2% and special tools for files 52%": why so far from 102 against 103? Is it the model or the tasks?
   - "It can say no to one file and yes to another": but finch keeps run_command beside edit_file, so does refusing protect anything? (Answered only in the closed answer.)
   - "We took read_file and edit_file away": what happens with special tools only and no shell?
5. MISCONCEPTION: shell alone is just as good (102 against 103), or that having edit_file already makes tests/ safe.
6. FOLLOW: 4

## 8 What do better tools buy?

1. LOST AT (main line): "In only 2 of 72 comparisons could it detect a difference in success, and in none after a stricter calculation." Missing: what was compared (eight models, three programs: how that makes 72), and what the stricter calculation is and why it is right.
2. UNEXPLAINED: "a stricter calculation"; "72 comparisons"; "11 set-ups"; "more refused edits" is listed among repaired wrong turns though it is a harm; "batch" (caption).
3. EXPLAIN BACK: A change of tools is judged by two numbers: tasks solved and cost of a try. None of the four changes had a range without 0, so the authors cannot tell for any. Wrong turns clearly changed, but they are not the goal. In 2024 SWE-agent's tools solved 18.0% against 11.0% with a shell; at the end of 2026 HarnessTax found hardly any difference in success but a dearer program cost 1.33 times as much in the middle case. The likely reason: strong models work around poor tools, paying in calls and tokens. So tools that hide something cost tasks, clumsy tools cost turns and often money. Could not write: how much each of the four changes saved in tokens (only in the figure, which my text lacks).
4. QUESTIONS:
   - "keep the change only if success or cost got better": by this rule, which of our four changes do we keep? None has a proven gain in success, and list_files saved no visible tokens. Yet "they are worth repairing" stands a few lines above.
   - "A difference of a few points would be hidden in our counts": how many tries would I need to see 5 points? I am told to test my change and not whether my test can answer.
   - "The likely reason for the change: a strong model finds its way round a poor tool, as finch did with ls": finch is a small model and did it too. So does it need a strong model?
5. MISCONCEPTION: "our counts prove that tools do not matter", or, from the summary sentence, "our better tools saved money".
6. FOLLOW: 4

## Summary for later

1. LOST AT: None.
2. UNEXPLAINED: nothing new.
3. EXPLAIN BACK: The same model does better with better tools because it can work only with what they tell it. A tool that hid something needed, once repaired, wins tasks; a clumsy one, once repaired, saves wrong turns and often money. This lesson's own counts showed only the second kind. The eight ideas are repeated in one or two sentences each.
4. QUESTIONS:
   - "Where a tool hid something the model needs, a better one wins tasks": the cut journal hid something the model needed, and its repair did not measurably win tasks. Is that not a counterexample?
   - "In our own counts we saw the second kind only": fewer wrong turns, yes; was money saved as well?
5. MISCONCEPTION: that idea 4 (useful error) was confirmed by the measurement; the summary does not mention that it did worse.
6. FOLLOW: 5

## End

Three places most likely to make a newcomer give up:
1. Section 4, "helpful: 37, each of 50 ... We do not know why", followed at once by "How to write one". The lesson measures its own advice as worse, sets aside the only range without 0, and then teaches the advice. A newcomer no longer knows what the ranges are for.
2. Section 1, the paragraph after the table: "points", "the range", "plain again" and "contains 0" all at once, with the difference itself (100 against 103) left to the reader. All later sections rest on it.
3. Sections 7 and 8, the dense number paragraphs: "1.13 times (0.98 to 1.30)" after a middle try 1.6 times as long, then "2 of 72 ... none after a stricter calculation".

Single change that would help most: explain once, in the main line of section 1, how every comparison in the lesson is read, worked on the list_files numbers: 100 against 103 of 230 is 1.3 percentage points fewer; the 95% range is -8 to +5; it contains 0, so we cannot tell; 46 test tasks and ten practice tasks, and what each is for; and what we do with a change when we cannot tell (keep it for fewer wrong turns, or drop it?). Then use that same reading in section 4 to say plainly why the helpful error is still advised, and in section 8 to say which of the four changes finch keeps.
