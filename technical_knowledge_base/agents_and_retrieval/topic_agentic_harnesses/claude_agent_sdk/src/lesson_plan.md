# Lesson plan: Claude Agent SDK (lesson 16)

**Question**: how do you build on that loop?
**Slogan**: The loop can be theirs. What it is told, what it may do, and whether it is done stay yours.
**Prerequisites**: lessons 0 and 1, a little Python; 10, 14 and 15 help.
**Shape**: two short programs, both report "success", one has done nothing. Then along the program: where the loop is, what goes in, what is allowed, when it stops, what the report means, what is left after a crash.

| Section | One idea | Evidence |
|---|---|---|
| Start | the same word for done and not done | mend 3, bare 3 |
| 1 Child process | the loop runs in a second program | own.py beside mend.py; mend1 line by line |
| 2 Your tools | where a tool runs decides what holds it back | kiosk_tools.py |
| 3 Defaults | little text, all tools, every setting on the computer | front.py |
| 4 Three lists | see, allow, forbid | bare 3, edits 2 |
| 5 Who is asked | callback 2 of 7, hook 6 of 7, messages all | order.py |
| 6 Limits | replies, not calls; over by one reply | turns 2, money 2, turns.py |
| 7 Success | how the loop ended, not whether the work is done | all 12; checked.py |
| 8 Saved call | written down first, outcome unknown | saved.py |
| 9 Theirs or yours | no measurement exists; decide by need | documentation; ours |

**Not here**: Claude Code's own parts (15), other libraries (17), attacks (11).

## Fix round 1 (25 December 2026)
Section 4 owns the one order of decisions (hook, deny, ask, mode, allow, still open) and walks one call through it; section 5 adds the hook, the callback and the measured check before station 1 to the same picture. Section 8 answers lesson 14 with its limits in the main line. `num_turns` only in a closed box.

## Fix round 4 (26 December 2026)
One thought for each of sections 4, 5 and 8 (three lists and a mode for the rest; a hook before and a callback after the lists; the file cannot know whether the last action happened). The order 0 to 6 left the main line: lesson 15 owns it.
