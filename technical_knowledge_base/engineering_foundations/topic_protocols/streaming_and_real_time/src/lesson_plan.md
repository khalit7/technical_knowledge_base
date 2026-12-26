# Lesson 13, Streaming an answer: plan

First lesson of Part 4, While it is still being written. Question: how does each word arrive as it is written? Slogan: one answer that has not ended yet.
Puzzle: a colleague puts one more proxy (nginx with nothing but `proxy_pass`) in front of the service. Status 200, text complete, the last word no later, but all words come at the end. Solved in section 5, answered again in the summary.
Line of thought: bytes (1), events (2, 3), finished or not (4), too late (5), nothing for a long time (6), cut (7), cut on purpose (8).

| # | Core idea | Worked instance | Evidence (lesson13/out) |
|---|---|---|---|
| 1 | Chunked | the part with "The": 30 in base 16, 48 bytes, 54 on the line; the last part, 5 bytes | bytes |
| 2 | The event | event 76 of a text of 113 words cut in two; a naive reader crashes 5 of 5, the right one works 10 of 10; every cut of 131 bytes | split, box |
| 3 | What an LLM sends | five deltas; names at Claude and OpenAI (documentation of 26 December 2026) | bytes, sources |
| 4 | The end mark | three breaks after two words; the third shows no error anywhere | ends, newer |
| 5 | Buffering | times at three stations; nginx's buffer; program, print, compression | hold, puzzle, newer |
| 6 | The sign of life | a model that thinks 90 s, with and without comments; httpx's 5 s | quiet, patience |
| 7 | Going on after a cut | Last-Event-ID after event 2; who offers it | resume, sources |
| 8 | Closing as "stop" | 40 words, Ana leaves after 800 ms; 3 s of thinking, Ana leaves after 500 ms | stop |

After them: four ways to get news (table), summary, interview.
Tempting wrong ideas: one read is one event; 200 means success; no error means finished; the slow part is the model; the header Last-Event-ID makes resuming work; closing stops the model.
Not here: both sides speaking, stop inside a conversation, webhooks (14); retries (10); doing something once (11); why the first word takes time (inference course); reading events in JavaScript (JavaScript course).
Next: lesson 14, what if the other side has something to say first?
Round 1 of the reviews (2026-12-26): section 4 tells case C as five numbered steps with a picture of its own, from a recording at the front proxy; section 6 shows that comments behind a collecting proxy do not help; the reader takes all common legal forms (`sse.py`); Gemini can resume, if the answer is stored. Reading 30 min, plus 6.
Round 2 (2026-12-26): the path stands above each output; section 6 says why its run ends with error 18 and what the other path does; a long answer comes one full buffer at a time. Reading 32 min, plus 6.
Last corrections (2026-12-26): the lines that send the comment (closed box in section 6), three steps to find a cut. Reading 33 min, plus 7.
