# Lesson 4, fix list 1 (coldread_v1.md: sections 5 and 7 at 3, the rest 4 or 5; expert_v1.md)
1. Section 7: replace the "32 calls" paragraph by ONE case worked out on the four lines already in section 6's figure: the file's 8 spaces, the copy's 4, what a loose matcher writes, why only one day is left. Where the 32 come from, in a clause. "Which lines belong to the if": show lines that have an if.
2. Section 5: say what "tokens a change" counts; if refused calls are left out, the patch looks cheapest and is not: use the expert's fair figure (expert_v1.md, 1). Fewer ranges: one plain sentence per comparison, the rest in a closed box, by the course's 9-point measure. Reconcile with section 8 ("more than luck" against "chance").
3. "A form that can never be refused" against 1 of 486 refused: say which call that was, or soften the sentence.
4. Section 6: only the very next reply is counted: say so. Which answer finch uses from now on, and why (expert_v1.md, 3; lesson 3's rule).
5. Section 4: one example of surrounding lines that are not the file's (one empty line where the file has two); fewer counts in a row.
6. Section 9: list the checks before the code, with the same number as in the code (four tests). Say whether finch has this rule and that it was not measured.
7. Small: why money.py is called shop.py in this try; "SWE-bench Lite" in a clause.
8. Lessons 1, 3, 5, 13 and 14 are live: link them. Wide code at iPad widths (common_lesson.txt).
Length: at most 24 minutes.

## From the expert (expert_v1.md, in full there). Check each yourself before changing.
9. FIRST: the tool of section 9 can lose a file: a character that cannot be encoded raises after the file was emptied; CRLF endings all turn into LF. Repair both (newline="", encode before writing; best also write to a second file and rename), test them, and name what it still does not do (paths outside the folder, links, missing or non-UTF-8 files, byte-order mark, null byte). "Four checks", and the true number of lines.
10. Point 1 above, the case: weekend-hours, try 12, exactly as in the expert's answer 2. Two distinct damaging cases, not three; 29 different calls (32 with repeats). Damage only with a matcher that keeps the model's spaces: aider's own repairs both Saturday calls and refuses the third. The project's tests would catch this one (3 fail after, 1 before).
11. Point 2, tokens per change: 745, 376, 1,083, 523 (lower bound) as means, refused calls included; say what is counted. Recompute them with your own script, saved in src/.
12. Point 2, the verdict on the patch: "Probably worse: 79 against 103, then 87 against 102. Certain is that 741 of 799 patches were refused." Delete "so this is more than luck" and "makes the whole agent worse".
13. Point 3: "It can never fail to fit; one call of 486 was cut off before its content."
14. Point 4: finch keeps answer 2 by lesson 3's rule, and why a gain could hardly show; showing the lines saves one reply (68 and 70 of 80 read the file first anyway), it does not solve more tasks as far as we can tell. "Went in" is not "was right".
15. Section 4: git's 3 are not our 3 (one in common); "the counts come before the lines" is a plausible cause, not a tested one. Section 2: write_file was given only for this comparison. Section 5: the patch had the longest description, which favours it.
