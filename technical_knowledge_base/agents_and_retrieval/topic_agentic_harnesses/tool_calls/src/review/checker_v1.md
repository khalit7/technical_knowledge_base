# Check of the EXPLAIN BACK answers, lesson 1, text v1

No large errors; mostly omissions.

| Section | Verdict | Wrong / skipped / added |
|---|---|---|
| 0 Opening | Correct | Skipped the goal (write the whole path, recognise it in any API). |
| 1 Plain words | Correct, nearly complete | Skipped that a cleverer rule or a second model both "keep the guessing". |
| 2 Tool call | Partly | "The program finds the form, reads the JSON": true only of our own CALL line; the trained form shown has no JSON. Skipped the two forms' shapes, how the first version failed, what the range means, and the advice to use the trained form. |
| 3 Tool description | Correct | Skipped that the makers wrote the call format and message marks, and that a wrong or missing description misleads the model. "Cost of the tool" 273 also includes the instructions. |
| 4 End mark | Partly | "Writes the person's part or, in a running text, an invented result": incomplete, since further calls also follow, and invented results occurred with the trained form too (12 of 229, aside). Skipped why it happens (a model continues any text) and all the counts. Added "the token is added to the text" (only implied). |
| 5 Reading a call | Correct and complete | Skipped only "readable, not right" and that 130 of 131 wanted to list files. |
| 6 Tool result | Correct | "The rest of the growth is the call and the marks": added, not said. |
| 7 Round trip | Correct | Skipped the run's outcome (line found, fix proposed) and that the server handles the end mark in the code. |
| 8 Several calls | Correct | Skipped the edit-then-tests example, that finch always runs calls in order, and the all-reads finding. |
| 9 API fields | Correct, incomplete | Skipped that arguments must be parsed again, and the Anthropic differences (input object, result inside a user message, is_error). |
| 10 Summary | Correct | None |

## Sections where the lesson is probably unclear

1. **4, End mark.** The reader could not relate 186 (messages in another's name) to 201 ("further calls that way"), or 179 (replies with a call, own form) to the 119 of section 2. The explanation silently drops all of them.
2. **8, Several calls.** "This is common" (184 of 230) seems to clash with 162 of 4,006. "Both names from our instructions" points to instructions the lesson never shows.
3. **7, Python.** `"tool_choice": "none"` reads as "no tools". "The first time the model had not seen the line" has no clear referent. FILES holds only `*.py`, yet section 8 reads README.md and RULES.md. "The only moment at which anything happens outside the text" sits beside code that reads the files at the start.
4. **2, Tool call.** The range is explained before the table that introduces it. Our own form's description is never shown, and the main line does not say the trained form came with instructions, so the 119 against 229 comparison is hard to judge.
5. **9, API fields.** How "this time let the server read the call" differs from section 7 is never said.
6. **3, minor.** The question changes from "Please fix it" to "Which line is wrong?" without notice.

Also a real gap: "never uses anything that stands after a call" seems to forbid a second call. "After the last call" (or "after the end mark") would fit section 8.
