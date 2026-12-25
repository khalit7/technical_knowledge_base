# Lesson plan: Tracing (lesson 13)

**Question**: what did the agent do, and where did the money go?
**Slogan**: The last sentence says what the model believes; the trace says what happened.
**Prerequisites**: lesson 0 (finch, the loop), lesson 1 (tool calls). Token, cache and hidden test are defined again.

| Section | One idea | Failure first | Evidence |
|---|---|---|---|
| Start | one sentence is all you get | "all tests pass", and there are three faults | april-journal, run 2; `runs/april.py` in the sandbox |
| 1 Trace and span | a piece of work with start, end, parent, facts | printed lines of two runs are mixed | `run/traced.py`, replayed: 60 spans |
| 2 Tree | what was done; read results too | a list of tool names hides "[cut here]" | step 5: CARD was in the cut part, Sale arrived |
| 3 Start of a mistake | three faults, three fates: absent, unnoticed, shown and hidden | the failing test at step 31 is about (c) only | the three faults tried in the sandbox; 20 failed runs read by a model: 4 shown later, 16 never |
| 4 Time | who took it; a person's wait is a span | "make the tools faster" | 63.1 s model, 1.1 s tools; invented waits, labelled |
| 5 Cost | four prices, sent again each time | one file, sent 28 times | $8.00 against $0.88; 36 cents; 72% of the tokens read |
| 6 Shared names | so others can read it | the same name counts differently | conventions 0.1.0; 10 of 13,086 |
| 7 Allow-list | say what may stay | two rules let 5 of 11 items through | `run/try_redact.py` |
| 8 Choosing traces | strong signs plus some by lot | "has an error" picks no better than chance | 230 runs |

**Not here**: evaluation in general (linked), how a cache works (6), saved state (14), several agents (9).
