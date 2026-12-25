# Check of EXPLAIN BACK answers, lesson 4, text_v2

**Verdict:** the reader understood the lesson. There are no serious errors, only small slips and skipped points.

## By section
- **0.** Correct and complete. Nothing added.
- **1.** Correct. "One-character repair" is not in section 1. It seems to echo section 2 ("One character changes"), which is itself wrong: `{rest}` to `{rest:02d}` adds four characters. Fix the lesson. Skipped: each form can go wrong in its own way.
- **2.** Correct. "So it always goes in" is slightly stronger than "nothing can fail to fit" (section 5 has one refused, cut-off call).
- **3.** Correct. Added: "Nothing is stored between calls in this version." The lesson does not say this here.
- **4.** Correct. Skipped: the verdict (a bad form for this model and a strict program, yes); larger models did better, though not all well; the outside formats are OpenAI's and aider's.
- **5.** Correct. Skipped: what "solved" means (hidden tests); the second round (104 against 102; patch 87 against 102); why finch uses old and new text (half the tokens, cost does not grow); the 83-line longest module, which favours the whole file.
- **6.** Correct. "finch keeps the count" is short for answer 2 (count and "Nothing was changed"). Skipped: after a bare answer the model mostly reread and changed one reply later; why finch does not adopt the lines (lesson 3's rule, only 16 of 230 tries met a refusal); showing lines is reasonable elsewhere; "went in" is not "was right"; the shorter-copy case.
- **7.** Correct but incomplete. Skipped: the 6 patches reported "succeeded" with the bug still there; kiosk's tests catch this case (3 fail instead of 1) but not always; the discount case where all 46 tests pass. The last two are the main point about danger.
- **8.** Correct. Skipped: finch does without the check; in your own agent it is cheap; the real example.
- **9.** Steps are correct. Wrong: "Six calls show each check once." Check 3 stops two calls (b and e), and d simply succeeds. "The earlier text is discarded" is a harmless addition. Skipped: all of "What it does not do" (no folder limit, errors on missing or non-UTF-8 files, leftover second file, no new files).
- **10.** Correct. Skipped: the "37 lines of section 9" advice and Codex's format.

## Sections where the lesson is probably unclear
These rest on the reader's explanations together with the questions raised beside them.

1. **7.** The explanation dropped the second case and the limits of the tests, so the dense damage example seems to crowd them out. The new text's extra `if end == start` lines are never mentioned in the prose.
2. **9.** "Each check once" suggests the six-calls-to-four-checks mapping is easy to lose. The limits paragraph was dropped entirely. The code mixes the four checks with bytes, temporary file and `copymode`. "finch has only check 3" comes late.
3. **6.** The reason finch keeps answer 2 did not come through. "1 of 80 ... That is no failure" needs a second reading.
4. **4.** The explanation is right, but the main line suggests counts are the main trouble. Only the closed aside says that ignoring them makes just 10 of 80 fit. In the figure "A line too few", the "+" line is unmarked and looks like the slip.
5. **5.** The explanation is right, but "points" against a table in tries forces a conversion, and the main line does not say the second round had the syntax check on.
