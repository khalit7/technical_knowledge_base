# Cold read of lesson 16, text_v4

Read with only the summaries of lessons 0 to 8 and 10 to 15. Lesson 9 is unfinished and unknown.

## Opening: Two short programs, one report: "success"

1. LOST AT: None (main line). The puzzle is clear, and the page says that the difference is settled in section 4.
2. UNEXPLAINED: "options" ("The difference is in a few options"), understandable from everyday use. The core-idea names ("Child process", "Three lists of tools", "Saved call") are only names here, as announced.
3. EXPLAIN BACK: The Claude Agent SDK is a library with which a Python or TypeScript program can use Claude Code's loop instead of writing one. Two short programs gave the same model the same small repair in kiosk. Both reported "success", but only A repaired the file; B's edit was blocked for want of permission. It went so in all three tries of each. So the word "success" alone cannot tell the two apart. Could not write: what exactly differs in the options (promised for section 4).
4. QUESTIONS:
   - "both report success": who writes this word, the model or the program? (Answered in sections 1 and 7.)
   - "write permission for that file hasn't been granted": who should have granted it, and why did nobody ask me? (Section 4.)
   - "with it a Python or TypeScript program can use Claude Code's loop": do I need Claude Code installed? (Section 1.)
5. MISCONCEPTION: "success" is the model's own claim of success, like finch's "done".
6. FOLLOW: 5

## 1 Child process: where is the loop now?

1. LOST AT: None that stops the reading. The nearest is in the main line: "for message in query(...)" with "(async for takes each message when it comes; asyncio.run, below, starts a program that waits in this way.)". Someone who has never used asyncio can go on, but takes the form on trust. In the listing, `mcp_servers` and `"mcp__kiosk__*"` appear before section 2 explains them; the page says that sections 2 to 4 do so.
2. UNEXPLAINED: "mcp_servers", "mcp__kiosk__*" and "strict_mcp_config" (deferred to sections 2 and 3); "tools/list" in the figure (guessable from "which tools do you offer?"); "1 CPU per agent" (source note). In the table, "shortens it when it gets too long" is known from lesson 7.
3. EXPLAIN BACK: The SDK starts Claude Code, a program named claude, as a child process, and the loop runs in there. The two programs exchange lines of text through the child's input and output.
   1. Your program starts the child; the options become its command line.
   2. The child asks which tools you offer and gets the list; your program sends the task.
   3. The child asks Claude over the internet and finds the calls in the reply.
   4. For a call to one of your tools it asks your program, which runs the function and writes the result back.
   5. It repeats 3 and 4 until a reply holds no call, then writes the report, a ResultMessage whose subtype says how the run ended.
   Yours remain: what the model is told, what it can do, what it may do, the limits and the check. Stored: the child keeps the list of messages. Could not write: when it shortens the list, and what is lost then.
4. QUESTIONS:
   - "It starts Claude Code itself ... as a child": why a second program, and not simply a library that runs the loop inside mine? No reason is given.
   - "For real work the makers advise at least 1 GB": why so much more than the 142 MB measured?
   - "The library brings its own copy": is the Claude Code that I already use on this computer touched or used?
5. MISCONCEPTION: The model runs in the child on my computer. (Step 3 says "over the internet", but a quick reader sees "the loop runs in there".)
6. FOLLOW: 4

## 2 Your tools: who carries out a call?

1. LOST AT: None in the main line. The hardest line is "The nested form is that of MCP, where a result can have several parts", because MCP is defined only in the next paragraph.
2. UNEXPLAINED: "MCP" at its first use in the text (explained one paragraph later). The decorator line `@tool(...)` over a nested `async def` is Python knowledge. "account" and "rights" are ordinary.
3. EXPLAIN BACK: A tool of your own is a function in your program with a name, a description and arguments. The child offers it to the model; when the model calls it, the child asks your program, which runs it and sends back the text. create_sdk_mcp_server bundles the functions under a server name, and the model sees mcp__kiosk__run_command and so on. Claude Code's own Read, Edit and Bash run in the child, with the rights of your account. So finch's sandbox holds only our three, and the child's Bash needs a wall of its own.
4. QUESTIONS:
   - "It needs a wall of its own: the sandbox of Claude Code, which is off until you switch it on": how do I switch it on from the SDK? No option is shown.
   - "Here the server is only an object inside your program": then why does it need a server at all?
   - "the side that offers tools is called the server": can I attach a server that is another program in the same way?
