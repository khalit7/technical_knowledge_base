# Lesson plan: The loop: when to go on, and when to stop (lesson 2)

**Question**: when should the loop go on, and when stop?
**Slogan**: The model goes on; the program must be able to stop.
**Prerequisites**: lesson 0 (finch, kiosk, solved, range), lesson 1 (tool, call, result, round trip, token). Not assumed: any limit, any product.

| Section | One idea | Failure first | Evidence |
|---|---|---|---|
| Start | one round trip is too few | the program is over, the model asks for a second call | a recorded run |
| 1 The loop | repeat the round trip | | closing-time, run by hand; the printed code |
| 2 The model's ending | a reply without a call, or a declared finish | the exit is "nothing was asked" | set-ups long and finish |
| 3 "Finished" is a claim | the ending says nothing about the work | wrong and confident | last replies against the hidden tests |
| 4 Limit on calls | a limit trades solved tasks for cost | a run that never ends by itself | one set of runs cut at 1 to 60 calls |
| 5 Going round in circles | a repeated call in an unchanged project is visible to a program | the same missing file, again and again | repeats; saying so; stopping |
| 6 Budgets | count what is paid for: tokens, time, room | 60 cheap calls and 60 dear ones | tokens per try, window |
| 7 The world's ending | a test can end the run, if it fails now | tests that already pass | the visible tests; a test for five cents |
| 8 The person's ending | a clean stop between two actions | | a recorded stop |
| All in one | the program with every ending | | how 230 tries end |

**Not here**: tool design (3), editing (4), checking the work (5), what the window holds (6), saved state after a crash (14).
