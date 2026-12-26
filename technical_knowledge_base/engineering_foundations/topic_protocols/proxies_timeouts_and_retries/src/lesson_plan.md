# Lesson 10, Proxies, timeouts and retries: plan

Question: who hangs up while the model is still thinking? Slogan: the first limit to run out ends the call.
Puzzle: 90 s of work, an error after 60, and nobody that Ana asks has hung up. Solved in sections 2 (who), 3 (why, though the app heard a word each second) and 5 (for whom the last 30 words were); undone in 6.

| # | Core idea | Worked instance | Evidence (lesson10/out) |
|---|---|---|---|
| 1 | The proxy | `ss` at the front proxy while Ana waits | two |
| 2 | 502, 503, 504: who speaks? | five faults, caused once each | speakers |
| 3 | Two clocks: silence and total | a limit of 3 s, five pieces in three rhythms | clocks |
| 4 | The chain of limits: what must each station sit through, until the one inside answers or gives up? | 600, 60, 300 against 90; then one case (90 words at most, sent at the end): 10, 120, 150 | puzzle, case, moved |
| 5 | Work for nobody | a careless and a careful app | puzzle, careful |
| 6 | Three cures | stream, 120 s, hand in and ask later | words, case, job |
| 7 | When to try again | the same 502 with the work done and not done | twice |
| 8 | Backoff and jitter | 100 programs, room for 10 | crowd, patient |
| 9 | The tries your library makes | the puzzle asked by the libraries' rule; 3 x 3 | three_times, nine |
| 10 | The routine | on the puzzle | puzzle |

Boundaries: idempotency keys are named as a promise (lesson 11), a proxy that holds a streamed answer back and the format of a streamed answer (lesson 13), deadlines that travel (lesson 12), circuit breakers and queues (software engineering course). No limit of a named service in the main line except nginx, httpx, curl and the two libraries; a dated table in Advanced.
