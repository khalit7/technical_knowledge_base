# Cold read, lesson 15, text v1

Read as a learner: only the summaries of lessons 0-7 and 10-14, then the lesson once in order. Lessons 8 and 9 are unknown to me.

## Opening: "The same small request, sent to two agents" (with "What stands before the model's first word")

1. LOST AT: None in the main line. Small stop at the figure caption: "The parts are the program's own estimate (its command /context), which adds up to about 16,000." The total beside it is 17,624, and nobody says what the missing 1,600 are (estimate error, or something not listed).
2. UNEXPLAINED: "/context" (what one does with it); the core-idea names "Stop hook", "Rule or wall", "Subagent", "Large fixed front" (a list of promises, all explained later). "Closed boxes are optional" can be read as the sandbox, because lesson 10 calls the sandbox a "closed box".
3. EXPLAIN BACK: finch and Claude Code are both a model with an ordinary program around it. finch's program has 121 lines, Claude Code's about 512,000. "Claude" will mean the model, "the program" Claude Code without the model. Both got the same request (format_money(5) should be '0.05') and both repaired it with 4 replies and 3 tool calls. finch's model had read 595 tokens before its first word, Claude 17,624, and the lesson will say what the rest is for.
4. QUESTIONS:
   - "Both agents repair it, and both need 4 replies and 3 tool calls." So what do 512,000 lines buy, if the result is the same? (Never answered directly: the lesson shows parts, not what most of the lines do.)
   - "finch: counted by the server that runs its model. Claude Code: counted by Anthropic's server." Is a token the same size in both? If not, can the bars share one scale?
5. MISCONCEPTION: Claude Code is 30 times more wasteful than finch for the same work.
6. FOLLOW: 5

## 1 Same loop

1. LOST AT (main line): "But the program runs the 46 tests once more itself, because we told it to (section 7)." I do not know how one tells it, and the step sits in the "ordinary" run, so I cannot tell what Claude Code does by itself and what we added. The box below says it ends "if nothing sends it back", also not explained yet. The pointer to section 7 lets me go on.
2. UNEXPLAINED: "turns" in "A limit on turns or dollars" (is a turn a reply, a lap?); "runs without a person" (comes in section 4); in the figure "542" (611 lines, but 542 of what?), "--include=*", "2>&1 | tail -20", the pattern ' -?[0-9]+\.[0-9]( |$)', "{rest:02d}" next to the bracketed "[puts ...]"; "main1".
3. EXPLAIN BACK:
   1. The program puts the front, CLAUDE.md and the request into a window and sends it.
   2. The model writes a reply.
   3. If there is a tool call in it, the program carries it out and adds the result (shortened if too long) to the window; go to 2 with the larger window.
   4. If there is no call, the loop ends, unless something sends it back; here the program first runs the 46 tests itself.
   In our run the window went 17,624, 19,587, 20,762, 21,043 tokens, and it took 7.2 seconds and 5.1 cents. Could not write: what happens if the last test run fails (section 7 tells), and how the cost is computed (section 3 tells).
4. QUESTIONS:
   - "What a stronger model changes is what it puts into one reply": how do we know it is the model and not the 17,000 tokens of standing text? The two were changed together.
   - "The command finds none, and the shop's own function can read the file": why are there no wrong amounts, if the journal is written with the same broken function?
   - "Ends at a reply without a call": lesson 2 said an agent that works alone should declare its finish. Why does Claude Code not do that?
5. MISCONCEPTION: Claude Code always runs the project's tests at the end by itself.
6. FOLLOW: 4

## 2 Shell and short results

