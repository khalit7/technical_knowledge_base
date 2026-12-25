# Lesson plan: The context window (lesson 6)

**Question**: what does the model see at each step, and what does that cost?
**Slogan**: What stands in the window is read again at every step.
**Prerequisites**: lessons 0 and 1 (finch, kiosk, reply, tool call, result, the whole list is sent again). Re-defined: token, window, standing text, try, range.
**Running case**: written-twice, try 1 (over after two calls), then the smallest task by hand (five-cents), then one long try (hour-totals, try 1); written-twice again at the end.

| Section | One idea | Failure first | Evidence |
|---|---|---|---|
| Start | room runs out | the same file read twice, the server refuses | written-twice 1, the server's message |
| 1 Context window | it is all the model has; who wrote which part | | 1,291 tokens of five-cents, opened; shares over 230 tries |
| 2 Everything is read again | the square | one 16,309-token result read 13 times | 595, 1,121, 1,217, 1,291; 329,508 |
| 3 Prefix cache | an unchanged beginning needs no new work | | 576, 1,152, 1,152; 90% |
| 4 Fixed front | what changes goes to the end | a clock in the first line | replay of 46 tries in three versions |
| 5 Price | a tenth to a fortieth | | price lists of 25 December 2026; one try worked out |
| 6 Full window | refused or cut off; big results fill it | the start again | 15 of 230 tries |
| 7 More text | shown for questions, less clear for agents | | 12,000 tokens of other code, 230 tries; two studies |
| 8 Choosing | read a part, cut, leave out | | limits of 500, 2,000 and 20,000 characters |

**Not here**: compaction, notes, memory files, skills (7); how a server stores the cache (inference course); memory of conversations (retrieval lesson 16).
**Old material**: the older page whole in Advanced B; its sections 4, 5, 7 and 8 wait there for lesson 7. The harnesses root's Trace and context lab stays with the root.
