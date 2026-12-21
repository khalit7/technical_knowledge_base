# Expert review v5, lesson 3, 2026-12-21 (round 5: changes since v4 only)

No Docker. Script: <review dir>/expert_l3/v5/r5.py.

## Errors
None in the changed text.

## Doubtful but defensible
1. S5: "The user already has the 200 header ..., so the stream simply ends early." The client does not see a normal end. Every repeat in l3_e2e.json records "user got 5 tokens, then the stream broke (RemoteProtocolError)". Better: "so the stream breaks off after 5 tokens (a protocol error, not a status)".
2. S4: "shrank it toward fewer and lower characters". Hypothesis 6.177.1 shrinks characters in its own order: '0' to 'Z' first, then the characters below '0' in reverse (intervalsets.py, char_in_shrink_order). That is not code point order. The example still holds. Exact wording: "toward fewer and simpler characters ('0' first)".
3. Tightening lost a little. S9 dropped "the times are this machine's", but its table quotes seconds. S6's "(here, streaming)" was "streaming over a network", and the network is the point. S3 dropped "best run often" (S8's aside covers it).

## Checked and correct
- S5: the two links match test_model_call.py 17 to 24. The hang matches stub.py 106 to 108: it sleeps, then returns with no token. first_token then gives "", and main.py saves "" with a 200 and keeps the credit. All 3 repeats agree: 0 chars, 200, balance 99, stored, 3.02 to 3.04 s. My medians are 0.0089, 0.0082, 0.3133, 3.03 and 0.0096, which match the table. "max_tokens does not matter" holds because hang returns before the token loop. "(untested)" is right: no test cuts a non-streamed call. One attempt holds because model_retries defaults to 0.
- S2: the code equals spend.py. r5.py gives the fake (10, 0), the pausing fake (50, 9), and one statement (10, 0). The Postgres runs charged 40 to 50 (race_rate r2, r3).
- S3: "refused only if its read saw 0" is right for cost 1.
- S4: '٠' passes isdigit and int('٠') is 0, so compare_digest gets an ASCII token and a non-ASCII one: TypeError. '1.é' is the same. prop_sweep.py takes the median over found runs only: 9 runs, median 54; 41 runs, median 353, of which 36 were ValueError and 5 TypeError. Seed 0 first fails at input 88.
- S9: CI is one of Hypothesis's _CI_VARS (any value). The ci profile is derandomize=True, database=None (plus deadline=None). run_local.py sets CI=true. The e2e cut test is not xfail, so a nightly run catches the bug.
- S7 and S8: 102 arcs, 61 taken, 21 partial. The weak suite's Retry-After inputs are "2", None and "soon", so "below 1" is exact. RETRYABLE and full_jitter(attempt, rng=None) match the code.
