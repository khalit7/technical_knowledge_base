# Lesson 4 (Code design), expert review v3 (round 3), 2026-12-21

Scope: fix_r2 items 1 to 14, text_v2 against text_v3. Checked against src/lab, runs/l4_steps.json, v3 chatapp, and my own expert_l4/r3_order.py (FastAPI 0.118.0). No Docker used.

## Errors

1. Section 1: "At step 10 one try wraps the whole reply, so the fix is moving five lines into it." Before fix A, step 10's try covers only the first-token R.call; the token loop sits after the except (step10.py; section 4's diff moves it in). Fix: "At step 10 both shapes read tokens in one place, Turn.events, so the fix is moving its five-line loop into the try that already refunds (and widening MODEL_ERRORS)."
2. Section 5: "every arrow from it points away, to a module that talks to a technology". main.py also imports auth, config, timing and resilience (main.py lines 25 to 29), and these use only the standard library. Fix: "to the modules that talk to a technology (db.py, the model client, the cache) and to plain helpers".

## Doubtful but defensible

- Section 1: "Both branches first fetch the first token, because until then nothing has reached the user." A whole reply sends nothing until the end, so this reason holds only for the stream. The real reason: one shared call comes before the branch, and the retry wraps only that call (first_token docstring).
- "(test 13; with a key, the key also stays claimed, test 11)": test 11 is a cut after 5 tokens. Say "as test 11 shows for a later cut".
- "Choosing the inputs": "the double charge goes unseen". On the rewrite, test 08 is red (None == 'true'), and the same moved spend line turns test 02 red. The suite flags the code but hides this consequence; use section 3's "which hides it".
- The skeleton comment "store the reply (and in the key's row)" is garbled. Suggest: "store the reply, and the response the key replays".

## Checked and correct

- 1: the skeleton matches step0.py (except list, both branches, save after the try).
- 2: the diff equals step10 against step10_fixA. Fix B's lines are the same in both shapes. +7/-6 = 1+1+5, as in runs diff_A. The duplicate is gone.
- 3: the table matches runs.fixes. Step 0 has 13 tests (9, 12, 13 passing); step 10 has 14 (10, 13, 14).
- 4 and 5: step 1's diff is 0 lines, only step 8 is at 13 of 14, and cancel_turn is step 6.
- 6 and 7: only test 11 sends a key. +30/-6, and no "36" remains.
- 8: my script gives 401 for empty content and for a missing field without a token, and 422 for malformed JSON.
- 9: main is drawn on the left. step10.py imports the same modules.
- 10 to 14: applied.