5. MISCONCEPTION: Because the tools are called an "MCP server", they run on some other machine. The page counters this directly.
6. FOLLOW: 4

## 3 Defaults: what does the model get if you set nothing?

1. LOST AT: None. All in the main line can be followed.
2. UNEXPLAINED: "its helpers and skills" in the figure caption (helpers: subagents, lesson 15, but maybe an unfinished lesson; skills: lesson 7). "the option env" (aside).
3. EXPLAIN BACK: A default is what the library does about an option that you leave out. With nothing set, the standing text is nearly one sentence, all 12 usual tools are described (32,184 characters), and everything on the computer is read: the project's notes, your personal notes and the hook. The hook's command ran before the model had seen anything. setting_sources=[] stops the settings and notes; strict_mcp_config=True leaves only the MCP servers that you name. Program A's first request is one sixteenth of the size. Could not write: its size in numbers from the text (only the ratio is given).
4. QUESTIONS:
   - "Standing text: nearly empty. Not Claude Code's instructions, as you might expect": why did the makers leave it out and yet send all tools?
   - "a command that lay in the folder of the project was carried out before the model had seen anything": does this also happen when I open a strange project in Claude Code itself?
   - "Write your own ... or ask for theirs": which should I take, and does the agent work worse without theirs?
5. MISCONCEPTION: An option left out means that nothing happens. Or: with the two options, nothing but my own text reaches the model (only the closed aside corrects this).
6. FOLLOW: 5

## 4 Three lists of tools: what decides about a call?

1. LOST AT: Main line: "The child sends each call through the same stations, 0 to 6, in the picture." The reader has to leave the text and learn seven stations before the table with the columns "4 mode, 5 allowed?, 6 still open" makes sense. It can be done, but it is the first real stop. In the picture itself: disallowed_tools stands at station 0 ("Is the path forbidden by a rule of disallowed_tools?") and again at station 2 ("another rule that fits"); why one list is looked at in two places is not said.
2. UNEXPLAINED: `**` in "Edit(/tests/**)" and "Edit(/**)" ("a path in brackets; / is the project's folder" explains the slash, not the stars); "a settings file of Claude Code, under permissions.ask"; "settings file" itself is only loosely known from section 3.
3. EXPLAIN BACK: tools says which of Claude Code's tools the model sees, disallowed_tools what is refused, allowed_tools what gets a yes in advance; permission_mode holds for all calls. A call is decided so:
   1. The tool's own check (old text present, path not forbidden), else no.
   2. The hook may say no.
   3. Another rule of disallowed_tools that fits: no.
   4. A rule "always ask" that fits: go straight to the last station.
   5. The mode: acceptEdits says yes to changes in the folder, bypassPermissions to nearly everything; default and dontAsk pass on.
   6. A fitting rule of allowed_tools, or a call that needs no yes: yes.
   7. Still open: no with dontAsk; otherwise your function is asked, and if there is none, no.
   The first yes or no ends the walk. In program B nothing said yes and nobody could be asked, so Edit was refused. Could not write: why the order is this one.
4. QUESTIONS:
   - "bypassPermissions: yes to nearly everything": what is the rest? And since it stands at station 4, do disallowed_tools still hold? (Only to be inferred from the order.)
   - "With dontAsk the end is the same": so when would I choose it if I have no function to be asked?
   - "tools says which of Claude Code's tools the model sees": program A has tools=[] and still three tools. The answer, "Your own tools come through mcp_servers, not tools", stands only in the source note.
5. MISCONCEPTION: allowed_tools is the list of the only tools that the agent has. The page names and corrects this trap. A second one that stays: disallowed_tools=["Edit(/tests/**)"] protects the tests against everything (corrected only in section 5).
6. FOLLOW: 3

## 5 Who is asked: can your own code decide about a call?

