# Cold read, lesson 3 (tools), text_v3

Read as a learner who knows only the summaries of lessons 0 to 2. Main line judged first, asides after.

## Opening: The model knows what it wants, and nobody has given it that

1. LOST AT: None. (The list of eight core ideas comes with bare names, but each is a heading later.)
2. UNEXPLAINED: "grep -r", "ls" (known from the shell). "special tools" in the idea list (explained in section 7). Nothing that stops me.
3. EXPLAIN BACK: finch had three tools, read_file, edit_file and run_command, and nobody asked whether they are good. In one real try at the task order-list it made nine calls, and three of them could only be answered with an error: one for a file that is not there, two for a tool list_dir that is not there. The model only wanted to know which files exist. The lesson keeps model and loop fixed, changes only the tools, and asks whether the same model then does better, and why.
4. QUESTIONS:
   - "But look at calls 2, 3 and 5." Why does it ask for list_dir again at call 5, when it was told at call 3 that there is no such tool and ls had just worked at call 4?
   - "finch solves it." If it is solved anyway, what did the three calls cost?
5. MISCONCEPTION: that the wrong calls are the reason why tasks fail, so removing them will raise the score.
6. FOLLOW: 5

## 1 A missing tool

1. LOST AT: None in the main line. Slowest place: "With nothing changed, finch solved between 88 and 108 of the 230 tries: up to 9 in every 100 apart, or 9 points." The table shows only 108 and 103; where 88 comes from (five batches) is said only in the aside. I can go on, but I have to take it on trust. In the asides: "Those three started the dice from the same numbers" (I can guess: random seed) and "Chance alone would keep most equal pairs within about 6 points" (no calculation).
2. UNEXPLAINED: "88" (its source, main line); "tokens read in the middle try" is clear from lesson 0. Aside: "A2 in Advanced", "loop_small", "without its thinking part", "temperature 0.7" (known to a user of models).
3. EXPLAIN BACK: A missing tool is something the model needs again and again and can only get by a detour. In 230 tries of the plain finch, 141 calls asked for a tool that does not exist (139 of them for a list of files) and 178 for a file that does not exist; both because the model does not know which files there are. The method: (1) count wrong calls in the records, (2) add one tool, list_files, changing nothing else, (3) run the same 46 tasks five times each, (4) also run the unchanged finch again, (5) compare the difference in solved tries with the widest gap between unchanged batches, 9 points; if it is not larger, say "we cannot tell". Wrong tool names fell from 127 to 3 and missing files from 192 to 50, but solved tries were 100 against 103. Not writable from the main line: how many unchanged batches there were (aside: five).
4. QUESTIONS:
   - "So a difference of 9 points or less cannot show that a change helped or harmed." Is there no better way, for instance more tries, or a standard error? With a bar this wide, could the test ever find a useful improvement?
   - "calls in the middle try 16 / 17.5 / 14", "tokens read 60,836 / 66,829 / 62,199". Three calls fewer than "plain again" but tokens in between the two plain runs: is it cheaper or not? The page then says "This tool gave us the third" (fewer wrong turns), so not cheaper, but it does not say why fewer calls do not save tokens.
   - "calls for files that do not exist ... 50". Why does the model still guess 50 times when it has the list?
5. MISCONCEPTION: "we cannot tell" means "the tool is useless" (the page warns against it), or that 9 points is a computed significance threshold.
6. FOLLOW: 5

## 2 The interface of a tool

1. LOST AT: None.
2. UNEXPLAINED: "Only names (493 tokens ...)" in the picture: a variant that the text never discusses. "ls -R" is shell knowledge.
3. EXPLAIN BACK: The interface is everything the model can see of a tool: name, description, arguments, result, error. The first three stand in the window before the first reply; the last two arrive after a call. The model never sees the code, so what is not in the five texts does not exist for it. A good test for a description is what a new colleague would have to ask. With full descriptions finch solved 118 against 103 tries, 6.5 points, so we cannot tell; calls to missing tools fell from 127 to 15, perhaps because the description of read_file names ls -R.
4. QUESTIONS:
   - "call the description 'by far the most important factor in tool performance'." The counts do not confirm it: does the advice hold only for other models?
   - "The new description of read_file says how to see which files there are, with ls -R." Then is a list_files tool needed at all, or does a sentence do the same?
   - "Only names (493 tokens in the first request)": how did finch do with only names? Was it tried?
5. MISCONCEPTION: longer descriptions are better, always.
6. FOLLOW: 5

## 3 A good result

