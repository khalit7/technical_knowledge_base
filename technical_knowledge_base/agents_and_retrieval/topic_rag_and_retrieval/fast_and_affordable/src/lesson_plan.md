# Lesson 20, plan (2026-12-24, before the runs were read)

**Question.** The answers are right. Now a thousand people ask at once, each waits, and a bill arrives every month. Where do the seconds and the money go, and what can be saved without making the answers worse?
**World.** wren as lesson 8 left it: claim into a vector, two searches, merging, the large reranker on the first ten, three abstracts into the prompt. 300 test claims, each one request. Guest: BANKING77, real questions to a bank.

Core ideas (7):
1. **Timeline**: one request, stage by stage; the usual guess (the search) against the clock; first word and last word; stages side by side save only the shorter one.
2. **95th percentile**: why the average lies; the slowest five of a hundred; five requests on one screen.
3. **The bill**: one answer line by line; prices to change; own card against an API.
4. **Smaller work**: one passage, cut passages, short answer, a smaller model: seconds, dollars, right answers with ranges; then the pair (small model first).
5. **Prefix cache**: exact, no verdict changed; the order of the prompt decides.
6. **Answer cache**: close is not equal: opposite claims; ordinary questions; whose answer is it?
7. **The queue**: arrivals above what the narrowest stage can do; the narrowest is not the longest; take several together.
8 (no core idea). Which one when; which signs to watch, and that nobody has shown which predict bad answers.

Asides: how measured; all ranges; second pass; GroundedCache in one line, rest in A3. Links, one clause each: inference course (KV cache, prefix caching, batching, queues), lesson 6 (smaller vectors), 13 (how many passages), 16 (long prompts), 19 (reader and version in the key).
Advanced: scorecard, laptop timeline and fan-out, cache keys, published measurements, whole bill, monitoring and size of a question set, shards and replicas, all numbers of the load test. Tab: Cost calculator with today's prices.
