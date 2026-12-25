# Lesson 0: What is an agent? (plan, 2026-12-25)
Question: what does a model need before it can act? World: finch on kiosk (`world/`), the tiny task five-cents.
Main line, 20 to 25 minutes, eight core ideas:
1. A model only writes text (the whole exchange without tools; two replies that look equally sure, one wrong).
2. A tool (one request, carried out by the program; one call is not enough).
3. The loop (the tiny task whole, eight steps; the loop as 12 lines).
4. The harness (model, tools, loop, window, and the program around the model; tokens read per reply).
5. An agent: who decides what (a request that the program refuses; the limits).
6. What the loop is worth (46 tasks, five tries, three settings; range; cost).
7. (a test, no core idea) The same tasks with a stronger model through Claude Code.
8. What goes wrong: the map of the course.
9. When not to use an agent.
Then summary and course list (`lesson0/course.json`).
Asides (closed): why the program and not the model opens the file; the whole exchange; other meanings of "agent"; were the replies without tools unlucky; do other models gain.
Not here: raw tokens of a call (1), stop rules (2), tool design (3), prices and caching (6), prompt injection (11).
Old Reading tab: Advanced (`t-adv`), ids kept, sections A1 to A8.
