# Check of the EXPLAIN BACK answers, lesson 1 (v2)

Overall the reader's account is sound. One clear misstatement (section 2), a few small additions and omissions.

**Opening.** Correct and complete (the example task and end goal are left out, harmless).

**1 Plain words.** Correct. Skipped only the example showing that a named file is not a request (kiosk/tax.py).

**2 Tool call.**
- Wrong: "gave 119 of 230 correct first replies". The lesson counts calls in the **right form** and says that whether the file exists is another question (220 of 229). The reader's own share note has it right.
- Otherwise complete.

**3 Tool description.** Correct. Skipped: the text has three authors, and the model never sees the function, so a wrong description misleads it (the first half is stated, the consequence only appears under misconception).

**4 End mark.**
- Mostly correct. Skipped: the model does not wait, it is simply not asked for more; the text was "our own CALL line".
- Stretched: "with an invented file, and then argued about it" is said for all 24; the lesson shows the arguing in one.
- Added: the three-step loop, including "completes a stop text", is the reader's own construction (compatible).

**5 Reading a call.** Correct and complete.

**6 Tool result.** Correct and complete. "One more message" followed by "adds two messages" repeats the lesson's own wording.

**7 Round trip.** Correct. Added: "Discarded: nothing" (the lesson does not say it). Skipped: running the function is the only step that touches the project.

**7b Python.** Correct. Skipped: the program stops if a reply is cut off (finish_reason "length"); "tool_choice": "none" leaves the reply unread here (raised only under lost/misconception).

**8 Several calls.** Correct. Skipped: the default rule (run one after another unless all only read) and that finch always does.

**9 API fields.** Correct but thin. Skipped: arguments is a string that must be read again (only "holding JSON"); finish_reason's other values (stop, length); this model's template drops the id, so order still matters (only in a question); the table's is_error, input, and placing tool_result before text.

**Summary.** Correct and complete.

## Where the lesson itself is probably unclear

1. **Section 4 (most serious).**
   - "one running text" and "we took the end mark away" do not say what the setup was (no messages, no template, a continued prompt, no stop); the reader had to guess.
   - "the program uses nothing that stands after the last call of a reply" does not cover the lesson's own example: the caption says another call follows the first invented RESULT. The invented text therefore stands *before* the last call, and the rule as written would keep it and run the later call. The reader is right; the rule should cut at the first text that only the program may write.
2. **Section 2 (mild).** "right form" is easily read as "correct", as happened.
3. **Section 7b (mild).** The code is dense for a newcomer, and "tool_choice": "none" appears before its explanation (the comment does say "see below").
4. **Section 9 (mild).** "auto" is never explained, and "before any text" comes without a reason. The thin explain-back suggests the table is read as detail rather than understood.
5. **Small.** "thinking part" is used in section 1's note and only explained under section 3.
