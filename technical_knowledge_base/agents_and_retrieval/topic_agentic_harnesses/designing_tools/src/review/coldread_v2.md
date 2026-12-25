# Cold read, lesson 3 (tools), text_v2

Read as text only: where a figure's drawing is not in the text, I say so.

## 0. Opening: "The model knows what it wants, and nobody has given it that"

1. LOST AT: None. (The title is a riddle until the second paragraph; "that" has no referent yet. It resolves quickly.)
2. UNEXPLAINED: `grep -r "5"` is ordinary shell. Nothing else.
3. EXPLAIN BACK: finch has had three tools (read_file, edit_file, run_command) and nobody asked whether they are good. In one real try it needs nine calls, and three lead nowhere: one file that does not exist, and twice a tool that does not exist. It wanted to know which files there are and had no tool for that. The lesson leaves model and loop alone, changes only the tools, and asks whether the same model does better, and why. Nothing I could not write.
4. QUESTIONS:
   - "two calls later it asks for it again": it had just been told that the tool does not exist, so why does it repeat it? Never answered.
   - "finch solves it": if it is solved anyway, what is the harm of three lost calls? (Section 1 answers partly.)
5. MISCONCEPTION: that a wrong turn is why tries fail, so removing it will solve more tasks.
6. FOLLOW: 5

## 1. A missing tool

1. LOST AT (main line): "We compare with "plain again", 103. We had planned to use the first run, 108, and changed that after two of the four changes were counted, when we saw how far batches differ; A3 has both comparisons." Missing: which "two of the four changes" (the four have not been introduced; the next paragraph does that), why "plain again" is the fairer partner, and whether the choice alters the verdict. I had to read on and come back. A softer stop just before: "Three batches of the plain finch in this course solved 108, 103 and 88": the table shows two; where the 88 comes from is not said.
2. UNEXPLAINED: "the four changes" (used before they are named); "batch" (guessable: 230 tries); "A3", "A2" (parts of the Advanced tab, never said at the first use of A3); "without its thinking part"; "temperature 0.7"; "17.5" calls in the middle try (half a call: average of the two middle ones, not said); "the rule is in section 8" (used before it is given).
3. EXPLAIN BACK: Wrong calls tell what the model expected: 141 calls for missing tools, 139 of them for a list of files, and 178 for missing files. A fourth tool, list_files, brought these down to 3 and 50, but 100 of 230 tries were solved against 103. How a comparison is read:
   1. Difference: solved tries of one batch minus the other, divided by 230, in points (100 - 103 = -3, so -1.3).
   2. Range: draw 46 tasks out of the 46, the same one may come twice; compute the difference again; do this 10,000 times; the middle 95% is the range (-8 to +5). If it contains 0, we cannot tell.
   3. Measure: equal finches differ by up to 9 points (108 against 88), so a smaller difference counts as no effect even if the range leaves out 0.
   4. If we cannot tell, keep the simpler finch.
   Better has three meanings: more solved, lower price, fewer wrong turns; this gave the third. Could not write: whether a drawn task brings its five tries of both batches along (I assume so); why both a range and a measure are needed, beyond "the range does not know that".
4. QUESTIONS:
   - "We never offered one." Why then does the model ask for list_directory at all? Where does the name come from? The page never says (section 2 repeats the fact without a reason).
   - "The range does not know that." Why not? It draws tasks again, not tries; one clause would do.
   - "So equal finches lie up to 9 points apart": if only 20 of 230 tries or more can count, can this set-up see any realistic improvement at all? Would more tries per task help?
5. MISCONCEPTION: "we cannot tell" = "the tool does nothing". Second: that 9 points is a fixed law, not the largest gap seen in three batches.
6. FOLLOW: 3 (the story is a 5; the four-step reading plus the change of the comparison partner is a lot of statistics for the first section).

## 2. The interface of a tool

