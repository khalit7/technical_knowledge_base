# Cold read of lesson 16 (text_v3), as a newcomer

"FN" = in the small source line under a section, not in the main text.

## 0. Opening: Two short programs, one report: "success"

1. LOST AT: None in the main line. I can follow everything up to the list of core ideas (those eight names are not explained yet, but they are clearly a list of what is coming).
2. UNEXPLAINED: "options" ("The difference is in a few options"; clear enough as settings). The eight names in the list ("Child process", "Defaults", "Saved call"), all explained later. "write permission for that file hasn't been granted" (granted by whom? answered in section 4).
3. EXPLAIN BACK: The Claude Agent SDK is a library that lets a Python or TypeScript program use Claude Code's loop. Two short programs give the same model the same small repair, format_money(5) should be '0.05'. Both report "success"; program A repaired the file and all 46 tests pass, program B changed nothing and 3 of 46 tests fail. That happened in all three tries of each. The difference lies in a few options. Could not write yet: which options (promised for section 4).
4. QUESTIONS:
   - "both report success": why does the library call it success when nothing was changed? (answered in 7)
   - "The first has repaired the file, the second has not touched it." Whose permission was missing, when I started the program myself? (answered in 4)
   - "a Python or TypeScript program can use Claude Code's loop": do I need Claude Code installed? (answered in 1: it brings its own copy)
5. MISCONCEPTION: that program B's model was worse or lazier, or that "success" is a bug of the library.
6. FOLLOW: 5

## 1. Child process: where is the loop now?

1. LOST AT: main line, "For later: mcp_servers hands over our tools (section 2), setting_sources and strict_mcp_config keep this computer's settings out (section 3), allowed_tools says yes in advance (section 4), here to mcp__kiosk__*, all tools from kiosk." I can go on because it says "for later", but "MCP" has no meaning yet, I do not know which "settings" of the computer are meant, nor to whom a yes is said. A slowdown, not a stop. No real stop in the section.
2. UNEXPLAINED: "mcp" in mcp_servers, strict_mcp_config, mcp__kiosk__* (until section 2); "this computer's settings" (until 3); "tools=[]" (only the code comment "none of their tools", until 4); "from kiosk_tools import kiosk" (until 2); "max_budget_usd" (readable; until 6); why 31 and not 30 (until 6); "own.py and mend.py" (FN: never said that mend.py is program A; I guess it); "mend1" (FN); "tools/list" in the figure; "a script answered for Claude" (FN, the stand-in, explained in 3).
3. EXPLAIN BACK: The SDK starts Claude Code, a program named claude, as a second program beside mine; the loop runs there. My program and the child write lines of text to each other.
   Loop: (1) my program starts the child, the options become its command line; (2) the child asks which tools I offer, gets three, and gets the task; (3) the child sends a request to Claude and gets a reply; (4) for each call to one of my tools it asks my program, which runs it and writes the result back; (5) the child keeps the conversation and asks again; (6) a reply without a call: the child writes the report (ResultMessage) and the loop is over.
   Stored: the conversation, by the child, which shortens it when it gets too long. Mine: what the model is told, what it can and may do, the limits, and whether the task is done. Costs: up to 142 MB in the test, 326 MB on the disk. Could not write: what exactly is discarded when the child shortens the conversation (known only from lesson 7).
4. QUESTIONS:
   - "The SDK starts Claude Code itself, a program named claude, as a child." Why a second program, and not simply functions in the library? The page gives consequences, no reason.
   - "The child asks your program for one, then for the other." Always one after the other, or can two of my tools run at the same time?
   - "the child's: it keeps the conversation". Can my program read or change that conversation while it runs?
   - "One run is one more program on your computer." What happens to the child when my program dies? (8 kills "both programs" and does not say.)
5. MISCONCEPTION: that the model runs on my computer inside the child. (Step 3, "asked Claude, over the internet", corrects it for those who read the steps.)
6. FOLLOW: 4 (all steps can be followed; the right-hand program holds five options that are only explained two or three sections later)

## 2. Your tools: who carries out a call?

1. LOST AT: None as a stop. Slowest place, main line: "It must return its text in this form." The nested form {"content": [{"type": "text", "text": ...}]} is accepted without a reason.
2. UNEXPLAINED: "async def run" (only async for and asyncio.run were explained); "finch.TOOLS[name]["function"]" (the "function" level); "the rights of the account" (everyday knowledge). "container" is explained in the sentence. MCP is "a common language"; enough here, more is behind a link (maybe an unfinished lesson).
3. EXPLAIN BACK: My tools are functions in my program, each with a name, a description and arguments. The child offers them to the model; when the model calls one, the child asks my program, which runs the function and returns text. create_sdk_mcp_server puts them under one name; this "server" is only an object in my program. The model sees mcp__kiosk__run_command. Claude Code's own Read, Edit and Bash run inside the child with my account's rights, so finch's sandbox does not hold them; they need Claude Code's sandbox or a container.
4. QUESTIONS:
   - "The child's Bash does not know that sandbox. It needs a wall of its own: the sandbox of Claude Code, which is off until you switch it on". How do I switch it on from the SDK? No option is named.
   - "MCP is a common language in which agents ask other programs for tools": why is it needed when the tools are in my own program?
   - "create_sdk_mcp_server puts the three under one name": what if my function raises an error, or takes ten minutes?
