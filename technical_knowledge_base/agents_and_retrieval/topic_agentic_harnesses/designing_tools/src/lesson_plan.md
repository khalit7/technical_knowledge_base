# Lesson plan: Designing tools (lesson 3)

**Question**: why does the same model do better with better tools?
**Slogan**: The model sees only what the tool says.
**Prerequisites**: lesson 0 (finch, kiosk, tool, harness, window, range), lesson 1 (tool call, description, four questions, result), lesson 2 (the loop, its limits). Not assumed: interface design, anything about other agents.

| Section | One idea | Failure first | Evidence |
|---|---|---|---|
| 1 A missing tool | a wrong call can be a wish | 141 calls for tools that do not exist | plus a listing tool |
| 2 A tool's five texts | an interface for a reader who sees only text | the model never sees our Python | description bare, ours, full; tokens |
| 3 Results | enough, not everything; say what was cut and how to get it | the journal read twice, window full | read_file by parts |
| 4 Errors | say what to do next | a missing file | the word "Error" against helpful errors |
| 5 Arguments | make the wrong call impossible | paths, old text found twice | what finch's tools refuse; one published case |
| 6 The price of a tool | read again at each reply | | tokens of each description |
| 7 One shell or special tools | what a shell gives and what it takes | | only run_command |
| 8 What better tools buy | success for weak models, cost for strong ones | | our four runs side by side; 2024 and 2026, dated, and who disputes it |

**Not here**: how a call is read (1), edit formats (4), checking the work (5), a full window (6, 7), permissions (10), MCP and tool search (Protocols; one clause).
