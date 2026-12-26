# Cold read of lesson 15 (text_v2), as a newcomer

## Opening: "The same small request, sent to two agents" (with the figure "What stands before the model's first word")
1. LOST AT: None. Slight pause, main line: "Claude had read 17,624." (17,624 of what is only clear from the previous sentence; fine.)
2. UNEXPLAINED: "when you type /context" (figure caption: typed where, and what it shows); "we had loaded no extra tools or notes" (what these would be); names in the idea list ("Stop hook", "Large fixed front") are announced only, explained later.
3. EXPLAIN BACK: finch and Claude Code are both a model plus a program around it; finch's has 121 lines, Claude Code's about 512,000. The page uses "Claude" for the model and "the program" for the rest. Both got the same repair (five cents printed as 0.5) and needed 4 replies and 3 calls. Before the first word finch's model had read 595 tokens, Claude 17,624. The lesson asks what the other 17,000 are for and what the larger program does in addition. Could not write: what the 1,600 grey tokens are (the page says that it does not know).
4. QUESTIONS:
 - "Both agents repair it, and both need 4 replies and 3 tool calls." So what do 512,000 lines buy me on this task? (Partly answered at the very end.)
 - "The parts are the program's own estimate" Why can the program not count its own text exactly?
 - "a study that read its source" How, is the source public?
5. MISCONCEPTION: that 17,000 extra tokens make the answer better, or that they are the 512,000 lines of program being sent.
6. FOLLOW: 5