1. LOST AT: Main line, code: `if args.get("path", "").startswith("tests/")` and `"hookSpecificOutput"`. One can go on, since the text says "in the nested form that Claude Code expects". What is missing is one sentence in words on what this hook looks for: an argument named path that begins with tests/. Without it, the later sentence "only our hook stopped it" has to be worked out from the code.
2. UNEXPLAINED: `event`, `call_id`, `context` (parameters; the last two are never mentioned); "PreToolUse" (the name of the moment, just before a call, is not spelled out); `PermissionResultAllow` / `PermissionResultDeny` (readable from their names).
3. EXPLAIN BACK: Two functions of yours can take part. The hook is told at station 1 about every call that passed the tool's own check, and returns "deny" with a reason, or {} to go on. The callback is asked last, at station 6, only about calls that nothing has decided, and it may wait minutes for a person. Of seven calls the hook saw 6 and the callback 2. A complete list of calls comes only from the messages. A rule knows names of tools: Edit(/tests/**) did not stop our own edit_file, only the hook did. What must never change needs a wall.
4. QUESTIONS:
   - "Even its yes does not cancel 2 and 3": what does a yes of the hook do, then? Does it skip 4 to 6?
   - "wait for the answer, here even for minutes": what if the person answers tomorrow? Lesson 14 ended the program for that; can this one?
   - "Our hook, too, knows only the calls it was written for": would run_command with a shell command that changes tests/ get past it? The page hints at it and does not say it.
5. MISCONCEPTION: The callback is a control point for all calls ("my code decides about every call"). The page works against this with 2 of 7.
6. FOLLOW: 3

## 6 Limits: when does the child stop by itself?

1. LOST AT: None in the main line. A short stop at "With one call in each reply that makes 30 replies, and one more for the last text. So program A has 31." It is clear on a second reading.
2. UNEXPLAINED: None in the main line. "mend3", "turns1", "money1" are names of runs, explained by the note.
3. EXPLAIN BACK: max_turns counts the model's replies, not its calls; when the limit is reached, the calls of the last reply are still carried out and no further reply is asked for. max_budget_usd is checked after each reply, against the program's own estimate, so it can be passed by the cost of one reply (1.17 and 1.13 cents with a limit of 1). If neither is set, there is no limit. To choose: count the replies and the cost of a normal run (here 3, and 1.3 to 2.1 cents) and set the limits several times higher. A run stopped in this way reports an error although the work may be done.
4. QUESTIONS:
   - "The budget is checked after each reply": are the calls of that reply still carried out, as with max_turns? Not said.
   - "Set both ... several times higher": then why 31 and 50 cents here, which is 10 and about 25 times as much?
   - "The two calls of reply 2 ... were still carried out": can I continue such a run and get the last sentence?
5. MISCONCEPTION: An error report means that the work failed. (The page shows the opposite.)
6. FOLLOW: 5

## 7 "Success": what does the word say?

1. LOST AT: Main line: "In the second case the word can still be success; only is_error is then true." Just before stands "success means only: the loop is over, and no limit stopped it". A reader has to stop and put together two fields and two kinds of break-off (a limit: subtype error, is_error true; a failed request: subtype perhaps success, is_error true). The facts agree, but nothing sets them side by side.
2. UNEXPLAINED: `agent.receive_response()` (readable from "In words"); `await agent.query(question)`; in the aside `async with`, `ResultError`, `permission_denials` (the last is explained there).
3. EXPLAIN BACK: success says that the loop ended and no limit stopped it, nothing about the work: of 12 runs 8 said success and 3 of those had repaired nothing, while all 4 with an error had repaired the file. So:
   1. Set aside a copy of the tests at the start; the first question is the task.
   2. Ask, and read messages until the report comes; keep the report.
   3. Run the kept tests.
   4. If the output ends with [exit code 0], stop: they pass.
   5. If not, and is_error is true, stop: a person must look.
   6. Otherwise the output is the next question; at most three rounds, then a person must look.
   One child stays open throughout; max_turns begins again with each question, the budget does not. Could not write: whether this helps with the real Claude (it was tried only with a stand-in).
4. QUESTIONS:
   - "at most three rounds": why three? Lesson 5 says that the first message brings most, but this page gives no reason.
   - "if it is true ... a person must look": why not simply raise the limit and go on?
   - "We tried it with a stand-in for the model, not with Claude": does sending back make Claude solve more?