5. MISCONCEPTION: that all tools of an SDK agent are safe because "the SDK" has a sandbox; or that a "server" is another machine (the page fends that off).
6. FOLLOW: 4

## 3. Defaults: what does the model get if you set nothing?

1. LOST AT: None.
2. UNEXPLAINED: "preset" (readable); "its helpers and skills" in the figure caption (skills: lesson 7; helpers: subagents in lesson 15, maybe an unfinished lesson); "CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 in the option env" (aside; the option env is not explained); "settingSources" (FN, other spelling of setting_sources).
3. EXPLAIN BACK: A default is what the library does about an option I leave out. The authors replaced Claude by a small server that writes down each request, and set no option. The standing text was one sentence, not Claude Code's instructions; 12 tool descriptions (32,184 characters) were there; both CLAUDE.md notes were in the request; a hook from the project's settings ran before the model saw anything. setting_sources=[] stops reading settings and notes, strict_mcp_config=True allows only the MCP servers I name. Program A's first request is one sixteenth of the size. Could not write: the total sizes in characters (they stand only in the figure, not in the text I have).
4. QUESTIONS:
   - "Not Claude Code's instructions, as you might expect, but one sentence". Why does the library leave them out, and does the agent work worse without them?
   - "Tools: all the usual ones. 12 descriptions": lesson 15 said 23 in its session. Why fewer here?
   - "a command that lay in the folder of the project was carried out before the model had seen anything". Does Claude Code in the terminal do the same with a foreign project, or does it ask first?
5. MISCONCEPTION: that the two options shut out everything. Only the closed aside says that organisation rules and automatic notes are still read; the main line says "Two options end this".
6. FOLLOW: 5

## 4. Three lists of tools: what decides about a call?

1. LOST AT: main line, "(Stations 1 to 3 have nothing to say here.)" together with the table whose columns are only "4 mode", "5 allowed?", "6 still open". I must leave the text, read six stations in the picture, two of which point to section 5, and come back. It can be done; it is the first place where I had to read twice. Nothing is missing.
2. UNEXPLAINED: "/**" and "/tests/**" (only "/" is explained; I read ** as "everything below" from the shell); "Rules 'always ask'" (explained under the picture); "nearly everything" (bypassPermissions: except what?); "a call that needs none" (examples, no rule); "bare1", "edits1" (FN).
3. EXPLAIN BACK: tools: which of Claude Code's tools the model sees; disallowed_tools: refused; allowed_tools: yes in advance; permission_mode holds for all calls.
   Per call: (1) a hook may say no; (2) a disallowed rule that fits: no; (3) an "always ask" rule: go to 6; (4) mode: acceptEdits says yes to changes in the folder, bypassPermissions to nearly everything, default and dontAsk pass on; (5) an allowed rule, or a call that needs no yes: yes; (6) still open: dontAsk says no, otherwise a function of mine is asked, and without one it is no. The first yes or no ends the walk.
   Program B's Edit reached 6, nobody could be asked, so nothing was repaired. Could not write: a rule for which calls need no yes.
