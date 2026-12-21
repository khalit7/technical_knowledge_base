# Checker v1: lesson 3 against the reader's explain-back

Overall: every explanation is correct against the lesson. No wrong statement found, and nothing was added that the lesson does not say. The reader only skipped detail.

## Section by section

- **Where we are.** Correct, complete.
- **1 Unit tests.** Correct. Skipped: the breaker test (fake clock via monkeypatch; "allowed, refused, allowed once"), the Dijkstra quote.
- **2 Test doubles.** Correct. Skipped: the app's own seams (transport, patched clock), the "Postgres has no seam" remark. Loose: "fails too (50 charged, balance 9), like Postgres". The lesson gives 49 or 50 and 0 to 9 for Postgres, so "like" holds only qualitatively.
- **3 Integration tests.** Correct. Skipped: the pinned image, the CHECK (balance >= 0) point (a constraint is not a behaviour test), the 10 integration tests (0.5 s).
- **4 Property tests.** Correct, nearly complete (input 88, '²', isdigit against int, compare_digest TypeError, 9 and 41 of 50, @example, the fix). Skipped: the shrink path '²²' to '²0' to '²', and the 36/5 split.
- **5 Fault injection.** Correct. Skipped: the table's numbers (0.311 s, 0.005 s) and that the stub's timings are zero.
- **6 End to end.** Correct. Skipped: setup 6.5 s, 99 credits, the bytes workaround, 70/20/10.
- **7 Coverage and mutation.** Correct (77%, 60%, 100% auth, 0% cache; 16 and 23 of 23). Skipped: the crash/value mutant split (10 of 16 kills) and the interactive lab.
- **8 Flaky tests.** Correct (4.7% of 12,000; 100 of 200 orders; quarantine). Skipped: the 563 breakdown, the spread check. The reader's question "seed or new assert, which made it pass?" is fair: the lesson changes both and never separates them.
- **9 CI.** Correct (29, 28, 12 s; pinned examples; cheapest first). Skipped: cancel-in-progress, the health-check aside, about 10 s of install per job.
- **Summary.** Correct recap. The puzzle table's second row cites section 7 under "What catches it", though section 7 is where coverage missed the crash; the opening table cites only "4, 6" for the same row.

## Where the lesson itself is probably unclear

1. **Section 5, "The cut that passed."** The reader got the conclusion but names it the likeliest give-up point. One paragraph packs buffering, two handler branches and the unexplained "ASGITransport". It needs a step figure.
2. **Section 8.** "Jitter" and "full_jitter" are never defined. The second flaky test is ambiguous about which test is culprit and which victim. "The cap" is 2.0 here but 8 in section 7. The pytest-randomly aside has garbled text at line 764 (a broken `&lt;seed&gt;` entity: "replayslt;seedthe printed seed ..."). This is a real defect.
3. **Test counts and layout.** Section 6's table counts the app's 14 and 10 but its "Caught in this lesson" column credits the lesson's own tests (property test, race, hang). Section 9 says "16 tests" in the unit job (14 + 2 property is never stated) and uses tests/unit and tests/integration, while section 1 says tests/test_units.py.
4. **Parameters never shown.** `how` in section 2 (no visible parametrize); `app_client` and `user` in section 5.
5. **Section 5 against section 9.** A deliberately failing deadline test beside "make the workflow a required check" raises how anything merges. The lesson never says the test is marked or excluded.
6. **Section 9 excerpt.** Called verbatim but omits `runs-on` for integration and how tests reach the Postgres service; `${{ github.ref }}` is unexplained.
7. **Section 7 lab text.** "all  mutants" and "(weak /, improved /)" show blanks in the text export, probably filled by script; worth checking.
