# Second check of section 5's code (lesson 13)

Ran in process: the code printed on both pages, inside the app's own message route (database faked) with lesson 11's error list.

## ERRORS
None. All five are fixed.

## DOUBTFUL (optional)
- **A 400 from the main provider is not logged.** Usually right, but Anthropic also answers 400 when you reach your own spend limit. Then every user gets an error, the breaker stays closed and nobody is alerted. Moving `log.error` above the `if` covers it.

## CHECKED
- **Main provider:** 400 gives an error and one refund, with no second call. 402 and 404: logged, the second answers. 429, silence, no token: the second answers.
- **Second provider (main at 500), and both failing alike:** one refund and one freed key in every case; status 500 for 400, 402 and 404, 503 for 429, silence and no token.
- **Log:** the second's 400, 402 and 404 are each logged; so are the main's 402 and 404.
- **Test call:** its place was always free afterwards.
- **Sentences:** `FAILED`, `Client`, the error list, "at that provider only" and the run note are right.

Clear to publish
