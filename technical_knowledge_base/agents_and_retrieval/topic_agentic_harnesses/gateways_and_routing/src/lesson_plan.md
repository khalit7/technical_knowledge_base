# Lesson plan: Gateways and routing (lesson 18)

**Question**: which model gets the call, and what if it fails?
**Prerequisites**: lesson 0 (finch), lesson 6 (prefix cache). Lessons 10, 13 and 14 are only linked.

| Section | One idea | Failure first | Evidence |
|---|---|---|---|
| Start | one failed question of five ends the work | "server error" with the file repaired, untested | `run/live.py`, second case |
| 1 Gateway | one line of finch changes; one table decides; three jobs under one word | keys and plans in every program | `run/gateway.py` |
| 2 Retry | the same question again, in one program only | 3 x 3 = 9 questions at a hanging provider | `live.py`, `again/e3_amplify.py` |
| 3 Fallback | another model goes on: empty cache, own habits, time | A is away from question 4 | `live.py`, last case |
| 4 Balancing, cooldown | balance runs, not questions | twice the reading | `again/balance.py`, `e2_failures.py` |
| 5 Silent loss | cache marks, a stream | status 200, six times the bill | `again/silent.py`, LiteLLM's report of 19 November |
| 6 Price of a switch | a model that takes over reads everything once at the full price; that pays only if enough replies follow | half from a model at half the price: dearer | `price.py`: one switch in a made-up try (20,000 and 2,000 tokens), one line with the recorded result; the rest in boxes |
| 7 Choosing a model | no gain found; results of tools say more than words; compare with the best single model | 42 of 46 tasks "simple" | `again/words.py`, `which.py`, Vals |
| 8 One place for every key | limits for each user; supply chain | the bad version of 21 October | LiteLLM's reports |

**Not here**: serving a model (inference course), caching of whole answers (Caching page), algorithms of waiting and limits (Failure and defences).
