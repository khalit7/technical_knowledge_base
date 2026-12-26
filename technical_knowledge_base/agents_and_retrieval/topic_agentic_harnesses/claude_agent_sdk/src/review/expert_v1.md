# Lesson 16, expert review v1
Checked with SDK 0.2.205 / Claude Code 2.1.358, the saved documentation, the author's records, and my own stand-in tests (no model asked): `expert_l16/` (`order_x`, `limits_x`, `early`, `early2`, `tests_x`, `lost`). Most cases ran once.

## Errors
1. S4 figure: "dontAsk: no", above allowed_tools. Wrong place. dontAsk acts only at the last step (permissions.md, steps 4 to 6).
2. S4: "Then everything not on the list is refused". Calls that need no approval still run: reads in the folder, read-only Bash, Agent (permissions.md). Measured: dontAsk with nothing allowed, both Reads ran, Edit was refused. To remove a tool: `tools`, or its bare name in disallowed_tools.
3. S4: mode = "a rule for all calls that no list mentions". acceptEdits and bypassPermissions say yes before the allow list is read.
4. S7: "success means: the loop ended by itself, with a reply without a call". Not always: a failed API request also gives `success`, with is_error true (agent-loop.md, "Handle the result"). Conversely, money1 and money2 did end with a reply without a call ("Fixed.") and report error_max_budget_usd. Read is_error, then check the work.
5. S8 small print: "nothing had been saved". The note was saved, the message was sent, and the conversation was missing; resume says "No conversation found" (early2). So "the answer is yes" is too strong.
6. S5: "We can only report what we saw". Explained in (a).

## Doubtful
- Lesson 15 S3 puts allow before mode; the SDK page puts mode before allow. Use one order in both.
- S3: program A also sends the SDK's one sentence before finch's text.

## The newcomer's questions
**(a) One order**
0. The tool checks its input. A file deny rule already refuses here.
1. Hook: no, or pass on. Its yes does not cancel steps 2 and 3.
2. Deny rules: no.
3. Ask rules: to step 6.
4. Mode: acceptEdits says yes to edits in the folder, bypassPermissions to nearly everything; default and dontAsk pass on.
5. allowed_tools, or a call that needs no approval: yes.
6. Still open: the callback. No callback: no. **dontAsk acts here: no, without asking the callback.**

Edit on money.py (outcomes measured, steps from the documentation):

| | hook | 4 mode | 5 list | 6 | file |
|---|---|---|---|---|---|
| program B | told | passes on | no match | nobody: no | unchanged |
| acceptEdits | told | yes | - | - | changed |
| allowed_tools=["Read","Edit"] + dontAsk | told | passes on | yes | - | changed |
| only Read allowed + dontAsk | told | passes on | no match | dontAsk: no | unchanged |

Exception (2.1.358): the hook was not told for path rules on file tools: Edit(/tests/**) and Edit(tests/**) against Edit, Edit(/tests/**) against Write, Read(/tests/**) against Read; from disallowed_tools, and for Edit also from project settings. The refusal is a `<tool_use_error>`, as for an edit whose old text is missing (hook not told either). A tool forbidden by bare name does not exist: no hook either. Bash(echo *) followed the documentation: hook first, then no. So a hook hears every call that passes the tool's own check, not every call the model writes. Lesson 10 claims nothing here; lesson 15's "for each call" needs this half sentence.

**(b) Turns**
max_turns counts replies. No single rule covers num_turns: normal end = calls + 1; stopped by max_turns = limit + 1. With three calls in the first reply: 6 at a normal end, 4 at limit 3. The reason is undocumented; my guess: "task plus results" against "number of the reply not allowed". Teach: ignore num_turns, count replies. finch: 30 calls, one per reply, plus the last reply = 31.

**(c) Limits and tests**
max_turns starts again with each question; the budget runs over all rounds (agent-loop.md; measured: 2 replies in each of 3 rounds; with 1 cent, round 2 hit the budget and round 3 ended without a request). A call in the reply that passes the budget was still carried out.
Yes, the agent can change the tests: edit_file changed tests/test_money.py (tests_x). Run the check with a fresh copy of tests/.

**(d) Two saved things**
The note (id, name, arguments) answers lesson 14: it is there before the tool runs, and resume rebuilt the call from it without the saved reply. But it needs the conversation, written later in batches. After an early kill that is lost: no resume; a new run knows nothing of the sent message and may send it again. One version, not promised.

**(e) "Server"**
"In MCP the side that offers tools is called the server and the side that uses them the client; here the server is only an object inside your program, not a second program or a machine."

## Correct
All 12 runs (8 success, 3 of them unrepaired; 4 errors, all repaired), costs, times, line counts, 52 fields, 12 tools, 32,184 characters, one sixteenth, memory, hook 6 and callback 2 of 7. S7 does not generalise from its few runs; S9 is marked as judgement; child and program are separated rightly. Against F's page: all recordings identical, no table, closed box or number of substance lost. No browser was opened: whether figures work is unchecked.