1. LOST AT: None that stops me. A stumble in the main line: "Each copy has about 16,300 tokens." It was just said that a copy is 20,000 characters, and that a token is "often a word or part of one"; that would be about 1.2 characters a token. I would think that I had misread. One clause is missing (that digits and signs of a journal take about a token each, if that is the reason).
2. UNEXPLAINED: "the parts stay in the window too, and one try filled it in eight small steps" is clear. The names "the fourth with parts" in the caption: understood after a second look. The 41 cut results: over all 230 tries, I assume; not said.
3. EXPLAIN BACK: A good result gives what is needed for the next step, says what was left out and how to get it. In the journal task finch cut the file at 20,000 characters and said only how much was missing; the model read the same file again, and two copies of about 16,300 tokens plus the rest made 33,293, more than the window of 32,768. The repaired read_file: (1) takes a path and first_line, (2) returns at most 100 numbered lines, (3) puts the range on the first line and the next first_line on the last. Cut results fell from 41 to 2 and full windows from 10 to 6 tries, solved 110 against 103: cannot tell. It also broke something: 14 times edit_file refused because the model had copied the line numbers.
4. QUESTIONS:
   - "14 times edit_file refused a change because the model had copied the line numbers". Then why keep the numbers? What are they good for? The page never says why each line has its number.
   - "at most 100 lines". Why 100, and is a file of 10,000 lines then read in 100 calls? Is searching the better way?
   - "one try filled it in eight small steps". So is the window problem solved at all, or only later? Can old parts be thrown out?
5. MISCONCEPTION: reading in parts saves the window; in fact all parts stay in it.
6. FOLLOW: 4

## 4 A useful error

1. LOST AT: None in the main line. Hardest place: "Too many requests: with "Wait before retrying." 6% of the tasks were still solved; the text named no call to repeat. With that name it was 88%." "That name" has to be worked out (the name of the call to repeat), and I need to know that a service refuses when it is asked too often.
2. UNEXPLAINED: "Too many requests", "An expired login" (everyday knowledge, no setting given: which tasks, which tools?); "multi_buy.py"; "exit code" is explained only in the aside's answer although the "Check yourself" asks about it (a shell user knows it).
3. EXPLAIN BACK: A useful error says what was wrong and what the model can do about it. For the same wrong call, "Error" led to more wrong calls, finch's own text named the cause but not the files, and the helpful one named the files, after which the next call opened an existing file. On ten practice tasks the call after an error failed in 27 of 69 cases with finch's own errors and 3 of 39 with helpful ones, but solved tries were 37 against 43, and the same finch had once 43 and once 35, so we cannot tell. A study shows that it depends on what the model lacks: for a missing file any wording worked, for too many requests naming the call mattered much, for an expired login a step that could not be taken did harm. The rule: say what the model cannot see, name only a step it can take, say whether anything was changed.
4. QUESTIONS:
   - "finch keeps its short ones." After an error, failures of the next call fell from 39% to 8%; why is that not reason enough, when section 1 says that fewer wrong turns are also a kind of "better"?
   - "after a helpful one, in 3 of 39": why are there fewer errors (39 against 69) in that set-up at all?
   - "With that name it was 88%." Why would a model not repeat the call it has just made, when its own call stands in the window?
5. MISCONCEPTION: helpful errors made finch worse (37 < 43); or the opposite, that error texts never matter.
6. FOLLOW: 4

## 5 Arguments

1. LOST AT: None in the main line. "at each step of writing they allow only tokens that still lead to a listed value" is short but can be followed by someone who knows next-token prediction.
2. UNEXPLAINED: "In the schema this is an enum": "schema" is known from lesson 1 (JSON Schema). "SWE-bench Verified" only in the source line. Nothing else.
3. EXPLAIN BACK: Error-proof arguments make a likely mistake impossible to write, or refuse it before it does harm. Four means: say what goes in, ask for less, list the allowed values, check and refuse what is unclear. With a list (enum), many servers can allow only tokens that still lead to a listed value. edit_file needs the old text exactly once, otherwise it changes nothing and says so, because a guess would turn a loud mistake into a quiet one. Anthropic's team required absolute paths after their model gave wrong relative ones.
4. QUESTIONS:
   - "Many servers can also hold the model to it". If the server can do that, why not hold every call to its form, and never have a malformed one?
   - "In their words, 'we simply made the tool always require an absolute path'". finch uses kiosk/money.py, a relative path; the page says that each command starts again in the project folder, so I infer that finch is safe. Is that the point?
   - No count here, unlike in all other sections: does it help finch?
5. MISCONCEPTION: an enum in the description is always enforced, so a wrong value cannot arrive.
6. FOLLOW: 5

## 6 The price of a tool

1. LOST AT: None.
2. UNEXPLAINED: "standing text" (known from lesson 0). "MCP" is glossed in a clause. Aside: "vLLM" (source line).
3. EXPLAIN BACK: The price of a tool is the tokens of its description, read again for every reply, used or not. Calculation: tokens of the description times the number of replies. One tool, list_files: 54 × 16 = 864, little beside 60,836. Twenty made-up tools: (4,069 - 850) × 16 = 51,504, almost a second try. A second price is choice between similar tools, not measured. So count how often each tool is called and remove first what nobody calls.
4. QUESTIONS:
   - "One more tool is cheap. list_files adds 54 tokens." But the first tool costs far more than 54 (119 to 595 for three): the reason stands only in the figure's caption.
   - "If three tools can search, the model may pick the wrong one. We did not measure this." So did the twenty extra tools lower the number of solved tries, or was it only a count of tokens?
   - "What nobody calls goes out first." What about a tool that is needed rarely but then badly?
5. MISCONCEPTION: 51,504 tokens is what was measured in runs with 23 tools; it is computed from one first request.
6. FOLLOW: 5

