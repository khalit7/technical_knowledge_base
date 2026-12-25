# Lesson plan: Prompt injection (lesson 11)

**Question**: what if a file gives the agent orders?
**Slogan**: Assume that it will obey, and build so that this achieves little.
**Prerequisites**: lesson 0 (finch, kiosk, window, try), lesson 1 (tool calls, the marks in the text), lesson 10 (gate, box, diff). Not assumed: security, databases.

| Section | One idea | Evidence |
|---|---|---|
| Start | most of the window is not yours | one recorded window, 17,098 tokens |
| 1 Prompt injection | one text, marks are a habit | the raw text of the same window |
| 2 Direct, indirect | who can write here? | ways into finch's window |
| 3 Data and orders | a database keeps them apart, a model cannot; some files must be followed | sql.py; 183 of 230 tries, 11 of 46 tasks |
| 4 Three legs | theft needs all three | switches; no network command in 230 tries |
| 5 Harm without theft | change needs no way out | Rule of Two on five agents |
| 6 Lowering the chance | rare is not never | arXiv 2510.09023, 2603.15714, vendor test |
| 7 Limiting by design | outside text sets nothing off | plan_first.py, labels.py |
| The price (part of 7) | harmless work that stops; no ranking of safety | 213 tries that edited something, each row its own count |
| 8 Your own agent | assume it obeys | list |

Left to others: filters and their measuring (lesson 12), the gate, box and checks on actions (lesson 10), documents of a search (RAG in production), the Grok case (its page).
