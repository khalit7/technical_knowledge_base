# Lesson plan: Tool calls (lesson 1)

**Question**: how does text become an action?
**Slogan**: The model writes; the program acts.
**Prerequisites**: lesson 0 (finch, kiosk, the program carries out what the model asks for). Not assumed: token, JSON, template, API.

| Section | One idea | Failure first | Evidence |
|---|---|---|---|
| 1 Plain words | a program needs a form, not a cleverer guess | five sentences for one request | 175 sentences, 55 without a file, 156 real files |
| 2 Tool call | name and arguments; use the form the makers supply | our own form is used half the time | 119, 146 (long instructions) and 229 of 230 |
| 3 Tool description | it is text in the prompt | the model knows only what is written | 317 tokens against 44 |
| 4 End mark | the server stops there | without it the model writes the other side | 24 of 230 running texts |
| 5 Reading a call | four questions, or an error as text | a readable call for a tool that does not exist | whole runs |
| 6 Tool result | a message; the whole list again | no memory | 843 tokens |
| 7 Round trip | eight steps, two of them the model's | | the program, run as printed |
| 8 Several calls | one result each, in order | swapped results | finch's first replies |
| 9 API fields | the same, read by the server | | the server's reply |

**Not here**: the loop and stopping (2), design of tools (3), injection (11), MCP (Protocols), constrained decoding (Sampling).
