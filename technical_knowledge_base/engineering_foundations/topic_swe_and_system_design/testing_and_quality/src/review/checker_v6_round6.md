# Checker v6: explanations against the lesson

No explanation contains a statement the lesson contradicts. I checked every figure the readers quote (88, 9 of 50, 41, 800 of 800, 4.7%, 77%, 16 of 23, 0.07/4.9/6.9 s, 12 s) against the lesson, and all match. The gaps are in what each explanation leaves out.

## Per section

- **Where we are:** Correct. It skips the numbers the table carries (800 of 800; 500 instead of 401; 5 tokens, 1 credit). It adds nothing.
- **1 Unit tests:** Correct. It skips the HMAC token worked example, arrange/act/assert, and the circuit breaker with the controlled clock (monkeypatch). The 14-test breakdown is also missing. Nothing added.
- **2 Test doubles:** Correct (50 charged, balance 9 with the pause). It skips the `one_statement` pass, the detailed rule for when `await` yields, and the "Mocks check conversations" paragraph (it keeps only the one-clause version).
- **3 Integration:** Correct. It skips "40 to 50 charged", the pool of 10, the CHECK-constraint aside and the app's own 10 integration tests. It adds nothing.
- **4 Property:** Correct. It skips the Arabic-Indic zero and "1.é" mechanics, the shrink path ('²²' to '²0' to '²') and the "no crash, not right answer" caveat on the property.
- **5 Fault injection:** Correct. It skips most of the table (the 503 rows, the 0.313 s deadline row) and the line that the user already has a 200 when the cut lands. It also omits the untested non-streaming network cut ("500, credit kept").
- **6 End to end:** Correct. It never says the Setup and Run columns belong to different test sets by row, so it does not reproduce the table's confusion. It skips the app-suite-versus-lesson-suite split.
- **7 Coverage and mutation:** Correct. It skips branch coverage (60%), the Redis cache explanation, the seven survivors, the Mutation lab and the crash-versus-value mutant kinds.
- **8 Flaky:** Correct. It skips the 5% arithmetic (0.1 s of a 2 s range), the culprit/victim naming, and the aside that the assert, not the seed, was the fix. The reader's own question names this as the point worth moving into the main line.
- **9 CI:** Correct. It skips the YAML details (concurrency, health check) and the "without pins" experiment details. It also leaves out the `@example` pins (`'²'`, `'1.é'`) as the thing that caught the revert, though it states "only the pinned examples catch the revert".
- **Summary:** Correct but thin. It does not mention that the token crash is listed as "still broken" even though section 4 fixed it in the lab.

## Where the lesson itself is probably unclear

1. **Section 5, streaming and status codes.** "The user already has the 200 header, sent with the first token... a protocol error, not a status" is stated, but never explained. Neither is why a failure after the first token cannot become a 503. The reader files the ASGITransport buffering away without knowing why it matters. This is the biggest gap, and the reader's proposed fix (state the fact and give the two cases before the "two links" paragraph) is sound.
2. **Section 6 levels table.** Setup and Run are the app's suite for unit and integration rows but this lesson's 3 tests for the end-to-end row, while the "app's own suite" column says "none". The footnote carries this alone.
3. **Section 3, "As counts vary, run such a test often."** This follows "needs no luck" and 800 of 800, so the advice looks unmotivated. The variation is in the count charged, not in pass or fail.
4. **Section 9, pins and fixed search.** "CI passed the reverted token check, in three runs of three" comes before its cause (the CI profile's `derandomize`). It conflicts with section 4's picture of a random search. "'1.é' ... hit as '0.\x80'" is also opaque.
5. **Section 9, service container versus testcontainers.** It is never said that the CI integration tests read `TEST_DSN` instead of using the section 3 fixture, nor why.
6. **Summary and section 6, token fix status.** The token crash is "still broken" yet fixed in the lab and CI repo, and the e2e stack is "the unchanged world app". The reader cannot tell whether the fix is in the app.
7. **Section 4, `bigserial` and the 18-digit limit.** `bigserial` is unexplained, as is why 18 digits and not 19. The Arabic-Indic zero comparison needs a rebuild of `make_token(secret, 0)` to follow.
8. **Section 2 pausing fake.** `if self.pause:` appears in code before the pausing fake is introduced.
9. **Section 1, clock patching.** The breaker's clock seam is explained only in section 2's closed aside.
10. **Opening.** It does not say whether this lesson fixes the two real bugs. Only the token fix is shown; the others are deferred to lessons 4 and 11.
