# Cold read of lesson 16 (text_v2), as a newcomer who knows only the summaries

"Main" = main line, "aside" = closed box. Line numbers refer to text_v2.txt.

## Opening: Two short programs, one report: "success"

1. LOST AT: None. (main)
2. UNEXPLAINED: "options" ("The difference is in a few options"; clear enough in everyday use). Nothing else.
3. EXPLAIN BACK: The Claude Agent SDK is a library with which a Python or TypeScript program can use Claude Code's loop, so I need not go on building finch. Two short programs gave the same model the same small task, a money format that returns '0.5' for five cents. Both reported success, but A had repaired the file and B had not touched it, in all three tries of each. In B the edit was blocked because nobody had given write permission. So the word success alone cannot tell the two apart. Could not write: which options differ (promised for section 4).
4. QUESTIONS:
   - "Both report success." Why does a library report success when the edit was blocked? (Answered in section 7.)
   - "with it a Python or TypeScript program can use Claude Code's loop" Is the SDK then the same as `claude -p` from lesson 15? (Answered only in an aside of section 9.)
5. MISCONCEPTION: Program B is broken, or its model was weaker. (The page counters the second.)
6. FOLLOW: 5

## 1 Child process: where is the loop now?

1. LOST AT: "async for message in query(prompt=sys.argv[2], options=options):" (main), mild. `async` gets one clause; what `async for` does, and why `asyncio.run(main())` is needed, must be guessed. The first real stop is in program A: `allowed_tools=["mcp__kiosk__*"]` with `mcp_servers={"kiosk": kiosk}`. The page says "for later", so I can postpone it, but the names mean nothing until section 2.
2. UNEXPLAINED: "cwd" (never explained; I guess the project folder); "mcp__kiosk__*" and "mcp_servers" / "strict_mcp_config" (MCP is explained in section 2); "asyncio.run"; "a script answered for Claude" (source line; the stand-in is explained in section 3); "1 CPU per agent" (source line).
3. EXPLAIN BACK: The SDK starts the program `claude` as a second program, the child, and the loop runs there. The two exchange lines of text. The loop as steps:
   1. My program starts the child; the options become its command line.
   2. The child asks which tools I offer and gets the list; my program sends the task.
   3. The child sends the conversation to Claude and gets a reply.
   4. For each call to a tool of mine in the reply, the child asks my program, which runs it and writes the result back. The child keeps the conversation (and shortens it when too long).
   5. If the reply has no call, the child writes the report (ResultMessage with subtype and result) and the loop is over; otherwise back to 3.
   Standing text, task, tools, permission, limit and the check stay mine. Could not write: why getting to know three tools took three lines, and whether two calls in one reply are always done one after the other.
4. QUESTIONS:
   - "Six of the 22 were for our tools: three to get to know them, three to use them." Why three, when the figure shows a single "which tools do you offer?"
   - "The loop runs in there." Why is it a separate program and not a normal library function? The reason is never given; only consequences are.
   - "the child took up to 142 MB ... the makers advise to begin with 1 GB" Why seven times more than was measured?
5. MISCONCEPTION: The model itself runs in the child on my computer. (The table and "over the internet" correct this if read.)
6. FOLLOW: 4

## 2 Your tools: who carries out a call?

1. LOST AT: "about = finch.TOOLS[name]["function"]   # name, description, arguments" (main), mild: the comment helps. No real stop.
2. UNEXPLAINED: the return form `{"content": [{"type": "text", "text": ...}]}` ("It must return its text in this form": no reason); "the rights of the account" (fine). "container" gets a clause.
3. EXPLAIN BACK: I write functions, mark each with `@tool` (name, description, arguments), and bundle them with `create_sdk_mcp_server`. MCP is a common language in which agents ask other programs for tools; the server here is only an object in my program. The model sees `mcp__kiosk__run_command`. When it calls one, the child asks my program, which runs the function and sends back text. Claude Code's own Read, Edit and Bash run in the child, with the rights of my account, outside finch's sandbox; they need a wall of their own. Could not write: how to switch on the sandbox of Claude Code from the SDK.
4. QUESTIONS:
   - "the sandbox of Claude Code, which is off until you switch it on" With which option? The page names none.
   - "The child's Bash does not know that sandbox." Can I use both kinds of tools at once?
   - "in which agents ask other programs for tools" Why is such a language needed if the server is in my own program? (Maybe an unfinished lesson, or the linked MCP page.)
