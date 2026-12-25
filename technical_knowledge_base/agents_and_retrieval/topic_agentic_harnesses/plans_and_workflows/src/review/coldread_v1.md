# Cold read of lesson 8, text_v1, as a newcomer

"Main" = main line, "aside" = closed box. I read text only; figures were judged by the step lists and captions in the text.

## Opening: "The same three steps repair one fault and miss the next"
1. LOST AT: None (main). One small stumble: "Both are typical: the first task was solved in 4 of 5 tries on this path, the second in none of 5." It sits after "Line 3 of the price list" and the quoted `"not an amount: 'cl"'"`, whose stray quote marks look like a typo until the caption explains the comma inside the name.
2. UNEXPLAINED: "scaffolding", "plan mode", "written workflow" (in the list of core ideas, only names so far; acceptable). `cl"` in the table cell, before the caption. In the last cell, "the fault is in kiosk/catalog.py" does not say what that file does; only the caption says that some program "cuts it at every comma".
3. EXPLAIN BACK: Until now the model chose every step. Repairs seem to need the same three steps (find, change, test), so one can write them into a program. That works for a wrong money format, solved in four seconds. It fails for a price list, because the faulty file was not opened in step 1 and cannot be opened in step 2. The question is who should choose the next step. Could write all of it.
4. QUESTIONS:
 - "46 tests pass; none of them loads such a file": should the path not first write a test that shows the fault?
 - "in the second step nobody can open a file any more": why not? (answered in section 1)
 - "decide when a plan is worth its price": what is the price of a plan? (answered in section 6)
5. MISCONCEPTION: The path failed because the tests were poor, not because the model could not go back.
6. FOLLOW: 5

## 1 Fixed path
1. LOST AT: None (main).
2. UNEXPLAINED: "STEP_1", "STEP_2", "LIST_OF_FILES" (readable from the names, but their actual wording is never shown). "It was given 2,102 tokens to read for them": not said that this is both replies added up.
3. EXPLAIN BACK: A fixed path is a program that calls the model in steps laid down beforehand; the program picks the steps, the model fills them in.
 1. Put standing text, task, list of files and the order for step 1 into the messages.
 2. Call the model with only the reading tool; store its reply; carry out its calls; store the file texts.
 3. Add the order for step 2; call the model with only the changing tool; carry out the change. The result of the change is not kept in the messages.
 4. Run the tests, without a model, and return their result. End.
 It is cheap and its shape is known beforehand; if the tests fail, nothing happens any more. Could write all of it.
