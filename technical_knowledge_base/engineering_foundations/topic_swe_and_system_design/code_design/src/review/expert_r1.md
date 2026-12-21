# Lesson 4 (Code design), expert review v1, 2026-12-21

Scripts: <scratch> Docker used once, under the lock; nothing left running.

## Errors

1. Summary, "Still broken": "every number here was measured with one user at a time." Not true. Section 7 and runs/l4_review7.json send ten messages at once (0.23 s against 2.11 s). Fix: "the refactor's numbers were measured one request at a time".
2. Section 3, step 8: "refused as 401 before its body is looked at." Too strong. FastAPI 0.118.0 reads and JSON-parses the body before it runs the dependencies. With no token, malformed JSON still gives 422; empty content and no body give 401 (fastapi_order.py). Fix: "before its body is validated".
3. Section 3, the rewrite: "One more slip no test covers: ... the outbox". There are more. rewrite.py also drops `state["cache"].invalidate(...)`. Its spend now runs before the key claim, outside the transaction, so a replay or a 409 is charged too. Test 08 fails on the header first, which hides it. Fix: "at least two slips no test covers (outbox, cache invalidation); test 08 also hides a double charge on replay".
4. Section 1 aside: "Which construct accounts for the difference here was not measured." Measured (cc_probe.py). radon counts the `and` (line 12), the `or` (line 31) and the comprehension, and ignores the nested save() and events(): 10+3 = 13. ruff ignores boolean operators and comprehensions, and adds each closure's paths (save's if, events' async for: +2 each): 10+4 = 14. The named example, `with`, counts in neither tool. The main line's "1 plus each if, loop, except, and/or" over "the 83 lines" is therefore not radon's 13.
5. A13: "pre-commit 4.6.2, 2026-08-10", given as read on PyPI 2026-12-21. The latest is 4.7.0 (2026-10-12). A4's import-linter 2.15 is dated; the latest is 2.18.
6. A4: "11 passed in 0.06s". The rerun in inputs/llmcall.json (2026-12-21) gives "11 passed in 0.05s".
7. Section 7 table, "Step 10, after fix A", and A14, "before and after fix A". runs/l4_ai_test.json ran fixes.step10_fixAB. It also passes on step10_fixA (my rerun), so only the label is off.

## Doubtful but defensible

- "Three of those bugs live in one 83-line function." The missing deadline lives in model_client.py (`Timeout(None, connect=5.0)`) and the policy defaults; the page itself says no test pins it.
- Section 1 cites "the errors listed in MODEL_ERRORS" at step 0, but the name only exists from step 3.
- "one class holds every line that spends, refunds, claims or releases": the release SQL is in module-level release_key().
- "the step is a commit" and "updated in its own commit": no commits exist. The steps are files, and test 04's change is the tests_v2 file.
- The rewrite has "slips such a rewrite tends to have". rewrite.py says "planted mistakes"; say planted, as A8 does.
- "the order the guide's What to look for suggests": that page is a list. Its reading order is in "Navigating a CL in review".

## Checked and correct
- Counted from the source files: concern runs (5, 5, 8 and 14/17 lines) and the cost used 3 times; radon 13 and 5; ruff 14>10 and 59>50, silent from step 5; handler lines 83/81/65/49/30/12; region 84 to 156; 439 lines changed; step 2 +8/−3; test 04 +5/−4; Turn 66 lines, 8 parameters, 3 fields; fix A +30/−6 and +7/−6 (5 lines moved), fix B +2.
- My rerun (rerun.out) gives every outcome the page states: steps 0, 8 and 10, the rewrite (02, 06, 08 and 09 fail), step 0 fixes 12/13 and 13/13, step 10 fixes 10/13/14 of 14, about 2.9 s a run. The AI-style test passes on both copies in 0.10 s.
- Facts: httpx RemoteProtocolError's ancestors (not an OSError); retries wrap only first_token; the module graph (9 imports; cache and resilience import metrics); Review7 numbers; the world's tests (14 unit in 0.07 s, 10 integration); lesson cross-references.
- Quotes and numbers checked at the source: Ousterhout CS190 (definition, symptoms, "judged by readers", "accumulation", "single most important idea"); GitHub Scientist (1%, 4 days, 24 h, "tens of millions", "roughly 5 days", 2015-12-15); Sadowski 2018 (24 lines, <25%, <4 h); Claude Code best practices (3 quotes, 1M window); METR; DORA; Spracklen; Pichai; Google guide; Beck; A8 demo numbers; A5's 16 against 5.