## 1 Same loop
1. LOST AT: None in the main line. A small stop: "By itself Claude Code does steps 1 to 7." One has to count the unnumbered boxes to see that step 8 is the test run.
2. UNEXPLAINED: "finch's sandbox, in which every command ran" (known from lesson 10, but why Claude Code runs in finch's box is only in A1); "Limits on turns or dollars" ("turn" is not defined; is it a reply or a lap?); "main1" and "A1"; in the figure "ls -R", "head -40", "wc -l" (I know the shell, fine).
3. EXPLAIN BACK: 1. The program sends the first window (tools, standing text, CLAUDE.md, request). 2. The model writes a reply. 3. If it holds a call, the program carries it out and adds the result to the window; a too long result is shortened. 4. Send again. 5. A reply without a call ends the loop, unless something sends it back. Here: look, repair plus tests plus journal, check of old amounts, final reply; then our own test run. 7.2 seconds and 5.1 cents. Stored: the growing window (17,624, 19,587, 20,762, 21,043). All writable from the page.
4. QUESTIONS:
 - "Claude checks what nobody asked for." Is that Claude the model, or something in the standing text?
 - "The same loop and the same end, if nothing sends it back." Is there no limit at all by default, where finch has 30 calls?
 - "three jobs in one command" Does finch's small model not do this because it cannot, or because it was not told?
5. MISCONCEPTION: that Claude Code always runs the tests at the end by itself (the page works against this twice).
6. FOLLOW: 5

## 2 Shell and short results
1. LOST AT: None in the main line. Slight: "if the command succeeded, up to about 30,000 characters go in whole; of a longer result the model gets the first 2,000". The jump from 30,000 to 2,000 looks like a slip until one reads the self-check; no reason is given.
2. UNEXPLAINED: "for timers" (a tool for timers: what for?); "most of them for special surroundings"; KB against characters (31.4 KB, 30,000 characters, "first 2 KB", "2,234 characters" are mixed).
3. EXPLAIN BACK: Claude had 23 tools and used only Bash. One command can hold several jobs, which saves replies. A shell can print any amount, and what is printed is read again at each later reply. So the program puts a successful result of up to about 30,000 characters in whole; of a longer one it stores everything in a file and shows the first 2,000 characters and the file's name; of a failed command about 10,000 from beginning and end. finch cuts at 20,000 and throws the rest away.
4. QUESTIONS:
 - "of a longer result the model gets the first 2,000" Why not the first 30,000? And why the beginning, when errors and test summaries stand at the end?
 - "The special tools for reading (Read) and editing (Edit) stood there unused." Then why pay for 23 descriptions at every reply? Lesson 3 said twenty are not cheap.
 - "Claude had 23 tools in this session" Who chose these 23 of the 58?
5. MISCONCEPTION: that a long result is lost or summarised; or that short results are guaranteed (29,000 characters go in whole).
6. FOLLOW: 4

## 3 Large fixed front
1. LOST AT: main line: "Cents for a million tokens: 10 from the cache, 400 new (they are kept for an hour), 1,000 written." followed two paragraphs later by "everything read at the plain price of 200 cents a million". A reader has to guess why "new" costs 400 when the plain price is 200; that keeping text for an hour costs double is said only in the closed aside.
2. UNEXPLAINED: "plain price" at first use; "finch read 4,224" (tokens, over all four replies? not said); "though the model could take more" (how much?); "a plan written in plan mode" is known; "with a key for the API" (aside).
3. EXPLAIN BACK: The front is tool descriptions (about 11,000), standing text (2,200), skill descriptions (2,300) and CLAUDE.md. Tokens read = the windows of all replies added: 79,016; the front's share = 17,624 x 4 / 79,016 = 89%. A cache keeps the work for an unchanged beginning, so what changes least stands first. Cost of a reply = cached x 10 + new x 400 + written x 1,000 cents per million; in total 5.1 cents, 9.7 from an empty cache, 16.5 without one. At about 367,000 tokens the conversation is replaced by a summary and CLAUDE.md is read from the disk again. Could not write from the main line: why new text costs 400 and not 200.
4. QUESTIONS:
 - "For Claude the program plans with 400,000, though the model could take more." Why less? And why compact at 367,000?
 - "Two thirds of Claude Code's front are descriptions of tools" Only one was used: could they be fetched on demand, like skills?
 - "nearly all of it from the cache" (figure) What happens to the bill if I pause for more than an hour?
5. MISCONCEPTION: that cached tokens are not in the window or are free; or that "new" is the ordinary input price.
6. FOLLOW: 3

## 4 Permission
1. LOST AT: main line: "Claude Code has the same, with one more question at the end." The figure shows a hook in front as well, and the next text uses "a small program of ours, looked at before all rules". The word hook and its explanation come in section 7, so one has to connect the "small program" with the first box alone.
2. UNEXPLAINED: "A hook of yours" (figure, half explained there); "the mode Manual" (named before it is said that modes are chosen, or how); "with one list of rules" against "rules in three lists".
3. EXPLAIN BACK: For each call: 1. a hook of yours may refuse or ask; 2. deny rule: no; 3. ask rule: a person decides; 4. allow rule: yes; 5. otherwise the mode decides. In Manual reading is free and the rest is asked; with claude -p nobody is there, so ask becomes no. When we asked about every shell command, Claude used Read and Edit instead, repaired the line and said that it had not run the tests. A refusal is a text the model works with.
4. QUESTIONS:
 - "It took the tools Read and Edit, which were permitted" Permitted by a rule of ours? Manual asks for everything but reading.
 - "Deny is looked at first." What does a hook's yes do to a deny rule? (Answered only in an aside of section 7.)
 - "If nobody is there, 'ask' becomes 'no'." Then how is claude -p useful at all; what did the other runs set?
5. MISCONCEPTION: that a refusal stops the agent, or that a more exact allow rule beats a broad deny (as in many other systems).
6. FOLLOW: 4

## 5 Rule or wall
1. LOST AT: main line, a stumble rather than a stop: "A rule knows the name of the tool; a wall stands around the file." Just before, the rule Edit(tests/**) also refused sed in the shell, so a rule knows more than the tool's name.
2. UNEXPLAINED: "in auto mode without a question, until you switch that off" (switch what off?); "container or a virtual machine" (known to me); "commands that the program recognises" (which?).
3. EXPLAIN BACK: The test file was asked for in the request and forbidden in CLAUDE.md. With the line only, it was changed in 5 of 5 tries, openly. With a deny rule for Edit it was changed in 2 of 2, through a Python script in the shell, which the rule does not see. With a read-only folder in the sandbox it stayed in 2 of 2. The rule covers the tool Edit and recognised commands, the wall covers whatever runs in the shell; both are needed because Edit runs outside. Claude Code's own wall is off by default and not a security boundary.
4. QUESTIONS:
 - "A command that failed inside may be tried again outside" Then what is the wall worth in its default setting?
 - "it surrounds only shell commands" Why not all tools, as finch does?
 - "With it on ... a rule like ours for Edit becomes part of the wall" So do I still need to configure two things, or only one?
5. MISCONCEPTION: that Claude tricked its way past the rule; or that switching on Claude Code's sandbox alone gives set-up 3 (which used finch's).
6. FOLLOW: 4

## 6 Subagent
1. LOST AT: None.
2. UNEXPLAINED: "three layers deep"; "The tokens fit the price exactly" (note).
3. EXPLAIN BACK: 1. The first Claude writes an assignment as a tool call. 2. A second loop starts with an empty conversation and a front of its own. 3. It runs its commands. 4. Its report comes back as the result; its window is thrown away. The first window grew by 948 tokens while the other reached 12,930. Tokens read by the subagent: 9,760 + 10,814 + 12,930 = 33,504; 4.4 of 7.3 cents. It keeps a window clean, it does not save money by itself.
4. QUESTIONS:
 - "It does not save money by itself." In a long session, would the 12,000 tokens kept out not pay for it? Nothing is worked out.
 - "Its three windows were 9,760..." Why is its front smaller than 17,624?
 - "Up to 64 at once" May two of them change the same file? (maybe an unfinished lesson: 9)
5. MISCONCEPTION: that a subagent is a different, smaller model or knows the conversation; or that it is cheaper because the first window stays small.
6. FOLLOW: 5

## 7 Stop hook
1. LOST AT: main line: the listing with "hooks" inside "Stop" inside "hooks". The command and the exit codes are explained well, the nesting and "type": "command" are not. One can copy it, not write it.
2. UNEXPLAINED: the double "hooks" and "type" in the JSON; "a change is taken over" comes later.
3. EXPLAIN BACK: 1. The model writes a reply without a call. 2. The program runs the hook's command. 3. Exit code 0: end. 2: the error output goes to the model as the reason and the loop goes on. Any other: noted, end. 4. After eight refusals in a row it ends anyway (aside). With a second bug planted, Claude without the hook repaired only what was asked and reported the other (2 of 2); with it, it repaired both (3 of 3). A hook enforces what you wrote, not what you want.
4. QUESTIONS:
 - "Any other number is only noted, and Claude may end all the same." Why is 1, the usual failure, not a no?
 - "It enforces what you wrote" Does it also run when I only ask a question and nothing was changed?
 - "passed is not yet correct" What if Claude makes the tests pass by changing them? The hook alone does not stop that; the link to section 5 is not made.
5. MISCONCEPTION: that failing tests by themselves send Claude back; that a hook is a text for Claude.
6. FOLLOW: 4

## 8 Who decides?
1. LOST AT: main line, table: "how hard the model is told to think" stands under "a model weighs", for the question of cost. Nothing in this course's summaries or on the page explains this setting; one guesses.
2. UNEXPLAINED: "how hard the model is told to think"; "before a change is taken over" (into what: a merge?); "the classifier of auto mode" is explained only in a closed aside of section 4 (known from lesson 10's summary).
3. EXPLAIN BACK: Instructions are weighed (read by a model, usually followed) or carried out (applied by the program each time). A line in CLAUDE.md promises only that it has been read; but it can be applied with understanding and allows exceptions. Build a rule in if it must hold every time, if a program can decide it, and if you want it even when it is wrong today. What must not be touched: rule and wall; what must be true at the end: a hook; all else stays a line.
4. QUESTIONS:
 - "the classifier of auto mode" The model decides, but the program enforces its no: which kind is it?
 - "Three times yes: build it in." And with two yeses, for example it must hold every time but no program can decide it?
 - "Not that ... it is followed on the hundredth reply." Is there a measurement? (Only a pointer to lesson 7.)
5. MISCONCEPTION: that lines in CLAUDE.md are worthless and everything important should become a hook.
6. FOLLOW: 4

## Summary for later
1. LOST AT: main line: "What must always hold, do not tell the model. Build it into the program." It contradicts section 8's answer (b): "keep the line, so that Claude knows and does not run into the wall".
2. UNEXPLAINED: none new.
3. EXPLAIN BACK: The same loop and parts, only bigger; different in kind are the order of the window for the cache, a second model that may say yes, and fixed moments for your own commands. The table repeats the seven comparisons.
4. QUESTIONS:
 - "three things are different in kind" finch also has a check at "done" and a cache (lesson 6: 90% of its tokens): why are these different in kind?
 - "It is affordable because it never changes." But the first reply paid for 5,724 new tokens; "never" within what time?
5. MISCONCEPTION: to delete the line once the rule exists.
6. FOLLOW: 4

## End
Three places most likely to make a newcomer give up:
1. Section 3, the bill: four prices (10, 400, 1,000, and later 200), three totals (5.1, 9.7, 16.5), with the reason for 400 against 200 in a closed aside; then compaction follows in the same section.
2. Section 5, from "Claude Code has such a wall": after a clear experiment, four conditions in one paragraph (off by default, shell only, rule becomes part of the wall, retry outside), none shown, and the wall just seen was finch's, not Claude Code's.
3. Section 4 to 7, the hook: it is used in the experiment and in the figure of section 4, but defined in section 7, where its JSON is nested without a word.

The single change that would help most: in section 3, say in the main line before the bill that the plain price is 200, that text kept for an hour costs double when it is first stored (400) and a twentieth when it is read again (10). One sentence, and the table, the three totals and the reason for the order of the front all follow.
