# Checker v3: lesson 3 against the reader's explanations

Overall: every EXPLAIN BACK is correct against the lesson. I found no statement that is wrong, and no number that is misquoted. The gaps are omissions, plus a few small additions.

## Per section

**Where we are.** Correct and complete. Added: nothing the lesson contradicts.

**1 Unit tests.** Correct. Skipped:
- the "Tempting, but wrong" claim (Dijkstra: tests show bugs, never their absence; the token check had every line run and still crashes);
- the circuit-breaker and monkeypatch example (the reader kept only the principle);
- "most of this lesson's tests start as a regression test".

**2 Test doubles.** Correct: fake passes (10, 0), one `asyncio.sleep(0)` gives 50 charged, mocks check conversations. Skipped:
- the reason the fake passes (the aside on awaits that never wait) is not in the explanation, although the explanation does say "nothing in the fake waits";
- the FakeStore code and the "A double is a claim about the dependency" idea.

**3 Integration tests.** Correct: 800/800 versus 0/800, 1.3 s, 0.09 s, 3.1 s. Skipped:
- the pool-of-10 overlap mechanism;
- the 40 to 50 charged and 0 to 9 balance spread (the explanation gives only 40 to 50);
- the CHECK constraint remark.

**4 Property-based.** Correct: input 88, '²²' to '²', 9 and 41 of 50, the 18-digit fix. Skipped: the second crash needs the id to pass the guard first (the explanation says only "non-ASCII tokens"). It also skipped the round-trip property.

**5 Fault injection.** Correct: 0.005 s, 0.312 s, 3.0 s, strict xfail, where the cut lands. Skipped:
- the fail/hang/cut definitions as separate modes;
- "reply quality is an eval, not a test";
- the xfail-versus-quarantine distinction.

Added: in its LOST AT, "two in-process links, both via transports". The lesson names a transport only for the app-to-stub link. How the test client reaches the app is not said.

**6 End-to-end.** Correct: 6.5 s, the 500, the cut with 5 tokens, 1 credit and no stored reply. Skipped:
- the first (passing) journey;
- the levels table's setup and run numbers (1.3 + 3.1, 0.07, 0.5, 0.37);
- the bytes-header workaround.

**7 Coverage and mutation.** Correct: 77%, 60%, 100% and 0%, 16 of 23 killed, 23 of 23 killed. Skipped:
- crash mutants versus value mutants;
- the interactive lab;
- 74% combined.

**8 Flaky.** Correct: 563 of 12,000 (4.7%), 2,000/2,000, 100 of 200. Skipped the aside's point that the assert, not the seed, fixed the jitter test. The explanation says "asserts the true bound and seeds", which is accurate but does not separate the two.

**9 CI.** Correct: 29 s, 12 s, skipped integration, pinned examples, cheapest first. Skipped:
- the concurrency and cancel-in-progress detail;
- the laptop-saves-'²' point (why a laptop would hide the CI gap);
- the nightly tier and merge queue (interview box).

**Summary.** Correct. Skipped the term table and the "what is still broken" handoff to lesson 4.

## Where the lesson itself is probably unclear (judged from the explanations)

1. **Section 2, why the fake passes.** The main line says the loop switches "where one actually waits". The reader treats `await` on a coroutine as a switch point. The refinement sits only in a closed aside. The reader's reported clash with lesson 1's summary is not checkable here. The lesson itself paraphrases lesson 1 as "whenever one waits", so the lesson is consistent with itself and the gap is just that `await` versus "waits" is not drawn on the main line.
2. **Section 5, the cut that passed.** Three ideas at once: two transports, buffering, and where the error lands. The handler sketch's comments point forward to it. The reader leans on the figure.
3. **Section 9.** YAML syntax (`>-`, `|`, `5432:5432`, health options) is explained only in asides. Also, '1.é' appears in the table as pinned before any text says it was pinned (section 4 shows only `@example("²")`).
4. **Section 4.** The second-crash sentence packs two cases into one nested parenthesis ("'٠' itself"). The reader also could not tell why 18 digits.
5. **Section 7.** The switch to the retry-policy module breaks the running world. "100% (all 4)" arcs and "21 ifs went one way only" next to 102 minus 61 are puzzling.
6. **Section 8.** How the culprit test "sets the model" (a global? an environment variable?) is unstated. Seed versus assert is clear only in the aside.
7. **Section 6.** The levels table mixes the app's own suite with the lesson's tests, and the explaining paragraph comes after the table.
8. **Opening puzzle table.** "Bearer" and "in the same process" are used before they are explained.