5. MISCONCEPTION: is_error is the field that really tells whether the work was done.
6. FOLLOW: 4

## 8 Saved call: what is left if a run is killed in the middle?

1. LOST AT: Main line: "It is written later, here about a tenth of a second after the tool had begun." followed by "In all four cases the model was shown its call". Two were killed just before the message was sent, so perhaps before the conversation with this call was written. Then where did the resumed run get the call from: from the note, or from the conversation? The page does not say how resume uses the note, and everything after it ("So the note keeps the rule", "It needs the conversation") rests on this.
2. UNEXPLAINED: "SystemMessage" (a kind of message, not introduced); "resume finds no conversation (7 of 7)" (what the program then does, an error or an empty start, is not said here); "the lower picture" depends on the layout.
3. EXPLAIN BACK: The session is the conversation, which the child writes to a file while it runs; a new child with resume and the session's number goes on from it. The number comes in the init message, before the first reply, and must be saved by you. For each call:
   1. A note with the name and the arguments is written before the tool runs (20 of 20).
   2. The tool runs.
   3. The conversation is written a little later.
   After a kill, a resumed model sees its call with the text "its outcome is unknown". The note does not say whether the call was done; soon after the start the conversation is missing, and then resume finds nothing; and the behaviour is not promised. So a tool that can look, or a key made from what your program has saved, is still needed. Could not write: how the note and the conversation are joined on resume, and how long "soon after the start" lasts.
4. QUESTIONS:
   - "What counts is the time since the start, not which call it is": how much time? The figure says that one second is enough, the text gives no bound.
   - "Then we killed both programs": what if only my program dies; does the child go on, and does it still act?
   - "a key by which the receiver notices a repetition": lesson 14 made the key from the saved list; why is that not possible here?
5. MISCONCEPTION: resume makes a run safe against crashes, because the call is "written down first".
6. FOLLOW: 2

## 9 Theirs or yours: which loop should you take?

1. LOST AT: None in the main line.
2. UNEXPLAINED: "helpers" (subagents; maybe an unfinished lesson, though lesson 15 names them); "API key" (aside); "Client SDK", "Managed Agents" (aside, each with a clause).
3. EXPLAIN BACK: No independent measurement was found that says which loop solves more tasks, so choose by need. Take theirs for work on a computer, with Claude, when you would otherwise have to build the handling of a full window, rules, helpers and saved sessions. Take your own for another model, for full knowledge of the window, for few tools with very many runs at once, or for an unusual loop. In either case the check whether it is done is yours.
4. QUESTIONS:
   - "Few tools and very many runs at once": how many is very many?
   - "a new version may change them": can I stay on one version of the library to prevent this?
   - "The SDK is made for Claude": is another model impossible, or only not supported?
5. MISCONCEPTION: The SDK's loop makes the agent better at the task than a loop of one's own.
6. FOLLOW: 5

## Summary for later

1. LOST AT: None.
2. UNEXPLAINED: None; the table of terms covers the new words.
3. EXPLAIN BACK: You start the loop as a second program and give it the standing text, the tools, the permissions, the limits and the check. The child does the rest, except the work of your own tools. "Success" only says that no limit stopped the loop. A note of a call is written before it is carried out, but does not say whether it was done.
4. QUESTIONS:
   - "is_error says whether the agent may go on": only if the check has failed; the summary drops this condition.
   - "an early kill can lose the conversation": how early?
5. MISCONCEPTION: The five things are all options of the library; the check is not, it is code of one's own.
6. FOLLOW: 5

## End

The three places most likely to make a newcomer give up:
1. Section 8, from "Two things are written" to the three limits: a note, a conversation, two kill experiments with different timing, and no word on how resume puts the note and the conversation together.
2. Section 4, the walk through stations 0 to 6: three lists, four modes and seven stations within one screen, with disallowed_tools at two of them.
3. Section 5, the two functions in code: nested return values and unused parameters before the reader has been told in words what the hook looks for.

The single change that would help most: in section 8, say in one or two sentences what resume does with the two things in the file (it loads the conversation, then uses the note to add the call that was begun and has no result; or whatever was in fact observed), before the four kills are told. Then "the model was shown its call", "it needs the conversation" and the lower picture follow from one mechanism and need not be guessed.
