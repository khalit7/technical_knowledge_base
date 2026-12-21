# Expert review v4, lesson 3, 2026-12-21 (round 4: changes since v3 only)

No Docker used. Scripts: <work dir>/swe/review_work/expert_l3/v4/r4.py, branches.py.

## Errors
None found in the changed text.

## Doubtful but defensible
1. S9 aside "Why pin...": "a fresh machine ... does not have that folder" is true but incomplete. Hypothesis 6.177.1's auto-loaded `ci` profile sets `derandomize=True, database=None` (_settings.py 659-661, 709), so CI would not read a saved folder even if it had one. Add "and its CI settings turn the folder off".
2. S7: "21 ifs went one way only, and the rest ... ifs that never ran." Coverage's branch points include loops. Of the 102 branch arcs, 94 come from `if`, 8 from `for`, `async for` and `while` (branches.py; the total matches l3_integ.json). Write "21 branch points (ifs and loops)".
3. S2: "something not ready (a socket, a timer) ... asyncio.sleep(0) is a real yield." sleep(0) is a bare yield, not a resource that is not ready. Add "or sleep(0)'s deliberate yield". The rule refines lesson 1 without contradicting it. r4.py: no pause, 50 charged; one sleep(0), 1 charged.
4. S5: "ASGITransport reads the stub's whole reply." With a cut there is none. httpx 0.28.1 runs the stub to its end or its error and re-raises the error (raise_app_exceptions=True) inside first_token. "Runs the stub to its end, or to its error" is exact; point A still holds.

## Checked and correct
- Q1: the exact await rule now sits in the main line before the table, and the aside agrees.
- Q2: the author is right. app_client is FastAPI's TestClient (test_model_call.py 17-21; in Starlette 0.48.0 that is `_TestClientTransport`). ASGITransport is only the app-to-stub link (line 20), and its handle_async_request collects body_parts before returning. The sketch matches main.py 208-291: the except on first_token refunds; the non-streamed branch (269-275) has no except, giving a 500 with the credit kept and nothing stored; events() has no except, and save runs only after a normal end. Stub cut: ConnectionResetError (stub.py 115). The table header now states the zero delays.
- Q3: ci.yml parses with the comments (`|` gives two lines, `>-` gives one, the group string is intact), and the page's YAML equals the file apart from the stated cuts. The overview and pinning come before the table. The search found '0.\x80' with TypeError (l3_prop_sweep.json, three configurations). '1.é', '0.\x80' and '٠' all raise that TypeError in the original auth.py; '²' raises ValueError. The revert run failed on both pins (2 distinct failures) with integration skipped (l3_ci_auth_revert.json). Without pins: 3 of 3 passed (l3_ci_nopin.json).
- Q4: 18 digits fits a bigserial (19-digit maximum); resilience.py line 100 is full jitter; "two ifs, both ways" equals auth.py's 4 arcs; CONFIG is settings_mod.py line 1; the 700,000 draws are cited to l3_jitter_check.json (0 failures, 0.0037 s, 1.9329 s). I found no main-line claim left without its number or reason.
