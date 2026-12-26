# Lesson 17: plan of the runs. Written 26 December 2026 before any run with a model.
Model: Qwen3.5-4B (small), thinking off, temperature 0.7, max 4,096 tokens a reply, window 32,768; the world's server settings plus vLLM's own reader of calls (`--enable-auto-tool-choice --tool-call-parser qwen3_coder`), which the libraries need. A logging proxy sets the sampling values for all alike, so that no library's own values count.
Tasks: the 10 practice tasks, seeds 71 to 75 (no lesson has used them), 5 tries each = 50 tries a set-up. All set-ups mixed in one queue, same card, same hold.
Same for all: finch's standing text, its three tools (same names, descriptions, sandbox, 20,000 characters a result), at most 30 calls (libraries that count replies: 31 replies).

| label | what |
|---|---|
| plain | finch as in lesson 2 |
| pai | Pydantic AI 2.84.0, nothing set but the limit of 30 calls |
| pai_set | the same, 5 retries for each tool, calls one after the other |
| oai | OpenAI Agents SDK 0.30.0, nothing set but the limit (31 replies) and tracing off |
| oai_set | the same, a wrong tool name goes back to the model, calls one after the other |
| smol | smolagents 1.26.2, CodeAgent; each program runs in the course's sandbox |
| rep_tool, rep_native, rep_prompt | pai_set, and at the end a typed Report (file, cause, solved) by each of the three routes; standing text ends "give your report"; a check of ours refuses a file that was not changed; 2 retries for the report |
| rep_drop | rep_native on a server that ignores the field (the proxy takes it out); 10 tries, seed 71 only |

Counted: solved (hidden tests and the 46), how the try ended, tokens read of the first request and of all, calls, replies, wrong tool names; for the reports: right shape, retries, "solved: true" although not solved.
Rule for a verdict: two set-ups differ in solved tasks only if they are more than 16 points apart (more than 8 of 50 tries), and only if that comes back with fresh seeds (76 to 80). Otherwise "we cannot tell". Price is not judged on 50 tries; the size of the FIRST request is exact, not a sample. How tries end is told as counts of what happened, with the library's own message as the cause.
**Changed on 26 December 2026, 11:50, after 340 tries of the first hold had been seen, before the runs named here:**
1. `plain` was broken by the server's reader of calls: it takes the calls out of the text, so finch saw none (0 calls in all its tries). Those tries are void and do not count. The proxy now asks for the token numbers and gives finch the text that the model wrote; for the tiny task it is word for word the reply of the course's recording. All 50 tries are run again.
2. No library run held a wrong tool name. Both libraries mark each tool with `"strict": true`, and vLLM then lets the model write only names and arguments that exist (its structural tag). So two set-ups more: `pai_loose` and `oai_loose`, as `pai` and `oai`, on a server that does not read this field (the proxy takes it out). Same tasks, seeds 71 to 75. They show what the default for a wrong name does. The rule for a verdict stays.

**Added at 11:58, after all first tries of the libraries had been seen, before the runs named here:**
3. The three report set-ups solved 20, 21 and 22 of 50, `pai_set` 37: more than 8 apart, so the rule asks for fresh seeds. `pai_set`, `rep_tool`, `rep_native`, `rep_prompt` again with seeds 76 to 80; `oai` and `oai_loose` as well.
4. A report set-up differs from `pai_set` in two things: the last sentence of the standing text ("give your report" instead of "answer in one or two sentences, without a tool call"), and the typed answer with its check. To part them: `say_report` (new sentence, no type) and `rep_old` (old sentence, report as a tool), seeds 76 to 80, in the same mixed hold. The same rule: more than 8 of 50 apart, otherwise "we cannot tell". These two have one batch only, so what they show is a first sign, not a result.
5. `rep_drop`: 10 tries, seed 71, as planned.

**Added at 12:10, while hold 3 ran (about 20 of 50 tries of each set-up seen):** a report beside the tools seems to cost solved tasks, the new sentence alone does not. A way round it that people use: first the work with a free last answer, then one more question, "Give your report.", without the other tools. `rep_after`: seeds 76 to 80, a small hold of its own with `rep_drop`. Asked: does a report come after each try that ends by itself, and is the number of solved tasks near that of `pai_set`? One batch, so a first sign.

**Added at 12:44, after the review of the first draft, before the runs named here: why do the report set-ups lose solved tasks?** What the records hold: with a report by any route the model never wrote a word before a call (0 of 350 tries), without one it did in most tries (`pai_set` 75 of 100, `say_report` 49 of 50). The server's code says why: the tool route sends `tool_choice: "required"`; for a response format this vLLM turns "auto" into "required", because "auto" allows plain text. Supposed reason: the model loses its room to think in words before a call. Two set-ups, both `pai_set` with the sentence "give your report":
| label | form | is a call forced in each reply? |
|---|---|---|
| rep_free | the Report as a tool, or plain text (`output_type=[ToolOutput(Report), str]`, which sends `tool_choice: "auto"`) | no |
| say_forced | no form: the last answer is one free text, but given as a call (`output_type=ToolOutput(str)`, which sends "required") | yes |
| rep_tool (there already) | the Report as a tool | yes |
| say_report (there already) | no form, free last answer | no |
Batch 1: `rep_free` and `say_forced`, seeds 76 to 80 (100 tries), beside the 50 tries each of `rep_tool` (20) and `say_report` (46) that exist on these seeds. Batch 2: all four, seeds 81 to 85 (200 tries), one mixed hold. No more after that, whatever comes out.
Verdict, by the rule above (more than 8 of 50 apart, in both batches): the force is the reason if BOTH hold in both batches: `rep_free` solves more than 8 above `rep_tool`, and `say_forced` more than 8 below `say_report`. If only one holds: say which, and that the reason is only partly found. If neither: it was tried and was not it. Also counted: tries with words before a call (does the change do what it should?), and reports that came back in `rep_free` (a try may end without one).

**Outcome, 12:59:** batch 1 (seeds 76 to 80): `rep_free` 46, `rep_tool` 20, `say_report` 46, `say_forced` 22 of 50. Batch 2 (81 to 85): 42, 22, 43, 21. Both conditions hold in both batches: the force to call is the reason. Words before a call: 195 of 200 free tries, 0 of 200 forced ones. Whether the missing words do the harm, or something else that comes with the force, was not tested.

What I expected at first: a default that ends a run at the first wrong tool name (Agents SDK; Pydantic AI after 1 retry) costs solved tasks, because this model asks for missing tools in about half of all tries; native output with tools may keep the model from calling tools at all.