1. LOST AT: None in the main line. Slight stop: "The documentation knows 58 names, most of them for special surroundings", what surroundings?
2. UNEXPLAINED: "for timers"; "special surroundings"; "<persisted-output>"; "KB" beside "characters" (31.4 KB, 30,000 characters, 2 KB, 2,000, 2,234 characters: treated as the same unit without saying so); "for other agents" (section 6). In the aside: why the Read tool stops at line 3,311, and whether the 30,000-character rule applies to Read (46,000 tokens came whole, so it cannot).
3. EXPLAIN BACK: Claude had 23 tools and used only Bash, because (the page guesses) one command can hold several jobs and saves replies. A shell can print any amount, so the program limits results: up to about 30,000 characters go in whole; a longer one is saved to a file, and the model gets the first 2,000 characters and the file's name. The 31.4 KB journal thus made the window grow by only 1,175 tokens, together with Claude's own reply, where finch's took 16,309. finch cuts at 20,000 and does not keep the rest. Could not write: the limit for the tool Read.
4. QUESTIONS:
   - "a result of up to about 30,000 characters goes in whole": why so high, when a result of 29,000 costs over 20,000 tokens at every later reply? (The check-yourself shows the weakness but gives no reason for the choice.)
   - "of a longer one the model gets the first 2,000": why the beginning? Test failures usually stand at the end. Here the OK was seen only because Claude had put the tests first.
   - "The special tools for reading (Read) and editing (Edit) stood there unused": why are they there, then, at the price of thousands of tokens? (Lesson 3's answer, "a special tool can refuse, report and be watched", would fit here and prepare section 5.)
5. MISCONCEPTION: Claude Code keeps every result small. In fact only those above 30,000 characters are shortened.
6. FOLLOW: 5

## 3 Large fixed front

1. LOST AT (main line): "new, kept in the cache  9,141 tokens × $4.00 a million = 3.7 cents". The front alone is 17,624 tokens and was sent first in this run, so I expected at least 17,624 new tokens, and in all 21,043. With only 9,141 new, about 11,900 tokens of the very first window must already have been in the cache before our "first" try. The page never says so. The optional aside makes it worse: of the second try's 13,387 cached tokens it says "The first try had put them there", which cannot be wholly true if the first try found most of them ready itself. So I cannot reproduce the bill from the windows I was shown.
2. UNEXPLAINED: "Another 11,400 tokens of tool descriptions are held back in the same way" (are these tools among the 23? How does Claude fetch a description?); "the program plans with 400,000, though the model could take more" (why not take more?); "about 367,000" (why there?); "a twentieth" of what (of the plain price, a reader must infer; lesson 6 said a tenth to a fortieth, so it fits); "plan mode", "Claude's own notes about the project", "rules for certain paths" (aside).
3. EXPLAIN BACK: The front is what stands first and stays the same: tool descriptions (about 11,000 tokens), standing text (2,200), short descriptions of skills (2,300), project instructions. Tokens read = the sum of the windows of all replies: 17,624 + 19,587 + 20,762 + 21,043 = 79,016; the front's share is 4 × 17,624 = 70,496, or 89%. Cost = cached tokens × $0.10 + new tokens × $4.00 + written tokens × $10.00, each per million: 0.7 + 3.7 + 0.7 = 5.1 cents; reading everything at the plain $2 would be 15.8 cents. It is cheap only because the order is from what changes least to what changes most, so the beginning stays the same for the server. At about 367,000 tokens the conversation is replaced by a summary, and CLAUDE.md is read from the disk again. Could not write: how 69,867 and 9,141 follow from the four windows (they also add up to 79,008, not 79,016).
4. QUESTIONS:
   - "Our bill shows what that is worth": what would a truly first run cost, with nothing in the cache? By the page's prices the front alone would be about 7 cents. Is 5.1 cents typical or lucky?
   - "Without a cache, reading 79,016 tokens at the plain price would cost 15.8 cents, for the same repair": this is reading only, but 5.1 includes writing. Is the fair comparison 16.5 against 5.1, or 15.8 against 4.4?
   - "Two thirds of Claude Code's front are descriptions of tools": why pay for 23 descriptions when one tool was used?
   - Does a large front make the model worse, as lesson 6 asked ("More text, worse work?")?
5. MISCONCEPTION: The first reply pays full price for the front and only later replies are cheap (natural after lesson 6, and contradicted by the bill without a word). Second: the cache makes the window itself smaller.
6. FOLLOW: 3

## 4 Permission

1. LOST AT (main line): "Started with claude -p, the program takes one request and has no person at the keyboard. Then "ask" becomes "no"." Just before, I learned that a new session starts in auto mode, where a second model judges and nobody is asked. So why is there an "ask" here? Which mode was this run in, and what is the mode of claude -p by default? "every shell command needs a yes" does not say whether that is an ask rule or Manual mode.
2. UNEXPLAINED: the other four of "six modes" (not even named); "a few harmless commands" (which, who decides?); "A hook of yours" in the figure (explained in passing there, properly in section 7); what the classifier reads (the call only, or the conversation too?); what happens after the classifier's "no" (is Claude told, is a person asked?); "judged" in "edits in the project are not judged at all".
3. EXPLAIN BACK: For each call:
   1. A hook of yours, if any, may refuse.
   2. If a deny rule matches: no.
   3. If an ask rule matches: a person decides (with claude -p nobody is there, so it becomes no).
   4. If an allow rule matches: yes.
   5. Otherwise the mode decides: Manual lets reading and a few harmless commands through and asks about the rest; auto lets edits inside the project through and gives the rest to a second model.
   The first match decides, so a narrow allow cannot open a broad deny. A refusal comes back as text: Claude then used Read and Edit, repaired the line, and said it had run no tests. The classifier let through 17% in one test and 81% in another. Could not write: how the classifier decides and what follows its "no".
4. QUESTIONS:
   - "The program looks at deny first, then ask, then allow": is this different from finch's one list, where the last line says "ask"? What did splitting it into three buy?
   - "A new session in the terminal starts in this mode": why is that the default, if 17% to 81% gets through?
   - "a classifier (a model that only says yes or no)": is this the "filter" of lesson 12, with a threshold and false alarms? How often does it stop something harmless?
5. MISCONCEPTION: With claude -p nothing but reading works, or: in auto mode every call is checked by the second model.
6. FOLLOW: 4

## 5 Rule or wall

1. LOST AT (main line): "And still the test file was changed, in 2 of 2 tries. Why?" The mechanism is explained well, but not why the script was allowed at all: section 4 said that what no rule mentions goes to the mode. That every shell command was allowed in these runs stands only in the closed aside (and in small print under section 4). On the main line it looks as if Claude Code lets any script through.
2. UNEXPLAINED: "tests/**" (section 4 explains it by example, fine); "a container or a virtual machine" (no difference given from the sandbox); whether set-up 3 still had the deny rule ("A wall:" may mean instead of, or as well).
3. EXPLAIN BACK: A rule looks at a call and says yes or no; a wall makes the thing impossible for whatever runs behind it. We asked for a new test although CLAUDE.md forbids changes under tests/. With the line only, the file was changed in 5 of 5 tries, because Claude weighed our two texts. With the rule deny: Edit(tests/**), it was changed in 2 of 2, because Claude used a Python script in the shell and the rule guards only the tool Edit and commands that the program recognises. With tests/ read-only in the sandbox it stayed the same in 2 of 2, and Claude put the test into its answer. Claude Code's own sandbox is off by default and covers only shell commands. Could not write: how the program recognises sed, or how one switches the sandbox on.
4. QUESTIONS:
   - "says the documentation, a rule like ours for Edit becomes part of the wall": then rule plus sandbox is the whole answer in practice? It is said to be untried, so may I rely on it?
   - "it is off until you switch it on": why is it off, if it is the only thing that held?
   - "it "isn't a security boundary"": but lesson 10 said the walls are held by the operating system. What is the hole?
   - "it surrounds only shell commands": what then keeps the tool Edit away from tests/? (The deny rule; the page lets me infer it but never says that each covers what the other misses.)
5. MISCONCEPTION: Claude went round the rule on purpose. The page's hint (it did the same in 3 of 5 tries without a rule) is there, but it never says in plain words "it was not avoiding the rule". Second: deny rules are useless (answered, but only in the aside).
6. FOLLOW: 4

## 6 Subagent

1. LOST AT: None that stops me. Slight stop in the main line: "The subagent has a front of its own, and reads it at every reply. All together it read 33,504 tokens." How big is this front, and how many replies were there? I cannot rebuild the number.
2. UNEXPLAINED: "Explore is a kind of subagent" (other kinds unnamed); "three layers deep"; "usually running beside the main one while it goes on" (main text describes waiting for the result; how does a late result arrive? maybe an unfinished lesson, 9); "the record of the subagent".
3. EXPLAIN BACK:
   1. The first Claude writes an assignment as a tool call.
   2. The program starts a second loop with an empty conversation and a front of its own.
   3. The second Claude searches, reads and writes a report.
   4. Only the report goes back as the tool's result; the second window is thrown away.
   5. The first Claude answers us.
   The first window grew by 948 tokens (assignment and report), while the other held about 11,000. The subagent caused 4.4 of 7.3 cents, 60%. It is for keeping a window clean, when much has to be read and little is needed later. Could not write: what the job would have cost without a subagent (the page says it was not measured).
4. QUESTIONS:
   - "So a subagent is a way to keep a window clean, not a way to get better answers": how is that known from one run with no comparison? And would a cleaner window, or several searching at once, not give better answers? (maybe an unfinished lesson, 9)
   - "Explore, does not even get your CLAUDE.md": why not? And do my deny rules and hooks hold for a subagent?
   - "It pays when much has to be read and little of it is needed later": roughly how much is much?
5. MISCONCEPTION: A subagent saves money. (The page works against it, but "What was gained? Room" is easily read as fewer tokens overall.)
6. FOLLOW: 4

## 7 Stop hook

1. LOST AT (main line): ""command": "python3 -m unittest 1>&2 || exit 2"" is explained after the listing and can be followed. The real stop is "With the hook, 3 of 3 tries": I do not know whether these runs used the printed hook, since the small print says "The printed command was tried in finch's sandbox" and the aside says the check "ran inside finch's sandbox (A1)". Minor.
2. UNEXPLAINED: "the right channel" (standard error; I know it from the shell, but it is not named); the nesting "hooks" inside "Stop" inside "hooks"; "why 2 and not 1" (what does exit code 1 do?); "--max-turns" (turn still undefined, aside).
3. EXPLAIN BACK:
   1. Claude writes a reply without a call.
   2. The program runs the command of the Stop hook.
   3. If it ends with 0, the run is over.
   4. If it ends with 2, what it printed goes to the model as the reason, and the loop goes on from there.
   5. (aside) After eight refusals in a row without a tool call in between, it may end anyway.
   With a planted second bug, runs without the hook ended with 45 of 46 passing and an honest report (2 of 2); with it Claude repaired the second bug too (3 of 3). A hook enforces what you wrote, not what you want. Could not write: what any other exit code does.
4. QUESTIONS:
   - "After eight refusals in a row without a tool call in between": and if the model does call tools between refusals, can it go on without end?
   - "With the hook it changed a function that we had not mentioned": lesson 5 showed that a model can change the test to pass. What stops it here? (Combining it with section 5's wall is not said.)
   - "In lesson 5 ... Whether it was right, the program did not know. A Stop hook puts a check there": but lesson 5 already had the program send work back. Is a Stop hook the same thing as lesson 5's "sending back"? The box says so; the main text sounds as if it were new.
   - Is the problem solved? Lesson 5: 53 of 77 wrong "done"s passed all tests of the project. The blind spot is not repeated here.
5. MISCONCEPTION: With a Stop hook, "done" means correct.
6. FOLLOW: 4

## 8 Who decides? (with "In use")

1. LOST AT: None that stops me. In the table (main line): "tests in a Stop hook, or on the server before a merge", which server? Until now "server" has been the program in which the model runs.
2. UNEXPLAINED: "how hard the model is told to think"; "--max-turns, --max-budget-usd" (seen before only in an aside; meaning can be guessed); "on the server before a merge"; "stations" ("Go back over the stations": the word was not used before). The classifier stands in the column "Claude weighs", though it is another model; the cell says so, but the column's name does not fit. "a person who must agree" stands under "the program carries out".
3. EXPLAIN BACK: An instruction is either weighed (a text that the model reads and usually follows) or carried out (a setting that the program applies each time). A line in CLAUDE.md promises only that it was read; in exchange Claude can apply it to new cases and see exceptions. Move it into the program if three answers are yes: must it hold every time; can a command check it with a clear yes or no; would I want it even when it is wrong today? Otherwise it stays a line. Begin with few lines and no hooks, and add one after something has gone wrong.
4. QUESTIONS:
   - "Three times yes: make it a hook, a rule or a wall": which of the three? The main line gives no way to choose; answer (b) shows it for one case only.
   - "Not that ... it is followed on the hundredth reply": is there a measurement that lines are forgotten in long sessions? The page sends me to lesson 7, whose summary only says "read but not enforced".
   - Answer (c), the licence text: is the third question a yes? The answer uses only the second.
   - Question 2 for "never change tests/": what is the command that checks it? A wall does not check anything, so the second question does not fit walls.
5. MISCONCEPTION: What is "carried out" by the program is therefore safe and right; section 5 showed a rule that was carried out and still did not hold.
6. FOLLOW: 4

## Summary for later

1. LOST AT: None. "there are fixed moments at which your own commands run" is clear by now.
2. UNEXPLAINED: "Claude Code 2.1.358" (version first named here); "17,624 in front, nearly all from the cache" (for the first reply this was not shown; see section 3).
3. EXPLAIN BACK: Claude Code has the same loop and the same parts as finch, larger. Three things are different in kind: the window is ordered for a cache, a second model may say yes for you, and your own commands run at fixed moments. What must always hold belongs in the program, not in a text to the model.
4. QUESTIONS:
   - "three things are different in kind": did lesson 6 not show finch's window using a cache too (90% of tokens)? And lesson 5 and the box in section 7 give finch a check at "done". What exactly is new?
   - "It is affordable because it never changes": what changes it by accident (editing CLAUDE.md, switching a tool on in mid-session)?
5. MISCONCEPTION: Everything the program enforces is a guarantee.
6. FOLLOW: 5

## End

### The three places most likely to make a newcomer give up
1. Section 3, the bill: 9,141 new tokens in a run whose first window alone had 17,624. Whoever applies lesson 6 with care gets a contradiction, and the aside ("The first try had put them there") does not resolve it.
2. Section 4, from auto mode to claude -p: "Then "ask" becomes "no"", without saying which mode or rule asked. Together with three lists, six modes, a hook in the figure and two error rates, this is the densest place.
3. Section 5, set-up 2: why the script was allowed at all. The reason (all shell commands were allowed in our set-up) stands only in a closed aside, so the rules of section 4 seem not to apply.

### The single change that would help most
Make the bill in section 3 follow from the four windows: say on the main line how much of the first window was already in the cache when our first try began, and from where, for instance as a small table with one line per reply (window, read from the cache, new) that adds up to 69,867 and 9,141. Correct the aside to match, and say in one sentence what a run with an empty cache would have cost.

### Small number checks made while reading
- 69,867 + 9,141 = 79,008, but the page says 79,016 tokens read (8 apart).
- 17,624 - 13,387 = 4,237, but the aside says 4,235 (2 apart).
- Replies 2 to 4 can take at most 17,624 + 19,587 + 20,762 = 57,973 from the cache; 69,867 - 57,973 = 11,894 must therefore come from the first window.
