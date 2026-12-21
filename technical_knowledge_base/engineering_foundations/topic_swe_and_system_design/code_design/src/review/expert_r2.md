# Lesson 4 (Code design), expert review v2 (round 2), 2026-12-21

Scope: fix_r1 items 1 to 19, text_v1 against text_v2. Lab code and runs are unchanged since round 1, so no Docker rerun was needed; no container or volume started.

## Errors

1. Recall, third ending: "A cut reply ends this way (tests 11 to 13, section 2)." Only test 11 sends an Idempotency-Key and checks the 409. Tests 12 and 13 send no key (tests_v1/test_send.py lines 132 to 143), so there is no row to leave claimed; they pin "500, charged, nothing stored". Fix: "A cut reply ends this way (test 11; tests 12 and 13 show the same missing refund without a key)".
2. Section 1: "so it is charged and the key stays claimed (test 13)". Same problem: test 13 has no key. Fix: "charged (test 13); with a key it would also stay claimed (test 11's path)".

## Doubtful but defensible

- Section 5, ports and adapters: coherent: it states the usual inward rule, then says plainly this app does not follow it (a contrast, not a contradiction). Three things to tighten: (a) "its rules (Turn and the handler) live in main.py": Turn exists only in the lab's step10.py, a copy of main.py; the app's main.py, which the figure draws, holds the step 0 handler. (b) "every arrow points from the rules outward": two arrows, cache to metrics and resilience to metrics, do not start at main. Say "every arrow from main.py". (c) Add a clause: in ports and adapters the wiring module also imports everything; what breaks the pattern here is that the rules sit in that module.
- "Choosing the inputs": by the page's own rule ("enough when every branch you are about to move runs"), the outbox gap is a case of the rule not being met, because `if S.outbox` never runs with OUTBOX off. The spend-before-claim slip is the better example of what branch coverage misses: its branches run, and test 08 asserts the header first.

## Checked and correct

- Item 1: the recall and its figure match step0.py, db.py and schema.sql. One transaction claims and spends. The refund and DELETE happen only before the first token. A claimed row with no response gets 409, and keys never expire. The lesson cross-references (2, 7, 8, 11) are right.
- Items 2 to 8: all applied as specified. Rewrite slips confirmed by diff; test 08 checks the header before the balance; radon 13 and ruff 14 recounted by hand; versions, 0.05 s and the AI-test labels.
- Items 9 to 19: fix sizes recounted (+7/-6 and +30/-6, then +2 each) and used the same way everywhere; MODEL_ERRORS named at step 3; the four bugs placed correctly. Tests 11 to 14 match their code, including the stub's hang mode and first_token returning "". Test 04 is +5/-4. The 8 parameters are 6+2. The terms, the deeper ModelClient fix, "planted", the mutation link and the 401 rationale are all present.