## 7 One shell or special tools

1. LOST AT: None that stops me. The densest place is the sed line in the figure, `s/card = re.sub(r"\\s", "", card).upper()/.../`: a reader who does not write sed cannot check why `[\s\-]` becomes `[s-]`; the text ("sed has its own rules for the backslash") and the last panel give enough to go on.
2. UNEXPLAINED: "quoting rules of the shell" (known). "locks the shell in" in the aside (a sandbox, known from lesson 0). Nothing else.
3. EXPLAIN BACK: A shell carries out typed commands, so run_command alone can already read, change, list and search. The difference is what can go wrong and what the model hears: a correct idea went through sed, arrived as another pattern, and the answer was [exit code 0]. With the shell alone 102 tries were solved against 103, cannot tell; 68 tries against 50 hit the limit of 30 calls; tokens were 1.13 times as many, within the 15% by which equal batches differ. An older test with another model gave 2% against 52%. A special tool is a place where the program can refuse, record, show or take back.
4. QUESTIONS:
   - "the shell alone solved 2% and special tools for files 52%". Why is the difference huge there and nothing here? Is it the model, the tasks, or the harness? "It need not go that well" gives symptoms only.
   - "sed ... writes [s-] into the file". The model noticed only through a test: how often does this happen unnoticed?
   - "68 tries were stopped at finch's limit of 30 calls, against 50." Would the shell have won with a higher limit?
5. MISCONCEPTION: special tools are there because they solve more tasks; the page's reason is control.
6. FOLLOW: 4

## 8 What do better tools buy?

1. LOST AT: main line, not a full stop but I had to reread: "(We compare with "plain again", 103. We had first planned to use the first run, 108, and changed that after two of the four were counted; A3 has both.)" It does not say why the comparison was changed, nor whether a verdict would change; the reason is only in A3. I also have to put together what "all four changes" are (list of files, full descriptions, read in parts, shell only): the main text does not name them, the figure does.
2. UNEXPLAINED: "the dice started from the same number" (guessable: seed); "three finished coding programs" (named only in the sources); "in 72 pairs" (aside/sources).
3. EXPLAIN BACK: A change of tools is judged by two numbers, tasks solved and price. The rule: (1) choose beforehand which should get better, (2) measure how far equal runs differ (9 points, 15% of tokens), (3) keep the change only if the chosen number got better by more, (4) otherwise keep the simpler set-up. None of the four changes passes, and the best one, full descriptions, was not confirmed in a second run, 105 against 98. Elsewhere: SWE-agent 11% to 18% in 2024, HarnessTax hardly any difference in success but in price, Freehand disputed. Better tools help when they remove the thing on which the task failed; they cannot do the thinking.
4. QUESTIONS:
   - "By this rule finch keeps none of the four." Then does finch go on in lesson 4 without list_files, although it removed almost all wrong turns? Fewer wrong turns was named as a kind of "better" in section 1 and is not among the choices of the rule.
   - "Success hardly differed, the price did." Why do tools matter less for stronger models? No reason is given.
   - "11% solved with only a shell, 18% with tools designed for the model": 7 points; would that pass a bar of 9 points? With 300 tasks the bar is surely another, but the page does not say so.
5. MISCONCEPTION: tools do not matter, since nothing in the lesson passed the test.
6. FOLLOW: 4

## Summary for later

1. LOST AT: None.
2. UNEXPLAINED: nothing new.
3. EXPLAIN BACK: The same model does better with better tools when a tool took away the thing on which the task failed; often only wrong turns go away. The model sees only what the tool says: name, description, arguments, result, error. In these counts there were fewer wrong turns and no sure gain in solved tasks. Keep a change only if success or price, chosen beforehand, got better by more than equal runs differ.
4. QUESTIONS:
   - "no gain in solved tasks that we could be sure of": so which tools does finch have from now on? (Three, I gather from section 8; it is not said here.)
   - "how should a model write down a change, so that it arrives in the file as it was meant?" A good lead into the next lesson.
5. MISCONCEPTION: as in section 8.
6. FOLLOW: 5

## The end part

Three places most likely to make a newcomer give up (none is a real wall):

1. Section 8, the paragraph from "On the right are all four changes" to "(33 of these plain tries repeat tries of lesson 2 ...)": several baselines (108, 103, 98), two noise bars (9 points, 15%) and two remarks in brackets about the bookkeeping, before the answer to the lesson's question arrives.
2. Section 4, from "What does it change?" to the study's three cases: 27 of 69, 3 of 39, 37, 43, 43, 43 and 35, then 6%, 88%, 82%, 45%, with "that name" to be worked out.
3. Section 3, "Each copy has about 16,300 tokens" for 20,000 characters: it contradicts "a token is often a word or part of one", at the point where the arithmetic carries the example.

The single change that would help most: in section 8, answer the question first ("when it does, it is because the tools took away the thing on which the task failed"), name the four changes in one line, and move both bracketed remarks (which plain run is the baseline, which tries repeat) to the closed box. In the same place, say in one sentence why fewer wrong turns alone is no reason to keep list_files, since section 1 counts it as a kind of "better".
