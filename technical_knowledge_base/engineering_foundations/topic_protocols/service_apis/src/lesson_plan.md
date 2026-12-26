# Lesson 11, Designing an API: plan

Question: how do you offer a service that others can use without asking you? Slogan: "Same request twice, one effect."
Puzzle: Ana buys 20 credits, the answer comes too late, her program tries again, and she has paid for 40. The service's log shows two good purchases. Solved in section 3: a key for the purchase, 20 and not 40.
Running instance: the chat service and its five calls (questions, chats, balance, purchase, job).

| # | Core idea | Worked instance | Evidence (lesson11/out) |
|---|---|---|---|
| 1 | The API: a promise | five calls, what each takes and gives | five |
| 2 | Names and methods | a preview program deletes a chat with a GET; cancel as an address of its own | names |
| 3 | The idempotency key | order-7: key, fingerprint, answer, until; again, other content, still at work, after 24 h | puzzle, key, twice, with_key |
| 4 | Errors that help | 200 "Something went wrong" against 400 amount_too_small, smallest 5 | errors |
| 5 | Pages by number, pages by a mark | chat 4 twice after a new chat; 2,997 rows read and thrown away | pages |
| 6 | Long work: a job | a 70 s answer: 504 after 60 s, against 202 at once and five looks | slow, failed |
| 7 | Too many requests | two a minute: 429, 44 s, a patient program | limit |
| 8 | Changing without breaking | one program against six changes; v1 beside v2; a new status word | changes |
| 9 | A description for programs (OpenAPI) | one call described, four bodies checked before sending | description |
| 10 | Three LLM APIs, one thin layer | the same question three times, from the documentation of 26 December 2026; no calls | description (thin.py) |

After section 3: the live box, the server's memory for keys. Its model is compared with 399 recorded rows of steps (`box`).
Tempting wrong ideas: a log would show the mistake; an address is a command; a new key for each try; the key may be made from the content; 200 means that it worked; page 2 is a fixed thing; keep the connection open and wait; a number that changes its unit is no change; one more word in a list is harmless.
Not here: how the server is built, databases, how requests are counted (SWE course); proxies, timeouts, how to repeat (10); webhooks (14); login (15); gRPC (12). The old page is the Advanced tab.
Next: lesson 12.
