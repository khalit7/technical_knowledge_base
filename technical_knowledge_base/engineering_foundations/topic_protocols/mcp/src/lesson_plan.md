# Lesson 17, MCP: tools over a protocol: plan

Question: how does a model use a tool it has never seen? Slogan: "Ask what it can do, then call it."
Puzzle: Ana's tool is wanted by three programs, 3 x 4 = 12 pieces of glue; and Ben's client, in which the word "sky" does not occur, uses it anyway. Solved in sections 2 (3 + 4 = 7) and 4 (the tool brings its own description).
Running instance: one server, `look_at_sky(city)`, on the reader's own laptop.

| # | Core idea | Worked instance | Evidence (lesson17/out) |
|---|---|---|---|
| 1 | The tool call: the model writes, a program acts | host.py; the model's replies are scripted, and the page says so | hosting |
| 2 | Host, client, server | one question all the way round; start 265 ms, a call 0.3 ms | two |
| 3 | JSON-RPC: a message with a number | one line by hand; answer 2 before answer 1 | terminal, order |
| 4 | tools/list | the entry of look_at_sky, and what of it the model reads | messages |
| 5 | tools/call, three failures | Cairo, Paris, unknown method, unknown version | messages, box |
| 6 | stdio | a print glued to the first answer: 10.41 s, not 0.67; time limits, a hang | stray, trouble, http |
| 7 | A server and a client | both files, then a second tool with an optional input | opening, two, edges, forms |
| 8 | Tool, resource, prompt | one of each on the same server | more |
| 9 | Two generations | the same call: 108 bytes and 291 | messages |

Live box after section 5: the reader is the client; 14 recorded lines.
Tempting wrong ideas: the model calls the tool; a server is a machine far away; only `error` means failure; every print breaks it; everything readable is a resource.
Not here: the loop, tool design, permissions, injection (agents course); MCP over HTTP and login (lesson 18). The old page is the Advanced tab.
Next: lesson 18.
