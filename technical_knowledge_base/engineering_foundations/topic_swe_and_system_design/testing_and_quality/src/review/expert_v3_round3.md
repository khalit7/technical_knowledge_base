# Expert review v3, lesson 3, 2026-12-21 (round 3: changes since v2 only)

No Docker used. Script: <work dir>/swe/review_work/expert_l3/v3/jit.py.

## Errors
None found in the changed text.

## Doubtful but defensible
1. S5's sketch leaves out the non-streaming branch (main.py 269-275), though the next code block, the hang test, sends `"stream": False`. That branch reads the rest of the reply with no except, so a cut there also keeps the credit and stores no reply, and the user gets a 500. The cut test streams (stream defaults to True), so the sketch holds for it. Suggest a comment: "(a non-streamed reply is read the same way, also with no except)".
2. S5's table shows 0.006 s for a normal reply. The reason ("the stub's timings are set to zero") is now only in the closed aside. Keep "(stub delays set to zero)" in the table's caption or header.
3. S3: "lesson 2's run, on its own setup, charged all 50" is true (l2_tx.json: 3 repeats, 50 of 50 each). Saying "over HTTP, three runs" would make the reconciliation concrete.
4. S8's aside says "0 failures in 700,000 unseeded draws". No run JSON records this. Reproduced: 0 of 700,000.
5. Nit, S8: "2000 of 2,000": write 2,000.

## Checked and correct
- Q1, sketch against main.py 208-291. Spend and the message row are in one transaction before the call. The try wraps first_token, catches ModelError, OSError, TimeoutError, ConnectionError and BreakerOpen, then refunds and answers 503. events() streams first, then rest, with no except; save() runs only after a normal end. In-process, the cut (ConnectionResetError, an OSError) is raised inside first_token, so it is refunded. Over the network it lands in events(): no refund, no reply. The bug follows from the sketch, which is faithful apart from point 1.
- Q2, S8. The code matches experiments/flaky/test_fixed_random.py (its comment now says 7,000), and 7 × 1,000 = 7,000. Random(1234) through the loop: draw 3, at attempt 1, is 0.0037 s. A seeded single draw at attempt 3 is 1.933 s. The unseeded failure rate is 0.0498 (10^6 draws). The batches, 563/12,000, 2000 passed and 100/200 match l3_flaky.json.
- Q3. The four JSONs give ranges [49,50], [40..50], [40..50], [48,50], so 40 to 50 over 800 runs is right. Counted runs: 197+193+199 = 589 of 600 at 50. Balances 0 to 9 (median 5), 800/800 caught and the one statement at 10, 0, 0/800 are correct. The caps (1g, 2 CPUs, cpuset 8,9) match conftest.py. The opening table agrees.
- Q4. make_ws.py swaps in auth_fixed.py only (base, spend_change), and the page says "section 4's fix to the token check" everywhere (S9's text, table and summary). The YAML differs from ci.yml only in the two stated cuts, and the three replaced steps are exactly unit's.
- Q5. The main line still carries claim, number and reason in every section. The asides hold method (repeats, caps, files) and sources. The one exception is point 2.
