# Lesson plan: Compaction, notes and skills (lesson 7)

**Question**: what survives when the window is full?
**Slogan**: What must survive goes into a file.
**Prerequisites**: lesson 0 (finch, kiosk), lesson 6 (window, what fills it, prefix cache). All re-defined in a clause.

| Section | One idea | Failure first | Evidence |
|---|---|---|---|
| Start | the same task in a window of 8,000 tokens | one real try stops in the middle | the try, the count over 230 |
| 1 Dropping old results | the largest part, and it can be read again | | same try, continued |
| 2 Compaction | a summary takes the place of the messages | what the summary left out | the summary, whole; 47 judged by hand against the files |
| 3 Notes | the model writes while it still sees everything | notes that are empty or late | same task, NOTES.md |
| 4 Fresh start with a handover | new conversation, the project's files carry the state | no memory of what was tried | same try, continued |
| 5 Side by side | which way saves the most tries | one try proves nothing | all 230 tries, one table |
| 6 When to compact | early makes more of them, and may solve less | "always early" | our count and one published test |
| 7 Instruction file | read always, paid always, not enforced | the model did not open RULES.md | our count and three studies |
| 8 Skill | the name always, the text when needed | nobody opens it | documentation, two tests |
| 9 What belongs where | three questions | | table |

**Not here**: cost of the window and caching (6), saved state after a crash (14), Claude Code's own details (15), memory across conversations (retrieval course, Long context and memory), permissions (10).
The runs were planned before the first one: `runs/plan_before_the_runs.md`.