1. LOST AT: None that stops. Small stumble, main line: "If something is not in them, for the model it is not there." "Them" points back to the five texts, but the sentences in between speak of the Python code and tools; I had to look back.
2. UNEXPLAINED: "ls -R" (shell, fine); "493/595/850 tokens in the first request" are explained in the caption. "Only names" as a set-up was never said to have been run or not.
3. EXPLAIN BACK: The interface is everything the model can see of a tool: name, description, arguments, result, error. The first three stand in the window before the first reply; the other two arrive after a call. A description should be written as for a new colleague: what it does, when to use it, what comes back, what it does not do. Fuller descriptions brought 118 against 103 of 230, 6.5 points, range just below 0 to 14: promising, not certain. Calls for missing tools fell from 127 to 15, perhaps because the text names ls -R. Nothing I could not write.
4. QUESTIONS:
   - "The model asked for list_directory although no text mentioned it." From where does it know the name?
   - "it looks promising": 6.5 is below the 9 points of section 1, which "is no effect for us". So why promising? The page's own step 3 is not applied here, and the reader notices.
   - "by far the most important factor in tool performance": the makers say so; does the test here contradict it?
5. MISCONCEPTION: longer descriptions are better. (Section 8 corrects it, five sections later.)
6. FOLLOW: 5

## 3. A good result

1. LOST AT: None that stops. Nearest, main line: "The dead end is rarer: only 2 results were cut, against 41 of the plain finch." If read_file now gives at most 100 lines, which results were still cut? (Presumably those of run_command; not said.)
2. UNEXPLAINED: "written-twice" (task name, only in the caption; guessable). The figure's curves are not in the text; the caption is enough to know what they show.
3. EXPLAIN BACK: A good result is what the next step needs, plus a word on what was left out and how to get it. finch cut the 611-line journal after 20,000 characters without saying how to go on; the model read it again, two copies of about 16,300 tokens each overfilled the window of 32,768, and the try ended with nothing changed. The repaired read_file gives at most 100 numbered lines and ends with "To go on: first_line=101". Cut results fell from 41 to 2 and full windows from 10 to 6; solved 110 against 103, cannot tell. The line numbers caused 14 refused edits, so a change to one tool changes all that use its result. Nothing I could not write.
4. QUESTIONS:
   - "each with its number": why line numbers at all, if they broke the edits? What are they good for? No reason is given.
   - "It returns at most 100 lines": why 100? And if the whole journal is needed, do the parts not add up to the same size?
   - "In one task some lines stand in it twice": would a small script not be the better way than reading at all? How did the solved try do it?
5. MISCONCEPTION: paging solves a full window. The parts add up too (the page says so, briefly).
6. FOLLOW: 5

## 4. A useful error

1. LOST AT (main line): "The range leaves out 0, from 22 to 2 points fewer. Ten tasks are few, and this was one of eight changes, so it may be chance." By the reading taught in section 1 this is a clear harm: 0 is left out, and 12 points is more than 9. The reader must guess why the steps do not hold here. Missing: that the 9 points were measured on 230 tries and that 50 tries scatter more, and why "one of eight" matters (try eight things and one looks special by chance).
2. UNEXPLAINED: "eight changes" (only counted, never listed); "every wording worked about equally well" (no number); "averages over five models" (caption). "Preprint" is fine.
3. EXPLAIN BACK: An error should say what was wrong and what the model can do. Three texts for the same failed call were compared: one word, finch's own, a helpful one that names the files. After finch's own error the next call failed in 27 of 69 cases, after the helpful one in 3 of 39, yet 37 of 50 tries were solved against 43 and 43. A study found: for a missing file the wording hardly matters; for too many requests, naming the call to repeat gave 88% instead of 6%; for an expired login, advice that cannot be followed did harm (45% against 82%). Rule: say what the model cannot see, name only a step it can take, say whether anything was changed. Could not write: why the helpful error could have solved fewer.
4. QUESTIONS:
   - "But fewer tries were solved": how can a better next call lead to fewer solved tasks? The picture hints (it opened the wrong file); the text gives no reason and does not say "we do not know".
   - "with "Wait before retrying." 6% ... for the models have no clock": what do they do instead: retry at once, or give up? And why does naming the call help, if they still cannot wait?
   - "finch keeps its short ones": is the list_files tool then not the same information, given on request?
