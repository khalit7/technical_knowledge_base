# Lesson plan: Editing files (lesson 4)

**Question**: how does a model change code without breaking it?
**Slogan**: The model says what stands there and what shall stand there. The program believes neither without looking.
**Prerequisites**: lessons 0 and 1 (finch, kiosk, tool call, result). Helpful: 2 (the loop), 3 (tools). Not assumed: diff, header, matching.

| Section | One idea | Failure first | Evidence |
|---|---|---|---|
| 0 Start | the description is the problem, not the repair | a right repair, refused | one recorded reply |
| 1 Edit format | where and what | | the same change in four forms, applied |
| 2 Whole file | costs the length, loses in silence | 492 of 536 lines gone, "Wrote" | run B, 80 replies |
| 3 Exact replacement | exactly once | one space too many; the same line twice in stock.py | shown step by step |
| 4 Patch | the counts come before the lines | 7 announced, 2 written | run B, 80 patches; git apply |
| 5 The four compared | (results, no idea of its own) | | run A |
| 6 Refusal | all or nothing, and a useful answer | "Error: the edit failed." | run C |
| 7 Forgiving matching | a wrong edit that looks accepted | the coffee loses its discount, 46 tests pass | run; replay of the patches |
| 8 Syntax check | still a program? | a real broken file | run A with and without |
| 9 Read before edit | is it still the file that was seen? | a file changed in between | printed program, six calls |

**Not here**: is the change right (5), undo and version control (10), design of tools in general (3), full window (6).
