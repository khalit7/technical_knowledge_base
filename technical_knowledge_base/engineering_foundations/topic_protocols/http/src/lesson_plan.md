# Lesson 8, HTTP: a request and its answer: plan

Question: what does a request say? Slogan: method, path, headers, body.
Puzzle: Ana types a request by hand, correct in every letter; the bytes arrive and are confirmed, and the server says nothing, for 60 seconds. Solved in section 2: the empty line was missing.
Running instance: the question about the sky, 137 bytes, and its answer.

| # | Core idea | Worked instance | Evidence (lesson8/out) |
|---|---|---|---|
| 1 | Request and answer | 28 + 17 + 32 + 20 + 2 + 38 = 137 bytes typed by hand | by_hand |
| 2 | The end of a message | the puzzle; announced lengths 38, 40, 30, none; one piece of 48 bytes | puzzle, patience, ends, pieces |
| 3 | The method: safe, idempotent | POST, PUT, DELETE twice, PATCH once | methods |
| 4 | Path and query | one address taken apart; sun & sky | query |
| 5 | Headers, content type | json= and data=; 415, 400, and a path that does not look | headers, wrong_type |
| 6 | The status | one real call for each family; 502 from the front proxy | families, status |
| 7 | Keeping an answer | 100,227 bytes against 187; readings at 0, 20, 70, 100 s | keeping, keep |
| 8 | If-Match | Ana and Ben change one chat, without and with the condition | two_people, change |
| 9 | One connection, many requests | 60 trips against 22 (look-up included); a quick answer waits 482 ms | one_connection, twenty |
| 10 | Looking | curl -v line by line, the same in Python | looking, ask |

After them: the live box, 768 combinations, each recorded (`box`).
Tempting wrong ideas: only a library can make a request; the server is held to its method; a path is a file; an error status raises an error; after a 412 repeat only the PUT; the server is unfair to my program.
Not here: many requests at once, versions 2 and 3 (9); proxies, timeouts, retries (10); designing an API, idempotency keys (11); events (13); cookies, login, CORS (15). Until those lessons exist, their old text stays in Advanced.
Next: lesson 9.