5. MISCONCEPTION: "MCP server" means a machine or a network service. (The page counters it.) Remaining: any tool of the SDK is automatically in a sandbox.
6. FOLLOW: 4

## 3 Defaults: what does the model get if you set nothing?

1. LOST AT: None. "ask for theirs with {"type": "preset", "preset": "claude_code"}" (main) makes me guess which option takes it (system_prompt?).
2. UNEXPLAINED: "preset"; "its helpers and skills" (figure note; helper = subagent from lesson 15, must be guessed); "the option env" (aside); "settingSources" (source line; the Python name is setting_sources).
3. EXPLAIN BACK: A default is what the library does about an option left out. With no options set, the standing text is one sentence, 12 tool descriptions (32,184 characters) go along, and both the project's and my personal CLAUDE.md are sent. A hook in the project's settings ran before the model saw anything. `setting_sources=[]` stops settings and notes, `strict_mcp_config=True` stops MCP servers I did not name. Program A's first request is one sixteenth of the size. Could not write: the total size of either request, so "one sixteenth" has no base in the text.
4. QUESTIONS:
   - "Standing text: nearly empty ... Tools: all the usual ones." Does the agent work worse without Claude Code's instructions? When should I take the preset?
   - "a command that lay in the folder of the project was carried out" Is a strange project safe once these two options are set? (Partly in the aside.)
   - Did program B have these two options? Its options are never listed in full.
5. MISCONCEPTION: `setting_sources=[]` makes the agent independent of the computer. The aside says some things are still read; a reader who skips it will not know.
6. FOLLOW: 5

## 4 Three lists of tools: what decides about a call?

1. LOST AT: "B, mode acceptEdits" in the table (main). "Mode" has not been introduced in this lesson at this point, and the page never says how it is set: no option name or code line for it appears anywhere in the lesson. The later advice, "and the mode dontAsk", and the exercise "Which options do you set?" therefore cannot be carried out from the page. Lesson 15's summary only tells me that a mode says which kinds of calls are permitted without a rule.
2. UNEXPLAINED: "mode" as an option (name missing); "acceptEdits", "dontAsk", "bypassPermissions", "default" (short glosses only in the figure, which the table precedes in the text); 'Rules "always ask"' (where are they written?); "a rule that fits" (the form of a rule); "/work/kiosk/money.py" (fine).
3. EXPLAIN BACK: `tools` says which of Claude Code's tools exist for the model, `disallowed_tools` what is refused, `allowed_tools` what gets a yes in advance. For each call:
   1. A hook can say no.
   2. A fitting rule in disallowed_tools: no.
   3. A fitting "always ask" rule: go to 6.
   4. Mode: may say yes (acceptEdits for changes in the folder), otherwise pass on.
   5. A fitting allowed_tools rule, or a call that needs no yes: yes.
   6. Still open: no under dontAsk; otherwise my function is asked; if there is none, no.
   The first yes or no ends the walk. Program B's Edit fell through to 6 and was refused. Could not write: how to set a mode, or how to write an "always ask" rule.
4. QUESTIONS:
   - "dontAsk works at this last station too: it says no there without asking anybody." In program B the open question became a no anyway. So what does dontAsk add if I have no callback? The page recommends it without this reason.
   - "disallowed_tools says what is refused." Does the model still see such a tool? When do I use this and when do I leave the tool out of `tools`?
   - "Some calls need no yes at all: ... a command that only reads, such as ls." Who decides that a command only reads? (Lesson 10 said the text of a command is not what it does.)
5. MISCONCEPTION: allowed_tools is the complete list of what the agent can do. The page names this trap well. Remaining one: dontAsk means "do not ask, just do it".
6. FOLLOW: 3

## 5 Who is asked: can your own code decide about a call?

