# Lesson 14 plan: System design case studies, from requirements to a design

Question: how do you design a system you have never built, out loud, in an hour? Motto: estimate first, then draw only the boxes the numbers ask for.
Reader knows lessons 0 to 13. Running world: a second small service of the same company, a link shortener for the links people share in chats, on FastAPI, Postgres 17 and Redis.

Puzzle: two drawings for one prompt (nine boxes; one app and one Postgres). Which boxes did a number ask for, and what broke first?
Answer: at the ordinary load the small drawing is enough. The announcement's minute broke it, and not at the reads: at counting the clicks.

| # | Section, core idea | The one number | Figure |
|---|---|---|---|
| 1 | The design method: six steps, each a question | - | six steps, what each hands to the next |
| 2 | Requirements and the back-of-the-envelope estimate | 232 redirects a second at the peak; 1,667 on one link in the worst minute | the estimate as a chain |
| 3 | Interface, data, simplest design | two calls, one table | the request's way, create and redirect |
| 4 | What breaks first, the fix and its price | share answered within a second, before and after | load test, version 1 against 2 |
| 5 | Rate limiter: the shared counter | admitted out of 200 at a limit of 100 | two copies, one counter, step by step |
| 6 | News feed: work on posting or on reading | 22.5 million look-ups a second against 375,000 writes | on reading, on posting, both |
| 7 | Booking a seat: the rule lives in the database | seats sold more than once out of 200 | two people, one seat |
| 8 | The hour, out loud | the clock | the clock as a bar |

Advanced (old order): A1 runs; A2 method out loud, toolkit, one-screen table; A3 to A9 the seven designs; A10 file upload, a payment; A11 practise and traps; A12 glossary. Tab: the Design drill.
Owned elsewhere, applied in a clause: Little's law 5, capacity and caches 6, queues and idempotency 7, replicas 9, partitions and leases 10, failure and fail open 11, observability 12, models 13.