4. QUESTIONS:
 - "But after step 3 comes nothing": why not send the failed tests back, as in lesson 5? (partly answered by an aside in section 2)
 - "The program chooses the steps": is a path still "fixed" if it contains an `if` or a loop with a limit? The term table says "no arrow is left to the model", which would allow it; the section says only "There is no loop in it".
 - "carry_out(reply) # puts the change into a file": what happens when the change does not fit (lesson 4's refusal)? Is it lost without a word?
5. MISCONCEPTION: A workflow never contains loops or conditions.
6. FOLLOW: 5

## 2 Free loop
1. LOST AT: None as a full stop (main). Slowest sentence: "it solved 30 of the 46 tasks in none of five tries, the loop 13." It has to be read twice; "solved ... in none" and the elided "the loop 13" (13 tasks never solved) can be read as the loop solving 13.
2. UNEXPLAINED: "which the task forbids to change": the task as quoted does not say so. "without a thinking step" (note). "Plan, scripts and results: src/runs/" (note; "Plan" collides with the lesson's own term).
3. EXPLAIN BACK: In a free loop the model chooses what happens next after each result. The price list needs this, since one learns only by looking that the amount reader is in order and that the text was cut wrongly elsewhere. The path solved it in 0 of 5 tries, the loop in 5 of 5. Over 46 tasks with five tries each, the loop solved 108 and the path 44 of 230; the path read 13,000 tokens a try instead of 114,000. Tokens for each solved try are all tokens read divided by solved tries: 69,000 against 243,000. Mostly the path lost because its one change was wrong and there was no step to correct it, not because a file was missing. The division is not written on the page; I had to work it out.
4. QUESTIONS:
 - "Even counted for each solved try it is the cheaper one": then why not run the path several times and keep a good try? (The aside hints at the blind spot, but only for path then loop.)
 - "In 170 of the 186 unsolved tries every file that had to be changed was open": so is the advantage of the loop choosing, or simply having more replies? The section's heading and first example say choosing; its own count says correcting. The page does not settle this.
 - "The path solves 28 points less": would a path with a second change after a failed test close most of the gap? (Aside: "would solve more", no number.)
5. MISCONCEPTION: The loop wins mainly because it finds the right file. The page contradicts this in one paragraph, but the opening, the example and the "So far" all point to it.
6. FOLLOW: 4

## 3 Workflow patterns
1. LOST AT: "The names in English texts, after a much-read article by Anthropic from 2024: prompt chaining, routing, parallelisation, orchestrator and workers, evaluator and optimiser, agent." (main) The page is itself in English, and the reader must match six names to six shapes by position. "orchestrator", "workers", "evaluator", "optimiser" are never tied to a part of a shape.
2. UNEXPLAINED: "orchestrator and workers", "evaluator and optimiser", "gate" (inferable), "SWE-bench Lite" (note), "all five patterns" (note; the section shows six shapes), "$0.70 a task" (clear, but the main line speaks of tokens).
3. EXPLAIN BACK: A workflow pattern is a usual shape of a workflow, and shapes differ in which "what comes next" is left to the model. Chain with a check: all arrows the program's. Choice of path: the model names one of the paths we wrote. Side by side: several calls at once, the program joins them. Handing out: the model writes the list of parts and so chooses how many calls there are. Check and send back: a test or a second model decides whether work goes back, with a limit by the program. Loop: every arrow out of the model is the model's. One should go to a freer shape only when the simpler one has failed. Could not write: who joins the answers in "Handing out", or when each pattern is the right one, beyond the general rule.
4. QUESTIONS:
 - "go one step further down only when the shape above has failed on your tasks", then at once "The tempting wrong idea: that this is a ladder": is it an order to walk down or not? The two sentences seem to disagree.
 - "Agentless solved 96 of 300 ... SWE-agent ... 55": in section 2 the loop won clearly, here the path wins. Why? "Models have become better at choosing since" is given without support, and our small model from section 2 is not said to be better than GPT-4o.
 - "each one differs from the last by one arrow or one label": is a side-by-side shape really one arrow away from a choice of path?
5. MISCONCEPTION: One should start with a chain and climb through all six in turn.
6. FOLLOW: 4

## 4 Plan
1. LOST AT: "No plan yet, although it was told to begin with one." (main) The quoted standing text says "write it with update_plan before you change anything", not "begin with one". Ten calls of looking around do not break that rule, so I went back to check what I had missed.
2. UNEXPLAINED: "The line that decides says 5 or fewer": a line of the code, not of the rules or the plan; must be guessed.
3. EXPLAIN BACK: A plan is a text listing the steps to come. With a to-do tool the model writes the whole list, with marks for open and done.
 1. The model calls update_plan with the full list; the program stores it in place of the older version.
 2. Before every reply the program puts the stored version at the end of the messages.
 3. The model replies, does steps, may write the list again.
 The program does not compare the ticks with anything. In the recorded try the model ticked four steps without changing a file, and the task stayed unsolved. Could write all of it; not stated is whether the earlier "Your plan now" texts are removed or pile up.
4. QUESTIONS:
 - "Before every reply it puts this version at the very end of the messages": is the old copy taken out? And does this spoil the prefix cache of lesson 6?
 - "The program did not compare the ticks with anything": could it, at least for "Test the change" or "a file was changed"?
 - "Who wrote it makes no difference to the program": does it make a difference to the model?
5. MISCONCEPTION: The to-do tool makes the program watch over the steps. (The page fights it well.)
6. FOLLOW: 4

## 5 Wrong plan
1. LOST AT: "7 of them were solved, whereas without a plan 40 of the 81 tries that left this file alone were." (main) Three counts from two set-ups in one sentence, the verb far at the end, and the 81 (100 minus 19) not derived. The conclusion follows only after working out 7 of 46 against 40 of 81.
2. UNEXPLAINED: "in the middle try" (the median, not said). "against no plan ... points" (100 times the difference divided by 120; known from before).
3. EXPLAIN BACK: A wrong plan sends the work to the wrong place or names an untrue cause. For 12 tasks a right and a wrong plan of three steps were written by people and placed under the task; each was tried ten times. Solved of 120: right 87, none 62, wrong 25. The right plan already held the place and the cause, so this does not show that planning helps. With the wrong plan the model changed the named file in 54 of 100 tries against 19, and did badly also in the others. In one try it found the plan false and took that as the end of the task. Could write all of it.
4. QUESTIONS:
 - "So a wrong step costs twice, once when it is followed and once when it is only checked": does one try pay both, or either? And is the second a cause? Tries that turned away from the plan may differ for other reasons.
 - "took tasks that finch had solved ... at least once but not always" (aside): would easy or hard tasks show the same?
 - "What you write into a task as a guess works like a plan": measured, or carried over from the plans? "If you are not sure, say so": was that tried? No reason or count is given.
5. MISCONCEPTION: "The right plan helps by 21 points" = planning helps. (The page answers it directly; good.)
6. FOLLOW: 4

## 6 Scaffolding
1. LOST AT: "The two strongest models solve no more tasks with a list; they only become cheaper, because they check less after the change." (main) The table is ordered by size, so which two are "strongest" has to be looked up in the solved column (69.0 and 67.8, the last two rows). The section had just shown on finch that the tool makes work dearer; why less checking follows from a list is not said.
2. UNEXPLAINED: "SWE-bench Verified" (only "real repairs in large projects"), "harness of the paper" (not described), "takes up the tool", "every second plan (53 of 103)" (can be read as "each second version"), "the same batch".
3. EXPLAIN BACK: Scaffolding is a part of the harness that makes up for a weakness of the model and can go when the weakness is gone. With a to-do tool our small model solved 91 instead of 108 of 230, the larger 63 instead of 52 of 138; both differences are within what equal runs can differ by, but the tokens rose by a quarter and to more than two and a half times. In a published test only the smallest of four models solved clearly more with it (13.6 to 25.2%), because it gave up less often. So a plan helps a model that stops too early or loses its way. For every scaffold: write down which weakness it is for, and measure again without it when the model changes. Could not write: how the 12 points were computed (aside says only "made larger").
4. QUESTIONS:
 - "a model that loses its way or stops too early": the numbers show stopping too early; where is "loses its way" shown?
 - "In 86 of its 230 tries Qwen3.5-4B never wrote a plan": did the tries with a plan do better than those without?
 - "they check less after the change": is that a good thing? Lesson 5 said that checks are what finds mistakes.
 - Is 30B vs 4B the point, or that the second model is "for code"? The larger one solves fewer (52 of 138, 38%, against 47%); the page never remarks on it.
5. MISCONCEPTION: "To-do tools help large models and hurt small ones" from our table, then the opposite from the published one. Both tables run small to large and point in opposite directions, and the page never says so outright.
6. FOLLOW: 3

## 7 Plan mode
1. LOST AT: "Where the automatic mode is available, another model, a classifier, judges the command instead of you, unless you switch that off." (main) "The automatic mode" has not been introduced; what is switched off ("that") is unclear.
2. UNEXPLAINED: "the automatic mode", "the editing tools" (which, as against a shell command; inferable from lesson 4), "side panel" and "current mode" (note).
3. EXPLAIN BACK: In plan mode an agent may look around and must show a plan to a person before changing things. The person can correct a wrong direction while it costs nothing. The person approves all steps together; afterwards the model is free again and may leave the plan. Editing tools are usually blocked until approval, but shell commands may run and can change files, so it is not a lock. Read a plan for the right place, the test, and things not asked for. Could write all of it.
4. QUESTIONS:
 - "a shell command may run, and can change your files": why is it built so, if the purpose is to hold back changes?
 - "it can leave an approved plan": then what is my approval worth, and how do I notice it left?
 - "Then change the text of the plan itself; it stays in the window, your remark about it is only one more message": both are text in the window, as section 4 says; why is one stronger?
5. MISCONCEPTION: Approving a plan binds the agent to it.
6. FOLLOW: 4

## 8 Written workflow
1. LOST AT: "`pipeline(list, ...)` starts one agent for each file on the list." (main) Not said whether they run at once or one after another, nor what comes back. The code has `file => agent(...)`, a function handed to pipeline, which a Python reader who does not know JavaScript must guess.
2. UNEXPLAINED: "export const meta", "const", `label`, `filter(Boolean)` (its effect is given), "handler", ".ts", backtick text with ${file}; "authentication" is explained only in the caption under the code. "many that never spoke with each other" comes later.
3. EXPLAIN BACK: The model writes a program holding the steps, and an ordinary program runs it.
 1. One agent with an empty window lists the files; the answer comes as data and is stored in `found`.
 2. For each file one agent with its own empty window looks for the missing check; the answers are stored in `audits`.
 3. Empty answers are discarded, the rest returned.
 Answers stand in variables, not in the writing model's window, and no file on the list is forgotten. The program cannot react to a surprise; it is a fixed path whose author is a model. Could write it, but not whether step 2 runs side by side.
4. QUESTIONS:
 - "The last line drops empty answers": when is an answer empty? If an agent failed, its file is dropped without a word, which is just the skipping this was meant to prevent.
 - "from then on nobody leaves them": each agent inside is a free loop, is it not? Then only the outer steps are fixed.
 - "The program returns an empty list": may the model that wrote the program then see this and write another?
 - "no file on the list is forgotten": who checks that the first agent's list is complete?
5. MISCONCEPTION: The whole job is now fixed and certain, because code runs it; in truth each part is still a model.
6. FOLLOW: 4

## Summary for later
1. LOST AT: None (main).
2. UNEXPLAINED: Nothing new. In the table, "there is nothing to leave" for the free loop takes a second reading.
3. EXPLAIN BACK: Whoever chooses should know what the choice depends on. Same steps for every task: write the path yourself. Next step depends on the last result: let the model choose while working. In between, give away single arrows. A plan is a text that steers, rightly or wrongly; a written workflow is a path that the model wrote once. Could write all of it.
4. QUESTIONS:
 - "a weaker model loses its way": our weak model gained nothing from it; how do I know that mine is one of those that do?
 - "it costs work when it is followed and when it is only checked": same doubt as in section 5.
5. MISCONCEPTION: One of the five rows must be picked for a whole system; that they nest (loops inside a written workflow) is not said.
6. FOLLOW: 5

## End
Three places most likely to make a newcomer give up:
1. Section 6: two tables that point in opposite directions, "we cannot tell" twice, a third count about unused plans, and the finding ("helps a model that stops too early") only after all of it.
2. Section 5, the paragraph "Did it follow the plans at all?": 54 of 100, 19 of 100, 46, 7, 40 of 81 in three sentences.
3. Section 3, from "The names in English texts" on: six names to be matched by position, a rule to go down the list step by step, then a warning that it is no ladder, then a count in which the path beats the agent, against section 2.

The single change that would help most: in section 6 state the answer first ("a to-do list helps a model that stops too early; for the others it changes little but the price"), then show the published table as the evidence, then our own counts as the case where we cannot tell, with one sentence on why the two tables seem to disagree.

Smaller fixes: put each English name beside its shape in section 3; correct "told to begin with one" in section 4 to match the quoted standing text; say in section 2 that the loop won mostly by being able to correct itself, in the "So far" as well; say in section 8 that each agent inside is itself a free loop, and whether they run at once.
