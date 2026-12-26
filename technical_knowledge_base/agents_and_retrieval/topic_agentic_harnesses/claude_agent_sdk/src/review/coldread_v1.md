# Cold read of lesson 16 (text_v1), as a newcomer

Judged on the text only; figures were read through their labels and step lists, so a note on a figure may be answered by what is drawn.

## 0. Opening: "Two short programs, one report: success"
1. LOST AT: None in the main line. Slight pause: "Both start the same model on the same task ... The first has repaired the file, the second has not touched it." The page does not say here in what the programs differ; it comes only in section 4.
2. UNEXPLAINED: "Claude Sonnet 5.6" (guessable: the model's name); "write permission ... hasn't been granted" (known from lesson 10). In the list of core ideas, "Three lists of tools", "Who is asked", "Saved call" are bare names, explained later.
3. EXPLAIN BACK: The Claude Agent SDK is a library with which a Python or TypeScript program can use Claude Code's loop. Two short programs gave the same model the same small repair. Both reported success, but only A had repaired the file; B was blocked for lack of permission. It was so in all three tries of each. So the word success does not tell whether the work was done. Not writable from here: what differs between A and B.
4. QUESTIONS:
   - "The first has repaired the file, the second has not touched it." What is different in program B?
   - "both report success" Why does a blocked run not count as a failure? (answered in 7)
   - "Or you use a loop that somebody has finished." Is this the same program that I type `claude` for? (answered in 1)
5. MISCONCEPTION: that B is a buggy program or that Claude lied; in fact it said honestly that it failed, and only the status word is misleading.
6. FOLLOW: 5

## 1. Child process: where is the loop now? (with "What the two programs say to each other")
1. LOST AT (main line): "from finch import SYSTEM, TOOLS, Settings, act, ask_model, find_calls". The left program is made of names that are never introduced (what is in Settings, what TOOLS[name] holds, what act returns). They can be guessed, and the table below helps, but only after the code. On the right, `mcp_servers={"kiosk": kiosk}`, `"mcp__kiosk__*"` and `strict_mcp_config` have to be passed over; MCP is explained only in section 2, and nothing at this point says "wait for section 2" for them (the table does so, for one row).
2. UNEXPLAINED: "mcp_servers", "mcp__kiosk__*", "strict_mcp_config=True", "setting_sources=[]" (a comment only; section 3), "message.subtype", "ResultMessage" (explained just after the code), "s.tools", "31" (finch's limit was 30 calls in lessons 2 and 5; why 31 here?), "--allowedTools" against "allowed_tools", "tools/list" in the figure, "CPU"/"GiB" fine.
3. EXPLAIN BACK: The SDK starts Claude Code, a program named claude, as a second program, and the loop runs in it. My program only reads messages that come in; the last one is the report. The two exchange lines of text through the child's input and output.
   Loop: 1. my program starts the child with my options as its command line. 2. The child asks which tools I offer; I send the list and the task. 3. The child asks Claude for a reply. 4. If the reply calls a tool of mine, the child asks my program, which runs it and writes the result back. 5. Repeat 3 and 4. 6. A reply without a call: the child writes the report.
   Stored: the conversation, by the child, which shortens it when it gets too long. One run costs one more program (up to 142 MB in the test, 1 GB advised). Could not write: what the 16 other lines of the child contain, beyond "what is going on".
4. QUESTIONS:
   - "for turn in range(31): # the limit" Lesson 2's limit was 30 calls. This counts replies. Why 31, and is it the same limit? (Section 6 says "finch has counted calls until now: 30", but this very program counts replies.)
   - "It is not there." Why a second program and not simply a library function? No reason for the design is given.
   - "The library brings its own copy" Then is the Claude Code that I installed used at all, and does it share my login?
5. MISCONCEPTION: that the model itself runs in the child on my computer. The page says "asked Claude, over the internet" only in a step of the figure and in one table cell.
6. FOLLOW: 4

## 2. Your tools: who carries out a call?
1. LOST AT (main line): "create_sdk_mcp_server puts the three under one name. MCP is a common language in which agents ask other programs for tools (MCP)." Enough to go on, but thin: why does a tool in my own program need a "server"? (Maybe an unfinished lesson: MCP, lesson 9 or elsewhere.) In the code, the step where `@tool(...)` returns something other than a plain function is not said.
2. UNEXPLAINED: "@tool" as a Python decorator (known to me), "container" (used here and in 1 and 8 without a word on it), `{"content": [{"type": "text", ...}]}` ("in this form", no reason), "the rights of the account under which your program runs" (clear). "with the options ... mark them as only reading" (small print).
3. EXPLAIN BACK: My tools are functions of my program that the child offers to the model. For a call to one, the child asks my program, which runs the function and returns text. Each tool has a name, a description and arguments; the model sees it as mcp__kiosk__name. Claude Code's own tools run inside the child and open the files themselves. So the place where a tool runs decides what limits it: mine are in finch's sandbox because my code puts them there; the child's Bash needs a sandbox of its own, which is off by default.
4. QUESTIONS:
   - "It needs a wall of its own: the sandbox of Claude Code, which is off until you switch it on" How do I switch it on from the SDK? No option is named, though the lesson promises the settings that decide what the agent may do.
   - "tools that many people have tested" Would Claude do better with its own Edit and Bash than with finch's three? Not measured, and not said.
   - "It must return its text in this form." What happens if my function raises an error?
5. MISCONCEPTION: that all tools go through my program, so that my program can stop any of them; or that an MCP server is always a separate machine.
6. FOLLOW: 4

## 3. Defaults: what does the model get if you set nothing?
1. LOST AT: None in the main line that stops me. Closest: "The second: no tool servers except those I name." I had not been told that a computer or a project can name tool servers.
2. UNEXPLAINED: "preset" (its use is clear, the word is not); "tool servers" (same as MCP server? the names are never tied together here); "helpers and skills" (skills: lesson 7; helpers: subagents of lesson 15, maybe also unfinished lesson 9); "Rules that an organisation has set" (aside).
3. EXPLAIN BACK: A default is what the library does about an option that I leave out. With none set, the first request held one sentence of standing text, 12 tool descriptions of 32,184 characters, and both notes files (project and personal); and a hook in the project's settings ran before the model saw anything. So the program can behave differently on two computers, and a foreign project can bring commands along. setting_sources=[] stops reading settings and notes; strict_mcp_config=True allows only the tool servers I name. With them neither note was there and the hook did not run. Measured by letting the child talk to a stand-in server that writes the requests down.
4. QUESTIONS:
   - "a command that lay in the folder of the project was carried out before the model had seen anything." Does Claude Code in the terminal do this too, or does it ask first whether I trust the folder? 
   - "Standing text: nearly empty. Not Claude Code's instructions" Does the agent work worse without them? When should I ask for the preset? No advice.
   - "12 descriptions" Lesson 15 counted 23 tools in a session. Why fewer here?
5. MISCONCEPTION: that setting_sources=[] gives a completely clean agent. The remaining things (organisation rules, Claude Code's own notes about a folder) stand only in the closed aside, and program A as printed does not switch the notes off, although "all our runs" did.
6. FOLLOW: 5

## 4. Three lists of tools: may it, or can it?
1. LOST AT (main line): "put the same names into allowed_tools, and choose the mode dontAsk. Then everything not on the list is refused". The figure beside it says that the child looks from top to bottom, and there the mode ("dontAsk: no") comes BEFORE "Has somebody said yes in advance? allowed_tools". Read literally, dontAsk would refuse a call before allowed_tools is looked at, so the recommended setting would refuse everything. Section 5's ordered list has the same order. What is missing: that dontAsk only turns the last step, "ask", into a no (or whatever the truth is).
2. UNEXPLAINED: "default: ask" in the figure (a mode named default, or what happens by default?); "in every mode" (modes not listed until the next row); "A bare name" ; "Edit(/tests/**)" (does the leading / mean the project's folder or the root of the disk?); "B with acceptEdits" clear.
3. EXPLAIN BACK: tools says which of Claude Code's tools exist for the model; allowed_tools which calls need no further question; disallowed_tools what is always refused. Program B had Read and Edit but no permission; the edit needed a yes, nobody could give it, so it became a no, and the run still ended with success, 3 of 3. One can say yes by a list or by a mode, the rule for calls that no list mentions. allowed_tools=["Read"] does not mean "may only read": the other tools stay. For an agent alone: only the needed names in tools, the same in allowed_tools, and dontAsk.
   Could not write: the exact procedure for one call, because the place of dontAsk and "ask" does not fit the stated order.
4. QUESTIONS:
   - "a question that nobody can answer becomes a no" If it is a no anyway, what does dontAsk add to the default mode? Program B already behaved like that.
   - "Reading a file in the project needs no question." Then why put Read into allowed_tools at all? And may it read files outside the project? The answer to the exercise sets only tools=["Read"], against the advice just given to put the same names into allowed_tools.
   - "tools: which of Claude Code's tools" With tools=["Read"], do tools from an MCP server of mine still exist? (Program A has tools=[] and still has three, so yes; it should be said here.)
5. MISCONCEPTION: that allowed_tools is a complete whitelist (the page fights this well); second, that dontAsk means "do not ask, just do it".
6. FOLLOW: 3

## 5. Who is asked: can your own code decide about a call?
1. LOST AT (main line): "But it missed one, too. Call 5 was refused by the rule about tests/, and our hook never heard of it. By the documented order, it should have been asked first." The page gives a numbered order as the truth and then reports that it does not hold. It is honest, but I do not know which order to keep in mind, and the figure of section 4 has no hook at all. No program code is shown, so I also cannot see how a hook or a callback is written or how it says no.
2. UNEXPLAINED: "PreToolUse" (only as a name), "rules that say 'ask' (from settings files)", "calls that a tool permits itself" (new category), "canUseTool" against "can_use_tool", "read_file"/"edit_file" against "Read"/"Edit" in one table: one must remember which are finch's and which Claude Code's.
3. EXPLAIN BACK: A hook is my function that is told about a call before it is carried out; a callback is my function that is asked when nothing else has decided. Documented order: 1. hook, 2. forbidden list, 3. rules that say ask, 4. mode, 5. allowed list and calls a tool permits itself, 6. callback. Of seven scripted calls the callback saw 2 and the hook 6; the hook did not hear of the call that the forbidden rule refused. So the callback is for asking a person, the hook for my own checks, and a complete list comes from the messages. A rule knows tool names, not what tools do: Edit(/tests/**) does not stop edit_file. Could not write: the code of either function, or what a hook can answer besides no.
4. QUESTIONS:
   - "your hook may say no, or leave it open" Can it say yes, or change the arguments?
   - "it is the place to ask a person" How long can the callback wait? What if the person answers tomorrow (lesson 14)?
   - "What must never change needs a wall" Our hook did refuse edit_file on tests/. Would run_command have got past it? The callback said yes to run_command, so a command could change the tests; the page does not say it.
5. MISCONCEPTION: that the callback sees every call and so guards everything (the page answers this); or that the hook is a dependable guard, since only its one miss is harmless here.
6. FOLLOW: 3

## 6. Limits: when does the child stop by itself?
1. LOST AT (main line): "It is not the number of replies that max_turns counts: after a normal end it was in all our runs the number of calls plus one. ... A limit chosen from that number is higher than you think." I had to work through it with the table. The second rule, "When the limit stopped the run, num_turns was the limit plus one", is under the table with no reason, so there are two rules for one field.
2. UNEXPLAINED: "error_max_turns" (clear from context); why "turn" means one thing in max_turns and another in num_turns; the quoted documentation sentence in the small print. "Three replies with four calls gave 5" is mend3, which is said only in the table.
3. EXPLAIN BACK: max_turns stops the loop after a number of the model's replies, max_budget_usd after an amount of money; without them there is no limit. The child counts replies; a reply can hold several calls, and those of the last allowed reply are still carried out. With a limit of 2 the file was repaired and tested, only the closing sentence was missing, and the report said error. The cost is added up and compared after each reply, so it can go over by one reply (1 cent set, 1.17 and 1.13 spent); it is an estimate from a price list. num_turns = calls + 1 at a normal end, limit + 1 when stopped. Set both several times above a normal run (3 replies, 1.3 to 2.1 cents).
4. QUESTIONS:
   - "finch has counted calls until now: 30, then stop." But own.py in section 1 has range(31) over replies. Which one is finch?
   - "set the limits several times higher" Is there one for time, as in lesson 2? A tool that hangs would not be stopped by either.
   - "So a run can go over by one reply." Can one reply be very expensive with a full window?
5. MISCONCEPTION: that num_turns can be used to choose max_turns; or that an error in the report means that the work failed or was undone.
6. FOLLOW: 4

## 7. "Success": what does the word say?
1. LOST AT (main line, code): `if output.endswith("[exit code 0]")`. Where this text comes from is not said (finch's own act writes it under a command's output, I suppose). Minor. The text itself has no stop.
2. UNEXPLAINED: "[exit code 0]", "async with", "receive_response()", "is_error", "ResultError", "raises an exception" (aside, fine for a Python reader).
3. EXPLAIN BACK: success means that the loop ended by itself with a reply without a call. Of 12 runs, 8 ended with success and 3 of these had repaired nothing; 4 ended with an error and all 4 had repaired the file. Whether the work is done, a check of my own program says.
   Loop: 1. question = the task. 2. Send it to the open child. 3. Read messages until the loop ends (all thrown away here). 4. Run the tests myself. 5. Pass: stop. 6. Fail: the output is the next question; at most three rounds, then a person looks. Kept: the conversation, in the child, because ClaudeSDKClient keeps it open. Tried only with a stand-in.
4. QUESTIONS:
   - "max_turns=31, max_budget_usd=0.50" in the program with three rounds: are the limits for each question or for all three together?
   - "async for message in agent.receive_response(): pass" The report is ignored. What if a round ended with error_max_turns: is it right to go on asking?
   - "For kiosk it is the project's tests." The agent can edit the tests (lesson 5, changed test). Does the check use a protected copy? It does not seem so, and the text does not warn.
5. MISCONCEPTION: that success is wrong in 3 of 8 cases in general (the page warns), or that error means "nothing done".
6. FOLLOW: 5

## 8. Saved call: what is left if a run is killed in the middle?
1. LOST AT (main line): "In all 20 tries a note was already there: 'this call begins now', with the name and the arguments. The model's reply itself came into the file later, after about a tenth of a second." Two different things are saved (a note and the reply), and what follows from the order is not said. Lesson 14's rule was about the reply being on the disk before the call. Is it kept by the note alone?
2. UNEXPLAINED: "the session's number" (where do I get it?), "resume" is given in one sentence without code, "session_store" (name only), "a key" (from lesson 14, recalled in a clause: good).
3. EXPLAIN BACK: The child writes the conversation, the session, into a file while it runs; a new child can read it with resume. Before a call is carried out, a note with name and arguments is in the file; the model's reply follows about 0.1 s later. Killed just before or just after sending, twice each, the resumed model saw its call with the result "interrupted, outcome unknown, check". So a call is written down first, but the file does not know whether it was done; a tool that can look, or a key, helps. The file lies on one computer; session_store copies it elsewhere. Could not write: how to resume in code, and what the model then did.
4. QUESTIONS:
   - "Check whether it took effect before relying on it" Did the resumed agent check, or send again? The model was a stand-in, so the question that matters is left open, and the main line does not say so.
   - "When the stand-in answered at once and we killed the run in its first moment, nothing had been saved" (small print). Had a call been carried out by then? If yes, "So the answer is yes" is too strong.
   - "Does the SDK keep this rule?" We may rely on it only in this version; the small print says that the documentation does not promise it. That belongs in the main line.
5. MISCONCEPTION: that resume makes a crash safe, so nothing can be sent twice.
6. FOLLOW: 4

## 9. Theirs or yours: which loop should you take?
1. LOST AT: None in the main line. In the aside: "The ordinary Client SDK only sends requests to the model; you write the loop, or use its small ready-made one" is dense but passable.
2. UNEXPLAINED: "API key" and "sign-in with a personal Claude account" (known from use); "helpers" (subagents, lesson 15; maybe unfinished lesson 9); "Managed Agents" (aside, one sentence).
3. EXPLAIN BACK: Nobody has measured independently, as far as the authors found, whether the SDK solves more tasks than an own loop with the same model. Take theirs for work on a computer, with Claude, when the rest (full window, rules, helpers, sessions) would have to be built. Take one's own for another model, full control of the window, few tools with very many runs at once, or an unusual loop. The loop is short; the rest is long. In both cases the check of the work is mine. Programs for other people need an API key.
4. QUESTIONS:
   - "Few tools and very many runs at once." From how many runs does it matter? (1 GB each was the advice in section 1; a link back would answer it.)
   - "Nobody ... has measured independently" Did you compare finch's loop with program A on Claude? Program A has everything needed for it.
   - "The SDK is made for Claude." Is another model impossible, or only not supported?
5. MISCONCEPTION: that the SDK is the grown-up choice and an own loop a toy.
6. FOLLOW: 5

## Summary for later
1. LOST AT: None. "You start it as a second program and give it five things of your own" ties the lesson together well.
2. UNEXPLAINED: "typed agent libraries" (next lesson).
3. EXPLAIN BACK: the eight ideas repeat the sections correctly. "setting_sources=[] and strict_mcp_config=True end the last" needs a second reading ("the last" = every setting on the computer).
4. QUESTIONS: "A call is written down before it is carried out." Always, or in the version tested? "Everything between the first request and the last reply is the child's work": but my tools run in my program, so not everything.
5. MISCONCEPTION: that the child also does the work of my tools (from that same sentence).
6. FOLLOW: 5

---

# End part

## The three places most likely to make a newcomer give up
1. Sections 4 and 5, the order of decisions. The figure puts the mode (with "dontAsk: no") above allowed_tools, while the text recommends dontAsk together with allowed_tools. Read as written, nothing would ever be allowed. Then section 5 gives the order again with more steps, and the measurement contradicts its first step.
2. Section 1, the two programs side by side. Some fifteen new names at once (Settings, act, find_calls, mcp_servers, mcp__kiosk__*, strict_mcp_config, ...), before MCP, defaults or the lists are explained; the table that sorts them comes after.
3. Section 5, the seven calls: hook, callback, two families of tools with similar names (Edit and edit_file), four ways of deciding, and no code for either function.

(Close behind: num_turns in section 6, with two rules for one field.)

## The single change that would help most
Give ONE order of decision for a call, once, in section 4, that agrees with the advice given: say what each mode does at its place, and that dontAsk only turns the last "ask" into a "no" after allowed_tools has been looked at (check this against the documentation). Let section 5 add only hook and callback to that same picture, with the measured exception marked in it, and walk one call (Edit on money.py) through it under program B, under acceptEdits, and under allowed_tools plus dontAsk.