5. MISCONCEPTION: helpful errors are bad for models; or the opposite, that the section's definition ("what the model can do about it") was refuted by its own test.
6. FOLLOW: 4

## 5. Arguments

1. LOST AT (main line): "Many servers can also hold the model to it while it writes, so that a fifth value cannot appear (Sampling and decoding)." How a server can hold a model to something while it writes is not said; the reader must follow the link or take it on trust. One clause would do (only tokens that keep the value allowed may be chosen). Not blocking.
2. UNEXPLAINED: "schema" (lesson 1's table has JSON Schema; fine); "enum" (explained by its use); "SWE-bench Verified" (caption only).
3. EXPLAIN BACK: Choose arguments so that a likely mistake cannot be written or is refused. Four means: say what goes in with an example; ask for less, with defaults; list the allowed values (enum); check and refuse when not clear, as edit_file does when the old text is not there exactly once. A guessing tool turns a loud mistake into a quiet one. Anthropic's team required absolute paths, because a relative one changes its meaning after cd. Nothing I could not write.
4. QUESTIONS:
   - "Better than an error is a tool that leaves no room for the mistake": was it measured, here or by anyone? This is the only section with no count, and only the caption hints at it.
   - "List the allowed values": what if the files change during the try, and the list with them?
   - "make the argument optional": does the model then use it when it should?
5. MISCONCEPTION: an enum makes the call right. It only makes it valid; the model can still choose the wrong one of four.
6. FOLLOW: 5

## 6. The price of a tool

1. LOST AT: None. Small stumble, main line: "behind three that are described as fully. The first request grows from 850": 595 was the number two paragraphs earlier; 850 is the full-description set-up, shown only in section 2's figure.
2. UNEXPLAINED: "vLLM 0.35.0" (caption); "MCP" is explained in a clause, enough here.
3. EXPLAIN BACK: The price of a tool is calculated as the tokens of its description times the number of replies, since the whole window is read for each reply, used or not. list_files: 54 x 16 = 864, little beside 60,836. Twenty made-up tools: (4,069 - 850) x 16 = 3,219 x 16 = 51,504, almost a second try. The second price is choice: with similar tools the model may pick the wrong one; not measured. So count the calls of each tool and drop the unused. Nothing I could not write.
4. QUESTIONS:
   - "We did not measure this": then does a long tool list make the model worse, or only dearer? This is what I most wanted to know.
   - "What nobody calls goes out first": what of a tool rarely needed but vital then?
   - "OpenAI suggests fewer than 20 tools": Claude Code seems to have many; how do large systems cope? (MCP is only pointed to.)
5. MISCONCEPTION: that a tool costs only when it is called; the page heads this off well. Remaining: that "tokens read" equals money (the aside corrects it).
6. FOLLOW: 5

## 7. One shell or special tools

1. LOST AT (main line): "The way was longer. 68 tries were stopped at finch's limit of 30 calls, against 50, and the shell is probably dearer." "Dearer" has no number in the main line, and the reason for "probably" is only in an aside. In that aside: "But the sum is ruled by the longest tries, and those are about as long with and without special tools." I had to read it three times; two baselines, two ratios and a median that disagrees.
2. UNEXPLAINED: the regular expression itself: `[\s\-]`, `r"\\s"`, and why the sed line shows a double backslash in one half and a single one in the other; "quoting rules of the shell" (known to a shell user); "real agents also lock the shell in" (aside; lesson 0's sandbox covers it).
3. EXPLAIN BACK: A shell can already read, change, list and search, so special tools add nothing that was impossible; the difference is what can go wrong and what the model hears of it. A sed command turned [\s\-] into [s-] and answered exit code 0; only a test showed it. edit_file takes the text as it is. Shell alone: 102 against 103 solved, cannot tell; more tries at the limit. In an older test with another model it was 2% against 52%. The lasting reason for special tools is that the program can step in: refuse, record, show, undo. Could not write: why those older results differ so much.
4. QUESTIONS:
   - "the shell alone solved 2% and special tools for files 52%": why so large there and nothing here? Smaller model, tasks, harness? The page says how it failed, not why this model does not.
   - "edit_file takes the new text as it is. There is no second language in between": but the call is JSON or a similar form, which has backslash rules too; is it really free of them? ("traps of its own" may mean this.)
   - "It can say no to one file": but finch keeps run_command beside edit_file, so is the refusal worth anything? Only the closed aside answers.
5. MISCONCEPTION: with edit_file in place, files are protected, although the shell stands beside it.
6. FOLLOW: 4

## 8. What do better tools buy?

1. LOST AT (main line): "(One limit: the plain tries are not all new. 33 of the 230 are word for word tries that lesson 2 had already made; A5.)" How a program that writes partly by chance can produce 33 identical tries is not said, nor what this does to the result. Before it, "Now it is 105 against 98" brings in another plain count, while the summary and section 1 list 108, 103 and 88: the reader wonders whether 98 is a fourth batch and why it is not in the list.
2. UNEXPLAINED: "Codex and Pi" (names only); "GPT-4 Turbo" (known); "in the middle case" (of what: pairs of programs? only the caption says 72 pairs); "after allowing for the number of comparisons" (caption); "A4", "A5". Figure: "at -0.4", and "the tokens are those of all tries together", while section 1's table gives the middle try.
3. EXPLAIN BACK: A change of tools is judged by two numbers: tasks solved and cost of a try. Rule:
   1. Choose beforehand which should get better.
   2. Run the same tasks with and without the change.
   3. Keep it only if that number got better by more than equal runs differ; otherwise keep the simpler set-up.
   finch keeps none of the four. The full descriptions were run again: 105 against 98, range -4 to +10, not confirmed, and 1.35 times the tokens. Others: in 2024 tools for the model gave 18% against 11%; at the end of 2026 success hardly differs and mostly price does, which is disputed. Better tools help when they remove the thing on which the task failed. Could not write: by how much equal runs differ in price (only the 9 points for solved tasks are given), so the rule cannot be applied to price from the page.
4. QUESTIONS:
   - "Keep the change only if that got better by more than equal runs differ": how much do equal runs differ in tokens?
   - "End of 2026: mostly the price differs": why did it change: because models grew stronger? The heading question suggests it; the text does not say it.
   - Both runs of the full descriptions were better (118 against 103, 105 against 98): would the two together, 223 against 201 of 460, not say more than each alone? The page calls it "not confirmed" and does not take this up.
5. MISCONCEPTION: tools do not matter. Seven sections of advice, then "finch keeps none of the four".
6. FOLLOW: 3

## Summary for later

1. LOST AT: None.
2. UNEXPLAINED: nothing new.
3. EXPLAIN BACK: The same model does better with better tools when a tool took away the thing on which the task failed; often only wrong turns go. The eight ideas are repeated, each with its rule; the counts showed fewer wrong turns and no sure gain in solved tasks. Nothing I could not write.
4. QUESTIONS:
   - "no gain in solved tasks that we could be sure of": then which of the rules rest on evidence, and which on the makers' advice?
   - "Few of them, with the allowed values listed": does this hold for larger models too?
5. MISCONCEPTION: 141 to 3 is remembered as a success of the tool in solving tasks.
6. FOLLOW: 5

## End

Three places most likely to make a newcomer give up:
1. Section 1, from "Every comparison in this lesson is read in the same four steps" to the practice tasks: difference, range, a 9-point measure, a changed comparison partner, test and practice tasks, all before the second idea of the lesson.
2. Section 8, "Does the promising one hold up?" with its bracket on 33 repeated tries: yet another pair of counts, a ratio with a range, and an unexplained limit; then three outside studies in a row.
3. Section 4, "What does it change?": the reading rule just learned says "harm", the page says "may be chance", and the lesson's advice stands against its own count.

The single change that would help most: lighten the statistics in section 1's main line. Keep there only "100 against 103; equal finches differ by up to 9 points, so we cannot tell", and move how the range is drawn, the change from 108 to 103 and the practice tasks into one closed aside ("How we read a comparison"). Then apply that one plain sentence the same way every time (sections 2, 4, 7, 8), and say in section 4 why 12 points on 50 tries is still not enough.