1. LOST AT: "Its await may take minutes, so here a person can be asked." (main). The callback shown contains no `await`, and `await` has not been explained, so I cannot see what waits or where I would ask.
2. UNEXPLAINED: "await"; "HookMatcher(hooks=[hook])"; "hookSpecificOutput" / "hookEventName"; "PermissionResultAllow", "PermissionResultDeny" (guessable); "event", "call_id", "context" as arguments; "Edit(/tests/**)" (rule form first used here; that it stands in disallowed_tools is only implied by "Forbidden"); "Bash(echo *)" (source line).
3. EXPLAIN BACK: A hook is my function that hears of a call at station 1 and can answer deny with a reason, or pass on with {}. A callback is asked at station 6 only, about what is still open. Of seven scripted calls the hook saw 6 and the callback 2. Before the hook, the tool itself looks at its input, and there call 5 was refused. For a complete list of calls I read the messages of my `async for`. The rule for Edit did not stop our own edit_file on the same file; the hook did. Could not write: how to find calls and results in the messages (no code), and what a hook's yes does skip.
4. QUESTIONS:
   - "A rule that fits: no" is station 2, but call 5, hit by a rule, was refused at 0. Why is the same rule looked at in two places? Only the source line mentions it, as an observation.
   - "Even its yes does not cancel 2 and 3" So does a hook's yes skip 4 to 6?
   - "For a complete list use the messages that your async for reads" What do such messages look like?
   - "if args.get("path", "").startswith("tests/")" What if the model writes ./tests/ or changes the file through run_command? The text says "needs a wall", but does not say that this hook has the same hole.
5. MISCONCEPTION: The hook makes the tests safe. In truth run_command could still change them.
6. FOLLOW: 3

## 6 Limits: when does the child stop by itself?

