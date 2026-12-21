# Checker v4: explanations against the lesson

Verdict per section: no explanation contains an outright false statement. Two small overclaims or omissions are quoted below; the main weakness is skipped steps.

## Where we are
Correct, complete for the puzzle. Skipped: the pause's range (none to about 2 s). Nothing added.

## 1 SGLang runtime
Correct. Skipped: weights 14.3 GiB, the 0.743-of-card result (aside), vLLM's own sizing. Nothing added.

## 2 Radix cache
Correct but thin. Skipped: the whole worked instance (308 shared tokens, split into two children, second turn stops at turn 1's prompt node because the history carries the scripted answer, 110 computed), the claim that the tree holds token ids and slot numbers, not keys and values, the 62 of 64 match and the 2 exceptions, and which node is evicted first. The explanation never says reuse is for a shared beginning only. Nothing added.

## 3 Radix tree against hash blocks
Correct. Skipped: 18 whole-document hits on each engine, vLLM's 8 partial hits (the whole difference), the tails-first-then-whole-document-node eviction chain, the 308 against 256 first-turn example. "so the start of a document often survives" is the lesson's own phrase. Nothing added.

## 4 Cache-aware scheduling
Correct, with one imprecision: "holds back a request that shares its first 32 tokens with one ahead of it" drops the lesson's condition "among waiting requests that have almost nothing cached (32 tokens or fewer)". Skipped: dfs-weight's numbers (86.6%, 1.5 s), the 88.5% ceiling, vLLM's 59.9%, the entire 192-question case (77.9%, 49.0%, 90.8%, "at least the first 64 in arrival order"), the hrrn aside. Nothing added.

## 5 Prefill-first
Correct. Skipped: the 8-requests-plus-one-prompt walkthrough (the 8 streams get no token that step), "why is it the default" reasoning (and its "not measured" caveat), no decode step between prefill batches by default. Nothing added.

## 6 First-token and stutter trade
One overclaim: "because its prompt step carries no decode tokens". The lesson says only "about half of the 6.3 ms is those tokens... the rest is not measured". Otherwise correct. Skipped: the Little's law 28 requests, backend control numbers (41.7), the mixed chunk 2,048 result (389 ms, 130.2 ms), why vLLM's first token is 383 (arrivals into a running loop; 1,119 from idle), the whole "count, by hand" (48, 258, 251, 213 ms; median batch 5; 28 of 256 no pause), and the trap that the p99 cannot see the pause (stated, but without 255 gaps, under 1%). Nothing else added.

## 7 Cache-aware routing
Correct. Skipped: the 1,024 gate's consequence (the chat trace's turns would route by load), admission limits, a long shared system prompt sending everything to one replica, power of two choices as "less loaded of two random". Nothing added.

## Summary
Correct. Skipped: the 256-user row (vLLM wins), the formulas.

## Sections where the lesson itself is probably unclear (judged from the explanations)
- Section 6: explanations cannot say where the 72 and 142 ms gaps come from, and the first-token gain is attributed wholesale to missing decode tokens; the lesson's "half measured" caveat did not land. The by-hand count was skipped entirely.
- Section 4: the 192-question paragraph (fallback checked once per batch, "at least 64") was dropped by the reader, so it is hard to retain.
- Section 2: the worked instance did not stick; only the generic mechanism came back.
- Section 1: the sizing arithmetic was kept but compressed; the 7.3 against 7.0 GiB reconciliation is not repeated, so the main line depends on the aside.
- Sections 3, 5, 7 came back accurate and complete in outline: probably clear.