4. QUESTIONS:
   - "dontAsk: what is still open at the end is refused, without a question." In program B, with default, it was refused too. So what does dontAsk change? In the table, "program B" and "B, dontAsk" have the same end. (It matters only with a callback, or a person; section 5's picture says so in half a sentence. Section 4 never says why the recommended set and the answer use it.)
   - "disallowed_tools says what is refused": if tools already leaves a tool out, when do I need disallowed_tools? (the tests/ example hints: for a part of a tool's work)
   - "bypassPermissions: yes to nearly everything": does a disallowed rule still hold then? From the order yes, but it is not said.
5. MISCONCEPTION: "allowed_tools is the list of tools it may use" (the page attacks it directly). Left over: that tools=[...] also governs my own tools; the correction stands only in the FN.
6. FOLLOW: 4

## 5. Who is asked: can your own code decide about a call?

1. LOST AT: main line, "Call 5 was refused before it, at number 0, which section 4 did not show." I had just learned six stations with the hook first, and that disallowed_tools acts at station 2; now a rule from that list acts at a number 0, before the hook. The bracket "(Both places read the same list: rules with a path act at 0, rules for commands at 2.)" repairs it, but I had to go back and correct section 4 in my head: its example Edit(/tests/**) never reaches station 2, where I had put it.
2. UNEXPLAINED: "PreToolUse" (only as the name of this hook); "call_id", "context", "event" (arguments never described); "hookSpecificOutput" ("the nested form that Claude Code expects"); "PermissionResultAllow"; "rules for commands" (no example of one); "Even its yes does not cancel 2 and 3" (a hook that says yes is not shown; does that yes skip 4 to 6?).
3. EXPLAIN BACK: A hook is a function told first about a call; it can say no with a reason, or pass on with {}. A callback (can_use_tool) is asked last, only when nothing has decided. In seven scripted calls the hook was told of 6, the callback of 2.
   Way: (0) the tool checks its own input, including forbidden paths; (1) hook; (2) disallowed rule for a command; (3) always ask; (4) mode; (5) allowed; (6) callback.
   A complete list of calls is only in the messages. A rule for Edit does not stop my own edit_file from changing the same file. Could not write: what happens after a hook says yes.
4. QUESTIONS:
   - "A hook (here: PreToolUse) is a function of yours": section 3 said a hook is "a command that Claude Code runs at a fixed moment". Is it the same thing? (Only the terms table at the end says: a command or a function.) And does setting_sources=[] switch mine off?
   - "wait for the answer, here even for minutes": what about a day? Lesson 14 said to write the question down and end; can that be done here?
   - "Our hook, too, knows only the calls it was written for." Would it have stopped Claude Code's Edit in tests/? It looks at args "path"; I cannot tell whether Edit uses that name.
   - When should I take a hook, when a callback, when a rule? No advice in one place.
5. MISCONCEPTION: that a hook sees everything because it is "first"; or that the callback is a safety check on every call.
6. FOLLOW: 3

## 6. Limits: when does the child stop by itself?

1. LOST AT: None.
2. UNEXPLAINED: "turn" in the field names (cleared up by "counts replies of the model"); "turns1", "money1" (FN). In the aside, "num_turns" has no known reason; the page says so.
3. EXPLAIN BACK: max_turns stops after a number of model replies, max_budget_usd after an amount of money; without them there is no limit. How counted: one per reply, however many calls it holds; 30 replies with one call each plus one last text gives 31. With max_turns=2 the run ended with error_max_turns, but both calls of reply 2 were carried out and all tests passed. The budget is checked after each reply, so a limit of 1 cent ended at 1.17 and 1.13 cents. Set both, several times above a normal run (3 replies, 1.3 to 2.1 cents).
4. QUESTIONS:
   - "finch has counted calls until now: 30": how can I limit calls here, if one reply can hold ten?
   - "The budget is checked after each reply": are the calls of that last reply carried out too, as with max_turns?
   - "If you set neither, there is no limit": is there no limit on time? My run could hang at night.
5. MISCONCEPTION: that an error report means the work is not done (the page contradicts it well); or that max_budget_usd is a hard ceiling.
6. FOLLOW: 5

## 7. "Success": what does the word say?

1. LOST AT: main line, "If it is not done, read is_error: if it is false, the agent may go on; if it is true, a person must look." I can follow the rule, but why a person must look after a limit is not given; right after it I read "max_turns begins again with each question", so the agent could go on.
   Second place: the short program in the main line uses agent, tests() and question without a definition; they stand only in the closed aside. "In words: ..." is enough to follow.
2. UNEXPLAINED: "agent", "agent.query", "receive_response", "tests()", "question" (code; only in the aside); "exception, ResultError" (aside, clear). Which settings the 12 runs had: 3 + 3 + 2 + 2 + 2 can be collected only from the FNs of 4 and 6.
3. EXPLAIN BACK: "success" says only that the loop is over and no limit stopped it. Of 12 runs, 8 ended with success, 3 of these without a repair; 4 ended with an error, all 4 repaired. is_error says that a limit or a failed request broke the loop off; with a failed request the word can still be success.
   Loop: (0) keep a copy of the tests; (1) send the question; (2) read messages until the loop ends, keep the report; (3) run the kept tests; (4) pass: stop; (5) is_error: stop, a person looks; (6) otherwise the tests' output becomes the next question; at most three rounds. The conversation stays in one open child; max_turns starts again each round, the budget runs on.
4. QUESTIONS:
   - "if it is true, a person must look": why not simply raise the limit and go on?
   - "Another way is a Stop hook" (FN): lesson 15 had one that does the same. Which should I take, and why?
   - "We tried it with a stand-in for the model, not with Claude." Does sending back help with Claude? Lesson 5 said it helps only if the check knows more than the model has tested.
5. MISCONCEPTION: that is_error is the reliable version of "success", so is_error = False means the work is done.
6. FOLLOW: 4

## 8. Saved call: what is left if a run is killed in the middle?

1. LOST AT: main line, "It needs the conversation, and that comes later. In the four runs above, its beginning was already in the file. We killed others at the very first call: one second after the message was sent, resume still worked; at once after it, only the note was in the file, and resume found no conversation." Missing: why the beginning was there in the four runs (I guess: they were killed at a later call), and that the note alone cannot be resumed. Four times (note, tool, conversation, kill) in three sentences; I read them three times.
2. UNEXPLAINED: "SystemMessage" (class appears without a word; not in any import shown); "message.data"; "its beginning" (of the conversation); where the session file lies; how resume is written in the options (no line of code); "saved.py", "number.py" (FN).
3. EXPLAIN BACK: The child writes the conversation into a session file; with resume and the session's number a new child goes on. The number comes in the init message before the first reply, so save it there.
   Order for one call: (1) a note with name and arguments is written; (2) the tool runs; (3) about a tenth of a second after the tool began, the conversation is written.
   After a kill just before or just after the sending, the resumed model sees its call and the text "outcome is unknown". So lesson 14's rule is kept, but the note does not say whether the call was done, it is useless without the conversation, and it is not promised. Still needed: a tool that can look, or a key. Could not write: how the note and the conversation are joined on resume.
4. QUESTIONS:
   - "Make the key from something that your own program has saved, such as the number of the task." Lesson 14 made the key from the saved list. Why not here, and what if one task sends two messages?
   - "Then we killed both programs": what if only my program dies? Does the child go on working and paying?
   - "a new child reads the file and goes on": lesson 14 said the files may have changed in between. Does resume check that?
   - Does resume work on another computer, or in a new container?
5. MISCONCEPTION: that resume makes a crash safe, because "the note keeps the rule of lesson 14".
6. FOLLOW: 3

## 9. Theirs or yours: which loop should you take?

1. LOST AT: None in the main line. "what lessons 7 to 14 were about: a full window, rules, helpers, saved sessions": "helpers" is maybe an unfinished lesson (9); lesson 15's subagents are enough to understand it.
2. UNEXPLAINED: aside: "Client SDK", "Managed Agents" (one clause each, enough), "API key" (known from use). Main line: "An unusual loop" (example given).
3. EXPLAIN BACK: No independent measurement was found of whether the SDK solves more tasks than one's own loop with the same model, so decide by need. Theirs: work on a computer, Claude as the model, and I would otherwise build the full window, rules, helpers and sessions. Mine: another model, every word in the window must be known, few tools and very many runs at once, or an unusual loop. In both cases the check whether it is done is mine.
4. QUESTIONS:
   - "few tools and very many runs at once": how many is many? With 142 MB each, are 20 fine?
   - "The SDK is made for Claude": can it not be pointed at another model at all? The authors' own stand-in answered in Claude's place.
   - For the nightly agent of the opening: which one? The example is not taken up again.
5. MISCONCEPTION: that the SDK is the grown-up choice and finch only a toy; or that "session file, resume" in the table solves the crash fully (section 8 said it does not).
6. FOLLOW: 5

## Summary for later

1. LOST AT: None.
2. UNEXPLAINED: None new.
3. EXPLAIN BACK: I start the loop as a second program and give it standing text, tools, permissions, limits and the check. The child does the rest, except the work of my own tools. "Success" says only that no limit stopped it. A saved call does not say whether it was done.
4. QUESTIONS:
   - "What is still open at the end is a no, if nobody can be asked." So is dontAsk only for the case that somebody could be asked?
   - "give it five things of your own: ... and the check": is the check given to the child? In section 7 it ran in my program, after the child.
5. MISCONCEPTION: that the check is an option of the library, since it is listed among the things that I "give it".
6. FOLLOW: 5

# End

Three places most likely to make a newcomer give up:
1. Section 8, the second of the three limits ("It needs the conversation, and that comes later. ... only the note was in the file, and resume found no conversation."): several moments in time, told in three dense sentences.
2. Section 5, "at number 0, which section 4 did not show": the six stations just learned get a seventh in front, and the rule Edit(/tests/**) moves from station 2 to 0; the nested hook code comes just before it.
3. Section 1, the right-hand program with "For later: mcp_servers ... setting_sources and strict_mcp_config ... allowed_tools ... mcp__kiosk__*": five unknown options at once, at the first piece of long code.

The single change that would help most: make the way of a call one consistent story over sections 4 and 5. Say already in section 4 that a rule with a path is looked at before everything else (or show number 0 in the first picture), and say there in one sentence what dontAsk changes compared with default when nobody can be asked. Next after that: in section 8, tell the kill at the very first call as a small timeline of its own (note, message sent, conversation written; kill here: lost, kill there: resumed).
