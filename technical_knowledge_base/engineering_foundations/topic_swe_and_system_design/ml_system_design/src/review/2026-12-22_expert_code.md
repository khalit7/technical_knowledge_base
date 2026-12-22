# Expert check of section 5's code (lesson 13)

Ran in process: this page's printed code with lesson 11's printed `Client` and `guarded`.

## ERRORS
1. **"the user gets an error and the credit back."** Not with the printed code: the app's `except` list lacks `Rejected`, so no refund. The lab passes only through `ForApp`, which is not printed or mentioned. Add: "The app's own list of errors needs `Rejected` too, or the credit is not given back (lesson 11)."
2. **A refusal by the second provider.** Its 401, 403 or 404 also leaves as `Rejected`: no log line, no refund (until 1 is fixed). Add: "Log the same refusals at the second provider."
3. **402 (billing, our account at that provider)** is treated as malformed: no second provider, no log. Add 402 to the tuple and the prose.
4. **`FAILED`** is not explained. Add: "`FAILED` is a `ModelError` or a timeout." Link lesson 11's section 5 here.
5. **Run note.** Not only the rule is newer: `guarded` replaced `R.call`, and `Client` changed. Print: "this run used the version before, with lesson 11's older call; the code shown was checked in one process".

## DOUBTFUL
- "`ask` adds one rule": lesson 11's printed `Client` now has that rule too. Harmless; drop `ask` or the claim.

## CHECKED
- **Main provider:** 400, 422: error, not counted. 401, 403, 404: second answers, logged, not counted. 408, 429, 500, silence, refused, no token: counted, second answers.
- **Second provider:** 408, 429, 500, silence, refused, no token: error, credit back. 400, 422: as error 1.
- **Test call:** its place was free after every case. Two at once: one tests, the other goes to the second provider; cancelling the test frees the place.
- **Step 4's clause:** right.

Fix first