1. LOST AT: None in the main line. In the aside: "three replies with four calls gave 5" (section 1's run had three replies with three calls; I must guess this is another run).
2. UNEXPLAINED: nothing; "turn" is explained by use ("counts replies of the model").
3. EXPLAIN BACK: `max_turns` counts the model's replies; at the limit no further reply is asked for, but the calls of the last reply are still carried out. Thirty calls, one per reply, plus a last text make 31. With max_turns=2 the report was error_max_turns, though the file was repaired and all tests passed. `max_budget_usd` adds up an estimated cost and is checked after each reply, so the last reply can pass it: 1.17 and 1.13 cents with a limit of 1. Without either there is no limit. Choose them several times higher than a normal run needs. Could not write: whether calls of the reply that passes the budget are still carried out.
4. QUESTIONS:
   - "The budget is checked after each reply." Are that reply's calls still carried out, as with max_turns?
   - "set the limits several times higher" Program A has 31 against 3, ten times: is that too high? Lesson 2 said to put the limit where few solved runs still go on.
   - Is there a limit on time (lesson 2 had one)?
5. MISCONCEPTION: An error report means the work was not done, or was undone. (The page counters it.)
6. FOLLOW: 5

## 7 "Success": what does the word say?

1. LOST AT: "Without it, as in program B, the work may still be missing. With it, the work may be done." (main), a short stop: "it" is is_error. Then "And when a request to the model fails, the report can say success" collides with the definition two paragraphs earlier, "the loop is over, and no limit stopped it"; it can be reconciled, but only by rereading.
2. UNEXPLAINED: "async with", "agent.receive_response()" (guessable); "raises an exception (ResultError)" (aside); "report" as a variable before the full program.
3. EXPLAIN BACK: success means that the loop ended and no limit stopped it, not that the work is done. Of 12 runs, 8 said success and 3 of those had repaired nothing; 4 said error and all 4 were repaired. The check loop:
   1. Set the tests aside at the start; open one conversation.
   2. Send the question and read messages until the report; keep the report.
   3. Run my copy of the tests on a copy of the project.
   4. If the output ends with [exit code 0], stop: tests pass.
   5. If is_error is set, stop: a person must look.
   6. Otherwise the output becomes the next question; at most three rounds.
   max_turns starts anew with each question, the budget covers all. Could not write: whether an error report also raises an exception with ClaudeSDKClient (the aside speaks only of query()).
4. QUESTIONS:
   - "read is_error, then check the work" The program does it the other way round: tests first, then is_error. Which order is right, and why?
   - "After an error report, query() also raises an exception" Then do programs A and B, which have no try/except, crash at a limit? And does the check program reach its `if report.is_error`?
   - "We tried it with a stand-in for the model" Does sending back help with real Claude, or in program B's case, where permission is missing? There it would only fail three times.
5. MISCONCEPTION: is_error = false means the task is solved; or from the dots, that errors go with repaired files (the page says the settings were chosen to show this).
6. FOLLOW: 4

## 8 Saved call: what is left if a run is killed in the middle?

1. LOST AT: "With the option resume and the session's number (it stands in the report), a new child reads the file and goes on." (main). The report is the LAST message of a run. A run that is killed in the middle, the very subject of this section, has no report. So where do I get the number?
2. UNEXPLAINED: "the session's number" for a killed run; "both programs" being killed (mine and the child; inferable); "a key" (lesson 14 taught it); "session_store" (what one gives it); "We did not cut the power" (source line; why it would matter is not said).
3. EXPLAIN BACK: The child writes the conversation, the session, into a file while it runs; resume goes on from it. Two things are written: a note that a call begins, before the tool runs (in all 20 tries), and the conversation, later (about a tenth of a second after the tool had begun). After a kill and resume the model is shown its call and a text saying that the outcome is unknown. The text is the same whether the message was sent or not. If the run is killed before the conversation is written, resume finds no session, though the message was sent. So I still need a tool that can look, or a key. Could not write: how to get the session's number after a crash.
4. QUESTIONS:
   - "In all four cases the model was shown its call" but "the conversation was not [there]" in five others. What made the difference? The answer (the first four were killed later than a tenth of a second) is left to the figure and a source line.
   - "or a key by which the receiver notices a repetition" Lesson 14 made the key from the saved list. If the conversation is lost, from what do I make it here?
   - "Otherwise the agent forgets the message it has just sent" So is resuming safe for finch's edit_file? Which of my tools need this care?
5. MISCONCEPTION: The note makes resuming safe, or resume always works. (The page's list counters it, but the core idea's name, "Saved call", invites it.)
6. FOLLOW: 3

## 9 Theirs or yours: which loop should you take?

1. LOST AT: None.
2. UNEXPLAINED: "helpers" (subagents, lesson 15; maybe an unfinished lesson: 9); "API key" (aside, common knowledge); "Client SDK", "Managed Agents" (aside, one clause each).
3. EXPLAIN BACK: Nobody seems to have measured whether an SDK agent solves more than a hand-written loop with the same model, so one decides by need. Take theirs for work on a computer with Claude, when a full window, rules, helpers and saved sessions would otherwise have to be built. Take your own for another model, full control of the window, few tools with very many runs at once, or an unusual loop. In both cases the check whether it is done is mine. Could not write: any number for how many runs at once is "very many".
4. QUESTIONS:
   - "The SDK is made for Claude." Can it not be pointed at another model, or is it only not recommended?
   - "you would otherwise have to build what lessons 7 to 14 were about" Lessons 11 to 13 were injection, filters and traces. Does the SDK bring those too? The list after the colon does not name them.
   - "Nobody ... has measured" You had finch's tasks: why not compare the two loops on them?
5. MISCONCEPTION: The SDK's loop is better because more is in it.
6. FOLLOW: 5

## Summary for later

1. LOST AT: None. It matches the sections. "What is still open at the end is a no, if nobody can be asked" is clear only after section 4's figure.
2. UNEXPLAINED: nothing new. "mode" is in the terms table, still without the option's name.
3. EXPLAIN BACK: I start the loop as a second program and give it five things: standing text, tools, permissions, limits and the check. The child does the rest, except the work of my own tools. The eight ideas repeat the sections.
4. QUESTIONS: "The child does all the rest" Does that include a record of the run (lesson 13)? The page never says.
5. MISCONCEPTION: The five things are all required; in fact leaving them out gives the defaults of section 3.
6. FOLLOW: 5

# End

Three places most likely to make a newcomer give up:

1. Section 4, the table of four walks and the six stations. Modes appear before they are introduced, 'always ask' rules have no place where they are written, and the option that sets a mode is never named, so the advice and the exercise cannot be carried out.
2. Section 5, the code of hook and callback. Nested dictionaries and HookMatcher are unexplained, "Its await" points at something not in the code, and stations 0 and 2 both seem to apply the same rule.
3. Section 8, resuming a killed run. The session's number is said to stand in the report, which a killed run does not have; and why four kills could be resumed and five not is hidden in a source line.

The single change that would help most: in section 4, introduce the mode before the table (one sentence: what it is, its four values, which one holds if you set nothing) and show one complete options line with the mode's option name, for example the settings recommended for an agent that works alone. Everything in sections 4 and 5 hangs on it.

Smaller fixes, in order of worth: say where the session's number comes from when there is no report; make "read is_error, then check" and the order in the program agree; show an await in the callback or drop the sentence; list program B's options once in full.
