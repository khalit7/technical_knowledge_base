# Expert review, lesson 1, v1 (2026-12-25)
Scripts: (local)/expert_l1/.

## Errors
1. **A4: "55 runs reached finch's limit of 60 calls".** The limit is 30: every loop record has `most_calls: 30`, and the 55 stopped runs hold 30 calls each. Lesson 0 says 30 too. Also in src/README.md.
2. **S2: "229 of 230 first replies hold a call that can be carried out" (also figure caption, summary).** Nine of the 229 name a file that does not exist (A1 says so), so they fail S5's fourth question. Write "a call in the right form"; 220 could be carried out (own form: 119 of 119).
3. **S4 aside: "an invented result came in 12 of the 229"; A3 "an invented result: 12".** I read all 12: eight are only an opening mark (`<tool_response>`, `<result>`), two are fragments, two have content (hour-totals 5: code; deposit-discount 5: "File not found"). Write "in 12 it opened a result; only 2 had real content".
4. **S7 program: `"tool_choice": "none",  # we read the calls`.** A5 says `none` means the model must not call. vLLM's docs say the same ("the model will not generate any tool calls") (docs.vllm.ai/en/latest/features/tool_calling, 25 Dec 2026). Say that this is a trick for our vLLM server, not for other APIs.
5. **S4: "the program never uses anything that stands after a call"** contradicts S8, where a second call stands after the first and must be answered. Write "nothing after its calls, up to the end mark".
6. **S7: "This program answers one call. ... the program would print it and end."** With two calls in one reply (184 of 230 in S2) it silently drops the second. A reply cut mid-call is taken for an ordinary answer (stub run), against S4's rule. Say so.
7. **S9: "The other values are stop ... and length".** OpenAI also lists `content_filter` and the deprecated `function_call` (its API reference, chat completions, seen through search, 25 Dec 2026). Write "The others you will meet most".
8. **S4: "the likeliest thing to come next is an answer to it."** Not in our data: in running text 163 of 179 wrote further calls, 24 a RESULT. Write "more of the conversation".

## Doubtful but defensible
- **"So use the form your model was trained on."** The 48 points do not isolate the form: the instructions changed too. Of our form's 111 failures, 110 have no call and one a wrong tool; none is malformed. Move the caveat out of the closed aside, or run our form with equally long instructions.
- A3's 24 all write RESULT, but about five give no file text.
- S4's card: between the invented file and "(Wait, ..." the record has another call and a second invented file (`amount/100`).
- S8: Anthropic's async tools now allow a later second result for a call.
- S8 omits that Anthropic wants all results in one user message (A8 has it).
- The file is 481 tokens here, 489 in lesson 0: say what is counted.

## Checked and correct
- Recounted: 119, 229, 186, 201, 24 of 179. Only compared with the saved counts: 55, 175, 156, 184, 4,136, 131, 12, 214, 162 of 4,006.
- Ranges, redrawn by task: 43 to 60, 99 to 100, difference 39 to 57.
- Read by hand (openings): 20 usable calls of each form, 20 failures of ours, 20 continuations, all 12 and 24 results. The form counts hold.
- Rebuilt with the model's tokenizer and template: 317, 44, 843, 481 and 29 tokens; path = 5; call closes at 28; results without ids, in a user turn. Thinking is on by default, as the page says.
- Program against a stub: good call, unknown tool, missing argument, missing file, outside path and plain answer behave as described. It only looks up names: no sandbox needed, and the page warns about paths.
- Anthropic fields, quote, results first, 285/286 tokens (platform.claude.com, tool-use pages, 25 Dec 2026); vLLM quote; both arXiv abstracts.
- "Model", "program", "finch": no wrong use found in Reading.
- Old sections 1 to 4: no knowledge lost (sentence comparison with HEAD).

Not checked: the 2023 OpenAI quote, the Harmony form, the October recordings.
