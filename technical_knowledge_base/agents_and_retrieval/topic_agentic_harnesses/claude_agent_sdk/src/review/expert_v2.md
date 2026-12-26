# Lesson 16, expert review v2
All six earlier errors are gone.

## Errors
1. S8, second limit: the reason is incomplete. In the failed resumes the stand-in answered at once. With one that thinks for a second, a kill right after sending, even at the first call, could be resumed (3 of 3, my `expert_l16/early.out`). Time since the start counts, not which call. Replace "In the four runs above [...] found no conversation." with:
"In the four runs above the stand-in thought for a second before each reply, so the beginning was already in the file. With a stand-in that answers at once, we killed others at the first call: one second after sending, resume still worked (2 of 2); at once after it, only the note was in the file, and resume found no conversation (7 of 7)."
2. S8: "such as the number of the task". A second message of that task would get the same key and be dropped (lesson 14). Write: "such as the number of the task and of the step in it."
3. S4: "It holds if you set nothing, as in program B." A settings file can name another (permissions.defaultMode). Write: "It holds if neither you nor a settings file names another, as in program B."

## Small
S5, "rules with a path act at 0": tested only with Read, Edit, Write. Write: "for Claude Code's file tools, rules with a path act at 0; rules for commands at 2".

## Right
- S4: names, values, options line, permissions.ask; the order agrees with lesson 15.
- S7: is_error, definition, program order. S8: number from init.
- Code: six printed programs equal their files; modes, order, check_test, number, own_test ran again on 0.2.205 with the same outcomes.
- Lost: nothing of substance; recordings identical. No browser opened.
